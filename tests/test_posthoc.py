"""D1, D2 and D3 on hand-made pools (protocol §10.3-§10.5, §7.5).

The primitives (``hard_filter_mask``, ``rake``, ``rejection_sample``,
``importance_resample``) already agree with the reference module
(``tests/test_reference_equivalence.py``). What is checked here is the
protocol's use of them:

* the **raking invariant**: every rule that is not stuck ends within 1e-4 of its
  target, and a rule whose region has only one side is reported as stuck;
* D1 keeps exactly the rows that break no hard rule and carry no forbidden pair;
* the §7.5 efficiency metrics, by hand;
* the row counts and the folder contents one D table writes.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
import pytest

from assoc.baselines import efficiency, rake
from assoc.itemize import Itemizer
from assoc.posthoc import TABLES, build_tables, raking_deviations, write_table
from assoc.rules import Rule
from assoc.vanilla import D1, D2, D3
from tests.conftest import base_card, card_from, write_csv

RAKE = {"iters": 200, "tol": 1e-4}


def rule_sets_for(pool: pd.DataFrame, target_rules, hard_rules=(), forbidden=()):
    itemizer = Itemizer(numeric_cols=[], near_constant_share=1.1).fit(pool)
    vocabulary = itemizer.vocab(pool)
    return {
        "itemizer": itemizer,
        "vocabulary": vocabulary,
        "groups": {"target": list(target_rules), "heldout": [], "hard": list(hard_rules)},
        "forbidden": list(forbidden),
        "folder": "hand-made",
    }


# ----------------------------------------------------------- the pool fixtures
@pytest.fixture
def pool():
    """40 rows: two regions, each 20 rows, each 50/50 on the consequent.

    Region ``a=in``: 10 rows with ``b=1``, 10 with ``b=0``.
    Region ``a=out``: the same.
    """
    return pd.DataFrame(
        {
            "a": ["in"] * 20 + ["out"] * 20,
            "b": (["1"] * 10 + ["0"] * 10) * 2,
            "c": ["p", "q"] * 20,
        }
    )


# ------------------------------------------------------- the raking invariant
def test_raking_reaches_every_target(pool):
    """Two overlapping-free rules with different targets: both must be reached."""
    rules = [
        Rule(("a=in",), "b=1", {"target": 0.8}),
        Rule(("a=out",), "b=1", {"target": 0.3}),
    ]
    sets = rule_sets_for(pool, rules)
    built = build_tables(pool, sets, rows=10, rake_settings=RAKE,
                         rng=np.random.default_rng(0))
    reached = built["raking"]
    assert reached["n_stuck"] == 0
    assert reached["max_deviation_not_stuck"] < 1e-4
    by_rule = {entry["rule"]: entry for entry in reached["per_rule"]}
    assert by_rule[rules[0].name()]["weighted_confidence"] == pytest.approx(0.8, abs=1e-4)
    assert by_rule[rules[1].name()]["weighted_confidence"] == pytest.approx(0.3, abs=1e-4)


def test_raking_reaches_every_target_with_overlapping_regions(pool):
    """Overlapping regions still converge: that is what makes it a joint solution."""
    rules = [
        Rule(("a=in",), "b=1", {"target": 0.75}),
        Rule(("c=p",), "b=1", {"target": 0.40}),
    ]
    built = build_tables(pool, rule_sets_for(pool, rules), rows=10,
                         rake_settings=RAKE, rng=np.random.default_rng(0))
    assert built["raking"]["n_stuck"] == 0
    assert built["raking"]["max_deviation_not_stuck"] < 1e-4


def test_raking_marks_a_one_sided_region_as_stuck():
    """A region with no exception row cannot be raked: it is stuck, not silently wrong."""
    pool = pd.DataFrame({"a": ["in"] * 10 + ["out"] * 10, "b": ["1"] * 10 + ["0"] * 10})
    rules = [Rule(("a=in",), "b=1", {"target": 0.6})]
    built = build_tables(pool, rule_sets_for(pool, rules), rows=5,
                         rake_settings=RAKE, rng=np.random.default_rng(0))
    entry = built["raking"]["per_rule"][0]
    assert entry["stuck"] is True
    assert entry["weighted_confidence"] == pytest.approx(1.0)
    assert built["raking"]["max_deviation_not_stuck"] is None
    assert built["tables"][D2]["efficiency"]["rules_stuck"] == 1


def test_raking_deviations_uses_the_weights_it_is_given(pool):
    rules = [Rule(("a=in",), "b=1", {"target": 0.8})]
    sets = rule_sets_for(pool, rules)
    oh = sets["itemizer"].onehot(pool, sets["vocabulary"])
    flat = raking_deviations(oh, rules, np.array([0.8]), np.ones(len(pool)))
    assert flat["per_rule"][0]["weighted_confidence"] == pytest.approx(0.5)
    assert flat["per_rule"][0]["deviation"] == pytest.approx(0.3)


def test_rake_lambda_is_the_log_tilt(pool):
    """lambda_k = log(a1/a0) accumulated: raising a target gives a positive lambda."""
    sets = rule_sets_for(pool, [])
    oh = sets["itemizer"].onehot(pool, sets["vocabulary"])
    up = [Rule(("a=in",), "b=1", {"target": 0.9})]
    down = [Rule(("a=in",), "b=1", {"target": 0.1})]
    _, lam_up, _ = rake(oh, up, [0.9], **RAKE)
    _, lam_down, _ = rake(oh, down, [0.1], **RAKE)
    assert lam_up[0] > 0
    assert lam_down[0] < 0
    # One sweep is enough here, so lambda is exactly logit(t) - logit(0.5).
    assert lam_up[0] == pytest.approx(np.log(0.9 / 0.1), rel=1e-6)


# -------------------------------------------------------------- D1, the filter
def test_d1_drops_forbidden_pairs_and_hard_rule_breakers():
    pool = pd.DataFrame(
        {
            "a": ["in", "in", "bad", "in"],
            "b": ["1", "0", "1", "1"],
            "c": ["ok", "ok", "ok", "no"],
        }
    )
    hard = [Rule(("a=in",), "b=1", {"target": 1.0})]       # row 1 breaks it
    forbidden = [{"pair": ["a=bad", "c=ok"]}]               # row 2 carries it
    built = build_tables(
        pool, rule_sets_for(pool, [], hard, forbidden), rows=10,
        rake_settings=RAKE, rng=np.random.default_rng(0),
    )
    assert list(built["tables"][D1]["index"]) == [0, 3]
    assert built["tables"][D1]["efficiency"]["keep_rate"] == pytest.approx(0.5)


def test_d1_ignores_a_hard_rule_below_one(pool):
    """Only zero-exception hard rules are enforced (§10.3)."""
    hard = [Rule(("a=in",), "b=1", {"target": 0.99})]
    built = build_tables(pool, rule_sets_for(pool, [], hard), rows=40,
                         rake_settings=RAKE, rng=np.random.default_rng(0))
    assert built["tables"][D1]["efficiency"]["keep_rate"] == pytest.approx(1.0)


def test_d1_takes_the_first_kept_rows_only(pool):
    built = build_tables(pool, rule_sets_for(pool, []), rows=7,
                         rake_settings=RAKE, rng=np.random.default_rng(0))
    assert list(built["tables"][D1]["index"]) == [0, 1, 2, 3, 4, 5, 6]


# --------------------------------------------------------------- D2 and D3
def test_d2_and_d3_row_counts_and_efficiency(pool):
    rules = [Rule(("a=in",), "b=1", {"target": 0.8})]
    built = build_tables(pool, rule_sets_for(pool, rules), rows=10,
                         rake_settings=RAKE, rng=np.random.default_rng(0))
    d2, d3 = built["tables"][D2], built["tables"][D3]
    assert len(d3["index"]) == 10                       # D3 always returns n rows
    assert len(d2["index"]) <= 10                       # D2 accepts what it accepts
    assert 0.0 <= d2["efficiency"]["acceptance"] <= 1.0
    assert d2["efficiency"]["rows_per_kept_row"] == pytest.approx(
        1.0 / d2["efficiency"]["acceptance"]
    )
    assert 0.0 <= d3["efficiency"]["duplicate_share"] <= 1.0
    assert 0.0 < d2["efficiency"]["ess_fraction"] <= 1.0


def test_d3_duplicate_share_by_hand():
    """Both D rows come from the same pool row, so the duplicate share is 0.5."""
    assert efficiency(duplicate_share=1 - 1 / 2)["duplicate_share"] == pytest.approx(0.5)


def test_efficiency_of_a_zero_acceptance():
    got = efficiency(acceptance=0.0)
    assert got["acceptance"] == 0.0
    assert got["rows_per_kept_row"] == float("inf")


def test_ess_fraction_of_flat_weights():
    assert efficiency(weights=np.ones(10))["ess_fraction"] == pytest.approx(1.0)


# ------------------------------------------------------------- what is written
def test_write_table_writes_a_complete_folder(tmp_path, pool):
    csv = write_csv(tmp_path / "tiny.csv", ["a", "b", "c"],
                    [[r.a, r.b, r.c] for r in pool.itertuples()])
    card = card_from(
        tmp_path,
        base_card(csv, ["a", "b", "c"], [], target_type="binary", positive_class="1"),
    )
    rules = [Rule(("a=in",), "b=1", {"target": 0.8})]
    built = build_tables(pool, rule_sets_for(pool, rules), rows=10,
                         rake_settings=RAKE, rng=np.random.default_rng(0))
    pool_folder = tmp_path / "pool"
    pool_folder.mkdir()
    pool.to_csv(pool_folder / "samples.csv", index=False)
    folder = tmp_path / "D3"
    stats = write_table(
        folder,
        card=card, seed=0, name=D3, pool=pool, orders=None,
        index=built["tables"][D3]["index"], built=built,
        pool_stats={"parse_failure_rate": 0.01, "valid_rows": len(pool)},
        pool_folder=pool_folder, config={"seed": 0}, seeds={"posthoc_seed": 1},
        smoke=True,
    )
    assert (folder / "DONE").exists()
    assert (folder / "manifest.json").exists()
    assert (folder / "efficiency.json").exists()
    rows = pd.read_csv(folder / "samples.csv")
    assert len(rows) == 10
    assert stats["parse_failure_rate"] == 0.01           # inherited from the pool
    assert stats["valid_rows"] == 10
    assert stats["derived_from_pool"] == str(pool_folder)
    saved = json.loads((folder / "efficiency.json").read_text())
    assert saved["efficiency"]["duplicate_share"] is not None
    assert saved["raking"]["max_deviation_not_stuck"] < 1e-4


def test_three_tables_are_named_as_the_protocol_names_them():
    assert TABLES == (D1, D2, D3)
