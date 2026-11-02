"""Entry point: train A or B by calling the vanilla scripts (protocol §5).

    python -m assoc.train --dataset <d> --seed <s> --stage A
    python -m assoc.train --dataset <d> --seed <s> --stage B

The vanilla scripts stay in charge of the training; this wrapper only does what
the protocol asks around them:

* builds the §5.3 command line, with the §5.2 flags and the S32-S37 settings;
* runs it with the run folder as the working directory, so ``be_great`` writes
  its ``trainer_great/`` there (``status.md`` §4.4);
* records the order-invariant hash of the SMOTE-augmented frame the script
  built (§6 step 1), so the sampler can prove it rebuilt the same frame;
* applies the §5.4 checks (a clean log, no NaN loss, rising ``rewards/margins``
  for B, the model folders present) and the CLAUDE.md success rule;
* writes ``manifest.json``, then ``DONE``.

Nothing here is dataset-specific (§13 G1).
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import numpy as np

from .augment import DYNAMIC_N_AUG, augmented_frame_fingerprint, n_aug_for, vanilla_training_frame
from .cards import Card, load_card
from .data import DataError
from .runs import RunRecorder, is_done, seed_all
from .vanilla import (
    LLM,
    STAGE_A,
    STAGE_B,
    checkpoint_names,
    dpo_command,
    log_problems,
    loss_values,
    margin_values,
    perturbation_stats,
    pretrain_command,
    run_logged,
    stage_dir,
    training_csv,
)

# Binding training settings, from protocol §1.
A_EPOCHS = 50                     # S32
A_BATCH_SIZE = 64                 # S32
B_EPOCHS = 3                      # S34
# S34 fixes B's effective batch at 64. It is run as 32 x 2 accumulation steps,
# because at 64 in one step B needs about 18 GB and the shared V100 does not
# always have it (Q15, the user's conditional approval of 2026-10-13; §4.3).
B_BATCH_SIZE = 16                 # S34's 64, split
B_GRAD_ACCUM = 4                  # ... into four accumulation steps (see §2.14)
B_LEARNING_RATE = 1e-4            # S34
N_AUG = DYNAMIC_N_AUG             # S33
STAGE_B_LIB = "Blib"              # S38, optional and informational


class TrainError(RuntimeError):
    """Training did not meet the protocol §5.4 / CLAUDE.md success rule."""


def a_model_folders(card: Card, seed: int, *, smoke: bool = False, llm: str = LLM) -> tuple[Path, Path]:
    """A's checkpoint and base-model folders, derived from ``pretrain.py``'s naming code."""
    root = stage_dir(card, seed, STAGE_A, smoke=smoke)
    data_name = training_csv(card, seed, smoke=smoke).stem
    checkpoint, base = checkpoint_names(data_name, int(seed), llm)
    return root / checkpoint, root / base


def run(
    card: Card,
    seed: int,
    *,
    stage: str,
    smoke: bool = False,
    force: bool = False,
    epochs: int | None = None,
    batch_size: int | None = None,
    learning_rate: float | None = None,
    llm: str = LLM,
    n_aug: int | None = None,
) -> dict:
    """Train one stage for one seed. ``n_aug`` defaults to the card's (S33)."""
    if n_aug is None:
        n_aug = card.n_aug
    if stage not in (STAGE_A, STAGE_B, STAGE_B_LIB):
        raise TrainError(f"unknown stage {stage!r}")
    if not card.is_confirmed and not smoke:
        raise DataError(
            f"card {card.path} has status {card.status}; a DRAFT card is for profiling and "
            f"smoke tests only (§13 G10). Re-run with --smoke, or confirm the card."
        )

    seed = int(seed)
    data_path = training_csv(card, seed, smoke=smoke)
    if not data_path.exists():
        raise DataError(
            f"no training rows at {data_path}; run "
            f"`python -m assoc.prepare_data --dataset {card.name}` first"
        )
    run_dir = stage_dir(card, seed, stage, smoke=smoke)
    if is_done(run_dir) and not force:
        print(f"[skip] {run_dir} already has DONE; nothing recomputed (CLAUDE.md).")
        return {"skipped": True, "run_dir": str(run_dir)}

    seeded = seed_all(seed)
    train = vanilla_training_frame(data_path)
    frame_hash = augmented_frame_fingerprint(train, seed, n_aug)
    resolved_n_aug = n_aug_for(len(train), n_aug)

    if stage == STAGE_A:
        epochs = A_EPOCHS if epochs is None else epochs
        batch_size = A_BATCH_SIZE if batch_size is None else batch_size
        command = pretrain_command(
            card, seed,
            data_path=data_path, checkpoint_dir=run_dir,
            epochs=epochs, batch_size=batch_size, n_aug=n_aug,
        )
        log_name = "pretrain.log"
    else:
        checkpoint, base = a_model_folders(card, seed, smoke=smoke, llm=llm)
        for path in (checkpoint, base):
            if not path.exists():
                raise TrainError(
                    f"A's folder {path} is missing; train stage {STAGE_A} for seed {seed} first"
                )
        library_defaults = stage == STAGE_B_LIB            # S38: leave lr and batch unset
        epochs = B_EPOCHS if epochs is None else epochs
        if library_defaults:
            batch_size, learning_rate = None, None
        else:
            batch_size = B_BATCH_SIZE if batch_size is None else batch_size
            learning_rate = B_LEARNING_RATE if learning_rate is None else learning_rate
        command = dpo_command(
            card, seed,
            data_path=data_path, checkpoint_path=checkpoint, base_model_path=base,
            output_dir=run_dir / "model", synth_data_dir=run_dir / "synth",
            epochs=epochs, batch_size=batch_size, learning_rate=learning_rate, n_aug=n_aug,
            gradient_accumulation_steps=None if library_defaults else B_GRAD_ACCUM,
        )
        log_name = "dpo.log"

    recorder = RunRecorder(
        run_dir,
        card=card,
        config={
            "stage": stage,
            "seed": seed,
            "llm": llm,
            "epochs": epochs,
            "batch_size": batch_size,
            "gradient_accumulation_steps": None if stage == STAGE_A else (
                None if stage == STAGE_B_LIB else B_GRAD_ACCUM),
            "learning_rate": learning_rate,
            "n_aug": n_aug,
            "n_aug_resolved": resolved_n_aug,
            "smoke": smoke,
            "command": command,
            "label": "SMOKE" if smoke else "ACTUAL (training)",
        },
        seeds={"seed_all": seeded, "training_seed": seed, "pair_split_seed": seed,
               "smote_random_state": 42 + seed},
        force=True,
    )
    recorder.add_input(data_path)
    recorder.note(
        "augmented_frame",
        {"n_aug": n_aug, "n_aug_resolved": resolved_n_aug, "rows": len(train) + resolved_n_aug,
         "sha256": frame_hash},
    )
    print(f"[frame] augmented-frame sha256: {frame_hash}", flush=True)

    started = time.time()
    code, log = run_logged(command, run_dir / "logs" / log_name, cwd=run_dir)
    wall_time = time.time() - started

    problems = log_problems(log, log_name, require_loss=True)
    if code != 0:
        problems.append(f"{log_name}: the script exited {code}")

    outputs: dict[str, Path] = {}
    if stage == STAGE_A:
        checkpoint, base = a_model_folders(card, seed, smoke=smoke, llm=llm)
        outputs = {"checkpoint": checkpoint, "base_model": base}
    else:
        outputs = {"model": run_dir / "model"}
    for name, path in outputs.items():
        if not path.exists():
            present = sorted(p.name for p in run_dir.iterdir()) if run_dir.exists() else []
            problems.append(f"missing output {name}: {path} (present: {present})")

    losses = loss_values(log)
    margins = margin_values(log)
    checks = {
        "exit_code": code,
        "wall_time_s": round(wall_time, 1),
        "loss_count": len(losses),
        "loss_first": losses[0] if losses else None,
        "loss_last": losses[-1] if losses else None,
        "outputs": {name: str(path) for name, path in outputs.items()},
    }
    if stage != STAGE_A:
        # The pair builder's own counters, so the §5.2 degenerate-perturbation
        # guard is visible in the manifest of every run that used it
        # (status.md §4.3): how often it fired, on which columns, and how many
        # pairs ended up with chosen == rejected, by cause.
        checks["perturbation"] = perturbation_stats(log)
        # §5.4: rewards/margins must rise over training.
        checks["margins_count"] = len(margins)
        if margins:
            checks["margins_first"] = margins[0]
            checks["margins_last"] = margins[-1]
            rising = margins[-1] > margins[0]
            checks["margins_rising"] = bool(rising)
            if not rising:
                problems.append(
                    f"{log_name}: rewards/margins did not rise ({margins[0]} -> {margins[-1]})"
                )
        else:
            checks["margins_rising"] = None
            problems.append(f"{log_name}: no 'rewards/margins' values were logged")
    checks["problems"] = problems
    recorder.note("checks", checks)

    for log_file in sorted((run_dir / "logs").glob("*.log")):
        recorder.add_output(log_file)
    for csv in sorted(run_dir.glob("synth/*.csv")):
        recorder.add_output(csv)

    if problems:
        print("[FAIL] " + "; ".join(problems), file=sys.stderr)
        raise TrainError("; ".join(problems))

    recorder.finish()
    print(
        f"[ok] {card.name} s{seed} {stage}: {wall_time / 60:.1f} min, "
        f"{len(losses)} logged losses -> {run_dir}",
        flush=True,
    )
    return {"run_dir": str(run_dir), "checks": checks, "augmented_frame_sha256": frame_hash}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Train A or B with the vanilla scripts (§5).")
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--stage", required=True, choices=[STAGE_A, STAGE_B, STAGE_B_LIB])
    parser.add_argument("--epochs", type=int, default=None, help="override S32/S34 (smokes only)")
    parser.add_argument("--batch-size", type=int, default=None)
    parser.add_argument("--learning-rate", type=float, default=None)
    parser.add_argument("--n-aug", type=int, default=None, help="default: the card's split.n_aug")
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args(argv)

    card = load_card(args.dataset)
    try:
        run(
            card,
            args.seed,
            stage=args.stage,
            smoke=args.smoke,
            force=args.force,
            epochs=args.epochs,
            batch_size=args.batch_size,
            learning_rate=args.learning_rate,
            n_aug=args.n_aug,
        )
    except (TrainError, DataError) as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
