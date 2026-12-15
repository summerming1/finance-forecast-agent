"""Read-only evidence for completed workspace comparisons. No evaluator or selection logic."""

from __future__ import annotations

import hashlib
import io
import json
import math
import os
import re
import zipfile
from datetime import date
from html import escape
from pathlib import Path

from finance_forecast_agent.focused_diagnostics import aligned_predictions, relative_group_losses
from finance_forecast_agent.focused_identity import identity
from finance_forecast_agent.focused_summary import build_candidate_comparison


def enabled():
    return os.environ.get("FFA_WORKSPACE_U1", "1") != "0"


def allowed(current):
    p = current["payload"]
    if not enabled() or current["task"]["status"] != "completed" or p.get("execution_status") != "completed":
        return False
    # A legacy snapshot stored separately cannot establish redistribution rights here.
    if p.get("literature_snapshot") is None and (Path(current["root"]) / "literature/snapshot.json").exists():
        return False
    return all(
        row.get("literature_binding", {}).get("redistribute_excerpt")
        and (row.get("reviewed_recipe") is None or row["reviewed_recipe"].get("redistribute_program"))
        for row in p.get("literature_snapshot") or []
    )


def _require(ok):
    if not ok:
        raise ValueError("证据与已验收记录不一致，请核对批次、样本和文件摘要。")


def _prediction(store, current, result):
    campaign = current["payload"]["campaign"]["campaign_id"]
    cid = result["candidate"]["candidate_id"]
    entry = store.get("campaign:" + campaign, "result:" + cid)
    if not entry or not result.get("prediction_artifact_ref"):
        return None
    row = entry["row"].get("result", entry["row"])
    rel = result["prediction_artifact_ref"]
    _require(
        all(
            row.get(k) == result.get(k)
            for k in ("candidate", "execution_manifest_ref", "prediction_artifact_ref", "metrics", "fold_metrics")
        )
    )
    refs = [ref for ref in entry["artifacts"] if ref["path"] == rel]
    root = Path(current["root"])
    path = root / rel
    _require(
        len(refs) == 1
        and not Path(rel).is_absolute()
        and not root.is_symlink()
        and not path.is_symlink()
        and not path.parent.is_symlink()
        and path.parent == root / "predictions"
        and root.resolve() in path.resolve().parents
    )
    data = path.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    _require(digest == refs[0]["sha256"])
    obj = json.loads(data)
    manifest = current["accepted_manifests"][cid]
    _require(
        obj["campaign_id"] == campaign
        and obj["candidate_id"] == cid
        and obj["candidate_fingerprint"] == row["candidate"]["candidate_fingerprint"]
    )
    for key in (
        "task_id",
        "task_version",
        "dataset_fingerprint",
        "split_spec",
        "evaluation_policy",
        "candidate_fingerprint",
    ):
        _require(obj[key] and obj[key] == manifest[key])
    return obj, rel, digest


def _targets(obj, manifest, *, legacy_csv=False):
    expected = [(f["fold_id"], key) for f in manifest["fold_row_contracts"] for key in f["test_row_ids"]]
    rows = obj["rows"]
    _require(len(rows) == len(expected))
    complete = not legacy_csv
    indices = ("fold_id", "row_id") if legacy_csv else ("fold_id", "row_id", "raw_row_id")
    prior = None
    for r, target in zip(rows, expected, strict=True):
        _require(all(type(r.get(k)) is int and r[k] >= 0 for k in indices))
        _require((r["fold_id"], r["row_id"]) == target)
        _require(all(type(r[k]) in (int, float) and math.isfinite(r[k]) for k in ("y_pred", "y_true")))
        dates = [r.get(k) for k in ("decision_time", "session_date", "target_observed_at")]
        if any(v is None for v in dates):
            complete = False
            continue
        _require(all(isinstance(v, str) and date.fromisoformat(v).isoformat() == v for v in dates))
        _require(dates[0] == dates[1] < dates[2] and (not prior or prior < dates[0]))
        prior = dates[0]
    return complete


def _close(a, b):
    _require(math.isclose(a, b, rel_tol=0, abs_tol=1e-12))


def _slices(pair, child, start, diagnostic):
    left, right = aligned_predictions(child, start)
    groups = None
    if diagnostic and isinstance(diagnostic.get("volatility_groups"), list):
        _require(diagnostic["prediction_hash"] == identity(child, domain="diagnostic-prediction-v1"))
        groups = diagnostic["volatility_groups"]
        for g in groups:
            _require(all(type(k) is int for k in g["rows"]))
    losses = relative_group_losses(child, start, groups)
    folds = []
    for f in pair["fold_deltas"]:
        i = f["fold_id"]
        high = set(groups[i]["rows"]) if groups else None
        days = []
        for a, b in zip(left, right, strict=True):
            if a["fold_id"] != i:
                continue
            x, y = abs(a["y_pred"] - a["y_true"]), abs(b["y_pred"] - b["y_true"])
            days.append(
                {
                    "decision": a["decision_time"],
                    "target": a["target_observed_at"],
                    "row_id": a["row_id"],
                    "current": x,
                    "start": y,
                    "delta": x - y,
                    "high": a["row_id"] in high if high is not None else None,
                }
            )
        n = len(days)
        _require(n == f["test_count"] and n > 0)
        for k, metric in (
            ("current", "current_mae"),
            ("start", "reference_mae"),
            ("delta", "mae_delta_current_minus_reference"),
        ):
            _close(math.fsum(d[k] for d in days) / n, f[metric])
        buckets = [r for r in losses["folds"] if r["fold_id"] == i and r["group"] != "all"]
        if buckets:
            _require(sum(r["rows"] for r in buckets) == n)
            _close(
                math.fsum(r["loss_delta"] * r["rows"] for r in buckets if r["rows"]) / n,
                f["mae_delta_current_minus_reference"],
            )
        folds.append(
            {
                **f,
                "fold_number": i + 1,
                "better": sum(d["delta"] < 0 for d in days),
                "worse": sum(d["delta"] > 0 for d in days),
                "flat": sum(d["delta"] == 0 for d in days),
                "groups": buckets,
                "days": days,
            }
        )
    return folds, losses["overall"]


def summaries(payload, comparisons):
    """Compute descriptive contributions only when every denominator is available."""
    start = payload.get("research_start_candidate_id")
    out = {}
    for cid, view in comparisons.items():
        valid = {r["reference_candidate_id"]: r for r in view["comparisons"] if r["comparable"]}
        pair = valid.get(start)
        if not pair or not pair["fold_metrics_complete"]:
            continue
        rows = pair["fold_deltas"]
        weights = [-r["mae_delta_current_minus_reference"] * r["test_count"] for r in rows]
        net = math.fsum(weights)
        n = sum(r["test_count"] for r in rows)
        top = weights.index(max(weights))
        out[cid] = {
            "screen_gain": valid.get(view["selection_reference_id"], {}).get("relative_mae_improvement"),
            "count": n,
            "top_fold": rows[top]["fold_id"] + 1,
            "share": weights[top] / net if net > n * 1e-12 else None,
        }
    return out


def evidence(store, current, cid):
    if not allowed(current):
        raise PermissionError("当前记录未开放逐日核对。")
    p = current["payload"]
    campaign = p["campaign"]["campaign_id"]
    _require(current["task"]["research_context"]["campaign_id"] == campaign)
    manifests = current["accepted_manifests"]
    items = {
        i["candidate"]["candidate_id"]: i["result"]
        for b in p["rounds"]
        for i in b["items"]
        if i.get("status") == "completed" and i.get("candidate") and i.get("result")
    }
    if cid not in items:
        raise ValueError("请选择本批已完成的研究候选。")
    view = build_candidate_comparison(p, manifests, cid)
    summary = summaries(p, {cid: view}).get(cid)
    if not summary:
        return None
    start = p["research_start_candidate_id"]
    pair = next(x for x in view["comparisons"] if x["reference_candidate_id"] == start)
    controls = list(p["baseline_results"])
    if p.get("incumbent_result"):
        controls.append(p["incumbent_result"])
    origin = next(x for x in controls if x["candidate"]["candidate_id"] == start)
    blobs = [_prediction(store, current, result) for result in (items[cid], origin)]
    if not all(blobs):
        return None
    child, ref = (b[0] for b in blobs)
    # Original explore CSVs did not have a price-row mapping. Preserve their
    # verified summary and original download. Never invent a raw price index.
    legacy_csv = (
        (p["campaign"].get("research_options") or {}).get("change_scope") == "explore"
        and not p["campaign"]["dataset"].get("feature_protocol")
        and all("raw_row_id" not in row for artifact in (child, ref) for row in artifact["rows"])
    )
    has_dates = [_targets(a, manifests[a["candidate_id"]], legacy_csv=legacy_csv) for a in (child, ref)]
    if legacy_csv:
        aligned_predictions(child, ref)
    if not all(has_dates):
        return None
    diag = next(
        (d for d in (p.get("diagnostic_research") or {}).get("diagnostics", []) if d["candidate_id"] == cid), None
    )
    if diag:
        accepted = store.get("campaign:" + campaign, "diagnostic:" + cid)
        if not accepted:
            diag = None
        else:
            _require(accepted["body"] == diag)
    folds, overall = _slices(pair, child, ref, diag)
    _close(overall["candidate_mae"], items[cid]["metrics"]["mae"])
    _close(overall["reference_mae"], origin["metrics"]["mae"])
    return {
        **summary,
        "campaign_id": campaign,
        "candidate_id": cid,
        "reference_id": start,
        "screen_id": view["selection_reference_id"],
        "gain": pair["relative_mae_improvement"],
        "overall": overall,
        "folds": folds,
        "sources": {rel: digest for _, rel, digest in blobs},
    }


def read_fold(store, current, args):
    if set(args) != {"project_id", "campaign_id", "candidate_id", "fold_id"} or type(args["fold_id"]) is not int:
        raise ValueError("请指定本批候选及折次。")
    _require(current["payload"]["campaign"]["campaign_id"] == args["campaign_id"])
    result = evidence(store, current, args["candidate_id"])
    if not result:
        return {"available": False}
    folds = result["folds"]
    i = args["fold_id"]
    if not 0 <= i < len(folds) or folds[i]["fold_id"] != i:
        raise ValueError("无此折次。")
    return {**args, "available": True, "reference_id": result["reference_id"], "fold": folds[i]}


def _section(x):
    def gain(v):
        return f"{v:+.2%}" if v is not None else "不可用"

    parts = [
        f"<h3>{escape(x['candidate_id'])} · 共 {x['count']} 日</h3>",
        f"<p>相对起点 {escape(x['reference_id'])} 改善 {gain(x['gain'])}　相对筛选参照 {escape(x['screen_id'] or '未记录')} 改善 {gain(x['screen_gain'])}</p>",
    ]
    if x["share"] is not None:
        parts.append(f"<p>第 {x['top_fold']} 折占本批净改善的 {x['share']:.2%}。各折按样本量加权。</p>")
    for f in x["folds"]:
        parts.append(
            f"""<details><summary>第 {f["fold_number"]} 折 · {f["test_count"]} 日 · 改善 {f["better"]} 日 / 变差 {f["worse"]} 日 / 持平 {f["flat"]} 日 · 平均差 {f["mae_delta_current_minus_reference"]:+.8f}</summary>"""
        )
        for g in f["groups"]:
            label = "高波动" if g["group"] == "high_volatility" else "其他"
            value = f"{g['rows']} 日，平均差 {g['loss_delta']:+.8f}" if g["rows"] else "无样本"
            parts.append(f"<p>候选自动诊断 · {label}组　{value}</p>")
        parts.append(
            "<table><tr><th>决策日</th><th>目标可见日</th><th>起点误差</th><th>本次误差</th><th>差值</th></tr>"
        )
        for d in f["days"]:
            parts.append(
                f"""<tr><td>{d["decision"]}</td><td>{d["target"]}</td><td>{d["start"]:.8f}</td><td>{d["current"]:.8f}</td><td>{d["delta"]:+.8f}</td></tr>"""
            )
        parts.append("</table></details>")
    return "".join(parts)


def _numbered_report(report):
    # The legacy report mixes display labels and zero-based raw IDs.
    # Limit conversion to its metrics table and diagnostic line, never author text.
    header = "<th>对象</th><th>fold</th><th>目标数</th><th>MAE</th></tr>"
    head, sep, tail = report.partition(header)
    if sep:
        cells, end, rest = tail.partition("</table>")
        _require(bool(end))
        cells = re.sub(r"(<tr><td>[^<]*</td><td>)([0-9]+)(</td>)", lambda m: m[1] + str(int(m[2]) + 1) + m[3], cells)
        report = head + sep.replace("fold", "折次") + cells + end + rest
    return re.sub(r"<p>fold ([0-9]+)；保存数值：", lambda m: f"<p>第 {int(m[1]) + 1} 折，保存数值为 ", report)


def annotated_download(store, current, data):
    """Enhance only the complete UI download, preserving the canonical on-disk package."""
    if not allowed(current):
        return data
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        index = json.loads(z.read("research_package.json"))
        if index["export_scope"] != "complete_local_artifacts" or not index["complete_campaign"]:
            return data
        p = current["payload"]
        _require(index["campaign_id"] == p["campaign"]["campaign_id"] and json.loads(z.read("campaign.json")) == p)
        items = [
            i["candidate"]["candidate_id"]
            for b in p["rounds"]
            for i in b["items"]
            if i.get("status") == "completed" and i.get("candidate") and i.get("result")
        ]
        views = [v for cid in items if (v := evidence(store, current, cid))]
        if not views:
            return data
        for v in views:
            for rel, digest in v["sources"].items():
                _require(hashlib.sha256(z.read(rel)).hexdigest() == digest)
        report = _numbered_report(z.read("REPORT.html").decode())
        extra = "<h2>逐日证据 · 开发验证</h2><p>绝对误差按本次减起点计算，正数表示变差。完整精度见 daily_evidence.json。分组为事后观察，不改变冻结选择。</p>"
        extra += "".join(_section(v) for v in views)
        added = {
            "REPORT.html": (report.removesuffix("</html>") + extra + "</html>").encode(),
            "daily_evidence.json": json.dumps(views, ensure_ascii=False, allow_nan=False).encode(),
        }
        index["files"] = [r for r in index["files"] if r["path"] not in added]
        index["files"].extend(
            {"path": k, "size": len(v), "sha256": hashlib.sha256(v).hexdigest()} for k, v in added.items()
        )
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as out:
            out.writestr("research_package.json", json.dumps(index, ensure_ascii=False, indent=2))
            for r in index["files"]:
                path = r["path"]
                value = added[path] if path in added else z.read(path)
                _require(len(value) == r["size"] and hashlib.sha256(value).hexdigest() == r["sha256"])
                out.writestr(path, value)
        return buf.getvalue()
