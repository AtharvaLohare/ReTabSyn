"""Gate 2 on hand-made metric tables (protocol §9).

Every outcome of the §9.2 table has to come out of the evaluator mechanically:
GO via (a), via (b) and via (c); the strongest case; "STOP: no problem";
"STOP: sampler only"; "Mixed"; and a failed precondition. The tables below are
written by hand, so each expected verdict can be read off the thresholds.
"""
from __future__ import annotations

import copy

import pytest

from assoc.gate2 import (
    EXAGGERATION_MARGIN,
    PARSE_FAILURE_MAX,
    RETENTION_WINDOW,
    ROWS_PER_TABLE,
    STRONGEST_MARGIN,
    UTILITY_TOLERANCE,
    VERDICT_GO,
    VERDICT_MIXED,
    VERDICT_NO_PROBLEM,
    VERDICT_PRECONDITION,
    VERDICT_SAMPLER,
    WMAE_GO_MARGIN,
    apply_gate2,
    check_preconditions,
    go_conditions,
)

SEEDS = [0, 1, 2]
FLOOR = {"wMAE": 0.030, "exaggeration": 0.012, "exception_retention": 1.015, "n_rules": 67}


def metrics(wmae: float, exaggeration: float, retention: float) -> dict:
    return {
        "wMAE": wmae,
        "exaggeration": exaggeration,
        "exception_retention": retention,
        "hardening_rate": 0.0,
        "n_rules": 67,
    }


def tables(rows: int = ROWS_PER_TABLE, rate: float = 0.01) -> list[dict]:
    return [
        {
            "stage": stage,
            "setting": setting,
            "seed": seed,
            "rows": rows,
            "parse_failure_rate": rate,
            "verified": True,
        }
        for seed in SEEDS
        for stage in ("A", "B")
        for setting in ("model", "default")
    ]


def inputs(
    *,
    model_a: dict,
    model_b: dict,
    default_a: dict | None = None,
    default_b: dict | None = None,
    utility_a: float = 0.85,
    utility_b: float = 0.85,
) -> dict:
    """One hand-made Gate 2 input structure; the same values in all three seeds."""
    default_a = default_a or model_a
    default_b = default_b or model_b
    return {
        "seeds": list(SEEDS),
        "group": "target",
        "floor": {str(s): dict(FLOOR) for s in SEEDS},
        "metrics": {
            "model": {
                "A": {str(s): dict(model_a) for s in SEEDS},
                "B": {str(s): dict(model_b) for s in SEEDS},
            },
            "default": {
                "A": {str(s): dict(default_a) for s in SEEDS},
                "B": {str(s): dict(default_b) for s in SEEDS},
            },
        },
        "utility": {
            "A": {str(s): utility_a for s in SEEDS},
            "B": {str(s): utility_b for s in SEEDS},
        },
        "tables": tables(),
        "artifacts": {},
    }


# A table that matches the floor closely in every respect.
QUIET = metrics(0.035, 0.015, 1.05)


# ------------------------------------------------------------- preconditions
def test_preconditions_pass_on_a_complete_set():
    pre = check_preconditions(inputs(model_a=QUIET, model_b=QUIET))
    assert pre["passes"], pre["problems"]
    assert pre["tables_expected"] == 12 and pre["tables_verified"] == 12


def test_a_missing_table_fails_the_preconditions():
    payload = inputs(model_a=QUIET, model_b=QUIET)
    payload["tables"] = payload["tables"][:-1]
    result = apply_gate2(payload)
    assert result["verdict"] == VERDICT_PRECONDITION
    assert any("table missing" in reason for reason in result["reasons"])
    assert result["model_setting"] is None          # calibration is not interpreted


def test_an_unverified_table_fails_with_one_line():
    payload = inputs(model_a=QUIET, model_b=QUIET)
    payload["tables"][2].update(verified=False, note="no DONE", rows=None,
                                parse_failure_rate=None)
    result = apply_gate2(payload)
    assert result["verdict"] == VERDICT_PRECONDITION
    assert sum("no DONE" in reason for reason in result["reasons"]) == 1
    assert not any("expected exactly" in reason for reason in result["reasons"])
    assert result["preconditions"]["tables_verified"] == 11


def test_a_short_table_fails_the_preconditions():
    payload = inputs(model_a=QUIET, model_b=QUIET)
    payload["tables"][3]["rows"] = ROWS_PER_TABLE - 1
    result = apply_gate2(payload)
    assert result["verdict"] == VERDICT_PRECONDITION
    assert any("expected exactly" in reason for reason in result["reasons"])


def test_a_high_parse_failure_rate_fails_the_preconditions():
    payload = inputs(model_a=QUIET, model_b=QUIET)
    payload["tables"][0]["parse_failure_rate"] = PARSE_FAILURE_MAX
    result = apply_gate2(payload)
    assert result["verdict"] == VERDICT_PRECONDITION
    assert any("parse-failure rate" in reason for reason in result["reasons"])


def test_a_utility_drop_fails_the_preconditions():
    payload = inputs(
        model_a=QUIET, model_b=QUIET, utility_a=0.85, utility_b=0.85 - UTILITY_TOLERANCE - 1e-6
    )
    result = apply_gate2(payload)
    assert result["verdict"] == VERDICT_PRECONDITION
    assert any("utility sanity" in reason for reason in result["reasons"])


def test_a_utility_drop_inside_the_tolerance_is_fine():
    payload = inputs(model_a=QUIET, model_b=QUIET, utility_a=0.85, utility_b=0.845)
    assert check_preconditions(payload)["passes"]


# -------------------------------------------------------------------- GO
def test_go_via_condition_a():
    b = metrics(FLOOR["wMAE"] + WMAE_GO_MARGIN, FLOOR["exaggeration"], FLOOR["exception_retention"])
    result = apply_gate2(inputs(model_a=QUIET, model_b=b))
    assert result["verdict"] == VERDICT_GO
    assert result["model_setting"]["conditions"] == {"a": True, "b": False, "c": False}


def test_condition_a_needs_every_seed():
    payload = inputs(
        model_a=QUIET,
        model_b=metrics(FLOOR["wMAE"] + WMAE_GO_MARGIN, FLOOR["exaggeration"],
                        FLOOR["exception_retention"]),
    )
    payload["metrics"]["model"]["B"]["2"]["wMAE"] = FLOOR["wMAE"] + WMAE_GO_MARGIN - 1e-6
    payload["metrics"]["default"]["B"]["2"]["wMAE"] = FLOOR["wMAE"] + WMAE_GO_MARGIN - 1e-6
    result = apply_gate2(payload)
    assert result["model_setting"]["conditions"]["a"] is False
    assert result["verdict"] == VERDICT_MIXED


def test_go_via_condition_b_is_floor_relative():
    # The model's own exaggeration is 0.024, but what counts is 0.024 - 0.012.
    b = metrics(FLOOR["wMAE"], FLOOR["exaggeration"] + EXAGGERATION_MARGIN + 0.002,
                FLOOR["exception_retention"])
    result = apply_gate2(inputs(model_a=QUIET, model_b=b))
    assert result["verdict"] == VERDICT_GO
    assert result["model_setting"]["conditions"] == {"a": False, "b": True, "c": False}
    assert result["model_setting"]["per_seed"]["0"]["exaggeration_minus_floor"] == pytest.approx(
        EXAGGERATION_MARGIN + 0.002
    )


def test_a_table_that_merely_copies_the_training_rows_cannot_trigger_condition_b():
    """The Q2 answer: the floor's own +0.012 is selection bias, not a defect."""
    b = metrics(FLOOR["wMAE"], FLOOR["exaggeration"], FLOOR["exception_retention"])
    result = apply_gate2(inputs(model_a=b, model_b=b))
    assert result["model_setting"]["conditions"]["b"] is False
    assert result["verdict"] == VERDICT_NO_PROBLEM


def test_condition_b_needs_one_sign_in_every_seed():
    payload = inputs(
        model_a=QUIET,
        model_b=metrics(FLOOR["wMAE"], FLOOR["exaggeration"] + 0.02, FLOOR["exception_retention"]),
    )
    for setting in ("model", "default"):
        payload["metrics"][setting]["B"]["1"]["exaggeration"] = FLOOR["exaggeration"] - 0.02
    result = apply_gate2(payload)
    assert result["model_setting"]["conditions"]["b"] is False
    assert {entry["b_sign"] for entry in result["model_setting"]["per_seed"].values()} == {1, -1}
    assert result["verdict"] == VERDICT_MIXED


def test_condition_b_accepts_a_negative_sign_in_every_seed():
    b = metrics(FLOOR["wMAE"], FLOOR["exaggeration"] - 0.03, FLOOR["exception_retention"])
    result = apply_gate2(inputs(model_a=QUIET, model_b=b))
    assert result["model_setting"]["conditions"]["b"] is True
    assert result["verdict"] == VERDICT_GO


@pytest.mark.parametrize("retention", [RETENTION_WINDOW[0] - 0.01, RETENTION_WINDOW[1] + 0.01])
def test_go_via_condition_c(retention):
    b = metrics(FLOOR["wMAE"], FLOOR["exaggeration"], retention)
    result = apply_gate2(inputs(model_a=QUIET, model_b=b))
    assert result["verdict"] == VERDICT_GO
    assert result["model_setting"]["conditions"] == {"a": False, "b": False, "c": True}


def test_condition_c_needs_every_seed():
    """The Q3 answer: (c) must hold in every seed, like (a) and (b)."""
    payload = inputs(
        model_a=QUIET, model_b=metrics(FLOOR["wMAE"], FLOOR["exaggeration"], 1.4)
    )
    for setting in ("model", "default"):
        payload["metrics"][setting]["B"]["1"]["exception_retention"] = 1.0
    result = apply_gate2(payload)
    assert result["model_setting"]["conditions"]["c"] is False
    assert result["verdict"] == VERDICT_MIXED


def test_the_window_edges_are_inside():
    for retention in RETENTION_WINDOW:
        block = go_conditions(
            inputs(model_a=QUIET, model_b=metrics(FLOOR["wMAE"], FLOOR["exaggeration"], retention)),
            "model",
        )
        assert block["conditions"]["c"] is False


# ------------------------------------------------------- GO, strongest case
def test_the_strongest_case_is_flagged():
    a = metrics(0.040, FLOOR["exaggeration"], 1.0)
    b = metrics(0.040 + STRONGEST_MARGIN, FLOOR["exaggeration"], 1.0)
    result = apply_gate2(inputs(model_a=a, model_b=b))
    assert result["verdict"] == VERDICT_GO
    assert result["strongest_case"]["holds"] is True
    assert any("strongest case" in reason for reason in result["reasons"])


def test_the_strongest_case_needs_every_seed():
    a = metrics(0.040, FLOOR["exaggeration"], 1.0)
    b = metrics(0.040 + STRONGEST_MARGIN, FLOOR["exaggeration"], 1.0)
    payload = inputs(model_a=a, model_b=b)
    payload["metrics"]["model"]["B"]["0"]["wMAE"] = 0.040 + STRONGEST_MARGIN - 1e-6
    result = apply_gate2(payload)
    assert result["strongest_case"]["holds"] is False
    assert result["verdict"] == VERDICT_GO          # still GO via (a)


# ------------------------------------------------------- STOP: no problem
def test_stop_no_problem():
    result = apply_gate2(inputs(model_a=QUIET, model_b=QUIET))
    assert result["verdict"] == VERDICT_NO_PROBLEM
    assert result["no_problem"]["holds"] is True


def test_stop_no_problem_needs_a_as_well_as_b():
    a = metrics(FLOOR["wMAE"] + 0.05, FLOOR["exaggeration"], 1.0)
    result = apply_gate2(inputs(model_a=a, model_b=QUIET))
    assert result["no_problem"]["holds"] is False
    assert result["verdict"] == VERDICT_MIXED


# ------------------------------------------------------ STOP: sampler only
def test_stop_sampler_only():
    quiet = QUIET
    loud = metrics(FLOOR["wMAE"] + WMAE_GO_MARGIN, FLOOR["exaggeration"], 1.0)
    payload = inputs(model_a=quiet, model_b=quiet, default_a=quiet, default_b=loud)
    # Nudge the model setting out of "no problem" without reaching any GO condition.
    for stage in ("A", "B"):
        for seed in SEEDS:
            payload["metrics"]["model"][stage][str(seed)]["wMAE"] = FLOOR["wMAE"] + 0.015
    result = apply_gate2(payload)
    assert result["model_setting"]["any"] is False
    assert result["default_setting"]["any"] is True
    assert result["verdict"] == VERDICT_SAMPLER


def test_a_quiet_model_setting_beats_a_loud_default_setting():
    """"STOP: no problem" is checked before "sampler only" and cannot both apply."""
    loud = metrics(FLOOR["wMAE"] + WMAE_GO_MARGIN, FLOOR["exaggeration"], 1.0)
    payload = inputs(model_a=QUIET, model_b=QUIET, default_a=loud, default_b=loud)
    result = apply_gate2(payload)
    assert result["verdict"] == VERDICT_NO_PROBLEM


# ------------------------------------------------------------------ Mixed
def test_mixed_when_nothing_applies():
    middling = metrics(FLOOR["wMAE"] + 0.015, FLOOR["exaggeration"] + 0.005, 1.1)
    result = apply_gate2(inputs(model_a=middling, model_b=middling))
    assert result["verdict"] == VERDICT_MIXED
    assert result["model_setting"]["any"] is False
    assert result["no_problem"]["holds"] is False


def test_a_missing_metric_block_is_an_error():
    payload = inputs(model_a=QUIET, model_b=QUIET)
    payload["metrics"]["model"]["B"].pop("1")
    with pytest.raises(Exception):
        apply_gate2(payload)


def test_the_inputs_are_not_modified():
    payload = inputs(model_a=QUIET, model_b=QUIET)
    before = copy.deepcopy(payload)
    apply_gate2(payload)
    assert payload == before
