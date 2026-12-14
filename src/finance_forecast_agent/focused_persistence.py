from __future__ import annotations

import hashlib
import json
import sys
import zipfile
from pathlib import Path
from typing import Any

from .evidence_output_contract import advisor_response_wire
from .focused_identity import canonical_json, identity
from .focused_state import atomic_json
from .task_queue import LocalTaskQueue, TaskRecord


def validate_advisor_wire_options(options: dict) -> None:
    """Admission only; mathematical and evidence validation stay in Controller.

    Missing/None retains the historical wire and never changes a frozen request.
    A new wire cannot silently opt an old profile into new response semantics.
    """
    wire = advisor_response_wire(options.get('advisor_wire_version'))
    if wire in {'evidence_decision_v4', 'evidence_decision_v5', 'evidence_decision_v6', 'evidence_decision_v7'}:
        strategy = options.get('feature_strategy') or {}
        if (options.get('change_scope') != 'feature_window_model' or not isinstance(strategy, dict)
                or strategy.get('arm', 'adaptive_batch') != 'adaptive_batch'
                or strategy.get('decision_support', 'J') != 'J' or strategy.get('feedback_support') == 'reference'):
            raise ValueError('Revision wire requires three-axis adaptive evidence research')
    if wire is not None and (wire not in {'evidence_decision_v2', 'evidence_decision_v3', 'evidence_decision_v4', 'evidence_decision_v5', 'evidence_decision_v6', 'evidence_decision_v7'}
            or options.get('research_protocol_id') != 'evidence_research_v1'
            or options.get('change_scope') not in {'feature_window','feature_window_model'}):
        raise ValueError('Unsupported advisor wire/protocol/profile pair')


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def manual_input_hashes(raw_spy_json, source_metadata):
    """Only the server computes this binding. Omitted metadata is bound as absent."""
    from .focused_feature_program import feature_capability

    def bounded_digest(path, limit):
        with Path(path).open('rb') as handle:
            data = handle.read(limit + 1)
        if len(data) > limit:
            raise ValueError('manual input exceeds the supported file size')
        return hashlib.sha256(data).hexdigest()

    cap = feature_capability()
    return {'raw_sha256': bounded_digest(raw_spy_json, cap['max_compute_bytes']),
            'source_metadata_sha256': bounded_digest(source_metadata, cap['max_json_bytes']) if source_metadata else None}


def manual_request(options, *, advisor_mode, budget=None):
    """Resolve the single controller contract. Do not silently discard conflicting inputs."""
    from .focused_research import manual_window_options
    profile = manual_window_options(options['manual_experiment'])
    expected_budget = profile.pop('budget')
    if advisor_mode != profile.pop('advisor_mode') or profile.pop('use_memory_prior') is not False:
        raise ValueError('manual experiment requires the local deterministic channel without memory')
    if budget is not None and budget != expected_budget:
        raise ValueError('manual experiment has a fixed one-step budget')
    profile['context_mode'] = 'compact_v1'
    if any(key not in profile or canonical_json(value) != canonical_json(profile[key])
           for key, value in options.items()):
        raise ValueError('manual experiment cannot override the fixed profile')
    return profile, expected_budget


def _validate_frozen_options(options):
    allowed = {"input_contract", "starting_baseline", "entry_mode", "change_scope", "allowed_feature_groups",
               "research_notes", "reviewed_evidence", "replay_call_ids", "literature_review_ids",
               "literature_project", "context_mode", "continuation_from", "feature_strategy",
               "diagnostic_mode", "research_protocol_id", "evidence_send_authorization", "advisor_wire_version",
               "manual_experiment", "manual_input_hashes"}
    if not isinstance(options, dict) or set(options) - allowed:
        raise ValueError("unsupported research request fields")
    if 'manual_experiment' in options or 'manual_input_hashes' in options:
        frozen = dict(options)
        hashes = frozen.pop('manual_input_hashes', None)
        if ('manual_experiment' not in frozen or not isinstance(hashes, dict)
                or set(hashes) != {'raw_sha256', 'source_metadata_sha256'}):
            raise ValueError('manual input binding required')
        profile, _ = manual_request(frozen, advisor_mode='deterministic')
        if set(frozen) != set(profile):
            raise ValueError('manual request missing frozen settings')
    validate_advisor_wire_options(options)


def focused_campaign_key(
    *,
    raw_spy_json: str | Path,
    source_metadata: str | Path | None,
    advisor_mode: str,
    rounds: int,
    candidates_per_round: int,
    max_fit_calls: int,
) -> str:
    raw = Path(raw_spy_json)
    payload = {
        "raw_sha256": _sha256(raw),
        "source_sha256": _sha256(Path(source_metadata)) if source_metadata and Path(source_metadata).exists() else None,
        "advisor_mode": advisor_mode,
        "rounds": int(rounds),
        "candidates_per_round": int(candidates_per_round),
        "max_fit_calls": int(max_fit_calls),
    }
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()[:24]


def submit_focused_campaign(
    queue: LocalTaskQueue,
    *,
    project_dir: str | Path,
    raw_spy_json: str | Path,
    source_metadata: str | Path | None = None,
    advisor_mode: str = "deterministic",
    fixture_dir: str | Path = "projects/finance_agent/llm_fixtures_focused",
    rounds: int = 3,
    candidates_per_round: int = 2,
    max_fit_calls: int = 40,
    start_immediately: bool = True,
    tenant_id: str = "default",
    use_memory_prior: bool = True,
    operation_id: str | None = None,
    research_options: dict[str, Any] | None = None,
    hold: bool = False,
    max_advisor_calls: int = 12,
    max_http_requests: int = 48,
    max_provider_seconds: float = 3600.0,
    expected_manual_inputs: dict | None = None,
) -> TaskRecord:
    options = json.loads(canonical_json(research_options or {}))
    if 'manual_input_hashes' in options:
        raise ValueError('manual input binding cannot be supplied as a research option')
    if 'manual_experiment' in options:
        from .focused_research import ResearchBudget
        budget = ResearchBudget(max_rounds=rounds, max_new_candidates_per_round=candidates_per_round,
            max_fit_calls=max_fit_calls, max_advisor_calls=max_advisor_calls, max_http_requests=max_http_requests,
            max_provider_seconds=max_provider_seconds)
        options, _ = manual_request(options, advisor_mode=advisor_mode, budget=budget)
        if use_memory_prior is not False:
            raise ValueError('manual experiment requires memory to be disabled')
        hashes = manual_input_hashes(raw_spy_json, source_metadata)
        if expected_manual_inputs is not None and hashes != expected_manual_inputs:
            raise ValueError('manual input changed since preflight')
        options['manual_input_hashes'] = hashes
    elif expected_manual_inputs is not None:
        raise ValueError('manual input binding requires a manual experiment')
    _validate_frozen_options(options)
    key = focused_campaign_key(
        raw_spy_json=raw_spy_json,
        source_metadata=source_metadata,
        advisor_mode=advisor_mode,
        rounds=rounds,
        candidates_per_round=candidates_per_round,
        max_fit_calls=max_fit_calls,
    )
    project = Path(project_dir).resolve()
    repo = Path(__file__).resolve().parents[2]
    source = {p.name: _sha256(p) for p in sorted(Path(__file__).parent.glob("*.py"))}
    provider = {}
    if advisor_mode == "live":
        from .llm_adapters import OpenAIJsonClient
        client = OpenAIJsonClient()
        provider = client.contract()
    key = identity({"data_request": key, "provider": provider, "project": str(project), "tenant": tenant_id,
                    "memory": use_memory_prior, "source": source, "max_advisor_calls": int(max_advisor_calls), "max_http_requests":int(max_http_requests), "max_provider_seconds":float(max_provider_seconds),
                    "fixture_dir": str(Path(fixture_dir).resolve()), "operation_id": operation_id}, domain="focused-submit-v2")
    if options:
        key = identity({"request": key, "options": options}, domain="focused-submit-options-v1")
    campaign_id = f"persistent-{key[:24]}"
    command = [
        sys.executable,
        str(repo / "scripts" / "run_focused_spy_campaign.py"),
        "--project-dir",
        str(project),
        "--raw-spy-json",
        str(Path(raw_spy_json).resolve()),
        "--advisor-mode",
        advisor_mode,
        "--fixture-dir",
        str(Path(fixture_dir).resolve()),
        "--rounds",
        str(int(rounds)),
        "--candidates-per-round",
        str(int(candidates_per_round)),
        "--max-fit-calls",
        str(int(max_fit_calls)),
        "--max-advisor-calls", str(int(max_advisor_calls)),
        "--max-http-requests", str(int(max_http_requests)),
        "--max-provider-seconds", str(float(max_provider_seconds)),
        "--campaign-id",
        campaign_id,
        "--resume-existing",
        "--state-db", str(queue.db.path),
        "--tenant-id", tenant_id,
    ]
    if options:
        request_path = project / "requests" / (key + ".json")
        expected = identity(options, domain="focused-options-v1")
        if request_path.exists():
            if identity(json.loads(request_path.read_text()), domain="focused-options-v1") != expected:
                raise ValueError("immutable research request has been modified")
        else:
            atomic_json(request_path, options)
        command.extend(["--request-json", str(request_path), "--request-hash", expected])
    if source_metadata:
        command.extend(["--source-metadata", str(Path(source_metadata).resolve())])
    if not use_memory_prior:
        command.append("--no-memory")
    return queue.submit(
        task_type="focused_campaign",
        command=command,
        cwd=repo,
        result_path=str(project / "focused_campaigns" / campaign_id / "campaign.json"),
        research_context={
            "run_mode": advisor_mode,
            "experiment_type": "forecast_only",
            "data_domain": "us_equity",
            "tenant_id": tenant_id, "project_dir": str(project), "campaign_id": campaign_id, "operation_id": operation_id,
            "expected_source": identity(source, domain="research-execution-source-v1"), "expected_provider": provider,
            "expected_raw_sha256": (options['manual_input_hashes']['raw_sha256']
                                    if 'manual_experiment' in options else _sha256(Path(raw_spy_json))),
        },
        start_immediately=start_immediately,
        idempotency_key=f"focused:{key}", hold=hold,
    )


def build_research_package(
    campaign_dir: str | Path,
    out_dir: str | Path | None = None,
    *,
    accepted_manifests: dict | None = None,
    expected_campaign: dict | None = None,
) -> tuple[Path, Path]:
    root = Path(campaign_dir)
    if root.is_symlink():
        raise ValueError("package root must not be a symlink")
    root = root.resolve()
    if not root.exists():
        raise FileNotFoundError(root)
    destination = Path(out_dir) if out_dir else root / "research_package"
    destination.mkdir(parents=True, exist_ok=True)
    files, content_bytes = [], {}
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise ValueError("package cannot include symlinks")
        if not path.is_file() or destination in path.parents:
            continue
        if root not in path.resolve().parents:
            raise ValueError("package file escapes campaign")
        rel = path.relative_to(root).as_posix()
        data = path.read_bytes()
        files.append({"path": rel, "sha256": hashlib.sha256(data).hexdigest(), "size": len(data)})
        content_bytes[rel] = data
    campaign_path = root / "campaign.json"
    campaign: dict[str, Any] = {}
    if campaign_path.exists():
        campaign = json.loads(content_bytes["campaign.json"])
    elif "campaign.partial.json" in content_bytes:
        campaign = json.loads(content_bytes["campaign.partial.json"])
    if accepted_manifests is not None and (
        expected_campaign is None or json.dumps(campaign, sort_keys=True) != json.dumps(expected_campaign, sort_keys=True)
    ):
        raise ValueError("workspace campaign changed before comparison export")
    snapshot = campaign.get("literature_snapshot")
    if snapshot is None and "literature/snapshot.json" in content_bytes:
        snapshot = json.loads(content_bytes["literature/snapshot.json"])
    restricted = any(not row.get("literature_binding", {}).get("redistribute_excerpt", False)
                     or (row.get("reviewed_recipe") is not None and not row["reviewed_recipe"].get("redistribute_program", False))
                     for row in (snapshot or []))
    omitted_files = []
    if restricted:
        # No raw prompt, explanation, reviewed quote, contract or event is copied.
        # Numeric prediction rows and allow-listed execution fields remain auditable.
        permitted = {}
        for rel, data in content_bytes.items():
            if rel.startswith("predictions/") and rel.endswith(".json"):
                permitted[rel] = data
            elif rel.startswith("manifests/") and rel.endswith(".json"):
                obj = json.loads(data)
                fields = {"schema_version", "campaign_id", "candidate_id", "candidate_fingerprint", "role",
                          "model_family", "requested_model_params", "effective_estimator_params", "actual_feature_columns",
                          "expected_feature_columns", "split_spec", "evaluation_policy", "fit_calls", "folds",
                          "dataset_fingerprint", "task_contract_hash", "execution_status", "conformance"}
                permitted[rel] = json.dumps({k:v for k,v in obj.items() if k in fields}, sort_keys=True).encode()
        omitted_files = sorted(set(content_bytes)-set(permitted))
        summary = {k:campaign.get(k) for k in ("execution_status", "research_outcome", "fit_calls",
            "best_candidate_id", "confirmation_status", "scientific_claim")}
        summary["literature_references"] = [{"review_id":r["evidence_id"], "revision":r["revision"],
            "source_hashes":r["literature_binding"]["source_hashes"]} for r in snapshot or []]
        summary["scope"] = "reference_only_no_source_derived_narratives; full local audit retained"
        permitted["reference_summary.json"] = json.dumps(summary,sort_keys=True).encode()
        content_bytes = permitted
        files = [{"path":rel,"sha256":hashlib.sha256(data).hexdigest(),"size":len(data)} for rel,data in sorted(permitted.items())]
    # Build the human entry only after redistribution filtering; never revive
    # omitted literature, prompts or narratives in the readable projection.
    from .focused_summary import render_research_report
    report = render_research_report(campaign, restricted=restricted, manifests=accepted_manifests).encode('utf-8')
    content_bytes['REPORT.html'] = report
    files = [r for r in files if r['path'] != 'REPORT.html']
    files.append({'path': 'REPORT.html', 'sha256': hashlib.sha256(report).hexdigest(), 'size': len(report)})
    index = {
        "schema_version": "focused_research_package_v1",
        "entrypoint": "REPORT.html",
        "campaign_id": (campaign.get("campaign") or {}).get("campaign_id", root.name),
        "execution_status": campaign.get("execution_status", "partial_or_interrupted"),
        "research_outcome": campaign.get("research_outcome", "inconclusive"),
        "complete_campaign": campaign_path.exists(),
        "export_scope": "reference_only" if restricted else "complete_local_artifacts",
        "omitted_files": omitted_files,
        "files": files,
        "limitations": [
            "package preserves development evidence and does not upgrade exposed data to independent confirmation",
            "missing artifacts remain missing rather than being fabricated",
            *( ["restricted source/program content omitted; this package is not independently executable"] if restricted else []),
        ],
    }
    index_path = destination / "research_package.json"
    index_path.write_text(json.dumps(index, indent=2, ensure_ascii=False), encoding="utf-8")
    zip_path = destination / f"{root.name}.research-package.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.write(index_path, arcname="research_package.json")
        for row in files:
            archive.writestr(row["path"], content_bytes[row["path"]])
    return index_path, zip_path


def load_research_request(path: str | Path | None, expected_hash: str | None) -> dict:
    if path is None:
        return {}
    target = Path(path)
    if not expected_hash or target.is_symlink():
        raise ValueError("research request requires a trusted expected hash and regular file")
    payload = json.loads(target.read_bytes())
    if identity(payload, domain="focused-options-v1") != expected_hash:
        raise ValueError("frozen research request hash mismatch")
    _validate_frozen_options(payload)
    return payload
