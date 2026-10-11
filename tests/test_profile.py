"""The profiler must reproduce its Adult REFERENCE output (protocol §13 G5).

The expected values are the REFERENCE numbers in ``status.md`` §2.1,
"Generic-rule checks on Adult", computed at the handoff with
``reference/ar/generality_checks.py``. These tests FAIL, rather than skip, when
the raw archive is missing.
"""
from __future__ import annotations

import json

import pytest

from assoc.cards import load_card
from assoc.paths import results_root
from assoc.profile import (
    DEPENDENCY_SHARE,
    NEAR_CONSTANT_SHARE,
    multi_column_determination,
    part_b,
    recommendations,
    single_column_dependencies,
    single_column_leakage,
    top_value_shares,
    type_proposal,
)

DATASET = "adult"          # the reference dataset (S01); not a column or a value

# status.md §2.1: distinct values in the pool, and the resulting S15 types.
POOL_DISTINCT = {
    "age": 73, "fnlwgt": 23065, "education-num": 16, "capital-gain": 119,
    "capital-loss": 92, "hours-per-week": 96,
}


@pytest.fixture(scope="module")
def card():
    return load_card(DATASET)


@pytest.fixture(scope="module")
def profile(card):
    """Part B, recomputed from the raw archive (no tokenizer needed)."""
    return part_b(card, verify_sha256=True, with_tokens=False)


def test_s15_type_proposal_recovers_the_six_numeric_columns(profile, card):
    types = profile["types"]
    proposed = sorted(c for c, v in types.items() if v["proposed"] == "numeric")
    assert proposed == sorted(card.numeric)
    assert all(v["agrees"] for v in types.values())
    for col, distinct in POOL_DISTINCT.items():
        assert types[col]["distinct"] == distinct


def test_no_near_constant_column(profile):
    shares = {c: v["share"] for c, v in profile["top_value_shares"].items()}
    highest = max(shares, key=shares.get)
    assert shares[highest] == pytest.approx(0.953, abs=5e-4)
    assert highest == "capital-loss"
    assert not any(v["flag"] for v in profile["top_value_shares"].values())
    assert shares[highest] < NEAR_CONSTANT_SHARE


def test_exactly_two_single_column_dependencies(profile):
    deps = profile["dependencies"]
    assert {(d["determines"], d["determined"]) for d in deps} == {
        ("education", "education-num"), ("education-num", "education")
    }
    for d in deps:
        assert d["share"] == pytest.approx(1.0, abs=1e-6)
        assert d["x_values"] == 16
        assert d["share"] >= DEPENDENCY_SHARE


def test_determination_flags_the_recoding_pair_only(profile):
    det = profile["determination"]
    flagged = sorted(c for c, v in det.items() if v["flag"])
    assert flagged == ["education", "education-num"]
    assert det["education"]["metric"] == "accuracy"
    assert det["education"]["score"] == pytest.approx(1.0, abs=1e-6)
    assert det["education-num"]["metric"] == "R2"
    assert det["education-num"]["score"] == pytest.approx(1.0, abs=1e-6)
    rest = {c: v["score"] for c, v in det.items() if not v["flag"]}
    highest = max(rest, key=rest.get)
    assert highest == "native-country"
    assert rest[highest] == pytest.approx(0.9106, abs=5e-4)


def test_no_leakage_flag(profile):
    leak = {c: v["score"] for c, v in profile["leakage"].items()}
    ranked = sorted(leak, key=leak.get, reverse=True)
    assert ranked[:2] == ["relationship", "marital-status"]
    assert leak["relationship"] == pytest.approx(0.778, abs=5e-4)
    assert leak["marital-status"] == pytest.approx(0.769, abs=5e-4)
    assert not any(v["flag"] for v in profile["leakage"].values())


def test_smote_invents_nothing_on_the_reference_dataset(profile):
    check = profile["smote"]["as_carded"]
    assert check["train_rows"] == 1000 and check["smote_rows"] == 5000
    assert all(v["unseen_share"] == 0.0 for v in check["per_column"].values())


def test_the_only_recommendations_are_the_recoding_pair(profile, card):
    recs = recommendations(card, profile)
    assert len(recs) == 4, recs
    assert sum(1 for r in recs if "dependency" in r) == 2
    assert sum(1 for r in recs if "determined by the other columns" in r) == 2


def test_committed_profile_matches_a_fresh_run(card, profile):
    path = results_root() / card.name / "profile.json"
    assert path.exists(), f"missing committed {path}; run `python -m assoc.profile --dataset {DATASET}`"
    payload = json.loads(path.read_text())
    assert payload["card"]["status"] == card.status
    assert payload["card"]["sha256"] == card.sha256
    assert payload["part_b"]["dependencies"] == profile["dependencies"]
    assert payload["part_b"]["types"] == profile["types"]
    assert payload["recommendations"] == recommendations(card, profile)
    # the token counts are part of the committed profile (S42/S46)
    assert payload["part_b"]["tokens"]["fits_context"] is True
    assert (results_root() / card.name / "profile.md").exists()


def test_part_a_sees_the_whole_source_file(card):
    path = results_root() / card.name / "profile.json"
    payload = json.loads(path.read_text())
    a = payload["part_a"]
    assert a["rows"] == card.expected["raw_rows"]
    # Part A reports the NA marker's effect, which is a row-level decision.
    assert sum(v["missing"] for v in a["columns"].values()) > 0
    assert a["target_counts"]
