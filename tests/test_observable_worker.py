"""Actual queue, worker and persistence. All answers are local simulation fixtures."""

import json
import subprocess
from pathlib import Path

import pytest
from test_direct_basis_worker import _check_parent_child_delivery, _direct_response
from test_evidence_research_recovery import server
from test_evidence_research_workspace import form
from test_grouped_worker import wait_task
from test_observable_prediction import PREDICTION, SELECTOR
from workspace_ui_service import WorkspaceUI

from finance_forecast_agent import research_mission as mission
from finance_forecast_agent.grouped_decision import verify_prompt
from finance_forecast_agent.research_state import evidence_send_manifest


def test_observable_parent_child_delivery(tmp_path, monkeypatch):
    _check_parent_child_delivery(tmp_path, monkeypatch, SELECTOR, 12)


def window_fixture(packet, ordinal):
    reply = _direct_response(packet, 1 if ordinal == 1 else 4, form_version=12)
    source = verify_prompt(packet)
    c = source["compact_decision_contract"]
    if ordinal == 1:
        action = reply["actions"][0]
        action["change"] = {"axis": "training_window", "policy": {"mode": "rolling", "sessions": 504}}
        action["test"]["question"] = "只改训练窗口为504期，共同开发误差会降低吗？"
        obs = next(iter(reply["assessments"][0]["observations"].values()))
        obs.update(finding="起点尚未验证窗口变化。", open_question=action["test"]["question"])
    elif ordinal == 2:
        # Reverse the usual automatic comparison. The rolling object's mask must be used.
        handles = {v: k for k, v in c["bindings"]["controls"].items()}
        pair = [
            handles[source["research_start_candidate_id"]],
            handles[source["prior_research_results"][0]["candidate_id"]],
        ]
        claim = "第一折按滚动窗口参照分组，高波动组内起点MAE更高。"
        reply["hypothesis_updates"] = [
            {
                "as": "@h1",
                "question": next(iter(source["evidence_research"]["state"]["questions"])),
                "conditions": "仅当组内非空",
                "status": "active",
                "contrast": {"claim": claim, "alternatives": "组内差持平或降低。"},
            }
        ]
        reply["choice_reason"] = "A1"
        action = {
            "action": "diagnose",
            "reason": {"A1": "反向核查第一折高波动组。"},
            "measurement": {"paired_group_loss": "按参照分组的误差如何？"},
            "compare": {"training_window": pair},
            "scope": "development_oof",
            "pairs": [],
            "factor": None,
            "tests": ["@h1"],
            "basis": [],
            "request": {
                "expected": claim,
                "branches": {
                    "supports": "核查其它折",
                    "weakens": "保留反证",
                    "insufficient": "无样本则未决",
                    "after_batch": "停止",
                },
            },
        }
        if c.get("comparison_profile") == "observable_prediction_v1":
            action["prediction"] = dict(PREDICTION, fold_id=0)
        reply["actions"] = [action]
    return reply


@pytest.mark.parametrize("selector", ["evidence_decision_v7_author_budget", SELECTOR])
def test_worker_window_query_resume(tmp_path, monkeypatch, selector):
    replies = []

    def answer(packet):
        reply = window_fixture(packet, len(replies) + 1)
        replies.append(reply)
        return reply

    with server(answer) as (url, requests):
        for key, value in {
            "OPENAI_API_KEY": "local-fixture",
            "DASHSCOPE_API_KEY": "local-fixture",
            "TEACHER_API_KEY": "local-fixture",
            "OPENAI_MODEL": "deepseek-v4.1-flash",
            "OPENAI_BASE_URL": url,
            "LLM_PROVIDER": "bailian",
            "LLM_HTTP_ATTEMPTS": "1",
            "LLM_ENABLE_THINKING": "false",
            "LLM_RESPONSE_FORMAT": "provider_default",
            "LLM_CALL_DEADLINE": "90",
            "LLM_READ_TIMEOUT": "90",
            "OMP_NUM_THREADS": "1",
            "MKL_NUM_THREADS": "1",
            "OPENBLAS_NUM_THREADS": "1",
        }.items():
            monkeypatch.setenv(key, value)
        ui = WorkspaceUI(tmp_path / "state.sqlite3", default_project=tmp_path / "project")
        supplied = {
            **form(tmp_path),
            "mode": "live",
            "change_scope": "feature_window_model",
            "entry_mode": "provided_start",
            "advisor_wire_version": selector,
            "live_consent": True,
            "evidence_send_consent": True,
            "fixture_dir": str(tmp_path / "fixtures"),
            "starting_config": {
                "model_family": "ridge_regression",
                "model_params": {"alpha": 1.0},
                "feature_groups": ["base_lags"],
            },
        }
        preview = ui.preflight(supplied)
        assert preview["advisor_wire_version"] == selector
        ids = ui.execute(
            "create",
            {"form": supplied, "preflight_hash": preview["preflight_hash"], "confirmed": True},
            "window-parent",
        )
        task = wait_task(ui.state_path, ids["task_id"])
        assert task.status == "completed", task
        project, cid = ids["project_id"], ids["campaign_id"]

        def saved():
            return mission.workspace_campaign(ui.state_path, project, cid)["payload"]

        parent = saved()
        assert parent["execution_status"] == "completed", parent.get("proposal_error")
        assert len(requests) == len(replies) == 2
        usage = parent["resource_usage"]["diagnostic_queries"]
        assert usage["logical_requests"] == usage["completed_queries"] == 1
        assert usage["new_fit_calls"] == usage["provider_requests"] == 0
        (query,) = [r for r in parent["evidence_research"]["requests"] if r["action_type"] == "diagnose"]
        receipt = parent["rounds"][1]["items"][0]["diagnostic_result"]
        assert receipt["query"]["object_ids"] == [
            "user_start",
            parent["rounds"][0]["items"][0]["candidate"]["candidate_id"],
        ]
        if selector == SELECTOR:
            feedback = query["observable_prediction"]
            assert feedback["prediction"] == replies[1]["actions"][0]["prediction"]
            actual = feedback["observation"]
            (row,) = [
                r
                for r in receipt["paired_group_losses"]["folds"]
                if r["fold_id"] == 0 and r["group"] == "high_volatility"
            ]
            assert all(actual[k] == v for k, v in row.items())
            assert feedback["scientific_review"] == "NOT_RUN"
        else:
            assert "observable_prediction" not in query
        cmd = task.command
        assert json.loads(Path(cmd[cmd.index("--request-json") + 1]).read_bytes())["advisor_wire_version"] == selector
        resumed = subprocess.run(cmd, cwd=task.cwd, capture_output=True, text=True, check=False, timeout=90)
        assert resumed.returncode == 0, resumed.stderr
        assert len(requests) == 2 and saved() == parent
        window = receipt["query"]["object_ids"][1]
        _, child = mission.continue_workspace_campaign(
            ui.state_path,
            project,
            cid,
            window,
            operation_id="window-child",
            evidence_send_authorization=evidence_send_manifest(),
        )
        assert wait_task(ui.state_path, child.task_id).status == "completed"
        assert len(requests) == 3
        inherited = verify_prompt(requests[2])["evidence_research"]["requests"]
        assert any(
            r["ref"] == query["ref"] and r.get("observable_prediction") == query.get("observable_prediction")
            for r in inherited
        )
