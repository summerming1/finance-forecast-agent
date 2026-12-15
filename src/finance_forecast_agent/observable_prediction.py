"""Opt-in window DQ-05 experiment. Bind what the advisor actually wrote, never infer it."""

from math import isclose, isfinite

from .focused_identity import identity

PROFILE = "observable_prediction_v1"
MEASURE = "paired_group_loss"
RULE = (
    "窗口单轴对照申请未见的paired_group_loss时（含数组、describe、audit）必须同槽填prediction，tests只列一个"
    "直接可观测的精确H，可新建；方向指候选MAE相对参照，按参照冻结波动组、原fold_id。"
    "window_groups.views可跟随；pairs_only只提示显式对象数组，不能沿用缺范围的读数。"
    "request仅可申请，样本与掩码待核；seen只读或审计，不填prediction。"
    "不能按训练行数分组或认定机制，动机用drives。其他行动不填。回执只核方向，缺样本不判断，后续自行评读。"
)


def window_groups(original):
    from .decision_batch import measured_purpose
    from .decision_comparison import _views, known_readings, objects
    from .diagnostic_measurements import bind_measurement

    c = original["compact_decision_contract"]
    views = _views(c)
    labels = objects(c)
    if original.get("diagnostic_research_policy", {}).get("diagnostic_visibility") != "on":
        raise ValueError("observable prediction requires visible diagnostics")
    inverse = {v: k for k, v in c["bindings"]["controls"].items()}
    index, pairs = {}, []
    for key, row in views.items():
        if row["type"] not in ("paired_mae", "paired_group_mae") or row["scope"] not in (None, "development_oof"):
            continue
        ids = [row["subject"], row["reference"]]
        if not all(cid in inverse for cid in ids) or ids[0] == ids[1]:
            continue
        pair = [inverse[cid] for cid in ids]
        try:
            bind_measurement(
                MEASURE,
                *ids,
                "development_oof",
                [],
                None,
                original["available_objects"],
                original["available_variables"],
            )
        except ValueError:
            continue
        action = {"measurement": MEASURE, "subject": labels[pair[0]], "reference": labels[pair[1]]}
        if measured_purpose(action, original) == "training_window":
            availability = "seen" if known_readings(c, views, MEASURE, pair) else "request"
            if row["scope"] == "development_oof":
                index[key] = availability
            elif [pair, availability] not in pairs:
                pairs.append([pair, availability])
    return {"fold_count": original["planning_fold_count"], "views": index, "pairs_only": pairs}


def shape(contract):
    from .compact_decision import _enum, _object

    return _object(
        {
            "kind": {"const": "observable"},
            "axis": {"const": "frozen_volatility"},
            "fold_id": {"type": "integer", "minimum": 0, "maximum": contract["window_groups"]["fold_count"] - 1},
            "group": _enum(["high_volatility", "other"]),
            "direction": _enum(["higher", "lower"]),
        }
    )


def bind_predictions(binding, canonical, sources):
    """Only after the original compiler has resolved slots, versions and query direction."""
    measures = {m["action_ordinal"]: m for m in binding["measurement_bindings"]}
    result = []
    for i, (intent, row) in enumerate(zip(binding["research_intents"], canonical["hypotheses"], strict=True)):
        slot = intent["slot"]
        _, authored = sources[slot]
        prediction = authored.get("prediction")
        link = intent.get("comparison", {})
        m = measures.get(i, {})
        if (
            m.get("measurement") != MEASURE
            or intent["executed_plan"].get("purpose") != "training_window"
            or link.get("existing_readings")
        ):
            if prediction is not None:
                raise ValueError(f"{slot}: prediction outside unseen paired window comparison")
            continue
        refs = row["hypothesis_refs"]
        if prediction is None or len(refs) != 1 or type(prediction["fold_id"]) is not int:
            raise ValueError(f"{slot}: prediction requires one directly tested version and an integer fold_id")
        q = m["query"]
        if (
            q["kind"] != "DQ-05"
            or q["scope"] != "development_oof"
            or q["object_ids"] != link["objects"]
            or m["mask_reference"] != q["object_ids"][1]
            or m["reference_role"] != "frozen_group_reference"
            or m["loss_direction"] != "subject_minus_reference_positive_is_worse"
        ):
            raise ValueError(f"{slot}: prediction and executed measurement differ")
        result.append(
            {
                "slot": slot,
                "request_id": row["evidence_request"]["id"],
                "hypothesis_version": refs[0],
                "prediction": prediction,
                "objects": q["object_ids"],
                "follow": link["follow"],
            }
        )
    return result


def observation(declared, request, result):
    """Consume only the original verified operation receipt, never another pair's aggregate."""
    if request["request"]["id"] != declared["request_id"] or request["hypothesis_refs"] != [
        declared["hypothesis_version"]
    ]:
        raise ValueError("prediction operation or hypothesis mismatch")
    if not result:
        return {"status": "failed" if request["status"] == "failed" else "not_run"}
    owner = request["owner_campaign_id"]
    query = request["request"]["query"]
    ids = declared["objects"]
    digest = identity(
        {k: v for k, v in result.items() if k not in ("result_hash", "compute_wall_seconds")},
        domain="evidence-diagnostic-result-v1",
    )
    if (
        result.get("result_hash") != digest
        or request["result_ids"] != [owner + ":query:" + digest]
        or result.get("owner_campaign_id") != owner
        or result["query"] != query
        or query["object_ids"] != ids
        or query["kind"] != "DQ-05"
        or query["scope"] != "development_oof"
        or result["diagnostic_id"] != owner + ":query:" + result["query_identity"]
    ):
        raise ValueError("prediction receipt identity mismatch")
    missing = {"status": "unavailable"}
    if result["status"] != "available":
        return missing
    reads, outputs = result["read_receipts"], result["results"]
    data = result.get("paired_group_losses") or {}
    if (
        [r["object_id"] for r in reads] != ids
        or [r["object_id"] for r in outputs] != ids
        or any(r["input_identity"] != result["query_identity"] or r["scope"] != query["scope"] for r in reads)
        or data.get("reference_candidate_id") != ids[1]
        or data.get("reference_prediction_hash") != reads[1]["prediction_artifact_hash"]
        or data.get("delta_sign") != "candidate_minus_frozen_reference_positive_is_worse"
    ):
        return missing
    p = declared["prediction"]
    masks = outputs[1].get("values")
    if not isinstance(masks, list):
        return missing
    group = [m for m in masks if m["fold_id"] == p["fold_id"]]
    rows = [r for r in data["folds"] if r["fold_id"] == p["fold_id"]]
    by_group = {r["group"]: r for r in rows}
    if (
        len(group) != 1
        or not isinstance(group[0].get("rows"), list)
        or len(set(group[0]["rows"])) != len(group[0]["rows"])
        or type(group[0]["fold_id"]) is not int
        or any(type(r["fold_id"]) is not int for r in rows)
        or len(rows) != 3
        or set(by_group) != {"all", "high_volatility", "other"}
        or any(type(r["rows"]) is not int or r["rows"] < 0 for r in rows)
        or by_group["high_volatility"]["rows"] != len(group[0]["rows"])
        or by_group["all"]["rows"] != by_group["high_volatility"]["rows"] + by_group["other"]["rows"]
    ):
        return missing
    row = by_group[p["group"]]
    a, b, d = (row[key] for key in ("candidate_mae", "reference_mae", "loss_delta"))
    if not row["rows"]:
        if (a, b, d) != (None, None, None):
            return missing
        status = "no_sample"
    elif (
        not all(type(x) in (float, int) and isfinite(x) for x in (a, b, d))
        or min(a, b) < 0
        or not isclose(a - b, d, abs_tol=1e-12)
    ):
        return missing
    elif a == b:
        status = "flat"
    else:
        status = "aligned" if (a > b) == (p["direction"] == "higher") else "opposed"
    return {"status": status, "mask_hash": identity(group[0], domain="observable-reference-group-v1"), **row}


def restrict_feedback(view, visible):
    """A retained request may outlive its result in the bounded planning view."""
    for request in view.get("requests", []):
        if "observable_prediction" not in request:
            continue
        ids = request["result_ids"]
        if not visible or (
            ids and (len(ids) != 1 or request["ref"] not in view["evidence"].get(ids[0], {}).get("request_refs", []))
        ):
            del request["observable_prediction"]
