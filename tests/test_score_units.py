"""The scorer's pieces on hand-made tables (protocol §7.1, §7.2, §7.4, §7.6).

The association metrics themselves are covered by ``tests/test_metrics_worked.py``
(the protocol §7.1 worked examples) and by the reference-dataset regression in
``tests/test_adult_floor.py``. What is checked here is the per-rule table, the
column-order diagnostics, the privacy metrics and Gate 2's table verification --
each with values computed by hand.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
import pytest

from assoc.gate2 import _table_entry
from assoc.itemize import Itemizer
from assoc.privacy import closest_distances, dcr_summary, exact_copy_share, score_privacy
from assoc.rules import Rule
from assoc import score
from assoc.score import markdown_table, order_diagnostics, order_positions, rule_table
from tests.conftest import base_card, card_from, write_csv


# ----------------------------------------------------------- the per-rule table
@pytest.fixture
def two_column_frames():
    """A table and a test split over two categorical columns, hand-made.

    In the table all four rows are inside the region ``x=1``; three of them
    carry ``y=1``. In the test split two of four rows carry ``y=1``.
    """
    table = pd.DataFrame({"x": [1, 1, 1, 1], "y": [1, 1, 1, 0]})
    test = pd.DataFrame({"x": [1, 1, 1, 0], "y": [1, 0, 0, 1]})
    # The toy region column is constant by design, which real S14 would drop, so
    # the near-constant rule is switched off for these two-column fixtures.
    itemizer = Itemizer(numeric_cols=[], near_constant_share=1.1).fit(table)
    vocabulary = itemizer.vocab(pd.concat([table, test], ignore_index=True))
    return itemizer, vocabulary, table, test


def test_rule_table_counts_by_hand(two_column_frames):
    itemizer, vocabulary, table, test = two_column_frames
    rule = Rule(("x=1",), "y=1", {"target": 0.75})

    got = rule_table(itemizer.onehot(table, vocabulary), [rule]).iloc[0]
    assert (got.nA, got.nAb, got.nb, got.n) == (4, 3, 3, 4)
    assert got.conf == pytest.approx(0.75)
    assert got.suppA == pytest.approx(1.0)
    assert got.base == pytest.approx(0.75)

    truth = rule_table(itemizer.onehot(test, vocabulary), [rule]).iloc[0]
    assert (truth.nA, truth.nAb, truth.nb, truth.n) == (3, 1, 2, 4)
    assert truth.conf == pytest.approx(1 / 3)
    assert truth.suppA == pytest.approx(0.75)


def test_rule_table_reports_an_empty_region():
    frame = pd.DataFrame({"x": [0, 0], "y": [1, 1]})
    itemizer = Itemizer(numeric_cols=[]).fit(pd.DataFrame({"x": [0, 1], "y": [0, 1]}))
    vocabulary = itemizer.vocab(pd.DataFrame({"x": [0, 1], "y": [0, 1]}))
    got = rule_table(itemizer.onehot(frame, vocabulary), [Rule(("x=1",), "y=1")]).iloc[0]
    assert got.nA == 0
    assert np.isnan(got.conf)


# ------------------------------------------------------- the order diagnostics
def test_order_positions_by_hand():
    orders = pd.DataFrame({"pos_0": ["x", "y"], "pos_1": ["y", "x"]})
    position = order_positions(orders, ["x", "y"])
    assert position.loc[0, "x"] == 0 and position.loc[0, "y"] == 1
    assert position.loc[1, "x"] == 1 and position.loc[1, "y"] == 0


def test_order_positions_marks_an_absent_column():
    orders = pd.DataFrame({"pos_0": ["x"], "pos_1": [None]})
    position = order_positions(orders, ["x", "y"])
    assert position.loc[0, "x"] == 0
    assert np.isnan(position.loc[0, "y"])


def test_order_diagnostics_split_the_error_by_order():
    """§7.6: the share written consequent-last, and the error on each side."""
    # Four rows, all inside the region x=1. The two rows that wrote y after x
    # both carry y=1 (confidence 1.0); of the two that wrote y first, one does
    # (confidence 0.5). The test-split truth is 0.5 with weight 1.0, so the
    # weighted errors are 0.5 and 0.0.
    table = pd.DataFrame({"x": [1, 1, 1, 1], "y": [1, 1, 1, 0]})
    orders = pd.DataFrame(
        {"pos_0": ["x", "y", "x", "y"], "pos_1": ["y", "x", "y", "x"]}
    )
    test = pd.DataFrame({"x": [1, 1], "y": [1, 0]})
    itemizer = Itemizer(numeric_cols=[], near_constant_share=1.1).fit(table)
    vocabulary = itemizer.vocab(pd.concat([table, test], ignore_index=True))
    rule = Rule(("x=1",), "y=1", {"target": 0.75})
    oh_table = itemizer.onehot(table, vocabulary)
    real = rule_table(itemizer.onehot(test, vocabulary), [rule])
    syn = rule_table(oh_table, [rule])
    assert real.iloc[0].conf == pytest.approx(0.5)

    out = order_diagnostics(order_positions(orders, ["x", "y"]), oh_table, real, syn, [rule])
    entry = out["rules"][0]
    assert entry["region_rows"] == 4
    assert entry["after_share"] == pytest.approx(0.5)
    assert entry["conf_after"] == pytest.approx(1.0)
    assert entry["conf_before"] == pytest.approx(0.5)
    assert out["mean_after_share"] == pytest.approx(0.5)
    assert out["wMAE_consequent_after_lhs"] == pytest.approx(0.5)
    assert out["wMAE_consequent_before_lhs"] == pytest.approx(0.0)


# ------------------------------------------------------------------- privacy
@pytest.fixture
def privacy_card(tmp_path):
    """Two training rows: one numeric column, one categorical, one label."""
    columns = ["x", "c", "label"]
    rows = [[0, "a", "yes"], [10, "b", "yes"]]
    csv = write_csv(tmp_path / "p.csv", columns, rows)
    card = card_from(tmp_path, base_card(csv, columns, ["x"]), name="priv")
    return card, pd.DataFrame(rows, columns=columns)


def test_dcr_distance_by_hand(privacy_card):
    card, train = privacy_card
    # x is min-max scaled by the training rows, so 0 -> 0, 10 -> 1 and 5 -> 0.5.
    # The training vectors are (0, 1, 0, 1) and (1, 0, 1, 1): x, c=a, c=b, label=yes.
    table = pd.DataFrame([[5, "a", "yes"]], columns=card.columns)
    # (0.5, 1, 0, 1) is 0.5 from the first row and sqrt(0.25 + 1 + 1) from the second.
    assert closest_distances(card, train, table)[0] == pytest.approx(0.5)


def test_an_unseen_category_is_all_zeros(privacy_card):
    card, train = privacy_card
    table = pd.DataFrame([[5, "z", "yes"]], columns=card.columns)
    # (0.5, 0, 0, 1) is sqrt(0.25 + 1) from both training rows.
    assert closest_distances(card, train, table)[0] == pytest.approx(np.sqrt(1.25))


def test_dcr_summary_median_and_p5(privacy_card):
    card, train = privacy_card
    table = pd.DataFrame(
        [[0, "a", "yes"], [5, "a", "yes"], [10, "b", "yes"]], columns=card.columns
    )
    out = dcr_summary(card, train, table)
    assert out["rows"] == 3
    assert out["median"] == pytest.approx(0.0)      # distances 0.0, 0.5, 0.0
    assert out["zero_share"] == pytest.approx(2 / 3)


def test_exact_copy_share_by_hand(privacy_card):
    card, train = privacy_card
    table = pd.DataFrame(
        [[0, "a", "yes"], [10, "b", "yes"], [5, "a", "yes"], [0, "b", "yes"]],
        columns=card.columns,
    )
    assert exact_copy_share(card, train, table) == pytest.approx(0.5)


def test_exact_copy_share_ignores_numeric_formatting(privacy_card):
    card, train = privacy_card
    table = pd.DataFrame([[0.0, "a", "yes"]], columns=card.columns)
    assert exact_copy_share(card, train, table) == pytest.approx(1.0)


def test_score_privacy_reports_both_references(privacy_card):
    card, train = privacy_card
    table = pd.DataFrame([[5, "a", "yes"]], columns=card.columns)
    test = pd.DataFrame([[2, "a", "yes"]], columns=card.columns)
    out = score_privacy(card, train, table, test=test, augmented=train)
    assert out["exact_copy_share"] == pytest.approx(0.0)
    assert out["reference"]["holdout_exact_copy_share"] == pytest.approx(0.0)
    assert out["reference"]["smote_augmented_exact_copy_share"] == pytest.approx(1.0)
    assert out["reference"]["holdout_dcr"]["median"] == pytest.approx(0.2)


# --------------------------------------------- Gate 2's table verification
def _write_table(folder, rows: int, rate: float, *, done: bool = True, manifest: bool = True):
    folder.mkdir(parents=True, exist_ok=True)
    pd.DataFrame({"a": range(rows)}).to_csv(folder / "samples.csv", index=False)
    (folder / "sample_stats.json").write_text(
        json.dumps({"parse_failure_rate": rate, "valid_rows": rows, "sampling_seed": 7000})
    )
    if manifest:
        (folder / "manifest.json").write_text("{}")
    if done:
        (folder / "DONE").write_text("now\n")
    return folder


def test_table_entry_counts_rows_and_reads_the_rate(tmp_path):
    folder = _write_table(tmp_path / "A_model", 25, 0.0123)
    entry = _table_entry(folder, "A", "model", 0)
    assert entry["verified"] is True
    assert entry["rows"] == 25
    assert entry["parse_failure_rate"] == pytest.approx(0.0123)


def test_table_entry_refuses_a_folder_without_done(tmp_path):
    folder = _write_table(tmp_path / "B_model", 25, 0.01, done=False)
    entry = _table_entry(folder, "B", "model", 1)
    assert entry["verified"] is False
    assert "no DONE" in entry["note"]


def test_table_entry_refuses_a_folder_without_a_manifest(tmp_path):
    folder = _write_table(tmp_path / "B_default", 25, 0.01, manifest=False)
    entry = _table_entry(folder, "B", "default", 1)
    assert entry["verified"] is False
    assert "no manifest.json" in entry["note"]


def test_table_entry_catches_a_row_count_mismatch(tmp_path):
    folder = _write_table(tmp_path / "A_default", 25, 0.01)
    (folder / "sample_stats.json").write_text(
        json.dumps({"parse_failure_rate": 0.01, "valid_rows": 30})
    )
    entry = _table_entry(folder, "A", "default", 2)
    assert entry["verified"] is False
    assert "samples.csv has 25" in entry["note"]


# ------------------------------------------------------------- the report table
def test_markdown_table_handles_missing_cells():
    text = markdown_table([{"a": 1, "b": None}, {"b": 2.5, "c": "x"}])
    lines = text.splitlines()
    assert lines[0] == "| a | b | c |"
    assert lines[2] == "| 1 | - | - |"
    assert lines[3] == "| - | 2.5000 | x |"


def test_markdown_table_of_nothing():
    assert markdown_table([]) == "(no rows)"


# --------------------------------------------- the committed floor summary
def _floor_scored(seed: int) -> dict:
    """The little of a scored floor that `summary_row` reads."""
    return {
        "dataset": "tiny",
        "seed": seed,
        "label": "floor_and_real",
        "rows": 1000,
        "association": {"target": {"n_rules": 10 + seed, "wMAE": 0.01 * (seed + 1)}},
        "forbidden": {"rate": 0.0, "real_test_rate": 0.0},
    }


def test_scoring_one_seed_keeps_the_seeds_already_committed(tmp_path, monkeypatch, tiny):
    """A seed-0 run used to rewrite the committed table with a single row.

    The runbook recommends running seed 0 first, so on 2026-10-25 scoring the
    real Adult seed 0 dropped the seed-1 and seed-2 floor rows from
    `results/ar/adult/phase1/floor_and_real/summary.csv`. The per-seed JSONs
    are the record; the summary is derived from all of them.
    """
    monkeypatch.setenv("ASSOC_RESULTS", str(tmp_path / "results"))
    csv, columns, numeric = tiny
    card = card_from(tmp_path, base_card(csv, columns, numeric))

    folder = score.commit_floor(card, {s: _floor_scored(s) for s in (0, 1, 2)})
    assert len(pd.read_csv(folder / "summary.csv")) == 3

    # ... and now only seed 0 is re-scored.
    score.commit_floor(card, {0: _floor_scored(0)})
    table = pd.read_csv(folder / "summary.csv")
    assert list(table["seed"]) == [0, 1, 2]
    assert sorted(p.name for p in folder.glob("s*.json")) == ["s0.json", "s1.json", "s2.json"]
