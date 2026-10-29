"""The cross-dataset results summary (assoc/summary.py): a report, nothing re-scored."""
from __future__ import annotations

import json

import pytest

from assoc.cards import load_card
from assoc.summary import FLOOR, BASELINE, gap_closed, metric, metric_table, run
from assoc.vanilla import scores_dir


def _run(target, heldout=None, utility=0.7):
    return {"association": {"target": {"wMAE": target}, "heldout": {"wMAE": heldout}},
            "utility": {"primary": utility}}


def test_gap_closed_is_per_seed_against_b_and_the_floor():
    scores = {FLOOR: [_run(0.02), _run(0.04)], BASELINE: [_run(0.22), _run(0.14)],
              "C_model": [_run(0.12), _run(0.14)]}
    assert gap_closed(scores, "C_model", "target") == pytest.approx([0.5, 0.0])
    assert metric(scores["C_model"][0], "assoc:target:wMAE") == 0.12
    assert metric(scores["C_model"][0], "utility") == 0.7


def test_a_metric_table_shows_every_seed_the_mean_and_the_gap_closed():
    scores = {FLOOR: [_run(0.02), _run(0.04)], BASELINE: [_run(0.22), _run(0.14)],
              "C_model": [_run(0.12), _run(0.14)]}
    text = metric_table(scores, [(FLOOR, "floor"), (BASELINE, "B"), ("C_model", "C")],
                        "assoc:target:wMAE", "f", [0, 1], closed_group="target")
    row = [line for line in text.splitlines() if line.startswith("| **C")][0]
    assert "| 0.120 | 0.140 | 0.130 | 50% / 0% | 25% |" in row


def test_the_summary_reproduces_the_scored_numbers(tmp_path):
    root = scores_dir(load_card("adult"))
    if not all((root / f"{label}_s{s}" / "DONE").exists() for label in (FLOOR, BASELINE) for s in (0, 1, 2)):
        pytest.skip(f"no Adult score runs on this machine ({root})")
    out = run(["adult"], [0, 1, 2], out=tmp_path / "summary.md")
    text = out.read_text()
    reported = json.loads((root / "B_model_s1" / "score.json").read_text())["association"]["target"]["wMAE"]
    assert f"{reported:.3f}" in text
    assert "## How to read the metrics" in text and "## adult" in text
