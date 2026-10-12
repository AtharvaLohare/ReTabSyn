"""The Phase-2 go/no-go on hand-made metric tables (protocol §11).

Every outcome of the §11 table has to come out of the evaluator mechanically:
"Promising" (through the cost half of condition 5 and through the held-out
half), "DPO adds little", "Abandon" by each of its three routes,
"Report and ask", and a failed precondition. The tables below are written by
hand, so each expected verdict can be read off the thresholds.

Two tests pin the readings the user confirmed (Q4): privacy is judged on the
exact-copy share and the median DCR with their own margins, and "beats D2/D3"
needs either the cost condition in full or a held-out win in every seed.
"""
from __future__ import annotations

import copy

import pytest

from assoc.gonogo import (
    ABANDON_UTILITY_LOSS,
    COST_D2_ACCEPTANCE_MAX,
    COST_D3_DUPLICATE_MIN,
    GAP_CLOSE_FRACTION,
    PARSE_FAILURE_MAX,
    PRIVACY_COPY_MARGIN,
    PRIVACY_DCR_FACTOR,
    RETENTION_WINDOW,
    ROWS_PER_TABLE,
    UTILITY_TOLERANCE,
    VERDICT_ABANDON,
    VERDICT_ASK,
    VERDICT_LITTLE,
    VERDICT_PRECONDITION,
    VERDICT_PROMISING,
    abandon,
    adds_little,
    apply_gonogo,
    check_preconditions,
    promising_conditions,
)
from assoc.vanilla import D1, D2, D3, STAGE_B, STAGE_C

SEEDS = [0, 1, 2]
FLOOR_WMAE = 0.030


def association(wmae: float, *, retention: float = 1.0, heldout: float = 0.05) -> dict:
    return {
        "target": {
            "wMAE": wmae,
            "exaggeration": 0.01,
            "exception_retention": retention,
            "hardening_rate": 0.0,
            "n_rules": 67,
        },
        "heldout": {"wMAE": heldout, "n_rules": 41},
        "hard": {"wMAE": 0.01, "n_rules": 10},
    }


def inputs(
    *,
    b_wmae: float = 0.090,
    c_wmae: float = 0.055,
    d1_wmae: float = 0.085,
    d2_wmae: float = 0.060,
    d3_wmae: float = 0.058,
    c_retention: float = 1.0,
    b_utility: float = 0.80,
    c_utility: float = 0.80,
    b_copies: float = 0.02,
    c_copies: float = 0.02,
    b_dcr: float = 1.0,
    c_dcr: float = 1.0,
    d2_acceptance: float = 0.08,
    d3_duplicates: float = 0.18,
    c_heldout: float = 0.040,
    d2_heldout: float = 0.050,
    d3_heldout: float = 0.051,
    rows: int = ROWS_PER_TABLE,
    parse_rate: float = 0.01,
    lever_escalate: bool = False,
) -> dict:
    """A complete, passing §11 input structure; every number can be overridden."""
    wmae = {STAGE_B: b_wmae, STAGE_C: c_wmae, D1: d1_wmae, D2: d2_wmae, D3: d3_wmae}
    heldout = {STAGE_B: 0.06, STAGE_C: c_heldout, D1: 0.06,
               D2: d2_heldout, D3: d3_heldout}
    retention = {STAGE_B: 0.9, STAGE_C: c_retention, D1: 0.9, D2: 0.95, D3: 0.95}
    utility = {STAGE_B: b_utility, STAGE_C: c_utility, D1: 0.79, D2: 0.79, D3: 0.79}
    copies = {STAGE_B: b_copies, STAGE_C: c_copies, D1: 0.02, D2: 0.03, D3: 0.05}
    dcr = {STAGE_B: b_dcr, STAGE_C: c_dcr, D1: 1.0, D2: 1.0, D3: 1.0}
    efficiency = {
        D1: {"keep_rate": 0.97},
        D2: {"acceptance": d2_acceptance, "rows_per_kept_row": 1 / d2_acceptance,
             "ess_fraction": 0.75, "rules_stuck": 0},
        D3: {"duplicate_share": d3_duplicates, "ess_fraction": 0.75, "rules_stuck": 0},
        STAGE_B: None,
        STAGE_C: None,
    }
    tables = [
        {"table": table, "seed": seed, "rows": rows, "parse_failure_rate": parse_rate,
         "verified": True}
        for seed in SEEDS for table in (STAGE_B, STAGE_C, D1, D2, D3)
    ]
    return {
        "dataset": "hand-made",
        "seeds": SEEDS,
        "setting": "model",
        "group": "target",
        "metrics": {
            table: {
                str(seed): association(wmae[table], retention=retention[table],
                                       heldout=heldout[table])
                for seed in SEEDS
            }
            for table in wmae
        },
        "floor": {str(seed): association(FLOOR_WMAE) for seed in SEEDS},
        "utility": {table: {str(seed): utility[table] for seed in SEEDS} for table in wmae},
        "privacy": {
            table: {
                str(seed): {"exact_copy_share": copies[table], "dcr_median": dcr[table],
                            "dcr_p5": 0.5}
                for seed in SEEDS
            }
            for table in wmae
        },
        "efficiency": {
            table: {str(seed): efficiency[table] for seed in SEEDS} for table in wmae
        },
        "tables": tables,
        "lever_check": {"escalate": lever_escalate, "path": None},
        "artifacts": {},
    }


# ------------------------------------------------------------- preconditions
def test_the_default_input_passes_every_precondition():
    got = check_preconditions(inputs())
    assert got["passes"], got["problems"]
    assert got["tables_verified"] == 12            # B, C, D2, D3 over three seeds


def test_a_missing_table_fails_a_precondition():
    data = inputs()
    data["tables"] = [t for t in data["tables"] if not (t["table"] == D2 and t["seed"] == 1)]
    got = check_preconditions(data)
    assert not got["passes"]
    assert any("D2 seed 1" in problem and "missing" in problem for problem in got["problems"])


def test_a_short_table_fails_a_precondition():
    got = check_preconditions(inputs(rows=9_999))
    assert not got["passes"]
    assert any("9999 rows" in problem for problem in got["problems"])


def test_a_high_parse_failure_rate_fails_a_precondition():
    got = check_preconditions(inputs(parse_rate=PARSE_FAILURE_MAX))
    assert not got["passes"]
    assert any("parse-failure rate" in problem for problem in got["problems"])


def test_an_unverified_folder_fails_a_precondition():
    data = inputs()
    data["tables"][0].update(verified=False, note="no DONE")
    got = check_preconditions(data)
    assert not got["passes"]
    assert any("no DONE" in problem for problem in got["problems"])


def test_a_lever_check_escalation_fails_a_precondition():
    got = check_preconditions(inputs(lever_escalate=True))
    assert not got["passes"]
    assert any("lever check" in problem for problem in got["problems"])


def test_a_failed_precondition_stops_the_verdict():
    result = apply_gonogo(inputs(rows=5))
    assert result["verdict"] == VERDICT_PRECONDITION
    assert result["promising"] is None


# --------------------------------------------------------------- "Promising"
def test_promising_through_the_cost_condition():
    result = apply_gonogo(inputs())
    assert result["verdict"] == VERDICT_PROMISING
    assert result["promising"]["conditions"] == {"1": True, "2": True, "3": True,
                                                 "4": True, "5": True}
    assert result["promising"]["5"]["cost"]["holds"] is True


def test_promising_through_the_heldout_condition():
    """D2 is cheap, so the cost half fails; C still wins on held-out rules."""
    data = inputs(d2_acceptance=0.50, d3_duplicates=0.01, d2_wmae=0.075, d3_wmae=0.075)
    result = apply_gonogo(data)
    assert result["promising"]["5"]["cost"]["holds"] is False
    assert result["promising"]["5"]["heldout"]["holds"] is True
    assert result["verdict"] == VERDICT_PROMISING


def test_condition_one_is_the_half_gap_rule():
    """B 0.090, floor 0.030: C must reach 0.060 to close half the gap."""
    just_enough = promising_conditions(inputs(c_wmae=0.060))
    assert just_enough["conditions"]["1"] is True
    entry = just_enough["1_per_seed"]["0"]
    assert entry["needed"] == pytest.approx((0.090 - 0.030) * GAP_CLOSE_FRACTION)
    assert entry["closed"] == pytest.approx(0.030)
    assert promising_conditions(inputs(c_wmae=0.0601))["conditions"]["1"] is False


def test_condition_one_needs_every_seed():
    data = inputs()
    data["metrics"][STAGE_C]["2"] = association(0.085)          # one bad seed
    got = promising_conditions(data)
    assert got["conditions"]["1"] is False
    assert got["1_per_seed"]["0"]["holds"] is True
    assert got["1_per_seed"]["2"]["holds"] is False


@pytest.mark.parametrize("retention", [0.79, 1.26])
def test_condition_two_is_the_retention_window(retention):
    assert promising_conditions(inputs(c_retention=retention))["conditions"]["2"] is False
    low, high = RETENTION_WINDOW
    assert promising_conditions(inputs(c_retention=low))["conditions"]["2"] is True
    assert promising_conditions(inputs(c_retention=high))["conditions"]["2"] is True


def test_condition_three_is_the_utility_tolerance():
    ok = inputs(b_utility=0.80, c_utility=0.80 - UTILITY_TOLERANCE)
    assert promising_conditions(ok)["conditions"]["3"] is True
    bad = inputs(b_utility=0.80, c_utility=0.80 - UTILITY_TOLERANCE - 0.005)
    assert promising_conditions(bad)["conditions"]["3"] is False


def test_condition_four_reads_privacy_as_the_user_settled_it():
    """Q4: exact copies within +0.01 of B's, median DCR at least 0.95 of B's."""
    copies_edge = inputs(b_copies=0.02, c_copies=0.02 + PRIVACY_COPY_MARGIN)
    assert promising_conditions(copies_edge)["conditions"]["4"] is True
    copies_bad = inputs(b_copies=0.02, c_copies=0.02 + PRIVACY_COPY_MARGIN + 0.005)
    got = promising_conditions(copies_bad)
    assert got["conditions"]["4"] is False
    assert got["4"]["copies_ok"] is False and got["4"]["dcr_ok"] is True

    dcr_edge = inputs(b_dcr=1.0, c_dcr=PRIVACY_DCR_FACTOR)
    assert promising_conditions(dcr_edge)["conditions"]["4"] is True
    dcr_bad = inputs(b_dcr=1.0, c_dcr=PRIVACY_DCR_FACTOR - 0.01)
    got = promising_conditions(dcr_bad)
    assert got["conditions"]["4"] is False
    assert got["4"]["dcr_ok"] is False


def test_the_cost_condition_needs_all_three_parts():
    """Q4: C within 0.01 of D2's wMAE, D2 acceptance below 30%, D3 duplicates above 5%."""
    base = {"d2_wmae": 0.060, "d2_acceptance": 0.08, "d3_duplicates": 0.18}
    assert promising_conditions(inputs(**base))["5"]["cost"]["holds"] is True
    cheap_d2 = promising_conditions(
        inputs(**{**base, "d2_acceptance": COST_D2_ACCEPTANCE_MAX})
    )
    assert cheap_d2["5"]["cost"]["holds"] is False
    few_duplicates = promising_conditions(
        inputs(**{**base, "d3_duplicates": COST_D3_DUPLICATE_MIN})
    )
    assert few_duplicates["5"]["cost"]["holds"] is False
    worse_than_d2 = promising_conditions(inputs(**{**base, "c_wmae": 0.075}))
    assert worse_than_d2["5"]["cost"]["holds"] is False


def test_the_heldout_condition_needs_every_seed():
    data = inputs(d2_acceptance=0.50, d3_duplicates=0.01)
    data["metrics"][STAGE_C]["1"] = association(data["metrics"][STAGE_C]["1"]["target"]["wMAE"],
                                                heldout=0.060)
    got = promising_conditions(data)
    assert got["5"]["heldout"]["per_seed"]["0"]["holds"] is True
    assert got["5"]["heldout"]["per_seed"]["1"]["holds"] is False
    assert got["5"]["heldout"]["holds"] is False


# ----------------------------------------------------------- "DPO adds little"
def test_dpo_adds_little_when_d2_matches_c_cheaply():
    data = inputs(d2_wmae=0.056, d2_acceptance=0.45, c_heldout=0.060)
    result = apply_gonogo(data)
    assert result["adds_little"]["holds"] is True
    assert result["verdict"] == VERDICT_LITTLE


def test_dpo_adds_little_when_d3_matches_c_with_few_duplicates():
    data = inputs(d3_wmae=0.056, d3_duplicates=0.01, d2_acceptance=0.10, c_heldout=0.060)
    got = adds_little(data)
    assert got["D3_reaches_C"] is True and got["acceptable_cost"] is True
    assert got["holds"] is True


def test_an_expensive_baseline_is_not_little():
    """D2 matches C but accepts only 8% of rows, so the cost is not acceptable."""
    got = adds_little(inputs(d2_wmae=0.056))
    assert got["D2_reaches_C"] is True
    assert got["acceptable_cost"] is False
    assert got["holds"] is False


# ------------------------------------------------------------------ "Abandon"
def test_abandon_when_c_does_not_reduce_the_wmae():
    data = inputs(c_wmae=0.095, d2_wmae=0.200, d3_wmae=0.200, c_heldout=0.080)
    result = apply_gonogo(data)
    assert result["abandon"]["no_reduction"] is True
    assert result["verdict"] == VERDICT_ABANDON


def test_abandon_when_the_utility_loss_is_too_big():
    data = inputs(
        b_utility=0.80, c_utility=0.80 - ABANDON_UTILITY_LOSS - 0.005,
        d2_wmae=0.200, d3_wmae=0.200, c_heldout=0.080,
    )
    result = apply_gonogo(data)
    assert result["abandon"]["utility_loss"] is True
    assert result["verdict"] == VERDICT_ABANDON


def test_abandon_when_the_improvement_changes_sign():
    data = inputs(d2_wmae=0.200, d3_wmae=0.200, c_heldout=0.080)
    data["metrics"][STAGE_C]["2"] = association(0.100)          # worse than B in one seed
    result = apply_gonogo(data)
    assert result["abandon"]["sign_change_across_seeds"] is True
    assert result["verdict"] == VERDICT_ABANDON


def test_a_consistent_improvement_is_not_abandoned():
    got = abandon(inputs())
    assert got["holds"] is False
    assert got["sign_change_across_seeds"] is False


# ------------------------------------------------------------ "Report and ask"
def test_report_and_ask_when_no_row_applies():
    """C helps, but not by half the gap; the baselines are expensive, so nothing applies."""
    data = inputs(c_wmae=0.080, d2_wmae=0.200, d3_wmae=0.200, c_heldout=0.080)
    result = apply_gonogo(data)
    assert result["promising"]["conditions"]["1"] is False
    assert result["adds_little"]["holds"] is False
    assert result["abandon"]["holds"] is False
    assert result["verdict"] == VERDICT_ASK
    assert "ask the user" in result["reasons"][0]


def test_the_verdict_records_which_promising_conditions_held():
    result = apply_gonogo(inputs(c_wmae=0.080, d2_wmae=0.200, d3_wmae=0.200,
                                 c_heldout=0.080))
    assert any("condition(s) that do hold" in reason for reason in result["reasons"])


def test_the_settled_readings_are_recorded_with_the_verdict():
    result = apply_gonogo(inputs())
    assert "Q4" in result["settled_questions"]
    assert "seed_quantifiers" in result["settled_questions"]


def test_the_table_is_applied_top_to_bottom():
    """Both "Promising" and "DPO adds little" can hold; §11's order decides."""
    data = inputs(d2_wmae=0.056, d2_acceptance=0.45)
    assert promising_conditions(data)["all"] is True
    assert adds_little(data)["holds"] is True
    assert apply_gonogo(data)["verdict"] == VERDICT_PROMISING


def test_the_inputs_are_not_mutated_by_the_evaluator():
    data = inputs()
    before = copy.deepcopy(data)
    apply_gonogo(data)
    assert data == before
