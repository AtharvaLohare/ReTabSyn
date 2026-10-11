"""The reference dataset's rule sets must reproduce the REFERENCE numbers exactly.

protocol §4.8 for seeds 0-2, and the seed-0 checks in ``status.md`` §2.1 that
belong to this phase: the frozen bins, the 112-item vocabulary and the
training-side Married -> Male counts. The floor and the test-side counts come
later, through ``assoc/score.py`` (roadmap B3), because only the scorer may read
the test split.

These tests prove the generic code (§13 G11). They FAIL, rather than skip, when
the prepared data is missing.
"""
from __future__ import annotations

import json

import pytest

from assoc.cards import load_card
from assoc.config import load_rules_config
from assoc.data import read_table
from assoc.itemize import item_column
from assoc.mine_rules import committed_dir
from assoc.prepare_data import data_dir
from assoc.rules import build_rule_sets, counts, gate1

DATASET = "adult"          # the reference dataset (S01); not a column or a value
SEEDS = (0, 1, 2)

# protocol §4.8: candidates, validated, hard, soft, soft after duplicate removal,
# target, held-out, forbidden, Gate 1 count.
REGRESSION = {
    0: dict(candidates=457, validated=137, hard=10, soft=127, soft_after_duplicate_removal=108,
            target=67, heldout=41, forbidden=11, gate1=103),
    1: dict(candidates=449, validated=154, hard=6, soft=148, soft_after_duplicate_removal=129,
            target=88, heldout=41, forbidden=10, gate1=105),
    2: dict(candidates=455, validated=157, hard=11, soft=146, soft_after_duplicate_removal=120,
            target=97, heldout=23, forbidden=10, gate1=102),
}

# status.md §2.1: the consequent columns of each group.
GROUP_COLUMNS = {
    0: (["relationship", "sex", "workclass"], ["age", "marital-status"]),
    1: (["age", "education", "relationship", "sex"], ["hours-per-week", "marital-status", "workclass"]),
    2: (["hours-per-week", "marital-status", "relationship", "sex"], ["age", "education", "occupation"]),
}

# status.md §2.1: the frozen bins at seed 0 (own item, interior edges).
BINS_SEED0 = {
    "age": (None, [26, 33, 41, 49.2]),
    "capital-gain": (0, [4064, 7298, 9812]),
    "capital-loss": (0, [1740, 1887, 1977]),
    "hours-per-week": (40, [30, 45, 50]),
}

MARRIED_MALE = ("marital-status=Married-civ-spouse", "sex=Male")


@pytest.fixture(scope="module")
def card():
    return load_card(DATASET)


@pytest.fixture(scope="module")
def cfg():
    return load_rules_config()


@pytest.fixture(scope="module")
def rule_sets(card, cfg):
    """Recompute the rule sets for every seed from the prepared training rows."""
    data = data_dir(card, smoke=False)
    out = {}
    for seed in SEEDS:
        seed_dir = data / f"s{seed}"
        train_path = seed_dir / f"{card.name}_n{card.n_train}_s{seed}.csv"
        assert train_path.exists(), (
            f"missing prepared data {train_path}; run `python -m assoc.prepare_data "
            f"--dataset {DATASET}` (roadmap B1)"
        )
        train = read_table(train_path, card)
        mine_idx = json.loads((seed_dir / "mine_idx.json").read_text())
        val_idx = json.loads((seed_dir / "val_idx.json").read_text())
        out[seed] = build_rule_sets(
            train,
            train.iloc[mine_idx].reset_index(drop=True),
            train.iloc[val_idx].reset_index(drop=True),
            numeric_cols=card.numeric,
            target_column=card.target,
            exclude=card.transaction_exclude,
            settings=cfg,
            seed=seed,
        )
        out[seed]["train"] = train
    return out


@pytest.mark.parametrize("seed", SEEDS)
def test_protocol_4_8_regression(seed, rule_sets, cfg):
    rs = rule_sets[seed]
    want = REGRESSION[seed]
    got = dict(
        candidates=rs["n_candidates"],
        validated=len(rs["validated"]),
        hard=len(rs["hard"]),
        soft=len(rs["soft_all"]),
        soft_after_duplicate_removal=len(rs["soft"]),
        target=len(rs["target"]),
        heldout=len(rs["heldout"]),
        forbidden=len(rs["forbidden"]),
        gate1=gate1(rs, **cfg["gate1"])["count"],
    )
    assert got == want


@pytest.mark.parametrize("seed", SEEDS)
def test_gate1_passes_for_every_seed(seed, rule_sets, cfg):
    assert gate1(rule_sets[seed], **cfg["gate1"])["passes"]


@pytest.mark.parametrize("seed", SEEDS)
def test_group_consequent_columns(seed, rule_sets):
    rs = rule_sets[seed]
    want_target, want_heldout = GROUP_COLUMNS[seed]
    assert sorted({item_column(r.rhs) for r in rs["target"]}) == want_target
    assert sorted({item_column(r.rhs) for r in rs["heldout"]}) == want_heldout


def test_frozen_bins_at_seed_0(rule_sets):
    itz = rule_sets[0]["itemizer"]
    assert sorted(itz.spec) == sorted(BINS_SEED0)
    for col, (mode, edges) in BINS_SEED0.items():
        spec = itz.spec[col]
        if mode is None:
            assert spec["mode"] is None
        else:
            assert float(spec["mode"]) == pytest.approx(mode)
        assert list(spec["inner"]) == pytest.approx(edges, abs=0.05)
    assert itz.near_constant == {}          # S14 removes nothing from the reference dataset
    assert len(itz.cols) == 13


def test_item_vocabulary_at_seed_0(rule_sets):
    assert len(rule_sets[0]["vocab"]) == 112


def test_itemization_fixture_gives_the_13_labels(rule_sets, card):
    """status.md §2.1: one raw row becomes exactly these 13 items."""
    import pandas as pd

    row = {
        "age": 42, "workclass": "Self-emp-inc", "fnlwgt": 204598, "education": "Assoc-voc",
        "education-num": 11, "marital-status": "Married-civ-spouse", "occupation": "Other-service",
        "relationship": "Husband", "race": "White", "sex": "Male", "capital-gain": 3464,
        "capital-loss": 0, "hours-per-week": 80, "native-country": "United-States",
        "income": "<=50K",
    }
    expected = [
        "age=[41,49.2)", "workclass=Self-emp-inc", "education=Assoc-voc",
        "marital-status=Married-civ-spouse", "occupation=Other-service", "relationship=Husband",
        "race=White", "sex=Male", "capital-gain=<4064", "capital-loss=0",
        "hours-per-week=>=50", "native-country=United-States", "income=<=50K",
    ]
    itz = rule_sets[0]["itemizer"]
    items = itz.item_frame(pd.DataFrame([row])[card.columns])
    assert list(items.iloc[0]) == expected
    assert len(expected) == 13


def test_married_to_male_training_counts(rule_sets, card, cfg):
    """status.md §2.1: the worked rule, on the training side only."""
    rs = rule_sets[0]
    itz, vocab, train = rs["itemizer"], rs["vocab"], rs["train"]
    data = data_dir(card, smoke=False) / "s0"
    mine_idx = json.loads((data / "mine_idx.json").read_text())
    val_idx = json.loads((data / "val_idx.json").read_text())
    oh_tr = itz.onehot(train, vocab)
    oh_mi = itz.onehot(train.iloc[mine_idx].reset_index(drop=True), vocab)
    oh_va = itz.onehot(train.iloc[val_idx].reset_index(drop=True), vocab)
    lhs, rhs = (MARRIED_MALE[0],), MARRIED_MALE[1]

    nA, nAB, nB, n = counts(oh_mi, lhs, rhs)
    assert (n, nA, nAB) == (500, 217, 191)
    assert nAB / nA == pytest.approx(0.880, abs=5e-4)
    assert nB / n == pytest.approx(0.660, abs=5e-4)

    nA, nAB, nB, n = counts(oh_va, lhs, rhs)
    assert (n, nA, nAB) == (500, 243, 208)
    assert nAB / nA == pytest.approx(0.856, abs=5e-4)
    assert nB / n == pytest.approx(0.664, abs=5e-4)

    nA, nAB, nB, n = counts(oh_tr, lhs, rhs)
    assert (n, nA, nAB) == (1000, 460, 399)
    assert nAB / nA == pytest.approx(0.8674, abs=5e-5)
    assert nB / n == pytest.approx(0.662, abs=5e-4)

    rule = next(r for r in rs["validated"] if r.lhs == lhs and r.rhs == rhs)
    assert rule.stats["kind"] == "soft" and rule.stats["group"] == "target"
    assert (rule.stats["target_lo"], rule.stats["target_hi"]) == pytest.approx((0.833, 0.895), abs=5e-4)
    assert rule.stats["p_val"] == pytest.approx(1.7e-19, rel=0.05)


def test_soft_target_spread_at_seed_0(rule_sets):
    """status.md §2.1: the validated soft rules' targets, before duplicate removal."""
    targets = [r.stats["target"] for r in rule_sets[0]["soft_all"]]
    assert min(targets) == pytest.approx(0.476, abs=5e-4)
    assert max(targets) == pytest.approx(0.973, abs=5e-4)
    assert sum(t < 0.5 for t in targets) == 3
    assert sum(t < 0.6 for t in targets) == 23
    assert sum(t > 0.97 for t in targets) == 1


def test_soft_rules_after_duplicate_removal_at_seed_0(rule_sets):
    soft = rule_sets[0]["soft"]
    assert len(soft) == 108
    assert sum(1 for r in soft if len(r.lhs) == 1) == 26
    assert sum(1 for r in soft if len(r.lhs) == 2) == 82
    target_col = "income"          # the card's target may appear in a LHS (S21)
    assert sum(1 for r in soft if any(item_column(i) == target_col for i in r.lhs)) == 10


def test_hard_rules_at_seed_0(rule_sets):
    """status.md §2.1: the ten hard rules, with their training-row targets and region sizes."""
    want = {
        ("relationship=Husband", "marital-status=Married-civ-spouse"): (1.000, 394),
        ("relationship=Husband", "sex=Male"): (1.000, 394),
        ("marital-status=Married-civ-spouse|sex=Male", "relationship=Husband"): (0.987, 399),
        ("education=Some-college|income=>50K", "marital-status=Married-civ-spouse"): (1.000, 38),
        ("occupation=Machine-op-inspct", "workclass=Private"): (0.984, 64),
        ("occupation=Machine-op-inspct|race=White", "workclass=Private"): (1.000, 50),
        ("relationship=Wife", "sex=Female"): (1.000, 58),
        ("relationship=Wife", "marital-status=Married-civ-spouse"): (0.983, 58),
        ("marital-status=Married-civ-spouse|occupation=Craft-repair", "sex=Male"): (0.986, 73),
        ("marital-status=Married-civ-spouse|occupation=Farming-fishing", "relationship=Husband"): (1.000, 27),
    }
    got = {
        ("|".join(r.lhs), r.rhs): (round(r.stats["target"], 3), r.stats["nA_train"])
        for r in rule_sets[0]["hard"]
    }
    assert got == want


def test_forbidden_pairs_at_seed_0(rule_sets):
    """status.md §2.1: the eleven forbidden pairs, with their expected counts."""
    want = {
        ("relationship=Husband", "sex=Female"): (63.2, 69.9),
        ("marital-status=Never-married", "relationship=Husband"): (62.9, 64.5),
        ("marital-status=Divorced", "relationship=Husband"): (27.9, 28.7),
        ("marital-status=Married-civ-spouse", "relationship=Unmarried"): (22.6, 24.8),
        ("relationship=Wife", "sex=Male"): (15.2, 23.2),
        ("age=>=49.2", "relationship=Own-child"): (13.4, 16.2),
        ("marital-status=Never-married", "relationship=Wife"): (7.8, 10.8),
        ("capital-gain=[7298,9812)", "income=<=50K"): (9.3, 10.7),
        ("capital-gain=>=9812", "income=<=50K"): (5.4, 9.9),
        ("marital-status=Widowed", "relationship=Husband"): (5.2, 6.2),
        ("age=<26", "education=Masters"): (5.6, 6.0),
    }
    got = {
        tuple(p["pair"]): (round(p["E_mine"], 1), round(p["E_val"], 1))
        for p in rule_sets[0]["forbidden"]
    }
    assert got == want


@pytest.mark.parametrize("seed", SEEDS)
def test_committed_outputs_agree_with_a_fresh_run(seed, rule_sets, cfg):
    """The committed results/ar/<d>/rules/ files must match what the code produces now."""
    directory = committed_dir(load_card(DATASET), seed)
    for name in ("bins.json", "rules.json", "forbidden.json", "summary.json"):
        assert (directory / name).exists(), f"missing committed {directory / name}"
    summary = json.loads((directory / "summary.json").read_text())
    rs = rule_sets[seed]
    assert summary["counts"] == {
        "candidates": rs["n_candidates"],
        "validated": len(rs["validated"]),
        "hard": len(rs["hard"]),
        "soft": len(rs["soft_all"]),
        "soft_after_duplicate_removal": len(rs["soft"]),
        "target": len(rs["target"]),
        "heldout": len(rs["heldout"]),
        "forbidden": len(rs["forbidden"]),
    }
    assert summary["gate1"] == gate1(rs, **cfg["gate1"])
    assert summary["vocabulary_size"] == len(rs["vocab"])
    bins = json.loads((directory / "bins.json").read_text())
    assert bins == rs["itemizer"].to_spec()
