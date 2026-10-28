"""The confidence-band report (assoc/bands.py): a view beside the protocol."""
from __future__ import annotations

import json

import pytest

from assoc.bands import (
    BandsError,
    band_labels,
    band_metrics,
    band_of,
    collect,
    gap_closed,
    run,
)
from assoc.cards import load_card
from assoc.vanilla import scores_dir


def _rule(t, test_conf, w, table_conf):
    return {"target_train": t, "test": {"conf": test_conf, "w": w},
            "table": None if table_conf is None else {"conf": table_conf}}


def test_bands_split_at_the_threshold_with_the_threshold_in_the_upper_band():
    assert band_labels([0.8]) == ["< 0.8", ">= 0.8"]
    assert band_labels([0.9, 0.7]) == ["< 0.7", "[0.7, 0.9)", ">= 0.9"]
    assert band_of(0.79, [0.8]) == "< 0.8"
    assert band_of(0.8, [0.8]) == ">= 0.8"


def test_band_wmae_is_the_score_formula_within_each_band():
    rules = [_rule(0.6, 0.50, 2.0, 0.70),       # low band, error 0.20, weight 2
             _rule(0.7, 0.60, 1.0, 0.60),       # low band, error 0.00, weight 1
             _rule(0.9, 0.90, 1.0, 0.80),       # high band, error 0.10
             _rule(0.95, 0.90, 1.0, None)]      # missing in the table: counted, not scored
    m = band_metrics(rules, [0.8])
    assert m["< 0.8"]["wMAE"] == pytest.approx((2 * 0.20 + 0.0) / 3)
    assert m[">= 0.8"]["wMAE"] == pytest.approx(0.10)
    assert m[">= 0.8"]["n_missing"] == 1
    assert m["all"]["wMAE"] == pytest.approx((0.40 + 0.0 + 0.10) / 4)


def _write_table(root, name, seed, rules):
    folder = root / f"{name}_s{seed}"
    folder.mkdir(parents=True)
    (folder / "score.json").write_text(json.dumps({"per_rule": {"target": rules, "heldout": rules}}))
    (folder / "DONE").write_text("done\n")


def test_gap_closed_is_measured_against_b_and_the_floor_per_band(tmp_path):
    _write_table(tmp_path, "floor_and_real", 0, [_rule(0.6, 0.5, 1, 0.52), _rule(0.9, 0.9, 1, 0.91)])
    _write_table(tmp_path, "B_model", 0, [_rule(0.6, 0.5, 1, 0.72), _rule(0.9, 0.9, 1, 0.99)])
    _write_table(tmp_path, "C_model", 0, [_rule(0.6, 0.5, 1, 0.62), _rule(0.9, 0.9, 1, 0.99)])
    (tmp_path / "unfinished_s0").mkdir()                       # no DONE: ignored
    tables = collect(tmp_path, 0, [0.8])
    assert set(tables) == {"floor_and_real", "B_model", "C_model"}
    low = gap_closed(tables, "target", "< 0.8")
    high = gap_closed(tables, "target", ">= 0.8")
    assert low["C_model"] == pytest.approx((0.22 - 0.12) / (0.22 - 0.02))
    assert high["C_model"] == pytest.approx(0.0)


def test_run_writes_both_reports_and_refuses_a_bad_threshold(tmp_path):
    _write_table(tmp_path / "s", "B_model", 1, [_rule(0.6, 0.5, 1, 0.7)])
    card = load_card("adult")
    run(card, [1], [0.8], scores_root=tmp_path / "s", out_dir=tmp_path / "out")
    assert (tmp_path / "out" / "confidence_bands.json").exists()
    assert "Seed 1, target rules" in (tmp_path / "out" / "confidence_bands.md").read_text()
    with pytest.raises(BandsError):
        run(card, [1], [1.5], scores_root=tmp_path / "s", out_dir=tmp_path / "out")


def test_the_all_band_reproduces_every_reported_wmae():
    """On the real score runs the split loses nothing: the "all" band equals score.py's wMAE."""
    root = scores_dir(load_card("adult"))
    folders = [f for f in sorted(root.glob("*_s0")) if (f / "DONE").exists() and (f / "score.json").exists()]
    if not folders:
        pytest.skip(f"no Adult score runs on this machine ({root})")
    tables = collect(root, 0, [0.8])
    for folder in folders:
        reported = json.loads((folder / "score.json").read_text())["association"]["target"]["wMAE"]
        got = tables[folder.name[: -len("_s0")]]["target"]["all"]["wMAE"]
        assert got == pytest.approx(reported, abs=1e-12), folder.name
