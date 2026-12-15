"""U1 tests. One isolated synthetic experiment, no retraining while inspecting."""

import json
from copy import deepcopy
from pathlib import Path

import pytest
import workspace_evidence as u
from test_focused_pr5_delivery import _write_chart
from test_focused_r6_workspace import _wait_task
from test_manual_workspace import _attempts, _confirmed
from workspace_ui_service import WorkspaceUI, mission


@pytest.fixture(scope="module")
def example(tmp_path_factory):
    root = tmp_path_factory.mktemp("u1")
    raw = root / "simulation.json"
    _write_chart(raw, 1200)
    source = root / "source.json"
    source.write_text('{"provenance_type":"simulation_only","provider":"simulation_only"}')
    s = WorkspaceUI(root / "isolated.db", default_project=root / "project")
    form = {
        "raw_path": str(raw),
        "source_metadata": str(source),
        "data_consent": True,
        "manual_experiment": {"v": 1, "axis": "training_window", "sessions": 756},
    }
    job = s.execute("create", _confirmed(s, form), "local-u1")
    task = _wait_task(mission.workspace_queue(s.state_path), job["task_id"], timeout=120)
    assert task.status == "completed", Path(task.log_path).read_text()
    pid, cid = job["project_id"], job["campaign_id"]
    current = mission.workspace_campaign(s.state_path, pid, cid)
    candidate = current["payload"]["rounds"][0]["items"][0]["candidate"]["candidate_id"]
    before = _attempts(s)
    yield s, current, {"project_id": pid, "campaign_id": cid, "candidate_id": candidate, "fold_id": 2}
    assert _attempts(s) == before
    assert mission.workspace_campaign(s.state_path, pid, cid)["payload"] == current["payload"]


def test_summary_only_until_selected(example):
    s, current, a = example
    snap = s.snapshot(a["project_id"], a["campaign_id"])["current"]
    v = snap["fold_evidence"][a["candidate_id"]]
    assert "days" not in json.dumps(v)
    assert v["count"] == 252 and v["top_fold"] == 4 and v["share"] == pytest.approx(0.90753, abs=0.0001)
    assert v["screen_gain"] == pytest.approx(-0.01274, abs=0.0001)
    assert current["payload"]["diagnostic_research"]["recommendation"]["selection_action"] == "retain_start"
    daily = s.execute("read_fold", a, "view")
    f = daily["fold"]
    assert "folds" not in daily and daily["campaign_id"] == a["campaign_id"]
    assert (f["fold_number"], f["better"], f["worse"], f["flat"]) == (3, 33, 30, 0)
    assert f["mae_delta_current_minus_reference"] == pytest.approx(0.00001524, abs=1e-8)
    peak = max(f["days"], key=lambda d: d["delta"])
    assert (peak["decision"], peak["target"]) == ("2023-04-25", "2023-04-26")
    assert [x["rows"] for x in f["groups"]] == [20, 43]
    assert f["groups"][0]["loss_delta"] < 0 < f["groups"][1]["loss_delta"]
    first = s.execute("read_fold", dict(a, fold_id=0), "first")["fold"]
    assert first["flat"] == first["test_count"] == 63
    assert first["current_train_count"] == first["reference_train_count"] == 756
    assert first["groups"][0]["rows"] == 0 and first["groups"][0]["loss_delta"] is None


@pytest.mark.parametrize("change", ["missing", "order", "boolean", "row", "timing", "label", "score", "fingerprint"])
def test_pair_is_bound_to_original_targets(example, monkeypatch, change):
    s, current, a = example
    original = u._prediction

    def alter(store, c, result):
        doc, rel, digest = original(store, c, result)
        rows = doc["rows"]
        if change == "missing":
            del rows[0]["decision_time"]
        elif result["candidate"]["candidate_id"] == a["candidate_id"]:
            if change == "order":
                rows[0], rows[1] = rows[1], rows[0]
            if change == "boolean":
                rows[0]["fold_id"] = False
            if change == "row":
                rows[0]["row_id"] += 1
            if change == "timing":
                rows[0]["target_observed_at"] = "2024-05-10"
            if change == "label":
                rows[0]["y_true"] += 0.01
            if change == "score":
                rows[0]["y_pred"] += 0.2
            if change == "fingerprint":
                rows[0]["candidate_fingerprint"] = "different"
        return doc, rel, digest

    monkeypatch.setattr(u, "_prediction", alter)
    if change == "missing":
        assert u.read_fold(s.store, current, a) == {"available": False}
    else:
        with pytest.raises(ValueError):
            u.read_fold(s.store, current, a)


@pytest.mark.parametrize(
    "override",
    [
        {"fold_id": True},
        {"fold_id": 4},
        {"fold_id": -1},
        {"candidate_id": "baseline_ridge"},
        {"project_id": "other"},
        {"campaign_id": "stale"},
        {"path": "untrusted"},
    ],
)
def test_request_rejects_wrong_scope(example, override):
    s, _, a = example
    with pytest.raises((ValueError, PermissionError)):
        s.execute("read_fold", {**a, **override}, "bad")


def test_stale_and_restricted(example, monkeypatch):
    s, current, a = example
    other = WorkspaceUI(s.state_path, tenant_id="other")
    with pytest.raises(PermissionError):
        other.execute("read_fold", a, "other")
    bad = deepcopy(current)
    bad["task"]["research_context"]["campaign_id"] = "other"
    with pytest.raises(ValueError):
        u.read_fold(s.store, bad, a)
    blocked = deepcopy(current)
    blocked["payload"]["literature_snapshot"] = [{"literature_binding": {"redistribute_excerpt": False}}]
    with pytest.raises(PermissionError):
        u.read_fold(s.store, blocked, a)
    assert u.annotated_download(s.store, blocked, b"original") == b"original"
    monkeypatch.setenv("FFA_WORKSPACE_U1", "0")
    with pytest.raises(PermissionError):
        s.execute("read_fold", a, "off")
    old = s.snapshot(a["project_id"], a["campaign_id"])["current"]
    assert "fold_evidence" not in old and old["candidate_comparisons"]


def test_digest_rechecked_at_read_time(example, monkeypatch):
    s, current, a = example
    before = Path.read_bytes

    def stale(path):
        data = before(path)
        return data + b" " if path.parent.name == "predictions" else data

    monkeypatch.setattr(Path, "read_bytes", stale)
    with pytest.raises(ValueError, match="证据"):
        u.read_fold(s.store, current, a)


def test_no_contribution_for_near_zero_net():
    pair = {
        "fold_deltas": [
            {"mae_delta_current_minus_reference": x, "test_count": 5, "fold_id": i}
            for i, x in enumerate([-0.01, 0.01 - 1e-14])
        ],
        "fold_metrics_complete": True,
        "reference_candidate_id": "r",
        "comparable": True,
    }
    out = u.summaries(
        {"research_start_candidate_id": "r"}, {"c": {"comparisons": [pair], "selection_reference_id": None}}
    )
    assert out["c"]["share"] is None


def test_report_numbers_only_the_legacy_display_rows():
    table = "<th>对象</th><th>fold</th><th>目标数</th><th>MAE</th></tr>"
    html = table + "<tr><td>child</td><td>0</td><td>63</td><td>0</td></tr></table>"
    html += "<p>fold 2；保存数值：13</p><pre>fold 2</pre>"
    out = u._numbered_report(html)
    assert "<td>1</td><td>63</td><td>0</td>" in out
    assert "第 3 折" in out and "<pre>fold 2</pre>" in out
    assert u._numbered_report(out) == out


@pytest.mark.parametrize("scope", ["legacy", "partial", "price"])
def test_legacy_csv_without_raw_ids_keeps_original_report_only(example, monkeypatch, scope):
    s, current, args = example
    local = deepcopy(current)
    if scope != "price":
        campaign = local["payload"]["campaign"]
        campaign["dataset"].pop("feature_protocol", None)
        campaign["research_options"]["change_scope"] = "explore"
    original = u._prediction

    def old_csv(store, context, result):
        doc, rel, digest = original(store, context, result)
        if scope != "partial" or result["candidate"]["candidate_id"] == args["candidate_id"]:
            for row in doc["rows"]:
                del row["raw_row_id"]
        return doc, rel, digest

    monkeypatch.setattr(u, "_prediction", old_csv)
    if scope == "legacy":
        assert u.read_fold(s.store, local, args) == {"available": False}
    else:
        with pytest.raises(ValueError):
            u.read_fold(s.store, local, args)
