"""The C tuning grid and its selection rule (protocol §10.7, S74).

The grid runner itself needs a GPU, so what is checked here is everything
around it: the grid the user approved is the one on disk, the points it expands
to, the selection rule with its utility guard, and the training-side wMAE the
selection reads -- computed by hand.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from assoc.config import load_phase2_config
from assoc.itemize import Itemizer
from assoc.metrics import training_target_metrics
from assoc.rules import Rule
from assoc.tune import SELECTION_KEYS, grid_points, point_id, select

# The grid the user approved (S74): first on 2026-10-12, then for C-joint on
# 2026-10-28 (status.md §2.22). It serves every dataset, so a change here is a
# change to every dataset's Phase 2.
APPROVED = {
    "learning_rate": [1.0e-5, 3.0e-5],
    "epochs": [1, 3],
    "batch_size": [16],
}


def test_the_approved_grid_is_the_one_on_disk():
    grid = load_phase2_config()["tuning"]["grid"]
    assert {k: list(v) for k, v in grid.items()} == APPROVED


def test_the_grid_expands_to_four_points():
    points = grid_points(APPROVED)
    assert len(points) == 4
    assert all(set(point) == set(SELECTION_KEYS) for point in points)
    assert points[0] == {"learning_rate": 1.0e-5, "epochs": 1, "batch_size": 16}
    assert points[-1] == {"learning_rate": 3.0e-5, "epochs": 3, "batch_size": 16}


def test_the_diverged_rate_stays_out():
    """1.0e-4 diverged (status.md 2.18); it must not creep back into the grid."""
    assert all(p["learning_rate"] < 1.0e-4 for p in grid_points(APPROVED))


def _point(pid, wmae, utility, short):
    return {"id": pid, "point": {"learning_rate": 1e-5, "epochs": 1, "batch_size": 16},
            "sample": {"short": short},
            "measured": {"target_wMAE_training_side": wmae, "primary_utility_on_train_rows": utility}}


def test_a_short_sample_is_never_selected():
    """The sampling guard: a point that broke the row format cannot win, however
    good the few rows it did produce look."""
    points = [_point("broken", 0.001, 0.85, True), _point("healthy", 0.05, 0.85, False)]
    sel = select(points, utility_guard=0.01, baseline_utility=0.85)
    assert sel["selected_id"] == "healthy"
    assert points[0]["complete_sample"] is False


def test_smoke_runs_may_select_a_short_sample():
    points = [_point("short", 0.001, 0.85, True), _point("other", 0.05, 0.85, False)]
    sel = select(points, utility_guard=0.01, baseline_utility=0.85, require_complete=False)
    assert sel["selected_id"] == "short"


def test_the_tuning_has_a_sampling_guard():
    assert float(load_phase2_config()["tuning"]["max_sample_factor"]) > 1


def test_point_ids_are_distinct_and_readable():
    ids = [point_id(point) for point in grid_points(APPROVED)]
    assert len(set(ids)) == len(ids)
    assert ids[0] == "lr1e-05_ep1_bs16"


def test_phase2_config_carries_the_tuning_settings():
    tuning = load_phase2_config()["tuning"]
    assert tuning["seed"] == 0                 # seed 0 only (§10.9)
    assert tuning["sample_rows"] == 10000      # S44
    assert tuning["utility_guard"] == 0.01     # §10.7 step 3


# ------------------------------------------------------- the training-side wMAE
def test_training_target_metrics_by_hand():
    """Two rules, hand-computed weights and errors.

    Training rows: 10 in region ``a=in`` (8 with b -> t = 0.8), 10 in ``a=out``
    (5 with b -> t = 0.5); each region's weight is 0.5.
    The table: ``a=in`` confidence 0.6 (error 0.2), ``a=out`` 0.5 (error 0.0).
    wMAE = 0.5*0.2 + 0.5*0.0 = 0.1.
    """
    train = pd.DataFrame(
        {
            "a": ["in"] * 10 + ["out"] * 10,
            "b": ["1"] * 8 + ["0"] * 2 + ["1"] * 5 + ["0"] * 5,
        }
    )
    table = pd.DataFrame(
        {
            "a": ["in"] * 10 + ["out"] * 10,
            "b": ["1"] * 6 + ["0"] * 4 + ["1"] * 5 + ["0"] * 5,
        }
    )
    itemizer = Itemizer(numeric_cols=[], near_constant_share=1.1).fit(train)
    vocab = itemizer.vocab(train)
    rules = [Rule(("a=in",), "b=1", {"target": 0.8}), Rule(("a=out",), "b=1", {"target": 0.5})]
    got = training_target_metrics(
        itemizer.onehot(table, vocab), itemizer.onehot(train, vocab), rules
    )
    assert got["n_rules"] == 2
    assert got["wMAE"] == pytest.approx(0.1)
    assert got["MAE"] == pytest.approx(0.1)
    assert got["mean_signed_error"] == pytest.approx(-0.1)
    assert got["truth"] == "the 1,000-row targets t_k"


def test_training_target_metrics_drops_a_rule_the_table_never_shows():
    train = pd.DataFrame({"a": ["in"] * 5 + ["out"] * 5, "b": ["1"] * 5 + ["0"] * 5})
    table = pd.DataFrame({"a": ["in"] * 5, "b": ["1"] * 5})
    itemizer = Itemizer(numeric_cols=[], near_constant_share=1.1).fit(train)
    vocab = itemizer.vocab(train)
    rules = [Rule(("a=in",), "b=1"), Rule(("a=out",), "b=1")]
    got = training_target_metrics(
        itemizer.onehot(table, vocab), itemizer.onehot(train, vocab), rules
    )
    assert got["n_rules"] == 1
    assert got["rules_missing_in_table"] == 1
    assert got["wMAE"] == pytest.approx(0.0)


def test_training_target_metrics_with_no_usable_rule():
    frame = pd.DataFrame({"a": ["in"], "b": ["1"]})
    itemizer = Itemizer(numeric_cols=[], near_constant_share=1.1).fit(frame)
    vocab = itemizer.vocab(frame)
    got = training_target_metrics(
        itemizer.onehot(frame, vocab), itemizer.onehot(frame, vocab),
        [Rule(("a=missing",), "b=1")],
    )
    assert got["n_rules"] == 0
    assert np.isnan(got["wMAE"])


# ------------------------------------------------------------- the selection rule
def point(pid: str, wmae: float, utility: float, **overrides) -> dict:
    return {
        "id": pid,
        "point": {"learning_rate": 1e-5, "epochs": 1, "batch_size": 16, **overrides},
        "measured": {
            "target_wMAE_training_side": wmae,
            "primary_utility_on_train_rows": utility,
            "rows": 10000,
        },
    }


def test_selection_takes_the_lowest_wmae():
    points = [point("a", 0.05, 0.80), point("b", 0.03, 0.80), point("c", 0.04, 0.80)]
    got = select(points, utility_guard=0.01, baseline_utility=0.80)
    assert got["selected_id"] == "b"
    assert got["selected_wMAE"] == pytest.approx(0.03)
    assert got["n_eligible"] == 3


def test_selection_skips_a_point_that_fails_the_utility_guard():
    """The lowest wMAE loses 0.03 of utility, so the guard rejects it (§10.7 step 3)."""
    points = [point("cheap", 0.02, 0.77), point("safe", 0.04, 0.795)]
    got = select(points, utility_guard=0.01, baseline_utility=0.80)
    assert got["selected_id"] == "safe"
    assert got["n_eligible"] == 1
    by_id = {entry["id"]: entry for entry in points}
    assert by_id["cheap"]["passes_guard"] is False
    assert by_id["cheap"]["utility_drop_vs_B"] == pytest.approx(0.03)
    assert by_id["safe"]["utility_drop_vs_B"] == pytest.approx(0.005)


def test_a_drop_exactly_at_the_guard_still_passes():
    points = [point("edge", 0.02, 0.79)]
    got = select(points, utility_guard=0.01, baseline_utility=0.80)
    assert got["selected_id"] == "edge"


def test_selection_returns_nothing_when_every_point_fails_the_guard():
    points = [point("a", 0.02, 0.70), point("b", 0.03, 0.60)]
    got = select(points, utility_guard=0.01, baseline_utility=0.80)
    assert got["selected"] is None
    assert got["selected_id"] is None
    assert got["n_eligible"] == 0


def test_without_a_baseline_the_guard_cannot_reject():
    points = [point("a", 0.02, 0.10)]
    got = select(points, utility_guard=0.01, baseline_utility=None)
    assert got["selected_id"] == "a"
    assert points[0]["utility_drop_vs_B"] is None
    assert points[0]["passes_guard"] is True


def test_a_point_with_no_wmae_is_not_selectable():
    points = [point("broken", float("nan"), 0.80), point("fine", 0.05, 0.80)]
    got = select(points, utility_guard=0.01, baseline_utility=0.80)
    assert got["selected_id"] == "fine"
    assert points[0]["wMAE"] is None


def test_the_selection_rule_is_recorded_with_the_choice():
    got = select([point("a", 0.02, 0.80)], utility_guard=0.01, baseline_utility=0.80)
    assert "lowest target-rule wMAE" in got["rule"]
    assert got["utility_guard"] == 0.01
    assert got["baseline_utility"] == pytest.approx(0.80)
