"""Offline R2-01a shadow review of synthetic answers only. Never dispatch or score prose."""

import json
import math
from hashlib import sha256

from core_decision_materials import evaluate_response

from finance_forecast_agent import decision_comparison as comparisons
from finance_forecast_agent import grouped_decision as grouped
from finance_forecast_agent.decision_batch import measured_purpose, objects
from finance_forecast_agent.diagnostic_measurements import bind_measurement

PROFILE = "author_budget_v1"
MEASURE = "paired_group_loss"


def _simulation(source):
    if source.get("provenance") != "simulation_only/assistant_authored_semantic_fixture":
        raise ValueError("only offline semantic fixtures")


def project(packet, follow):
    """One selected view only. Visible summaries do not imply dispatch availability."""
    source = grouped.verify_prompt(packet)
    _simulation(source)
    contract = source["compact_decision_contract"]
    if contract.get("comparison_profile") != PROFILE:
        raise ValueError("requires author budget control")
    views = comparisons._views(contract)
    if follow not in views:
        raise ValueError("missing visible comparison")
    handles = comparisons._pair(views[follow], contract)
    ids = [contract["bindings"]["controls"][h] for h in handles]
    scope = views[follow]["scope"]
    bound = bind_measurement(MEASURE, *ids, scope, [], None, source["available_objects"], source["available_variables"])
    labels = objects(contract)
    purpose = measured_purpose(
        {"measurement": MEASURE, "subject": labels[handles[0]], "reference": labels[handles[1]]}, source
    )
    known = comparisons.known_readings(contract, views, MEASURE, handles)
    return dict(
        follow=follow,
        fact=contract["bindings"]["facts"][views[follow]["fact"]],
        method_difference=purpose,
        scope=scope,
        fold_count=source["planning_fold_count"],
        visible_overall=comparisons.known_readings(contract, views, "paired_loss", handles),
        visible_group=known,
        availability="read_or_audit" if known else "request_only",
        mask_identity="UNVERIFIED",
        **{
            key: bound[key]
            for key in (
                "measurement",
                "objects",
                "reference_role",
                "mask_reference",
                "loss_direction",
                "actual_returns",
            )
        },
    )


def _json(value):
    # Typed comparison: true, 1 and 1.0 are distinct in annotated identities.
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def _check(note, required, view):
    if note is None:
        return "needs_declaration"
    free = {"kind", "axis", "fold_id", "group", "expected"}
    if set(note) != set(required) | free or any(_json(note[k]) != _json(v) for k, v in required.items()):
        return "binding_conflict"
    if len(required["tests"]) != 1:
        return "multiple_claims_pending_review"
    if note["kind"] == "mechanism":
        return "indirect_claim"
    if note["axis"] != "frozen_volatility":
        return "unsupported_axis"
    if (
        note["kind"] != "observable"
        or type(note["fold_id"]) is not int
        or not 0 <= note["fold_id"] < view["fold_count"]
        or note["group"] not in ("high_volatility", "other")
        or note["expected"] not in ("higher", "lower")
    ):
        return "binding_conflict"
    return "compatible_pending_review"


def review(source, text, notes):
    """Compile unchanged first. Input notes are a separate fixture, never an answer repair.

    Strict rejections propagate as before. Return the entire original (including
    reasons, dependencies, versions and branches) even on a shadow conflict.
    """
    _simulation(source)
    packet = grouped.prepare_comparison_prompt(source, profile=PROFILE)
    original = evaluate_response(text, {"payload": packet, "canonical_prompt": source, "case_id": source["case_id"]})
    binding = original["binding"]
    digest = sha256(text.encode()).hexdigest()
    result = {
        "original": original,
        "answer_sha256": digest,
        "notes_sha256": sha256(_json(notes).encode()).hexdigest(),
        "annotation_status": "not_applicable",
        "slots": {},
        "views": {},
        "scientific_review": "NOT_RUN",
        "joint_acceptance": "NOT_RUN",
    }
    slots = result["slots"]
    measures = {row["action_ordinal"]: row for row in binding["measurement_bindings"]}
    pending = {}
    for i, (intent, action) in enumerate(
        zip(binding["research_intents"], original["canonical"]["hypotheses"], strict=True)
    ):
        slot = intent["slot"]
        link = intent.get("comparison", {})
        measure = measures.get(i, {})
        if action["action_type"] == "stop":
            slots[slot] = "stop_pending_review"
        elif link.get("existing_readings"):
            slots[slot] = "audit_no_new_reading"
        elif measure.get("measurement") != MEASURE or not link.get("follow"):
            slots[slot] = "outside_pilot"
        else:
            view = project(packet, link["follow"])
            result["views"][slot] = view
            if view["method_difference"] != "training_window":
                slots[slot] = "outside_pilot"
                continue
            keys = ("objects", "measurement", "mask_reference", "loss_direction", "reference_role", "actual_returns")
            if (
                any(measure[k] != view[k] for k in keys)
                or measure["query"]["kind"] != "DQ-05"
                or measure["query"]["scope"] != view["scope"]
                or link["objects"] != view["objects"]
                or view["visible_group"]
                or view["reference_role"] != "frozen_group_reference"
                or "paired_overall_and_group_absolute_loss_if_two_objects" not in view["actual_returns"]
            ):
                slots[slot] = "projection_conflict"
                continue
            pending[slot] = dict(
                slot=slot,
                answer_sha256=digest,
                request_hash=binding["request_hash"],
                tests=action["hypothesis_refs"],
                follow=link["follow"],
                scope=view["scope"],
                quantity="mae_delta",
                **{k: measure[k] for k in ("objects", "measurement", "mask_reference", "loss_direction")},
            )
    by_slot = {}
    if not isinstance(notes, list):
        raise TypeError("expected a list of fixture annotations")
    for note in notes:
        key = note.get("slot") if isinstance(note, dict) else None
        if not isinstance(key, str) or key not in pending or key in by_slot:
            result["annotation_status"] = "invalid_slots"
            slots.update(dict.fromkeys(pending, "invalid_slots"))
            return result
        by_slot[key] = note
    for slot, required in pending.items():
        slots[slot] = _check(by_slot.get(slot), required, result["views"][slot])
    if "projection_conflict" in slots.values():
        result["annotation_status"] = "projection_conflict"
    elif pending:
        result["annotation_status"] = (
            "consistent_pending_review"
            if all(slots[k] == "compatible_pending_review" for k in pending)
            else "unverified"
        )
    return result


def local_feedback(expected, status, row):
    """Compare one already scoped, eligible fixture receipt. Never infer an explanation."""
    if expected not in ("higher", "lower"):
        raise ValueError("explicit prediction required")
    if status in ("failed", "not_run"):
        return status
    if status != "available" or not row:
        return "unavailable"
    n = row.get("rows")
    if type(n) is not int or n < 0:
        return "unavailable"
    if not n:
        return "no_sample"
    a, b = row.get("candidate_mae"), row.get("reference_mae")
    if any(type(x) not in (float, int) or not math.isfinite(x) or x < 0 for x in (a, b)):
        return "unavailable"
    if "loss_delta" in row:
        d = row["loss_delta"]
        if type(d) not in (float, int) or not math.isclose(a - b, d, abs_tol=1e-12):
            return "unavailable"
    if a == b:
        return "flat"
    return "aligned" if (a > b) == (expected == "higher") else "opposed"
