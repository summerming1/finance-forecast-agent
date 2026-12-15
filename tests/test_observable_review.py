"""Simulation only. These declarations are authored test data, never model output."""

import hashlib
import json
from copy import deepcopy

import pytest
import test_decision_comparison
import test_pair_delivery
from core_decision_materials import _case, evaluate_response
from observable_review import local_feedback, project, review
from test_comparison_origins import diagnostic
from test_decision_comparison import diagnostic as old_diagnostic
from test_decision_comparison import reply
from test_decision_measurement_index import _parts
from test_pair_delivery import driver

from finance_forecast_agent import decision_comparison as dc
from finance_forecast_agent import grouped_decision as gd
from finance_forecast_agent.decision_measurement_index import by_measurement

context = test_decision_comparison.context
ledger = test_pair_delivery.ledger


def packet():
    canonical, _ = _case(
        "dev-window",
        "window_contrast",
        "feature_window_model",
        paired={
            "period": 21,
            "control": [0.02] * 4,
            "candidate": [0.019, 0.019, 0.021, 0.018],
            "declaration": "dev-window",
        },
    )
    p = gd.prepare_comparison_prompt(canonical, profile="author_budget_v1")
    return {"payload": p, "canonical_prompt": canonical, "case_id": "dev-window"}


def response(job, kind):
    c = gd.verify_prompt(job["payload"])["compact_decision_contract"]
    f = next(x[0] for x in c["numeric_facts"]["views"]["rows"] if x[2] == "paired_mae")
    obs = {
        k: {
            "assessment": "not_distinguished",
            "finding": "总体改善但第三折变差，机制未决。" if k == f else "相关性不能确定窗口效应。",
            "open_question": "高波动组是否也变差？",
            "disposition": "evaluated",
        }
        for k in c["bindings"]["facts"]
    }
    r = {
        "schema_version": "evidence_decision_v7",
        "question_updates": [],
        "hypothesis_updates": [],
        "choice_reason": "A1",
        "assessments": [{"hypothesis": h, "observations": deepcopy(obs)} for h in ("H1", "H2")],
    }
    if kind == "stop":
        r["actions"] = [
            {"action": "stop", "reason": {"A1": "保留反向折，现有条件不能识别机制。"}, "tests": ["H1"], "basis": [f]}
        ]
        return r
    pred = "第三折按参照冻结的高波动组内候选MAE更高。"
    if kind == "rows":
        pred = "第三折训练不足504行的组内候选MAE更高。"
    if kind == "cause":
        pred = "训练历史中过时的关系是当前预测误差的主要原因。"
    if kind != "cause":
        r["hypothesis_updates"] = [
            dict(
                question="q",
                status="active",
                conditions="固定窗口比较与共同目标",
                contrast={"claim": pred, "alternatives": "样本波动"},
                **{"as": "@h1"},
            )
        ]
        r["assessments"].append({"hypothesis": "@h1", "observations": deepcopy(obs)})
    a = {
        "action": "diagnose",
        "reason": {"A1": "核对第三折误差差异。"},
        "measurement": {"paired_group_loss": "组内配对差如何？"},
        "compare": {"training_window": f + ":0"},
        "scope": "development_oof",
        "pairs": [],
        "factor": None,
        "tests": ["H2" if kind == "cause" else "@h1"],
        "basis": [],
        "request": {
            "expected": pred,
            "branches": {
                "supports": "检视分组差异。",
                "weakens": "保留反证。",
                "insufficient": "缺样本则未决。",
                "after_batch": "复核证据。",
            },
        },
    }
    if kind in ("seen", "audit"):
        a["measurement"] = {"paired_loss": "总体误差如何？"}
    if kind == "audit":
        a["compare"] = {"audit": f + ":0"}
    r["actions"] = [a]
    if kind == "two":
        r["actions"].insert(0, diagnostic("A2", a["request"]["branches"]))
        r["choice_reason"] = "分别检查折内误差、起点残差。"
    if kind == "ablate":
        r["actions"] = [
            {
                "action": "ablate",
                "reason": {"A1": "相关只是线索。删除生成项，检查总体误差。"},
                "tests": ["@h1"],
                "basis": [],
                "remove": "gen_smooth",
                "control": "C1/start",
                "metric_scope": "contribution",
                "test": {
                    "question": "删除后误差会降低吗？",
                    "expected": "删除后MAE更小。",
                    "alternative": "样本波动",
                    "falsifier": "删除后MAE增加。",
                    "branches": a["request"]["branches"],
                },
            }
        ]
        r["hypothesis_updates"][0]["contrast"]["claim"] = "删除后MAE更小。"
    return r


@pytest.fixture(scope="module", autouse=True)
def offline():
    import socket

    from sklearn.pipeline import Pipeline

    from finance_forecast_agent import focused_research

    def blocked(*args, **kwargs):
        pytest.fail("offline fixtures cannot connect, train or refit")

    with pytest.MonkeyPatch.context() as guard:
        guard.setattr(socket.socket, "connect", blocked)
        guard.setattr(socket, "create_connection", blocked)
        guard.setattr(focused_research, "_make_model", blocked)
        guard.setattr(Pipeline, "fit", blocked)
        yield


@pytest.fixture(scope="module")
def job():
    return packet()


def sample(job, kind="ok", reverse=False):
    raw = response(job, kind)
    if reverse:
        raw["actions"].reverse()
    text = json.dumps(raw, ensure_ascii=False)
    if kind in ("stop", "ablate", "audit", "seen"):
        return text, []
    _, b = gd.expand_decision(raw, job["payload"])
    ref = ["mechanism", 1] if kind == "cause" else b["state_bindings"]["hypothesis_versions"]["@h1"]
    notes = [
        {
            "slot": "A1",
            "request_hash": b["request_hash"],
            "answer_sha256": hashlib.sha256(text.encode()).hexdigest(),
            "tests": [ref],
            "follow": "F1:0",
            "objects": ["comparison", "start"],
            "mask_reference": "start",
            "measurement": "paired_group_loss",
            "scope": "development_oof",
            "quantity": "mae_delta",
            "axis": "training_count" if kind == "rows" else "frozen_volatility",
            "kind": "mechanism" if kind == "cause" else "observable",
            "fold_id": 2,
            "group": "high_volatility",
            "expected": "higher",
            "loss_direction": "subject_minus_reference_positive_is_worse",
        }
    ]

    # The broader claim does not supply a local prediction. Never invent one.
    if kind == "cause":
        notes[0].update(axis=None, fold_id=None, group=None, expected=None)
    if kind == "rows":
        notes[0]["group"] = "below_504"
    return text, notes


def check(job, text, notes):
    before = deepcopy((job, notes))
    old = evaluate_response(text, job)
    new = review(job["canonical_prompt"], text, notes)
    assert old == new["original"] and before == (job, notes)
    assert new["scientific_review"] == new["joint_acceptance"] == "NOT_RUN"
    return new


def test_m01_visible_and_requestable(job):
    p = project(job["payload"], "F1:0")
    assert p["visible_overall"] == ["F1:0"] and p["visible_group"] == []
    assert p["availability"] == "request_only" and p["method_difference"] == "training_window"
    assert p["mask_reference"] == "start" and p["objects"] == ["comparison", "start"]
    assert p["scope"] == "development_oof" and p["fold_count"] == 4
    assert p["mask_identity"] == "UNVERIFIED" and "rows" not in p
    assert check(job, *sample(job))["slots"] == {"A1": "compatible_pending_review"}
    with pytest.raises(ValueError):
        project(job["payload"], "F2:0")


@pytest.mark.parametrize("kind,reason", [("cause", "indirect_claim"), ("rows", "unsupported_axis")])
def test_m02_m03_explicit_only(job, kind, reason):
    text, notes = sample(job, kind)
    assert check(job, text, notes)["slots"] == {"A1": reason}
    assert check(job, text, [])["slots"] == {"A1": "needs_declaration"}
    # A false annotation cannot establish that the prose agrees.
    notes[0].update(kind="observable", axis="frozen_volatility", fold_id=2, group="high_volatility", expected="higher")
    assert check(job, text, notes)["joint_acceptance"] == "NOT_RUN"


def readings(parts):
    return by_measurement(*parts).get("paired_group_loss", {})


def test_m04_reversed_pair_does_not_inherit_rows(job):
    text, notes = sample(job)
    notes[0]["objects"].reverse()
    assert check(job, text, notes)["slots"]["A1"] == "binding_conflict"
    parts = _parts()
    assert "C4>C5" not in readings(parts)
    parts[0]["automatic_diagnostics"][1]["volatility_groups"][0]["rows_hash"] = "different"
    # A disagreement about mask equality across the two domains invalidates both.
    assert readings(parts) == {}
    query(parts)["results"][1]["values"][0]["rows_hash"] = "query-different"
    assert readings(parts) == {"C5>C4": ["F8:1"]}
    assert "C4>C5" not in readings(parts)


def query(parts):
    return parts[0]["evidence_research"]["evidence"][parts[1]["facts"]["F8"]]["result"]


def test_m05_missing_is_not_zero():
    parts = _parts()
    high = [r for r in query(parts)["paired_group_losses"]["folds"] if r["group"] == "high_volatility"]
    assert local_feedback("higher", "available", high[1]) == "no_sample"
    same = dict(high[0], candidate_mae=0.2, loss_delta=0)
    assert local_feedback("higher", "available", same) == "flat"
    assert local_feedback("higher", "not_run", same) == "not_run"
    del query(parts)["results"][1]["values"][0]["rows_hash"]
    assert "F8:1" not in readings(parts)["C5>C4"]
    assert local_feedback("higher", "unavailable", same) == "unavailable"


def test_m06_visible_audit(job):
    with pytest.raises(ValueError, match="already visible"):
        review(job["canonical_prompt"], *sample(job, "seen"))
    result = check(job, *sample(job, "audit"))
    assert result["slots"] == {"A1": "audit_no_new_reading"}
    assert result["original"]["binding"]["research_intents"][0]["comparison"]["existing_readings"] == ["F1:0"]


@pytest.mark.parametrize("side", ["automatic", "explicit"])
def test_m07_preserve_independent_sources(side):
    parts = _parts()
    assert readings(parts) == {"C5>C4": ["F3:1", "F8:1"]}
    if side == "automatic":
        parts[0]["evidence_research"]["evidence"][parts[1]["facts"]["F3"]]["result"]["source_artifact_hash"] = "other"
        assert readings(parts) == {"C5>C4": ["F8:1"]}
    else:
        query(parts)["results"][1]["values"][0]["threshold"] = 0.04
        assert readings(parts) == {"C5>C4": ["F3:1"]}


def test_m08_ablation_preserved(job):
    text, notes = sample(job, "ablate")
    assert check(job, text, notes)["slots"] == {"A1": "outside_pilot"}
    with pytest.raises(ValueError):
        review(job["canonical_prompt"], text.replace("gen_smooth", "other"), [])


@pytest.mark.parametrize(
    "value,expected", [(0.009, "aligned"), (0.011, "opposed"), (0.010, "flat"), (None, "unavailable")]
)
def test_m09_direction_only(value, expected):
    row = {"rows": 63, "reference_mae": 0.010, "candidate_mae": value}
    assert local_feedback("lower", "available", row) == expected
    assert local_feedback("lower", "failed", row) == "failed"


@pytest.mark.usefixtures("context")
def test_m10_scope_and_origin(request):
    ctx = request.getfixturevalue("context")
    raw = reply({"test": {}})
    raw["actions"][0]["basis"] = ["F1"]
    dc.project(raw, ctx)
    assert raw["actions"][0]["test"]["basis_source"] == []
    raw = reply({})
    raw["assessments"] = [{"hypothesis": "H1", "observations": {"F1": {}, "F1:0": {}}}]
    with pytest.raises(ValueError, match="duplicate"):
        dc.project(raw, ctx)


@pytest.mark.usefixtures("context")
def test_m11_equivalent_and_swap(request, monkeypatch):
    from finance_forecast_agent import compact_decision as compact

    ctx = request.getfixturevalue("context")
    dc.project(old_diagnostic("audit", "F2:0", "paired_loss"), ctx)
    with pytest.raises(ValueError, match="isolate"):
        dc.project(old_diagnostic("model", "F2:0", "paired_tail_loss"), ctx)
    methods = deepcopy(compact._method_records(ctx))
    monkeypatch.setattr(compact, "_method_records", lambda p: methods)
    for name, fields in [("start", "XYZ"), ("ridge", "XY")]:
        methods[name]["feature_program"] = {"features": [{"name": x} for x in fields]}
    dc.project(old_diagnostic("feature_contribution", "F2:0", "paired_tail_loss"), ctx)
    methods["start"]["feature_program"]["features"].pop(0)
    with pytest.raises(ValueError, match="isolate"):
        dc.project(old_diagnostic("feature_contribution", "F2:0", "paired_tail_loss"), ctx)


@pytest.mark.parametrize("reverse", [True, False])
def test_m12_atomic_slots(job, reverse):
    text, notes = sample(job, "two", reverse)
    assert check(job, text, notes)["slots"] == {"A1": "compatible_pending_review", "A2": "outside_pilot"}
    for bad in (notes * 2, [dict(notes[0], slot="A2")], [dict(notes[0], slot="A3")]):
        assert check(job, text, bad)["annotation_status"] == "invalid_slots"
    assert check(job, text, [])["slots"]["A1"] == "needs_declaration"
    notes[0]["tests"][0][1] += 1
    assert check(job, text, notes)["slots"]["A1"] == "binding_conflict"


def test_m13_no_forced_experiment(job):
    text, notes = sample(job, "stop")
    assert check(job, text, notes)["slots"] == {"A1": "stop_pending_review"}
    raw = json.loads(text)
    raw["actions"][0]["reason"] = {"A1": ""}
    with pytest.raises(ValueError):
        review(job["canonical_prompt"], json.dumps(raw), [])


@pytest.mark.parametrize(
    "field,bad",
    [
        ("mask_reference", "comparison"),
        ("loss_direction", "reverse"),
        ("expected", "up"),
        ("fold_id", 4),
        ("fold_id", True),
        ("fold_id", -1),
        ("group", "all"),
        ("scope", "train"),
        ("quantity", "accuracy"),
        ("follow", "F2:0"),
        ("measurement", "paired_loss"),
        ("tests", []),
        ("request_hash", "other"),
        ("extra", 0),
    ],
)
def test_m14_single_change(job, field, bad):
    text, notes = sample(job)
    notes[0][field] = bad
    assert check(job, text, notes)["slots"]["A1"] == "binding_conflict"


@pytest.mark.usefixtures("ledger")
def test_m14_text_and_unknown_delivery(job, request):
    text, notes = sample(job)
    assert check(job, text + " ", notes)["slots"]["A1"] == "binding_conflict"
    jobs, rows, calls = request.getfixturevalue("ledger")
    calls[0]["state"] = "unknown"
    assert not driver.pair_delivery(jobs, rows, calls)["comparable_originals"]
    with pytest.raises(ValueError):
        review(dict(job["canonical_prompt"], provenance="live"), text, [])


def test_m05_read_only_eligible_receipt():
    parts = _parts()

    def visible(pair, locator, fold):
        if locator not in readings(parts).get(pair, []):
            return "unavailable"
        fact = parts[0]["evidence_research"]["evidence"][parts[1]["facts"][locator.split(":")[0]]]
        rows = fact["result"]["paired_group_losses"]["folds"]
        (selected,) = [r for r in rows if r["group"] == "high_volatility" and r["fold_id"] == fold]
        return local_feedback("higher", fact["result"]["status"], selected)

    assert visible("C5>C4", "F8:1", 0) == "aligned"
    assert visible("C5>C4", "F8:1", 1) == "no_sample"
    assert visible("C4>C5", "F8:1", 0) == "unavailable"
    del query(parts)["results"][1]["values"][0]["rows_hash"]
    assert visible("C5>C4", "F8:1", 0) == "unavailable"


def test_m09_conflicting_delta_no_vote():
    row = {"rows": 10, "candidate_mae": 0.009, "reference_mae": 0.01, "loss_delta": 0.001}
    assert local_feedback("lower", "available", row) == "unavailable"
    row["loss_delta"] = -0.001
    assert local_feedback("lower", "available", row) == "aligned"
    assert local_feedback("higher", "available", row) == "opposed"


def test_m12_identity_is_typed_and_complete(job):
    text, notes = sample(job)
    del notes[0]["follow"]
    assert check(job, text, notes)["slots"]["A1"] == "binding_conflict"
    text, notes = sample(job)
    notes[0]["tests"][0][1] = True
    assert check(job, text, notes)["slots"]["A1"] == "binding_conflict"


def test_m14_profile_is_fixed(job):
    other = gd.prepare_comparison_prompt(job["canonical_prompt"], profile="mechanical_transfer_v1")
    with pytest.raises(ValueError, match="author budget"):
        project(other, "F1:0")


def test_m12_one_annotation_cannot_validate_two_claims(job):
    raw = response(job, "ok")
    raw["actions"][0]["tests"].append("H2")
    text = json.dumps(raw, ensure_ascii=False)
    _, notes = sample(job)
    notes[0]["answer_sha256"] = hashlib.sha256(text.encode()).hexdigest()
    notes[0]["tests"].append(["mechanism", 1])
    assert check(job, text, notes)["slots"] == {"A1": "multiple_claims_pending_review"}
