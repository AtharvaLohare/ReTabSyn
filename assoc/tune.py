"""Tuning C: the grid runner and the selection rule (protocol §10.7, S74).

    python -m assoc.tune --dataset <d>

The grid is in ``configs/ar/phase2.yaml`` and was approved once by the user
(S74, 2026-10-12); the same grid serves every dataset. It runs on seed 0 only
(§10.9), and the point it selects is then used for every seed.

Per grid point: train C on the same pairs, sample a fresh 10,000-row table in
the model setting, and measure two things.

* **Selection:** the lowest target-rule wMAE against the **1,000-row targets
  t_k**, with the rules' training-side region shares as weights
  (:func:`assoc.metrics.training_target_metrics`).
* **Guard:** the primary utility (S58) may not drop by more than
  ``tuning.utility_guard`` below B's. Both are measured by training on the
  synthetic table and testing on the **1,000 real training rows**.
* **Sampling guard:** a point that cannot give ``tuning.sample_rows`` valid
  rows within ``tuning.max_sample_factor`` times as many sequences has broken
  the row format; it is recorded as short and is never selected (§2.18: a
  diverged point once ran 331,000 sequences without a single valid row).

Neither number touches the test split or the held-out rules (§10.7 step 4), so
no tuning decision can leak the truth the audit is scored against. One round
only (S75): the fresh measurement in step 2 is the last one.
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from . import sample as sampler
from .calibrate import (
    SELECTION_KEYS,
    CalibrateError,
    TUNING_SELECTION,
    build_pairs_for_seed,
    train_pairs,
)
from .cards import Card, load_card
from .config import load_phase2_config
from .data import DataError, read_table
from .metrics import training_target_metrics
from .paths import results_root
from .runs import write_json
from .score import ScoreError, load_rule_sets, markdown_table
from .utility import score_utility
from .vanilla import STAGE_B, model_dir_for, phase2_dir, samples_dir, training_csv

TUNE_STAGE = "Ctune"              # the sampler's stage label for a grid point


class TuneError(ValueError):
    """The tuning grid cannot be run or cannot select a point."""


def grid_points(grid: dict) -> list[dict]:
    """The grid as a list of points, in a fixed order."""
    axes = [grid[key] for key in SELECTION_KEYS]
    return [
        dict(zip(SELECTION_KEYS, values))
        for values in itertools.product(*axes)
    ]


def point_id(point: dict) -> str:
    """A short folder name for one grid point."""
    return "lr{learning_rate:g}_ep{epochs:g}_bs{batch_size:d}".format(
        learning_rate=float(point["learning_rate"]),
        epochs=float(point["epochs"]),
        batch_size=int(point["batch_size"]),
    )


# ------------------------------------------------------------- the measurements
def measure_table(
    card: Card,
    table: pd.DataFrame,
    *,
    train: pd.DataFrame,
    oh_train: pd.DataFrame,
    rules,
    itemizer,
    vocabulary,
) -> dict:
    """The two tuning numbers for one table: §10.7 steps 2 and 3."""
    oh_table = itemizer.onehot(table, vocabulary)
    association = training_target_metrics(oh_table, oh_train, rules)
    # The guard: train on the synthetic table, test on the 1,000 real training
    # rows. Never the test split (§10.7 step 4).
    utility = score_utility(card, table, train)
    return {
        "rows": int(len(table)),
        "target_wMAE_training_side": association["wMAE"],
        "association": association,
        "primary_utility_on_train_rows": utility["primary"],
        "utility_metric": utility["metric"],
    }


# A drop of exactly the guard still passes ("must not drop by MORE than 0.01"),
# so the comparison carries a float-representation tolerance: 0.80 - 0.79 is
# 0.010000000000000009 in binary floating point.
GUARD_EPS = 1e-9


def selection_payload(card, seed: int, selection: dict, *, grid: dict, source) -> dict:
    """What the tuner writes to `tuning_selection.json`, and what C reads back.

    The one handoff between `assoc.tune` and `assoc.calibrate`: a real C run
    passes no grid flags, so `calibrate.resolve_grid_point` takes every value
    from the "selected" key of this payload.
    """
    return {
        "dataset": card.name,
        "seed": int(seed),
        "selected": selection["selected"],
        "selected_id": selection["selected_id"],
        "selected_wMAE": selection["selected_wMAE"],
        "rule": selection["rule"],
        "utility_guard": selection["utility_guard"],
        "baseline_utility": selection["baseline_utility"],
        "grid": grid,
        "source": str(source),
    }


def select(points: list[dict], *, utility_guard: float, baseline_utility: float | None,
           require_complete: bool = True) -> dict:
    """§10.7 steps 2-3: lowest wMAE among the points that pass the utility guard.

    With ``require_complete`` a point whose sample came up short (the sampling
    guard) is never eligible; smoke runs, whose samples are short by design,
    turn it off.
    """
    for entry in points:
        wmae = entry["measured"]["target_wMAE_training_side"]
        utility = entry["measured"]["primary_utility_on_train_rows"]
        drop = (
            None if baseline_utility is None or utility is None or not np.isfinite(utility)
            else float(baseline_utility) - float(utility)
        )
        entry["utility_drop_vs_B"] = drop
        entry["passes_guard"] = bool(drop is None or drop <= utility_guard + GUARD_EPS)
        entry["complete_sample"] = not bool((entry.get("sample") or {}).get("short"))
        entry["wMAE"] = None if wmae is None or not np.isfinite(wmae) else float(wmae)
    eligible = [e for e in points if e["passes_guard"] and e["wMAE"] is not None
                and (e["complete_sample"] or not require_complete)]
    best = min(eligible, key=lambda e: e["wMAE"]) if eligible else None
    return {
        "selected": None if best is None else {k: best["point"][k] for k in SELECTION_KEYS},
        "selected_id": None if best is None else best["id"],
        "selected_wMAE": None if best is None else best["wMAE"],
        "n_points": len(points),
        "n_eligible": len(eligible),
        "utility_guard": float(utility_guard),
        "baseline_utility": None if baseline_utility is None else float(baseline_utility),
        "rule": "lowest target-rule wMAE against the 1,000-row targets, among the points "
                "whose primary utility is within the guard of B's (§10.7)",
    }


# ------------------------------------------------------------------ the markdown
def to_markdown(card: Card, result: dict) -> str:
    rows = [
        {
            "point": entry["id"],
            "learning rate": entry["point"]["learning_rate"],
            "epochs": entry["point"]["epochs"],
            "batch": entry["point"]["batch_size"],
            "pairs": entry["training"]["n_pairs"],
            "loss first": entry["training"]["loss_first"],
            "loss last": entry["training"]["loss_last"],
            "rows sampled": entry["measured"]["rows"],
            "target wMAE (training-side)": entry["wMAE"],
            "utility on train rows": entry["measured"]["primary_utility_on_train_rows"],
            "utility drop vs B": entry["utility_drop_vs_B"],
            "passes guard": entry["passes_guard"],
            "selected": entry["id"] == result["selection"]["selected_id"],
        }
        for entry in result["points"]
    ]
    baseline = result["baseline"]
    return "\n".join(
        [
            f"# C tuning grid: {card.name}",
            "",
            f"Seed {result['seed']} only (§10.9). The grid was approved once by the user",
            "(S74) and is the same for every dataset; it lives in `configs/ar/phase2.yaml`.",
            "",
            "**Selection rule.** Lowest target-rule wMAE against the 1,000-row targets t_k,",
            "measured on a fresh model-setting sample, among the points whose primary utility",
            f"(S58) is no more than {result['selection']['utility_guard']} below B's. Both",
            "numbers are measured without the test split and without the held-out rules",
            "(§10.7 step 4): the utility is trained on the synthetic table and tested on the",
            "1,000 real training rows, and the wMAE's truth and weights both come from those",
            "same rows.",
            "",
            "This training-side wMAE is **not** the §7.1 wMAE (which is scored against the test",
            "split), so the two must not be compared with each other.",
            "",
            "## B, measured the same way",
            "",
            markdown_table(
                [
                    {
                        "table": baseline.get("table"),
                        "rows": (baseline.get("measured") or {}).get("rows"),
                        "target wMAE (training-side)": (baseline.get("measured") or {}).get(
                            "target_wMAE_training_side"
                        ),
                        "utility on train rows": (baseline.get("measured") or {}).get(
                            "primary_utility_on_train_rows"
                        ),
                    }
                ]
            ),
            "",
            "## Grid",
            "",
            markdown_table(rows),
            "",
            "## Selected",
            "",
            f"- **{result['selection']['selected_id'] or 'none'}**: "
            f"{json.dumps(result['selection']['selected'])}",
            f"- eligible points: {result['selection']['n_eligible']} of "
            f"{result['selection']['n_points']}",
            "",
        ]
    ) + "\n"


# --------------------------------------------------------------- the entry point
def run(
    card: Card,
    *,
    seed: int | None = None,
    smoke: bool = False,
    rules_root: Path | None = None,
    pool_dir: Path | None = None,
    b_table: Path | None = None,
    model_dir: Path | None = None,
    out_dir: Path | None = None,
    config_path: Path | None = None,
    sample_rows: int | None = None,
    device: str = "cuda",
    max_batches: int | None = None,
    allow_short: bool = False,
    force: bool = False,
) -> dict:
    phase2 = load_phase2_config(config_path)
    seed = int(phase2["tuning"]["seed"] if seed is None else seed)
    rows = int(sample_rows if sample_rows is not None else phase2["tuning"]["sample_rows"])
    guard = float(phase2["tuning"]["utility_guard"])
    points = grid_points(phase2["tuning"]["grid"])
    if max_batches is None:
        # The sampling guard: a point that breaks the row format is cut short and
        # recorded, instead of sampling for hours and failing the whole grid.
        max_batches = math.ceil(
            float(phase2["tuning"]["max_sample_factor"]) * rows / sampler.GENERATION_BATCH
        )
        allow_short = True
    if not card.is_confirmed and not smoke:
        raise DataError(
            f"card {card.path} has status {card.status}; a DRAFT card is for profiling and "
            f"smoke tests only (§13 G10)."
        )

    rule_sets = load_rule_sets(card, seed, rules_root=rules_root, smoke=smoke)
    itemizer = rule_sets["itemizer"]
    vocabulary = rule_sets["vocabulary"]
    rules = rule_sets["groups"]["target"]
    train = read_table(training_csv(card, seed, smoke=smoke), card)
    oh_train = itemizer.onehot(train, vocabulary)

    built = build_pairs_for_seed(
        card, seed, smoke=smoke, rules_root=rules_root, pool_dir=pool_dir,
        config_path=config_path,
    )
    pairs = built["pairs"]
    if not pairs:
        raise TuneError(
            "the pair builder produced no pairs, so there is nothing to tune: see "
            "the noise gate and the raking lambdas in the pair stats"
        )

    # B, measured exactly as every grid point is.
    b_path = Path(b_table) if b_table else samples_dir(
        card, seed, STAGE_B, phase2["pool"]["setting"], smoke=smoke
    ) / "samples.csv"
    baseline: dict = {"table": str(b_path)}
    if b_path.exists():
        baseline["measured"] = measure_table(
            card, read_table(b_path, card), train=train, oh_train=oh_train,
            rules=rules, itemizer=itemizer, vocabulary=vocabulary,
        )
    else:
        baseline["measured"] = None
        baseline["note"] = (
            "B's model-setting table is missing, so the utility guard has no baseline and "
            "every point passes it; the selection is then the lowest wMAE alone"
        )
        print(f"[warn] {baseline['note']} ({b_path})", file=sys.stderr)
    baseline_utility = (
        (baseline["measured"] or {}).get("primary_utility_on_train_rows")
        if baseline["measured"] else None
    )

    source = Path(model_dir) if model_dir else model_dir_for(card, seed, STAGE_B, smoke=smoke)
    if not source.exists():
        raise DataError(f"no B model at {source}; train stage B for seed {seed} first")
    base = Path(out_dir) if out_dir else phase2_dir(card, seed, smoke=smoke) / "tuning"
    base.mkdir(parents=True, exist_ok=True)

    measured_points: list[dict] = []
    for point in points:
        pid = point_id(point)
        folder = base / pid
        print(f"\n=========== tuning point {pid} ===========\n", flush=True)
        training = train_pairs(
            pairs,
            model_dir=source,
            output_dir=folder / "model",
            learning_rate=float(point["learning_rate"]),
            epochs=float(point["epochs"]),
            batch_size=int(point["batch_size"]),
            beta=float(phase2["loss"]["beta"]),
            lambda_reg=float(phase2["loss"]["lambda_reg"]),
            seed=seed,
        )
        if training["non_finite_losses"]:
            raise TuneError(f"{pid}: the training log has a non-finite loss")
        stats = sampler.run(
            card,
            seed,
            stage=TUNE_STAGE,
            setting=phase2["pool"]["setting"],
            n_rows=rows,
            model_dir=folder / "model",
            out_dir=folder / "samples",
            device=device,
            smoke=smoke,
            force=force,
            max_batches=max_batches,
            allow_short=allow_short,
            label=("SMOKE" if smoke else "ACTUAL (tuning sample)"),
        )
        table = read_table(folder / "samples" / "samples.csv", card)
        measured = measure_table(
            card, table, train=train, oh_train=oh_train,
            rules=rules, itemizer=itemizer, vocabulary=vocabulary,
        )
        entry = {
            "id": pid,
            "point": point,
            "folder": str(folder),
            "training": {k: v for k, v in training.items() if k != "log_history"},
            "sample": {
                "rows": int(len(table)),
                "parse_failure_rate": stats.get("parse_failure_rate"),
                "sampling_seed": stats.get("sampling_seed"),
                "short": stats.get("short"),
            },
            "measured": measured,
        }
        write_json(folder / "tuning_point.json", entry)
        measured_points.append(entry)
        print(
            f"[tune] {pid}: target wMAE (training-side) "
            f"{measured['target_wMAE_training_side']}, utility on the train rows "
            f"{measured['primary_utility_on_train_rows']}"
        )

    selection = select(measured_points, utility_guard=guard, baseline_utility=baseline_utility,
                       require_complete=not smoke)
    result = {
        "dataset": card.name,
        "card_sha256": card.sha256,
        "seed": seed,
        "sample_rows": rows,
        "grid": phase2["tuning"]["grid"],
        "pairs": built["pair_summary"],
        "noise_gate": {k: v for k, v in built["noise_gate"].items() if k != "rules"},
        "baseline": baseline,
        "points": measured_points,
        "selection": selection,
        "label": "SMOKE" if smoke else "ACTUAL (tuning, GPU)",
        "settings": {"loss": phase2["loss"], "tuning": {k: v for k, v in phase2["tuning"].items()
                                                        if k != "grid"}},
    }

    folder = results_root() / card.name / "phase2"
    folder.mkdir(parents=True, exist_ok=True)
    if not smoke:
        write_json(folder / "tuning.json", result)
        (folder / "tuning.md").write_text(to_markdown(card, result))
        if selection["selected"] is not None:
            write_json(
                folder / TUNING_SELECTION,
                selection_payload(card, seed, selection,
                                  grid=phase2["tuning"]["grid"],
                                  source=folder / "tuning.json"),
            )
        print(f"[tune] written {folder}")
    else:
        write_json(base / "tuning.json", result)
        (base / "tuning.md").write_text(to_markdown(card, result))
        print(f"[tune] SMOKE: written {base}")

    if selection["selected"] is None:
        print(
            "[FAIL] no grid point passed the utility guard: C cannot be tuned without "
            "losing more than the guard allows. Stop and ask the user (§10.7).",
            file=sys.stderr,
        )
    else:
        print(f"[tune] selected {selection['selected_id']}: {selection['selected']}")
    return result


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Run and select the C tuning grid (§10.7).")
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--seed", type=int, default=None, help="default: the config's tuning seed")
    parser.add_argument("--rows", type=int, default=None, dest="sample_rows")
    parser.add_argument("--rules", default=None)
    parser.add_argument("--pool", default=None)
    parser.add_argument("--b-table", default=None, help="B's model-setting samples.csv")
    parser.add_argument("--model-dir", default=None, help="B's model folder")
    parser.add_argument("--out", default=None)
    parser.add_argument("--config", default=None)
    parser.add_argument("--device", default="cuda")
    parser.add_argument("--max-batches", type=int, default=None)
    parser.add_argument("--allow-short", action="store_true")
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args(argv)

    card = load_card(args.dataset)
    try:
        result = run(
            card,
            seed=args.seed,
            smoke=args.smoke,
            rules_root=Path(args.rules) if args.rules else None,
            pool_dir=Path(args.pool) if args.pool else None,
            b_table=Path(args.b_table) if args.b_table else None,
            model_dir=Path(args.model_dir) if args.model_dir else None,
            out_dir=Path(args.out) if args.out else None,
            config_path=Path(args.config) if args.config else None,
            sample_rows=args.sample_rows,
            device=args.device,
            max_batches=args.max_batches,
            allow_short=args.allow_short,
            force=args.force,
        )
    except (TuneError, CalibrateError, ScoreError, DataError) as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 1
    return 0 if result["selection"]["selected"] is not None else 1


if __name__ == "__main__":
    raise SystemExit(main())
