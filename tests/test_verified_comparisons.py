"""Negative and positive controls for the accepted-record comparison view."""

import json
from copy import deepcopy
from zipfile import ZipFile

import pytest

from finance_forecast_agent.focused_persistence import build_research_package
from finance_forecast_agent.focused_summary import build_candidate_comparison, build_round_reviews


def example():
    def result(cid, score, fold_score):
        return {
            "candidate": {"candidate_id": cid},
            "metrics": {"mae": score},
            "fold_metrics": [{"fold_id": i, "mae": v} for i, v in enumerate(fold_score)],
        }

    baseline = result("base", 0.01, [0.01, 0.01])
    candidate = result("c", 0.009, [0.011, 0.007])
    candidate["candidate"]["parent_candidate_id"] = "base"
    item = {
        "candidate": candidate["candidate"],
        "status": "completed",
        "result": candidate,
        "observation": {"information": {"relative_mae_improvement": 0.99}},
    }
    payload = {
        "campaign": {"campaign_id": "demo"},
        "execution_status": "completed",
        "research_start_candidate_id": "base",
        "baseline_results": [baseline],
        "rounds": [{"round_index": 1, "advisor_source": "manual_window_v1", "items": [item]}],
    }
    manifest = {
        "schema_version": "focused_execution_manifest_v3",
        "execution_conformant": True,
        "task_id": "spy",
        "task_version": "1",
        "campaign_id": "demo",
        "dataset_fingerprint": "same",
        "split_spec": {"max_folds": 2, "test_size": 2},
        "evaluation_policy": {"metric": "mae"},
        "fold_row_contracts": [
            {"fold_id": i, "train_count": 756, "test_row_ids": ids} for i, ids in enumerate(([757, 758], [760, 761]))
        ],
    }
    records = {k: dict(deepcopy(manifest), candidate_id=k) for k in ("base", "c")}
    for fold in records["c"]["fold_row_contracts"]:
        fold["train_count"] = 504
    return payload, records


def pair(payload, records):
    return build_candidate_comparison(payload, records, "c")["comparisons"][0]


@pytest.mark.parametrize(
    "bad",
    [
        [{}],
        [],
        [{"fold_id": 0, "test_row_ids": []}],
        [{"fold_id": 0, "test_row_ids": [11, 12]}, {"fold_id": 0, "test_row_ids": [13, 14]}],
        [{"fold_id": 0, "test_row_ids": [11, 12]}, {"fold_id": 1, "test_row_ids": [12, 14]}],
        [{"fold_id": 0, "test_row_ids": [11, 12]}],
        [{"fold_id": 0, "test_row_ids": [11, 12]}, {"fold_id": 1, "test_row_ids": [13, False]}],
    ],
)
def test_identically_broken_evidence_never_qualifies(bad):
    payload, records = example()
    for record in records.values():
        record["fold_row_contracts"] = bad
    comparison = pair(payload, records)
    assert not comparison["comparable"] and comparison["relative_mae_improvement"] is None
    assert not comparison["fold_deltas"]
    assert "未知" in build_round_reviews(payload, manifests=records)[0]["experiments"][0]["comparison"]


def test_matching_different_training_rows_with_worse_fold_and_missing_metrics():
    payload, records = example()
    x = pair(payload, records)
    assert x["relative_mae_improvement"] == pytest.approx(0.1)
    assert x["fold_metrics_complete"]
    assert x["fold_deltas"][0]["mae_delta_current_minus_reference"] == pytest.approx(0.001)
    assert x["fold_deltas"][1]["current_train_count"] == 504
    assert x["fold_deltas"][1]["reference_train_count"] == 756
    assert "10.000%" in build_round_reviews(payload, manifests=records)[0]["experiments"][0]["comparison"]
    fold_metrics = payload["baseline_results"][0]["fold_metrics"]
    fold_metrics.pop()
    fold_metrics.append(fold_metrics[0])
    x = pair(payload, records)
    assert x["comparable"] and not x["fold_metrics_complete"]
    assert all(f["mae_delta_current_minus_reference"] is None for f in x["fold_deltas"])
    payload["baseline_results"][0]["metrics"]["mae"] = 0
    assert pair(payload, records)["relative_mae_improvement"] is None
    records["c"]["campaign_id"] = "other"
    assert not pair(payload, records)["comparable"]


def test_download_is_bound_to_same_payload_and_never_looks_up_arbitrary_files(tmp_path):
    p, records = example()
    (tmp_path / "campaign.json").write_text(json.dumps(p))

    def report(**opts):
        with ZipFile(build_research_package(tmp_path, **opts)[1]) as z:
            return z.read("REPORT.html").decode()

    assert "99.000%" not in report()
    text = report(accepted_manifests=records, expected_campaign=p)
    assert "用户选窗口" in text and "10.000%" in text and "+0.001000" in text
    assert "504" in text and "756" in text and "变差" in text
    with pytest.raises(ValueError, match="workspace"):
        report(accepted_manifests=records, expected_campaign={**p, "fit_calls": 42})

@pytest.mark.parametrize("problem", ["prior_fold", "backward", "training_leak", "missing_run",
                                     "missing_candidate", "wrong_result", "bad_count", "unknown_schema"])
def test_two_equally_corrupt_manifests_do_not_validate_each_other(problem):
    p, records = example()
    for r in records.values():
        first, second = r["fold_row_contracts"]
        if problem == "prior_fold":
            first["test_row_ids"], second["test_row_ids"] = second["test_row_ids"], first["test_row_ids"]
        elif problem == "backward":
            first["test_row_ids"].reverse()
        elif problem == "training_leak":
            first["train_last_row"] = first["test_row_ids"][0]
        elif problem == "missing_run":
            del r["campaign_id"]
        elif problem == "missing_candidate":
            del r["candidate_id"]
        elif problem == "wrong_result":
            p["rounds"][0]["items"][0]["result"]["candidate"] = {"candidate_id": "wrong"}
        elif problem == "bad_count":
            first["train_count"] = -1
        else:
            r["schema_version"] = "unknown"
    result = pair(p, records)
    assert not result["comparable"] and result["relative_mae_improvement"] is None
    assert not result["fold_deltas"]
