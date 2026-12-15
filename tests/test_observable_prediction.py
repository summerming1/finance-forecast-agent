"""R2-01b: local authored answers only, never provider evidence."""

import json
from copy import deepcopy

import pytest
from core_decision_materials import evaluate_response
from test_observable_review import packet, response

from finance_forecast_agent import grouped_decision as gd
from finance_forecast_agent.evidence_output_contract import check_selected_authoring_form

PROFILE = "observable_prediction_v1"
SELECTOR = "evidence_decision_v7_observable_prediction"
PREDICTION = {
    "kind": "observable",
    "axis": "frozen_volatility",
    "group": "high_volatility",
    "fold_id": 2,
    "direction": "higher",
}


@pytest.fixture(scope="module")
def control():
    return packet()


@pytest.fixture(scope="module")
def trial(control):
    return {**control, "payload": gd.prepare_comparison_prompt(control["canonical_prompt"], profile=PROFILE)}


def authored(job, kind="ok"):
    answer = response(job, kind)
    answer["actions"][-1]["prediction"] = PREDICTION.copy()
    return answer


def run(job, answer):
    return evaluate_response(json.dumps(answer, ensure_ascii=False), job)


def test_old_protocol_has_no_structured_declaration(control):
    for kind in ("ok", "rows", "cause"):
        result = run(control, response(control, kind))
        assert result["semantic_review"]["status"] == "REQUIRES_REVIEW"
        assert "observable_predictions" not in result["binding"]
    with pytest.raises(ValueError):
        run(control, authored(control))


def test_predict_in_original(trial):
    answer = authored(trial)
    result = run(trial, answer)
    binding = result["binding"]
    (prediction,) = binding["observable_predictions"]
    assert prediction["prediction"] == PREDICTION
    assert prediction["hypothesis_version"] == result["canonical"]["hypotheses"][0]["hypothesis_refs"][0]
    assert prediction["objects"] == ["comparison", "start"]
    assert prediction["slot"] == "A1"
    assert json.loads(result["semantic_review"]["original_response"]) == answer
    assert result["semantic_review"]["status"] == "REQUIRES_REVIEW"
    assert "source_obligations" not in gd.verify_prompt(trial["payload"])["compact_decision_contract"]
    check_selected_authoring_form(SELECTOR, trial["payload"])
    with pytest.raises(ValueError):
        check_selected_authoring_form("evidence_decision_v7_author_budget", trial["payload"])


@pytest.mark.parametrize(
    "key,value",
    [
        ("axis", "training_count"),
        ("kind", "mechanism"),
        ("group", "all"),
        ("group", "missing"),
        ("direction", "either"),
        ("fold_id", -1),
        ("fold_id", 4),
        ("fold_id", True),
        ("fold_id", 2.0),
        ("reference", "start"),
        ("hypothesis_version", ["mechanism", 1]),
    ],
)
def test_invalid_prediction_is_never_repaired(trial, key, value):
    raw = authored(trial, {"axis": "rows", "kind": "cause"}.get(key, "ok"))
    raw["actions"][0]["prediction"][key] = value
    original = deepcopy(raw)
    with pytest.raises(ValueError):
        run(trial, raw)
    assert raw == original


@pytest.mark.parametrize("role", ["training_window", "describe", "audit"])
@pytest.mark.parametrize("by_array", [False, True])
def test_role_and_array_cannot_bypass_prediction(trial, role, by_array):
    raw = response(trial, "ok")
    action = raw["actions"][0]
    c = gd.verify_prompt(trial["payload"])["compact_decision_contract"]
    assert c["window_groups"]["views"]["F1:0"] == "request"
    handles = {v: k for k, v in c["bindings"]["controls"].items()}
    action["compare"] = {role: [handles["comparison"], handles["start"]] if by_array else "F1:0"}
    with pytest.raises(ValueError, match="prediction requires"):
        run(trial, raw)
    action["prediction"] = PREDICTION.copy()
    result = run(trial, raw)
    assert result["binding"]["observable_predictions"][0]["objects"] == ["comparison", "start"]


@pytest.mark.parametrize("kind", ["audit", "stop", "ablate"])
def test_other_actions_unaffected(trial, control, kind):
    raw = response(trial, kind)
    new = run(trial, raw)
    old = run(control, raw)
    assert new["binding"]["observable_predictions"] == []
    assert new["binding"]["design_budgets"] == old["binding"]["design_budgets"]
    assert new["canonical"]["hypotheses"][0]["action_type"] == old["canonical"]["hypotheses"][0]["action_type"]
    with pytest.raises(ValueError):
        run(trial, authored(trial, kind))


def test_seen_reading_and_multiple_direct_versions(trial):
    with pytest.raises(ValueError, match="already visible"):
        run(trial, response(trial, "seen"))
    raw = authored(trial)
    raw["actions"][0]["tests"].append("H2")
    with pytest.raises(ValueError, match="one directly tested"):
        run(trial, raw)


def test_prose_cannot_be_mechanically_approved(trial):
    result = run(trial, authored(trial, "cause"))
    assert result["semantic_review"]["status"] == "REQUIRES_REVIEW"
    assert result["binding"]["observable_predictions"][0]["hypothesis_version"] == ["mechanism", 1]


@pytest.mark.parametrize("reverse", [False, True])
def test_slot_binding_recovery_and_tamper(trial, reverse):
    from finance_forecast_agent.compact_decision import expand_persisted_decision

    raw = authored(trial, "two")
    if reverse:
        raw["actions"].reverse()
    result = run(trial, raw)
    saved = {"expanded_advice": result["canonical"], "binding": result["binding"]}
    frozen = json.loads(json.dumps(trial["payload"], sort_keys=True))
    _, b = expand_persisted_decision(raw, frozen, accepted_context=None, recorded=saved)
    (item,) = b["observable_predictions"]
    assert item["slot"] == "A1" and item["request_id"] == result["canonical"]["hypotheses"][0]["evidence_request"]["id"]
    for field, value in [
        ("hypothesis_version", ["mechanism", 2]),
        ("slot", "A2"),
        ("objects", ["start", "comparison"]),
    ]:
        changed = deepcopy(saved)
        changed["binding"]["observable_predictions"][0][field] = value
        with pytest.raises(ValueError, match="binding mismatch"):
            expand_persisted_decision(raw, frozen, accepted_context=None, recorded=changed)
    next(a for a in raw["actions"] if "prediction" in a)["prediction"]["direction"] = "lower"
    with pytest.raises(ValueError, match="binding mismatch"):
        expand_persisted_decision(raw, frozen, accepted_context=None, recorded=saved)


def test_shared_schema_and_visibility(control, monkeypatch):
    from finance_forecast_agent import llm_adapters as adapter
    from finance_forecast_agent.compact_decision import prepare_prompt

    source = deepcopy(control["canonical_prompt"])
    source["diagnostic_research_policy"]["diagnostic_visibility"] = "off"
    with pytest.raises(ValueError):
        prepare_prompt(source, wire_version=SELECTOR)
    source = control["canonical_prompt"]
    serialize = adapter.serialize_prompt_payload

    def force_shared(p):
        if p.get("compact_decision_contract", {}).get("schema_style") == "full":
            return "a" * 64001
        return serialize(p)

    monkeypatch.setattr(adapter, "serialize_prompt_payload", force_shared)
    payload = prepare_prompt(source, wire_version=SELECTOR)
    assert gd.verify_prompt(payload)["compact_decision_contract"]["schema_style"] == "shared"
    job = {**control, "payload": payload}
    run(job, authored(job))
    with pytest.raises(ValueError):
        run(job, response(job, "ok"))
    monkeypatch.undo()
    assert serialize(control["payload"]) == serialize(gd.prepare_comparison_prompt(source, profile="author_budget_v1"))


def receipt(scale=2.0, empty=False, reverse=False):
    from test_diagnostic_measurements import bind, objects

    from finance_forecast_agent.focused_diagnostics import dispatch_diagnostic_query

    q = bind("paired_group_loss", "B")["query"]
    if reverse:
        q["object_ids"].reverse()
    source = objects(scale)
    if empty:
        source["B"]["diagnostic"]["volatility_groups"][0]["rows"] = []
    out = dispatch_diagnostic_query(q, source, campaign_id="local")
    request = {
        "request": {"query": q, "id": "op"},
        "hypothesis_refs": [["h", 2]],
        "owner_campaign_id": "local",
        "result_ids": ["local:query:" + out["result_hash"]],
        "status": out["status"],
    }
    declared = {
        "request_id": "op",
        "objects": q["object_ids"],
        "prediction": {**PREDICTION, "fold_id": 0},
        "hypothesis_version": ["h", 2],
    }
    return declared, request, out


@pytest.mark.parametrize("scale,expected", [(0.5, "opposed"), (2.0, "aligned"), (1.0, "flat")])
def test_actual_measurement(scale, expected):
    from finance_forecast_agent.observable_prediction import observation

    item, request, out = receipt(scale)
    result = observation(item, request, out)
    assert result["status"] == expected and result["rows"] == 1
    assert result["loss_delta"] == pytest.approx(result["candidate_mae"] - result["reference_mae"])
    item["prediction"]["direction"] = "lower"
    assert (
        observation(item, request, out)["status"]
        == {"aligned": "opposed", "opposed": "aligned", "flat": "flat"}[expected]
    )


def test_reverse_requires_fresh_reference_mask():
    from finance_forecast_agent.observable_prediction import observation

    a, r, o = receipt(empty=True)
    result = observation(a, r, o)
    assert result["status"] == "no_sample" and result["candidate_mae"] is None
    b, s, t = receipt(empty=True, reverse=True)
    with pytest.raises(ValueError):
        observation(b, s, o)
    reverse = observation(b, s, t)
    assert reverse["rows"] == 1 and reverse["mask_hash"] != result["mask_hash"]


@pytest.mark.parametrize("key", ["owner", "body", "id", "version", "query", "hash"])
def test_corrupt_or_foreign_receipt_rejected(key):
    from finance_forecast_agent.observable_prediction import observation

    a, r, o = receipt()
    if key == "owner":
        r["owner_campaign_id"] = "other"
    elif key == "body":
        o["paired_group_losses"]["folds"][1]["loss_delta"] = 0
    elif key == "id":
        a["request_id"] = "stale"
    elif key == "version":
        r["hypothesis_refs"][0][1] = 3
    elif key == "query":
        r["request"]["query"] = {**r["request"]["query"], "object_ids": ["B", "A"]}
    else:
        o["result_hash"] = "unknown"
    with pytest.raises(ValueError):
        observation(a, r, o)


def test_missing_not_zero_and_bounded_view():
    from finance_forecast_agent.observable_prediction import observation, restrict_feedback

    a, r, o = receipt()
    assert observation(a, r, None) == {"status": "not_run"}
    r["status"] = "failed"
    assert observation(a, r, None) == {"status": "failed"}
    r.update(ref="r", observable_prediction={"observation": observation(a, r, o)})
    for visible, refs, keep in [(True, ["r"], True), (False, ["r"], False), (True, [], False)]:
        view = {"requests": [deepcopy(r)], "evidence": {r["result_ids"][0]: {"request_refs": refs}}}
        restrict_feedback(view, visible)
        assert ("observable_prediction" in view["requests"][0]) == keep
