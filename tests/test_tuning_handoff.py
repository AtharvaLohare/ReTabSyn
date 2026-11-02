"""The tuning -> C handoff (protocol §10.7 step 4, §10.6), on the CPU.

A smoke chain passes C its grid point as explicit flags, so the link a real
Phase 2 depends on -- the tuner writes `tuning_selection.json` on seed 0, and
every seed's C reads its learning rate, epochs and batch size back out of it --
is the one step no smoke exercises. These tests walk that link with no GPU:

    tune.select -> tune.selection_payload -> a file on disk
                -> calibrate.selected_grid_point -> calibrate.resolve_grid_point
                -> the three numbers handed to the trainer.

They also check the two ends of the pipeline: a real `train_C` command carries
no grid flags (so the file is the only source), and a smoke one carries all
three (so a smoke never depends on, or writes, a selection).
"""
from __future__ import annotations

import json

from assoc import plan
from assoc.calibrate import (
    SELECTION_KEYS,
    TUNING_SELECTION,
    resolve_grid_point,
    selected_grid_point,
)
from assoc.tune import select, selection_payload
from tests.test_pipelines import tiny_run_tree  # noqa: F401  (the card and run tree)

GRID = {"learning_rate": [1.0e-6, 1.0e-5, 1.0e-4], "epochs": [1, 3], "batch_size": [16]}


def measured(pid: str, point: dict, wmae: float, utility: float) -> dict:
    return {
        "id": pid,
        "point": point,
        "measured": {
            "target_wMAE_training_side": wmae,
            "primary_utility_on_train_rows": utility,
            "rows": 10000,
        },
    }


def tuned_file(tmp_path, card):
    """What the seed-0 tuning grid leaves on disk, written by the tuner's own code."""
    cheap = {"learning_rate": 1.0e-4, "epochs": 3, "batch_size": 16}
    chosen = {"learning_rate": 1.0e-6, "epochs": 1, "batch_size": 16}
    points = [
        measured("lr0.0001_ep3_bs16", cheap, 0.019, 0.60),   # rejected by the guard
        measured("lr1e-06_ep1_bs16", chosen, 0.031, 0.795),  # selected
        measured("lr1e-05_ep3_bs16", {**chosen, "learning_rate": 1.0e-5}, 0.044, 0.80),
    ]
    selection = select(points, utility_guard=0.01, baseline_utility=0.80)
    path = tmp_path / TUNING_SELECTION
    path.write_text(json.dumps(selection_payload(
        card, 0, selection, grid=GRID, source=tmp_path / "tuning.json")))
    return path, chosen


# ------------------------------------------------------- the handoff itself
def test_c_trains_with_the_point_the_tuner_selected(tmp_path, tiny_run_tree):
    card = tiny_run_tree
    path, chosen = tuned_file(tmp_path, card)

    selection = selected_grid_point(card, path=path)
    assert selection is not None
    resolved, missing, source = resolve_grid_point(selection)

    assert resolved == chosen           # every value came out of the file
    assert missing == []
    assert source == str(path)          # and the manifest records where from
    assert set(resolved) == set(SELECTION_KEYS)


def test_the_guard_decides_which_point_c_gets(tmp_path, tiny_run_tree):
    """The lowest wMAE is not selected when it costs too much utility (§10.7 step 3)."""
    card = tiny_run_tree
    path, _ = tuned_file(tmp_path, card)
    payload = json.loads(path.read_text())
    assert payload["selected_id"] == "lr1e-06_ep1_bs16"
    assert payload["selected_wMAE"] == 0.031
    assert payload["utility_guard"] == 0.01
    resolved, _, _ = resolve_grid_point(selected_grid_point(card, path=path))
    assert resolved["learning_rate"] == 1.0e-6


def test_every_seed_reads_the_same_seed_0_selection(tmp_path, tiny_run_tree):
    card = tiny_run_tree
    path, chosen = tuned_file(tmp_path, card)
    assert json.loads(path.read_text())["seed"] == 0
    for _ in (0, 1, 2):
        resolved, _, _ = resolve_grid_point(selected_grid_point(card, path=path))
        assert resolved == chosen


def test_flags_win_over_the_file_and_are_recorded_as_flags(tmp_path, tiny_run_tree):
    """A smoke passes all three, so nothing it does depends on a selection."""
    card = tiny_run_tree
    path, _ = tuned_file(tmp_path, card)
    resolved, missing, source = resolve_grid_point(
        selected_grid_point(card, path=path),
        learning_rate=1e-5, epochs=1, batch_size=16,
    )
    assert resolved == {"learning_rate": 1e-5, "epochs": 1, "batch_size": 16}
    assert missing == []
    assert source == "flags"


def test_without_a_selection_and_without_flags_c_has_nothing_to_train_with(tmp_path, tiny_run_tree):
    card = tiny_run_tree
    # Nothing tuned yet at the default location. (An explicit --selection that is
    # missing is an error instead: tests/test_v2_arms.py, job 43943.)
    assert selected_grid_point(card) is None
    resolved, missing, _ = resolve_grid_point(None)
    assert missing == list(SELECTION_KEYS)
    assert all(value is None for value in resolved.values())


def test_a_grid_that_selected_nothing_leaves_c_without_a_point():
    """§10.7 step 3: when no point passes the guard the tuner selects None."""
    selection = select(
        [measured("a", {"learning_rate": 1e-4, "epochs": 3, "batch_size": 16}, 0.01, 0.50)],
        utility_guard=0.01, baseline_utility=0.80,
    )
    assert selection["selected"] is None
    resolved, missing, _ = resolve_grid_point({"selected": selection["selected"]})
    assert missing == list(SELECTION_KEYS)
    assert all(value is None for value in resolved.values())


# ------------------------------------------------------- the two pipeline ends
def test_a_real_c_command_carries_no_grid_flags(tiny_run_tree):
    """So a real run can only get its point from the file the tuner wrote."""
    card = tiny_run_tree
    env = plan.pipeline_env(card, [0], phase=2)
    assert env.get("AR_C_POINT", "") == ""


def test_a_smoke_c_command_carries_all_three(tiny_run_tree):
    card = tiny_run_tree
    env = plan.pipeline_env(card, [0], phase=2, smoke=True)
    point = env["AR_C_POINT"].split()
    for flag in ("--learning-rate", "--epochs", "--batch-size"):
        assert flag in point
    assert dict(zip(point[::2], point[1::2])) == {
        "--learning-rate": str(plan.SMOKE_C_POINT["learning_rate"]),
        "--epochs": str(plan.SMOKE_C_POINT["epochs"]),
        "--batch-size": str(plan.SMOKE_C_POINT["batch_size"]),
    }
