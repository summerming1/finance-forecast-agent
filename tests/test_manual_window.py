"""Synthetic SPY history only. A user selects one window, not one of the advisor's guesses."""
from dataclasses import replace

import pytest
from test_focused_pr5_delivery import _write_chart

from finance_forecast_agent import focused_research as research
from finance_forecast_agent.focused_data import FocusedTaskSpec, build_spy_feature_research_frame


def manual(sessions=504):
    return {"v": 1, "axis": "training_window", "sessions": sessions}


def controller(root, sessions=504, *, size=1200, **changes):
    path = root / "simulation.json"
    metadata = root / "source.json"
    if not path.exists():
        _write_chart(path, size)
        metadata.write_text('{"provenance_type":"simulation_only"}')
    frame, dataset, raw = build_spy_feature_research_frame(path, source_metadata_path=metadata)
    assert dataset.exposure == "simulation_only"
    params = research.manual_window_options(manual(sessions))
    params.update(changes)
    result = research.FocusedResearchController(
        project_dir=root / "project", campaign_id="manual", frame=frame, raw_history=raw,
        dataset=dataset, task=FocusedTaskSpec(exposure=dataset.exposure), **params,
    )
    result.advisor.propose = lambda *_: pytest.fail("manual experiment called the advisor")
    return result


@pytest.mark.parametrize("sessions", [504, 756])
def test_only_confirmed_window_enters_real_fit(tmp_path, sessions):
    c = controller(tmp_path, sessions)
    preview = c.manual_preview
    assert preview["source"] == "manual_window_v1"
    assert preview["max_fit_calls"] == 16 and preview["http_requests"] == 0
    assert preview["sessions"] == sessions and len(preview["folds"]) == 4
    assert not (tmp_path / "project").exists()
    assert c._execution_contract()["research_options"]["manual_experiment"] == manual(sessions)

    out = c.run()
    assert out["execution_status"] == "completed", out.get("proposal_error")
    assert out["campaign"]["research_options"]["manual_experiment"] == manual(sessions)
    assert out["confirmation_status"] == "not_run_simulation_only"
    assert out["fit_calls"] == 16 and out["baseline_fit_calls"] == 12
    usage = out["resource_usage"]
    assert usage["provider"]["http_requests"] == 0 and usage["advisor_call_reservations"] == 1
    assert len(out["rounds"]) == 1
    result_round, = out["rounds"]
    assert result_round["advisor_source"] == preview["source"] and result_round["research_update"] is None
    row, = result_round["items"]
    assert row["status"] == "completed"
    start = next(r for r in out["baseline_results"] if r["candidate"]["candidate_id"] == preview["start_candidate_id"])
    parent = start["candidate"]
    assert parent["training_policy"] == {"mode": "expanding", "sessions": None}
    assert row["candidate"]["training_policy"] == {"mode": "rolling", "sessions": sessions}
    for key in ("model_family", "model_params", "seed", "feature_groups", "feature_program"):
        assert row["candidate"][key] == parent[key]
    hyp = row["hypothesis"]
    assert hyp["parent_candidate_id"] == hyp["control_candidate_id"] == parent["candidate_id"]
    assert hyp["declared_axis"] == "training_window" and hyp["source"] == preview["source"]
    design = hyp["research_design"]
    assert design["recipe_id"] == "RCP-01" and design["question"] == "overall"
    assert design["applicability"] == "unknown" and "decision" not in design
    splits = c.split_spec.build_splits(len(c.frame))
    for fold, (control, actual, expected, split) in enumerate(zip(
            start["training_execution"], row["result"]["training_execution"], preview["folds"], splits, strict=True)):
        train, test = split
        assert actual["fold_id"] == expected["fold_id"] == fold
        assert actual["test_row_ids"] == control["test_row_ids"] == test.tolist()
        assert actual["eligible_train"] == control["selected_train"] == train.tolist()
        assert actual["training_asof"] == control["training_asof"]
        assert actual["selected_train"] == train[-sessions:].tolist()
        assert actual["selected_count"] == actual["scaler_fit_rows"] == sessions
        assert actual["selected_train_hash"] == expected["selected_train_hash"]
        assert actual["actual_fit_calls"] == actual["actual_transformer_fit_calls"] == 1
        assert actual["columns"] == control["columns"]
    if sessions == 756:
        assert row["result"]["training_execution"][0]["selected_train"] == start["training_execution"][0]["selected_train"]
    # Do not depend on a particular estimator's score or choose a winner here.
    assert out["scientific_claim"] == "simulation_only_no_financial_evidence"
    assert controller(tmp_path, sessions, resume_existing=True).run()["resource_usage"] == usage


@pytest.mark.parametrize("choice", [
    None, [], {}, manual(True), manual("504"), manual(504.0), manual(503), manual(757),
    {**manual(), "v": True}, {**manual(), "v": 1.0}, {**manual(), "axis": "features"},
    {**manual(), "extra": 0}, {**manual(), "feature_program": {}}, {**manual(), "seed": 42},
])
def test_manual_payload_is_a_closed_typed_contract(choice):
    with pytest.raises(ValueError, match="manual_experiment"):
        research.manual_window_options(choice)


def test_manual_input_is_copied_and_cannot_pollute_an_old_campaign(tmp_path):
    choice = manual()
    c = controller(tmp_path, manual_experiment=choice)
    choice["sessions"] = 756
    assert c.spec.research_options["manual_experiment"] == manual()
    old = controller(tmp_path, manual_experiment=None)
    assert old.manual_preview is None
    assert "manual_experiment" not in old.spec.research_options
    assert "manual_experiment" not in old._execution_contract()["research_options"]
    assert old.spec.contract_hash != c.spec.contract_hash
    assert controller(tmp_path, 756).spec.contract_hash != c.spec.contract_hash
    c.spec.research_options["manual_experiment"]["sessions"] = 756
    with pytest.raises(ValueError, match="preflight"):
        c.run()
    assert not (tmp_path / "project").exists()


def test_manual_rejects_conflicts_before_first_fit(tmp_path):
    base = controller(tmp_path)
    strategy = base.feature_strategy
    budget = base.budget
    for change in [
        {"advisor_mode": "live"}, {"advisor_mode": "replay"}, {"benchmark_strategy": {}},
        {"research_protocol_id": "evidence_research_v1"}, {"advisor_wire_version": "evidence_decision_v7"},
        {"change_scope": "feature_window_model"}, {"use_memory_prior": True}, {"continuation_from": {}},
        {"diagnostic_mode": "off"}, {"reviewed_evidence": [{"evidence_type": "domain_hypothesis"}]},
        {"literature_review_ids": ["hidden"]}, {"research_notes": "Use 756 instead"},
        {"starting_baseline": {"model_family": "random_forest_regressor"}},
        {"feature_specs": [{"name": "future"}]}, {"allowed_feature_groups": ["base_lags"]},
        {"input_provenance": {"provenance_type": "historical_development_only"}},
        {"feature_strategy": {**strategy, "arm": "one_shot"}},
        {"feature_strategy": {**strategy, "arm": "random"}},
        {"feature_strategy": {**strategy, "decision_support": "J"}},
        {"feature_strategy": {**strategy, "feedback_support": "update"}},
        {"feature_strategy": {**strategy, "search_seed": 42.0}},
        {"budget": replace(budget, max_rounds=2)}, {"budget": replace(budget, max_fit_calls=15)},
        {"budget": replace(budget, max_fit_calls=17)}, {"budget": replace(budget, max_new_candidates_per_round=2)},
        {"budget": replace(budget, max_advisor_calls=2)},
    ]:
        with pytest.raises(ValueError):
            controller(tmp_path, **change)
    assert not (tmp_path / "project").exists()


def test_insufficient_rows_rejected_before_control_fit(tmp_path):
    with pytest.raises(ValueError, match="1009"):
        controller(tmp_path, size=1040)
    assert not (tmp_path / "project").exists()


@pytest.mark.parametrize("attack", ["two_actions", "model", "window", "source"])
def test_plan_drift_stops_before_research_candidate(tmp_path, monkeypatch, attack):
    original = research._manual_window_advice

    def corrupt(*args):
        advice, source = original(*args)
        row, = advice["hypotheses"]
        if attack == "two_actions":
            advice["hypotheses"].append(row.copy())
        if attack == "model":
            row["model_family"] = "random_forest_regressor"
        if attack == "window":
            row["training_policy"]["sessions"] = 756
        if attack == "source":
            source = "deterministic"
        return advice, source

    monkeypatch.setattr(research, "_manual_window_advice", corrupt)
    c = controller(tmp_path)
    out = c.run()
    assert out["terminal_status"] == "proposal_invalid"
    assert out["fit_calls"] == out["resource_usage"]["observed_completed_fits"] == 12
    assert out["resource_usage"]["feature_planning"]["invalid_decisions"] == 1
    assert not c._runtime.get("plan:1")


class SimulatedInterruption(BaseException):
    """Bypass ordinary estimator failure handling to exercise the existing interrupted-attempt ledger."""


@pytest.mark.parametrize("after_fit", [False, True])
def test_frozen_window_survives_restart_without_replanning_or_free_fit(tmp_path, monkeypatch, after_fit):
    def interrupt(event, data):
        if ((not after_fit and event == "batch.frozen") or
                (after_fit and event == "fit.completed" and data["role"] == "research_candidate")):
            raise SimulatedInterruption

    c = controller(tmp_path, checkpoint_hook=interrupt)
    with pytest.raises(SimulatedInterruption):
        c.run()
    plan = c._runtime.get("plan:1")
    assert plan["plan"]["advisor_source"] == "manual_window_v1"
    assert c._runtime.resource_usage()["charged_fit_calls"] == (16 if after_fit else 12)
    controls = {key: c._runtime.get("result:" + key) for key, *_ in research.DEFAULT_BASELINES}
    with pytest.raises(ValueError, match="identity mismatch"):
        controller(tmp_path, 756, resume_existing=True).run()

    def no_replan(*_args):
        pytest.fail("a frozen experiment was planned again")

    monkeypatch.setattr(research, "_manual_window_advice", no_replan)
    restarted = controller(tmp_path, resume_existing=True)
    out = restarted.run()
    assert restarted._runtime.get("plan:1") == plan
    assert all(restarted._runtime.get("result:" + k) == v for k, v in controls.items())
    assert out["fit_calls"] == 16 and out["resource_usage"]["advisor_call_reservations"] == 1
    assert out["resource_usage"]["provider"]["http_requests"] == 0
    if after_fit:
        assert out["resource_usage"]["observed_completed_fits"] == 13
        assert out["resource_usage"]["interrupted_attempts"] == 1
        assert out["stop_reason"] == "fit_budget_exhausted"
        assert out["execution_status"] == "partial" and out["research_outcome"] == "inconclusive"
        assert out["rounds"][0]["items"][0]["status"] == "blocked_budget"
    else:
        assert out["resource_usage"]["observed_completed_fits"] == 16
        assert out["execution_status"] == "completed"


def test_development_gain_against_start_alone_does_not_promote():
    from finance_forecast_agent.focused_diagnostics import select_recommendation, selection_policy

    def score(candidate_id, value):
        return {"candidate_id": candidate_id, "metrics": {"mae": value}}

    start, child, control = score("start", 1.0), score("window", 0.99), score("control", 0.98)
    result = select_recommendation(selection_policy(), start, [child], [start, control], execution_status="completed")
    assert result["best_available_model"] == control
    assert result["best_research_candidate"] == child
    assert result["selected_recommendation"] == start
    assert result["selection_action"] == "retain_start"
