"""The reference dataset's floor must reproduce the REFERENCE numbers exactly.

``status.md`` §2.1, the half of it that needs the test split and therefore the
scorer (roadmap B3):

* the seed-0 floor for target rules: wMAE 0.0295, exaggeration +0.0119,
  exception retention 1.015, hardening 0, logit slope 0.880;
* the seed-0 floor for held-out rules: wMAE 0.0292, exaggeration +0.0220,
  retention 0.924, hardening 0, logit slope 0.956;
* the real test forbidden-pair rate, 0.63%;
* the test-side counts of {marital-status=Married-civ-spouse} -> {sex=Male}:
  n_A 4,149 and n_Ab 3,683, confidence 0.8877.

These tests prove the generic scorer (§13 G11). They FAIL, rather than skip,
when the prepared data or the committed rule sets are missing.
"""
from __future__ import annotations

import pytest

from assoc.cards import load_card
from assoc.config import load_rules_config
from assoc.mine_rules import committed_dir
from assoc.prepare_data import data_dir
from assoc.score import load_rule_sets, read_splits, score_table

DATASET = "adult"          # the reference dataset (S01); not a column or a value
SEED = 0

# status.md §2.1, floor at seed 0, to the precision the table gives.
FLOOR_TARGET = {
    "wMAE": 0.0295,
    "exaggeration": 0.0119,
    "exception_retention": 1.015,
    "hardening_rate": 0.0,
    "logit_slope": 0.880,
    "n_rules": 67,
}
FLOOR_HELDOUT = {
    "wMAE": 0.0292,
    "exaggeration": 0.0220,
    "exception_retention": 0.924,
    "hardening_rate": 0.0,
    "logit_slope": 0.956,
    "n_rules": 41,
}
# status.md §2.1 prints wMAE and exaggeration to four decimals and retention and
# the logit slope to three, so each value is compared to its own precision.
TOLERANCE = {
    "wMAE": 5e-5,
    "exaggeration": 5e-5,
    "exception_retention": 5e-4,
    "hardening_rate": 5e-5,
    "logit_slope": 5e-4,
}
REAL_TEST_FORBIDDEN_RATE = 0.0063
MARRIED_MALE = "{marital-status=Married-civ-spouse} -> {sex=Male}"


@pytest.fixture(scope="module")
def card():
    return load_card(DATASET)


@pytest.fixture(scope="module")
def floor(card):
    data = data_dir(card, smoke=False)
    assert (data / "test.csv").exists(), (
        f"missing prepared data {data / 'test.csv'}; run `python -m assoc.prepare_data "
        f"--dataset {DATASET}` (roadmap B1)"
    )
    assert (committed_dir(card, SEED) / "rules.json").exists(), (
        f"missing committed rule sets {committed_dir(card, SEED)}; run "
        f"`python -m assoc.mine_rules --dataset {DATASET}` (roadmap B2)"
    )
    rule_sets = load_rule_sets(card, SEED)
    train, test, augmented = read_splits(card, SEED)
    # The floor is the seed's 1,000 real training rows scored against the test
    # split. Utility and privacy are exercised by their own tests.
    return score_table(
        card, SEED, train, test=test, train=train, rule_sets=rule_sets,
        settings=load_rules_config(), label="floor", with_utility=False, with_privacy=False,
    )


@pytest.mark.parametrize("group,expected", [("target", FLOOR_TARGET), ("heldout", FLOOR_HELDOUT)])
def test_floor_matches_the_reference_numbers(floor, group, expected):
    got = floor["association"][group]
    for key, want in expected.items():
        if key == "n_rules":
            assert got[key] == want, key
            continue
        assert got[key] == pytest.approx(want, abs=TOLERANCE[key]), (
            f"{group} {key}: {got[key]} != {want}"
        )


def test_no_rule_region_is_empty_in_either_table(floor):
    for group in ("target", "heldout", "hard"):
        got = floor["association"][group]
        assert got["rules_missing_in_syn"] == 0, group
        assert got["rules_missing_in_real"] == 0, group


def test_the_floor_contains_no_forbidden_pair(floor):
    assert floor["forbidden"]["n_pairs"] == 11
    assert floor["forbidden"]["rate"] == 0.0


def test_the_real_test_forbidden_rate(floor):
    assert floor["forbidden"]["real_test_rate"] == pytest.approx(REAL_TEST_FORBIDDEN_RATE, abs=5e-5)


def test_married_to_male_test_side_counts(floor):
    records = {r["rule"]: r for group in floor["per_rule"].values() for r in group}
    assert MARRIED_MALE in records, sorted(records)[:5]
    record = records[MARRIED_MALE]
    assert record["test"]["nA"] == 4149
    assert record["test"]["nAb"] == 3683
    assert record["test"]["conf"] == pytest.approx(0.8877, abs=5e-5)
    # The training-side target is 0.8674, not the test value (status.md §3, mistake 4).
    assert record["target_train"] == pytest.approx(0.8674, abs=5e-5)
    assert record["table"]["nA"] == 460
    assert record["table"]["nAb"] == 399


def test_the_test_split_is_read_only_through_the_scorer():
    """CLAUDE.md: no other module may open the test file."""
    import ast

    from assoc.paths import REPO

    allowed = {"score.py", "data.py", "prepare_data.py", "profile.py"}
    offenders = []
    for path in sorted((REPO / "assoc").rglob("*.py")):
        if path.name in allowed:
            continue
        tree = ast.parse(path.read_text(), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                if node.value == "test.csv":
                    offenders.append(f"{path.name}:{node.lineno}")
    assert not offenders, f"these modules name the test split directly: {offenders}"
