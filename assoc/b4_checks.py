"""The GPU check of roadmap B4: C's trainer actually moves the model (§10.6 step 2).

    python -m assoc.b4_checks --dataset <d> [--pairs 20] [--epochs 20] [--learning-rate 1e-4]

Three of C's four required checks are CPU tests (``tests/test_calibrate.py``):
the q = 1 loss equality, ``pref_prob`` surviving TRL 0.13's preprocessing, and
the ", " at the prompt/completion junction. The fourth needs a GPU and a real
model:

> a short overfit run of about 20 pairs, on the env-check model, moves
> P(b | context) in the direction of lambda.

So this check:

1. builds about 20 hand-made calibration pairs from the env-check rows with
   :func:`assoc.calibrate.build_calibration_pairs`, all with the same sign of
   lambda, taken from the dataset's own seed-0 rule set;
2. measures ``log pi(chosen | prompt) - log pi(rejected | prompt)`` for every
   pair under the untrained model;
3. runs :func:`assoc.calibrate.train_pairs` for a few epochs on those pairs;
4. measures the same log-ratios again.

The check passes when the mean log-ratio rises (lambda > 0 means the chosen
value's conditional probability must rise relative to the reference model) and
the training log holds no non-finite loss. It is **SMOKE**: a deliberate overfit
of a tiny model on 20 pairs is never a result.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

from .calibrate import (
    CalibrateError,
    build_calibration_pairs,
    pair_logratio,
    pair_summary,
    train_pairs,
)
from .cards import Card, load_card
from .data import DataError, read_table
from .paths import runs_root
from .runs import seed_all, write_json
from .score import ScoreError, load_rule_sets
from .vanilla import LLM, checkpoint_names

DEFAULT_PAIRS = 20
DEFAULT_EPOCHS = 20
DEFAULT_LR = 1e-4
LAMBDA = 1.0                      # a plain positive lambda: the chosen value must rise


def make_pairs(card: Card, seed: int, rows_csv: Path, n_pairs: int) -> tuple[list[dict], object]:
    """About ``n_pairs`` pairs with lambda = +1 on the first target rule that fits."""
    rule_sets = load_rule_sets(card, seed)
    itemizer = rule_sets["itemizer"]
    vocab = rule_sets["vocabulary"]
    rules = rule_sets["groups"]["target"]
    if not rules:
        raise CalibrateError(f"{card.name} seed {seed} has no target rules")
    train = read_table(rows_csv, card)

    for rule in rules:
        pairs = build_calibration_pairs(
            train, itemizer, vocab, [rule], [LAMBDA],
            beta=1.0, combine="sum", lam_cap=3.0,
            max_pairs_per_item=n_pairs, min_abs_lambda=0.05, seed=seed,
        )
        if pairs:
            return pairs, rule
    raise CalibrateError(
        f"no target rule of {card.name} seed {seed} produced a pair on {rows_csv}: "
        f"the env-check slice is too small"
    )


def run(dataset: str, *, rows: int, seed: int, n_pairs: int, epochs: float,
        learning_rate: float, batch_size: int) -> dict:
    card = load_card(dataset)
    run_dir = runs_root() / "env_check"
    rows_csv = run_dir / "data" / f"slice{rows}.csv"
    if not rows_csv.exists():
        raise DataError(
            f"no env-check rows at {rows_csv}; run `python -m assoc.env_check "
            f"--dataset {dataset} --rows {rows}` first (or the B3 checks)"
        )
    _, base = checkpoint_names(rows_csv.stem, seed, LLM)
    model_dir = run_dir / "A" / base
    if not model_dir.exists():
        raise DataError(f"no env-check model at {model_dir}; run the B3 GPU checks first")

    seed_all(seed)
    pairs, rule = make_pairs(card, seed, rows_csv, n_pairs)
    print(f"[b4] {len(pairs)} pairs with lambda = +{LAMBDA} from {rule.name()}", flush=True)

    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    device = "cuda" if torch.cuda.is_available() else "cpu"
    tokenizer = AutoTokenizer.from_pretrained(LLM)
    tokenizer.pad_token = tokenizer.eos_token

    before_model = AutoModelForCausalLM.from_pretrained(str(model_dir)).to(device).eval()
    before = [pair_logratio(before_model, tokenizer, p, device) for p in pairs]
    del before_model
    if device == "cuda":
        torch.cuda.empty_cache()

    out_dir = run_dir / "b4_overfit"
    training = train_pairs(
        pairs,
        model_dir=model_dir,
        output_dir=out_dir / "model",
        learning_rate=learning_rate,
        epochs=epochs,
        batch_size=batch_size,
        beta=1.0,
        lambda_reg=0.1,
        seed=seed,
        logging_steps=1,
    )
    after_model = AutoModelForCausalLM.from_pretrained(str(out_dir / "model")).to(device).eval()
    after = [pair_logratio(after_model, tokenizer, p, device) for p in pairs]

    moved_up = int(np.sum(np.array(after) > np.array(before)))
    checks = {
        "mean_logratio_rose": bool(float(np.mean(after)) > float(np.mean(before))),
        "majority_of_pairs_rose": bool(moved_up > len(pairs) / 2),
        "no_non_finite_loss": training["non_finite_losses"] == 0,
        "loss_recorded": training["loss_first"] is not None,
    }
    result = {
        "label": "SMOKE",
        "dataset": card.name,
        "seed": seed,
        "device": device,
        "rule": rule.name(),
        "lam": LAMBDA,
        "n_pairs": len(pairs),
        "pair_summary": pair_summary(pairs),
        "model_dir": str(model_dir),
        "mean_logratio_before": float(np.mean(before)),
        "mean_logratio_after": float(np.mean(after)),
        "mean_shift": float(np.mean(after) - np.mean(before)),
        "pairs_that_rose": moved_up,
        "logratio_before": [float(v) for v in before],
        "logratio_after": [float(v) for v in after],
        "training": {k: v for k, v in training.items() if k != "log_history"},
        "log_history": training["log_history"],
        "checks": checks,
        "passes": all(checks.values()),
        "note": "a deliberate overfit of ~20 pairs on the tiny env-check model: it proves the "
                "trainer moves P(b | context) in lambda's direction, never a result",
    }
    path = write_json(run_dir / "b4_checks.json", result)
    print("\n================ summary ================\n")
    print(
        f"mean log pi(chosen) - log pi(rejected): {result['mean_logratio_before']:.4f} -> "
        f"{result['mean_logratio_after']:.4f} (shift {result['mean_shift']:+.4f}); "
        f"{moved_up}/{len(pairs)} pairs rose"
    )
    print(f"loss {training['loss_first']} -> {training['loss_last']}")
    print(json.dumps(checks, indent=2))
    print(f"\nwritten: {path}")
    return result


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="The GPU check of roadmap B4 (§10.6 step 2).")
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--rows", type=int, default=50, help="the env-check slice size")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--pairs", type=int, default=DEFAULT_PAIRS)
    parser.add_argument("--epochs", type=float, default=DEFAULT_EPOCHS)
    parser.add_argument("--learning-rate", type=float, default=DEFAULT_LR)
    parser.add_argument("--batch-size", type=int, default=4)
    args = parser.parse_args(argv)
    try:
        result = run(
            args.dataset,
            rows=args.rows,
            seed=args.seed,
            n_pairs=args.pairs,
            epochs=args.epochs,
            learning_rate=args.learning_rate,
            batch_size=args.batch_size,
        )
    except (CalibrateError, ScoreError, DataError) as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 1
    return 0 if result["passes"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
