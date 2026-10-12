"""The lever check on hand-made tables (protocol §10.1).

Each fixture is small enough that every number can be read off by hand:

* a rule whose consequent one other column fixes completely (the "lever");
* a pool that keeps every stratum's rate but changes their mix ("mix");
* a pool that keeps the mix but changes a stratum's rate ("within").

The decomposition's identity -- within + mix = c_hat - t exactly -- is checked
on every fixture, including a pool that invents a stratum the training rows
never show.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from assoc.itemize import Itemizer
from assoc.lever_check import (
    MIX,
    NO_Z,
    WITHIN,
    classify,
    decompose,
    determining_column,
    fixing_share,
    lever_check,
)
from assoc.rules import Rule

SETTINGS = {
    "fix_high": 0.95,
    "fix_low": 0.05,
    "min_stratum_rows": 5,
    "min_fixed_share": 0.8,
    "escalate_gap_share": 0.5,
}


def frames(table: pd.DataFrame, *others: pd.DataFrame):
    """An itemizer fitted on ``table`` plus a vocabulary covering every frame."""
    itemizer = Itemizer(numeric_cols=[], near_constant_share=1.1).fit(table)
    vocabulary = itemizer.vocab(pd.concat([table, *others], ignore_index=True))
    return itemizer, vocabulary


# --------------------------------------------------------------- step 1: find Z
def test_fixing_share_counts_only_big_enough_strata():
    # Stratum "a": 6 rows, all b -> fixes. Stratum "c": 2 rows, all b -> too small.
    values = np.array(["a"] * 6 + ["c"] * 2)
    consequent = np.array([True] * 6 + [True] * 2)
    assert fixing_share(values, consequent, min_stratum_rows=5) == pytest.approx(6 / 8)
    assert fixing_share(values, consequent, min_stratum_rows=2) == pytest.approx(1.0)


def test_fixing_share_counts_both_ends():
    # "a": 5 rows all with b (rate 1.0); "z": 5 rows none with b (rate 0.0).
    values = np.array(["a"] * 5 + ["z"] * 5)
    consequent = np.array([True] * 5 + [False] * 5)
    assert fixing_share(values, consequent) == pytest.approx(1.0)


def test_fixing_share_ignores_a_middling_stratum():
    values = np.array(["m"] * 10)
    consequent = np.array([True] * 5 + [False] * 5)
    assert fixing_share(values, consequent) == 0.0


def test_fixing_share_of_an_empty_region():
    assert fixing_share(np.array([]), np.array([])) == 0.0


@pytest.fixture
def lever_table():
    """20 rows inside one region. ``z`` fixes ``b`` for every row; ``noise`` does not.

    Rows 0-9: z=up,   b=1 (10 rows, rate 1.0)
    Rows 10-19: z=down, b=0 (10 rows, rate 0.0)
    ``noise`` alternates, so its strata are 50/50.
    """
    return pd.DataFrame(
        {
            "a": ["in"] * 20,
            "z": ["up"] * 10 + ["down"] * 10,
            "noise": ["p", "q"] * 10,
            "b": ["1"] * 10 + ["0"] * 10,
        }
    )


def test_determining_column_finds_the_lever(lever_table):
    itemizer, vocabulary = frames(lever_table)
    rule = Rule(("a=in",), "b=1", {"target": 0.5})
    got = determining_column(
        itemizer.item_frame(lever_table),
        itemizer.onehot(lever_table, vocabulary),
        rule,
        itemizer.cols,
        **{k: v for k, v in SETTINGS.items() if k != "escalate_gap_share"},
    )
    assert got["best_column"] == "z"
    assert got["fixed_share"] == pytest.approx(1.0)
    assert got["Z"] == "z"
    assert got["region_rows_train"] == 20
    assert got["fixed_share_by_column"]["noise"] == 0.0


def test_determining_column_skips_the_lhs_and_the_consequent(lever_table):
    itemizer, vocabulary = frames(lever_table)
    rule = Rule(("a=in", "z=up"), "b=1")
    got = determining_column(
        itemizer.item_frame(lever_table),
        itemizer.onehot(lever_table, vocabulary),
        rule,
        itemizer.cols,
        **{k: v for k, v in SETTINGS.items() if k != "escalate_gap_share"},
    )
    assert "z" not in got["fixed_share_by_column"]        # z is in the LHS
    assert "b" not in got["fixed_share_by_column"]        # b is the consequent


def test_determining_column_keeps_no_z_below_the_threshold():
    # z fixes only 6 of 20 region rows (0.30), below min_fixed_share = 0.8.
    table = pd.DataFrame(
        {
            "a": ["in"] * 20,
            "z": ["up"] * 6 + ["mid"] * 14,
            "b": ["1"] * 6 + ["1"] * 7 + ["0"] * 7,
        }
    )
    itemizer, vocabulary = frames(table)
    rule = Rule(("a=in",), "b=1")
    got = determining_column(
        itemizer.item_frame(table), itemizer.onehot(table, vocabulary), rule, itemizer.cols,
        **{k: v for k, v in SETTINGS.items() if k != "escalate_gap_share"},
    )
    assert got["best_column"] == "z"
    assert got["fixed_share"] == pytest.approx(0.3)
    assert got["Z"] is None
    assert classify({**got, "within": 0.1, "mix": 0.0}) == NO_Z


# ------------------------------------------------- step 2: the decomposition
def test_decompose_pure_mix_by_hand():
    # Training: 10 rows "up" all b, 10 rows "down" none -> t = 0.5.
    # Pool: 15 "up" all b, 5 "down" none -> c_hat = 0.75, every rate unchanged.
    z_train = np.array(["up"] * 10 + ["down"] * 10)
    b_train = np.array([1] * 10 + [0] * 10)
    z_pool = np.array(["up"] * 15 + ["down"] * 5)
    b_pool = np.array([1] * 15 + [0] * 5)
    got = decompose(z_train, b_train, z_pool, b_pool)
    assert got["t"] == pytest.approx(0.5)
    assert got["c_hat"] == pytest.approx(0.75)
    assert got["within"] == pytest.approx(0.0)
    assert got["mix"] == pytest.approx(0.25)
    assert got["identity_error"] < 1e-12
    assert classify({"Z": "z", **got}) == MIX


def test_decompose_pure_within_by_hand():
    # Same mix (10/10), but in the pool the "up" stratum's rate drops to 0.8.
    z_train = np.array(["up"] * 10 + ["down"] * 10)
    b_train = np.array([1] * 10 + [0] * 10)
    z_pool = np.array(["up"] * 10 + ["down"] * 10)
    b_pool = np.array([1] * 8 + [0] * 2 + [0] * 10)
    got = decompose(z_train, b_train, z_pool, b_pool)
    assert got["t"] == pytest.approx(0.5)
    assert got["c_hat"] == pytest.approx(0.4)
    assert got["mix"] == pytest.approx(0.0)
    assert got["within"] == pytest.approx(-0.1)
    assert got["identity_error"] < 1e-12
    assert classify({"Z": "z", **got}) == WITHIN


def test_decompose_identity_holds_for_a_new_stratum():
    """A stratum the training rows never show cannot break the identity."""
    z_train = np.array(["up"] * 6 + ["down"] * 6)
    b_train = np.array([1] * 6 + [0] * 6)
    z_pool = np.array(["up"] * 4 + ["down"] * 4 + ["invented"] * 4)
    b_pool = np.array([1] * 4 + [0] * 4 + [1, 0, 1, 0])
    got = decompose(z_train, b_train, z_pool, b_pool)
    assert got["within"] + got["mix"] == pytest.approx(got["gap"], abs=1e-12)
    assert got["strata"] == 3
    assert got["strata_train"] == 2


def test_decompose_of_an_empty_region():
    got = decompose(np.array([]), np.array([]), np.array(["a"]), np.array([1]))
    assert got["gap"] is None and got["within"] is None
    assert classify({"Z": "z", **got}) == NO_Z


# ------------------------------------------------------ step 3: the escalation
def _rule_sets(table: pd.DataFrame, pool: pd.DataFrame, rules):
    itemizer, vocabulary = frames(table, pool)
    return {
        "itemizer": itemizer,
        "vocabulary": vocabulary,
        "groups": {"target": rules, "heldout": [], "hard": []},
        "forbidden": [],
        "folder": "hand-made",
    }


def test_lever_check_escalates_when_the_mix_carries_the_gap(lever_table):
    """One rule, pure mix: the mix share is 1.0, so the check escalates."""
    pool = pd.DataFrame(
        {
            "a": ["in"] * 20,
            "z": ["up"] * 15 + ["down"] * 5,
            "noise": ["p", "q"] * 10,
            "b": ["1"] * 15 + ["0"] * 5,
        }
    )
    rule = Rule(("a=in",), "b=1", {"target": 0.5, "nA_train": 20, "nAb_train": 10})
    result = lever_check(lever_table, pool, _rule_sets(lever_table, pool, [rule]),
                         settings=SETTINGS)
    assert result["counts"] == {WITHIN: 0, MIX: 1, NO_Z: 0}
    assert result["gap_share_by_kind"][MIX] == pytest.approx(1.0)
    assert result["escalate"] is True
    assert result["max_identity_error"] < 1e-12
    entry = result["per_rule"][0]
    assert entry["Z"] == "z"
    assert entry["weight_train"] == pytest.approx(1.0)
    assert entry["gap"] == pytest.approx(0.25)


def test_lever_check_does_not_escalate_when_the_error_is_within(lever_table):
    pool = pd.DataFrame(
        {
            "a": ["in"] * 20,
            "z": ["up"] * 10 + ["down"] * 10,
            "noise": ["p", "q"] * 10,
            "b": ["1"] * 8 + ["0"] * 12,
        }
    )
    rule = Rule(("a=in",), "b=1", {"target": 0.5, "nA_train": 20, "nAb_train": 10})
    result = lever_check(lever_table, pool, _rule_sets(lever_table, pool, [rule]),
                         settings=SETTINGS)
    assert result["counts"][WITHIN] == 1
    assert result["gap_share_by_kind"][WITHIN] == pytest.approx(1.0)
    assert result["escalate"] is False


def test_lever_check_weights_the_gap_by_the_training_region_share():
    """A wide "mix" rule and a narrow "within" rule: the weighted share decides.

    The mix rule covers 20 of 24 rows with a gap of 0.25; the within rule covers
    4 rows with a gap of 0.5. Weighted: 0.833*0.25 = 0.2083 against
    0.167*0.5 = 0.0833, so the mix carries 71% of the gap and the check
    escalates.
    """
    train = pd.DataFrame(
        {
            "a": ["in"] * 20 + ["other"] * 4,
            "z": ["up"] * 10 + ["down"] * 10 + ["up", "up", "down", "down"],
            "b": ["1"] * 10 + ["0"] * 10 + ["1", "1", "0", "0"],
        }
    )
    pool = pd.DataFrame(
        {
            "a": ["in"] * 20 + ["other"] * 4,
            "z": ["up"] * 15 + ["down"] * 5 + ["up", "up", "down", "down"],
            "b": ["1"] * 15 + ["0"] * 5 + ["0", "0", "0", "0"],
        }
    )
    wide = Rule(("a=in",), "b=1", {"target": 0.5})
    narrow = Rule(("a=other",), "b=1", {"target": 0.5})
    settings = {**SETTINGS, "min_stratum_rows": 2}
    result = lever_check(train, pool, _rule_sets(train, pool, [wide, narrow]),
                         settings=settings)
    kinds = {entry["rule"]: entry["kind"] for entry in result["per_rule"]}
    assert kinds[wide.name()] == MIX
    assert kinds[narrow.name()] == WITHIN
    assert result["gap_share_by_kind"][MIX] == pytest.approx(0.2083333 / 0.2916666, rel=1e-4)
    assert result["escalate"] is True


def test_lever_check_reports_no_z_without_escalating(lever_table):
    """With no lever, the gap is attributed to "no Z" and the mix share is 0."""
    train = pd.DataFrame(
        {
            "a": ["in"] * 20,
            "z": ["m"] * 20,
            "b": ["1"] * 10 + ["0"] * 10,
        }
    )
    pool = pd.DataFrame(
        {
            "a": ["in"] * 20,
            "z": ["m"] * 20,
            "b": ["1"] * 15 + ["0"] * 5,
        }
    )
    rule = Rule(("a=in",), "b=1", {"target": 0.5})
    result = lever_check(train, pool, _rule_sets(train, pool, [rule]), settings=SETTINGS)
    assert result["counts"][NO_Z] == 1
    assert result["gap_share_by_kind"][MIX] == pytest.approx(0.0)
    assert result["gap_share_by_kind"][NO_Z] == pytest.approx(1.0)
    assert result["escalate"] is False
    # A rule with no lever still has a gap, and it counts in the denominator, so
    # a few "mix" rules cannot escalate the check on their own.
    assert result["per_rule"][0]["gap"] == pytest.approx(0.25)
    assert result["per_rule"][0]["within"] is None
    assert result["weighted_gap_total"] == pytest.approx(0.25)


def test_no_z_gap_dilutes_the_mix_share():
    """One mix rule and one no-Z rule of equal weight and gap: the share is 0.5."""
    train = pd.DataFrame(
        {
            "a": ["in"] * 10 + ["other"] * 10,
            "z": (["up"] * 5 + ["down"] * 5) + ["m"] * 10,
            "b": (["1"] * 5 + ["0"] * 5) + (["1"] * 5 + ["0"] * 5),
        }
    )
    pool = pd.DataFrame(
        {
            "a": ["in"] * 10 + ["other"] * 10,
            "z": (["up"] * 8 + ["down"] * 2) + ["m"] * 10,
            "b": (["1"] * 8 + ["0"] * 2) + (["1"] * 8 + ["0"] * 2),
        }
    )
    mix_rule = Rule(("a=in",), "b=1", {"target": 0.5})
    no_z_rule = Rule(("a=other",), "b=1", {"target": 0.5})
    result = lever_check(
        train, pool, _rule_sets(train, pool, [mix_rule, no_z_rule]), settings=SETTINGS
    )
    assert result["counts"] == {WITHIN: 0, MIX: 1, NO_Z: 1}
    assert result["gap_share_by_kind"][MIX] == pytest.approx(0.5)
    assert result["escalate"] is False
