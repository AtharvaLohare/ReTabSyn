"""The reference dataset's prepared data must match protocol §3.3 exactly.

These tests prove the generic loader (§13 G11). They FAIL, rather than skip,
when the prepared data is missing: the data is a build artifact of roadmap B1.
"""
from __future__ import annotations

import json

import pandas as pd
import pytest

from assoc.cards import load_card
from assoc.data import clean_frame, pool_and_test, seed_split
from assoc.paths import results_root, runs_root

DATASET = "adult"          # the reference dataset (S01); not a column or a value
SEEDS = (0, 1, 2)


@pytest.fixture(scope="module")
def card():
    return load_card(DATASET)


@pytest.fixture(scope="module")
def prepared(card):
    """The clean frame, recomputed from the raw archive."""
    return clean_frame(card)


def test_expected_counts_match_the_card(card, prepared):
    _, counts = prepared
    expected = card.expected
    assert counts["raw_rows"] == expected["raw_rows"]
    assert counts["rows_with_na"] == expected["rows_with_na"]
    assert counts["clean_rows"] == expected["clean_rows"]
    assert counts["class_counts"] == {str(k): int(v) for k, v in expected["class_counts"].items()}


def test_pool_and_test_sizes(card, prepared):
    clean, _ = prepared
    pool, test = pool_and_test(clean, card)
    assert len(pool) == card.expected["pool_rows"]
    assert len(test) == card.expected["test_rows"]


def test_test_split_is_identical_across_seeds(card, prepared):
    clean, _ = prepared
    reference = list(pool_and_test(clean, card)[1].index)
    for _ in SEEDS:
        assert list(pool_and_test(clean, card)[1].index) == reference


def test_per_seed_split_sizes(card, prepared):
    clean, _ = prepared
    pool, _ = pool_and_test(clean, card)
    for seed in SEEDS:
        train, mine_idx, val_idx = seed_split(pool, card, seed)
        assert len(train) == card.n_train
        assert len(mine_idx) == card.n_train // 2
        assert len(val_idx) == card.n_train // 2
        assert sorted(mine_idx + val_idx) == list(range(card.n_train))


def test_integer_columns_stay_integers(card, prepared):
    clean, _ = prepared
    for col in card.numeric:
        assert str(clean[col].dtype) == "int64", f"{col} should be stored as an integer (S17)"


def test_prepared_files_exist_with_the_right_row_counts(card):
    data_dir = runs_root() / DATASET / "data"
    assert (data_dir / "DONE").exists(), (
        f"{data_dir} has no DONE; run `python -m assoc.prepare_data --dataset {DATASET}` (roadmap B1)"
    )
    assert len(pd.read_csv(data_dir / "clean.csv")) == card.expected["clean_rows"]
    assert len(pd.read_csv(data_dir / "test.csv")) == card.expected["test_rows"]
    for seed in SEEDS:
        seed_dir = data_dir / f"s{seed}"
        train = pd.read_csv(seed_dir / f"{card.name}_n{card.n_train}_s{seed}.csv")
        assert len(train) == card.n_train
        assert list(train.columns) == card.columns + ["SOURCE_LABEL"]
        assert set(train["SOURCE_LABEL"]) == {"train"}
        mine = json.loads((seed_dir / "mine_idx.json").read_text())
        val = json.loads((seed_dir / "val_idx.json").read_text())
        assert len(mine) == len(val) == card.n_train // 2


def test_committed_data_manifest_matches_the_card(card):
    path = results_root() / DATASET / "data_manifest.json"
    assert path.exists(), f"{path} is missing; it is committed in roadmap B1"
    manifest = json.loads(path.read_text())
    assert manifest["dataset"] == DATASET
    assert manifest["card_sha256"] == card.sha256, "the card changed after the data was prepared"
    assert manifest["card_status"] == "CONFIRMED"
    counts = manifest["data"]["counts"]
    assert counts["clean_rows"] == card.expected["clean_rows"]
    assert counts["pool_rows"] == card.expected["pool_rows"]
    assert counts["test_rows"] == card.expected["test_rows"]
