"""Rule-pipeline units that do not need the reference dataset: Wilson, groups, raking."""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from assoc.baselines import hard_filter_mask, importance_resample, rake, rejection_sample
from assoc.config import load_rules_config
from assoc.rules import Rule, counts, gate1, prune_redundant, split_target_heldout, wilson


def oh_from_items(rows, vocab):
    """``rows`` = list of item sets -> a boolean item matrix over ``vocab``."""
    data = {item: [item in r for r in rows] for item in vocab}
    return pd.DataFrame(data)


# -- settings --------------------------------------------------------------
def test_rules_yaml_matches_the_protocol_settings():
    cfg = load_rules_config()
    assert cfg["itemizer"] == {"n_bins": 5, "point_mass_share": 0.2, "near_constant_share": 0.99}
    assert cfg["mining"] == {
        "min_support": 0.02, "max_lhs": 2, "min_conf": 0.5, "min_lift": 1.2,
        "min_improvement": 0.02, "explore_alpha": 0.05,
    }
    assert cfg["validation"] == {"alpha": 0.05, "method": "holm"}
    assert cfg["groups"] == {"hard_threshold": 0.98, "max_jaccard": 0.8, "frac_target": 0.6}
    assert cfg["forbidden"] == {"min_expected": 5.0, "alpha": 0.05}
    assert cfg["gate1"] == {"min_rules": 20, "target_range": [0.6, 0.97]}
    assert cfg["metrics"] == {"soft_max": 0.97, "high_min": 0.70, "hardening_threshold": 0.99}
    assert cfg["rake"] == {"iters": 200, "tol": 1e-4}


# -- Wilson ----------------------------------------------------------------
def test_wilson_brackets_the_proportion():
    lo, hi = wilson(867, 1000)
    assert lo < 0.867 < hi
    assert (lo, hi) == pytest.approx((0.8445, 0.8866), abs=5e-4)
    assert all(np.isnan(v) for v in wilson(0, 0))


# -- counts ----------------------------------------------------------------
def test_counts_on_a_hand_made_matrix():
    vocab = ["a=1", "b=1", "c=1"]
    oh = oh_from_items(
        [{"a=1", "b=1"}, {"a=1"}, {"a=1", "b=1"}, {"b=1"}, {"c=1"}], vocab
    )
    nA, nAB, nB, n = counts(oh, ("a=1",), "b=1")
    assert (nA, nAB, nB, n) == (3, 2, 3, 5)
    # an item the table never shows counts as absent, not as an error
    assert counts(oh, ("zz=9",), "b=1")[0] == 0


# -- groups ----------------------------------------------------------------
def test_duplicate_removal_keeps_the_short_lhs():
    vocab = ["a=1", "x=1", "b=1"]
    rows = [{"a=1", "x=1", "b=1"}] * 9 + [{"a=1", "x=1"}]
    oh = oh_from_items(rows, vocab)
    short = Rule(("a=1",), "b=1", {"nA_train": 10})
    long = Rule(("a=1", "x=1"), "b=1", {"nA_train": 10})
    kept = prune_redundant([long, short], oh, max_jaccard=0.8)
    assert [r.lhs for r in kept] == [("a=1",)]


def test_duplicate_removal_spares_a_different_consequent():
    vocab = ["a=1", "b=1", "d=1"]
    oh = oh_from_items([{"a=1", "b=1", "d=1"}] * 10, vocab)
    r1 = Rule(("a=1",), "b=1", {"nA_train": 10})
    r2 = Rule(("a=1",), "d=1", {"nA_train": 10})
    assert len(prune_redundant([r1, r2], oh)) == 2


def test_target_heldout_split_is_by_consequent_column_and_seeded():
    rules = [Rule((f"x={i}",), f"{c}=1", {}) for i, c in enumerate("abcde")]
    tgt, held = split_target_heldout(rules, seed=0, frac_target=0.6)
    assert len(tgt) == 3 and len(held) == 2
    cols_t = {r.rhs.split("=")[0] for r in tgt}
    cols_h = {r.rhs.split("=")[0] for r in held}
    assert not (cols_t & cols_h)                     # a column is never in both groups
    again = split_target_heldout(rules, seed=0, frac_target=0.6)[0]
    assert [r.rhs for r in again] == [r.rhs for r in tgt]
    other = split_target_heldout(rules, seed=1, frac_target=0.6)[0]
    assert {r.rhs for r in other} != {r.rhs for r in tgt}


def test_a_single_consequent_column_stays_in_the_target_group():
    rules = [Rule((f"x={i}",), "a=1", {}) for i in range(3)]
    tgt, held = split_target_heldout(rules, seed=0)
    assert len(tgt) == 3 and held == []


# -- Gate 1 ----------------------------------------------------------------
def test_gate1_counts_soft_rules_in_the_window_before_duplicate_removal():
    soft_all = [Rule((f"x={i}",), "b=1", {"target": t}) for i, t in enumerate(
        [0.59, 0.6, 0.75, 0.97, 0.975] + [0.8] * 17
    )]
    g = gate1({"soft_all": soft_all}, min_rules=20, target_range=(0.6, 0.97))
    assert g["count"] == 20 and g["passes"]
    g2 = gate1({"soft_all": soft_all[:5]}, min_rules=20, target_range=(0.6, 0.97))
    assert g2["count"] == 3 and not g2["passes"]


# -- raking ----------------------------------------------------------------
def test_raking_hits_every_non_stuck_target():
    rng = np.random.default_rng(0)
    vocab = ["a=1", "b=1", "c=1", "d=1"]
    rows = []
    for _ in range(400):
        row = set()
        if rng.random() < 0.5:
            row.add("a=1")
        if rng.random() < 0.6:
            row.add("b=1")
        if rng.random() < 0.4:
            row.add("c=1")
        if rng.random() < 0.5:
            row.add("d=1")
        rows.append(row)
    oh = oh_from_items(rows, vocab)
    rules = [Rule(("a=1",), "b=1", {}), Rule(("c=1",), "d=1", {}), Rule(("a=1", "c=1"), "b=1", {})]
    targets = [0.9, 0.25, 0.8]
    w, lam, stuck = rake(oh, rules, targets, iters=200, tol=1e-4)
    for k, (r, t) in enumerate(zip(rules, targets)):
        if stuck[k]:
            continue
        a = np.ones(len(oh), dtype=bool)
        for it in r.lhs:
            a &= oh[it].to_numpy()
        got = w[a & oh[r.rhs].to_numpy()].sum() / w[a].sum()
        assert got == pytest.approx(t, abs=1e-4)
    assert np.all(lam[~stuck] != 0)


def test_raking_marks_an_impossible_rule_as_stuck():
    vocab = ["a=1", "b=1"]
    oh = oh_from_items([{"a=1"}] * 10, vocab)       # the consequent never occurs
    w, lam, stuck = rake(oh, [Rule(("a=1",), "b=1", {})], [0.8])
    assert stuck[0] and lam[0] == 0 and np.allclose(w, 1.0)


# -- filters ---------------------------------------------------------------
def test_hard_filter_drops_forbidden_pairs_and_zero_exception_rules():
    vocab = ["a=1", "b=1", "x=1", "y=1"]
    oh = oh_from_items(
        [{"a=1", "b=1"}, {"x=1", "y=1"}, {"a=1"}, {"x=1"}], vocab
    )
    pairs = [{"pair": ["a=1", "b=1"]}]
    hard = [Rule(("x=1",), "y=1", {"target": 1.0})]
    keep = hard_filter_mask(oh, pairs, hard)
    assert list(keep) == [False, True, True, False]
    # a hard rule with exceptions in the training rows is not enforced
    soft_hard = [Rule(("x=1",), "y=1", {"target": 0.99})]
    assert list(hard_filter_mask(oh, [], soft_hard)) == [True] * 4


def test_rejection_and_resampling_report_their_cost():
    rng = np.random.default_rng(0)
    w = np.r_[np.ones(900), np.full(100, 5.0)]
    idx, acc = rejection_sample(w, 10_000, rng)
    assert 0 < acc < 1 and len(idx) == int(round(acc * len(w)))
    idx2, dup = importance_resample(w, 500, np.random.default_rng(0))
    assert len(idx2) == 500 and 0 <= dup <= 1
