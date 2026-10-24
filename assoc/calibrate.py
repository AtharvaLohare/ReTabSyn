"""Method C: calibration DPO (protocol §10.6, S70-S76; `research_spec.md` §6).

    python -m assoc.calibrate --dataset <d> --seed <s>            # pairs + training
    python -m assoc.calibrate --dataset <d> --seed <s> --pairs-only

This is the port of ``reference/ar/retabsyn_calibration.py``, dataset-agnostic
like the rest of ``assoc/`` and with the same math. That reference trainer was
never executed (`status.md` §2.5), so four checks must pass before C trains on
real data (§10.6 step 2); three of them are CPU tests in
``tests/test_calibrate.py``, the fourth is the GPU overfit run in
``assoc/b4_checks.py``.

What C does, per seed:

1. **Measure.** Read B's 30,000-row model-setting pool and take each target
   rule's confidence on it.
2. **Noise gate (S76).** Drop every target rule whose pool confidence lies
   inside that rule's Wilson 95% interval, so C does not chase the sampling
   noise of the 1,000 rows. Dropped rules are recorded.
3. **Solve jointly.** Rake the pool on the remaining target rules; the
   accumulated log tilt of rule k is lambda_k (§10.4). Overlaps are therefore
   already accounted for, which is why the per-row lambdas are **summed**
   (S71, ``combine="sum"``).
4. **Pairs.** One pair per real training row and consequent item: clip
   lambda_row to +-3, skip |lambda_row| < 0.05, at most 400 pairs per consequent
   item, real rows only. chosen is always the row's own value; the rejected
   value comes from the dominant rule's region.
5. **Loss.** Soft-label DPO plus the DPO-Positive penalty, beta = 1,
   lambda_reg = 0.1. With q = 1 it is exactly ReTabSyn's DPO-Positive loss.

One round only (S75): measure, build pairs, train, re-measure, stop.
"""
from __future__ import annotations

import argparse
import json
import math
import random
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from .baselines import rake
from .cards import Card, load_card
from .config import load_phase2_config, load_rules_config
from .data import DataError, read_table
from .itemize import item_column
from .metrics import confidences
from .paths import REPO, results_root
from .posthoc import read_pool
from .rules import region_mask, wilson
from .runs import RunRecorder, is_done, seed_all, write_json
from .score import ScoreError, load_rule_sets
from .vanilla import LLM, STAGE_B, STAGE_C, c_model_dir, model_dir_for, phase2_table_dir, training_csv

PAIR_FIELDS = ("prompt", "chosen", "rejected", "pref_prob", "rule_item", "lam")
TUNING_SELECTION = "tuning_selection.json"
# The three axes of the tuning grid (S74): what `assoc.tune` selects and what
# C trains with. Defined here because the selection file is read here.
SELECTION_KEYS = ("learning_rate", "epochs", "batch_size")


class CalibrateError(ValueError):
    """C cannot run as the protocol specifies."""


# ---------------------------------------------------------------- serialization
def format_value(val):
    """The numeric formatting ReTabSyn uses when it writes pairs."""
    if isinstance(val, (float, np.floating)):
        val = round(float(val), 4)
        if val == int(val):
            val = int(val)
    elif isinstance(val, (int, np.integer)):
        val = int(val)
    return val


def serialize_pair(row: pd.Series, target_col: str, chosen_val, rejected_val,
                   rng: random.Random) -> dict:
    """S73: context in a random order, ending with ","; completion " col is value".

    This reproduces GReaT's own token sequence, which vanilla ReTabSyn's pairs do
    not: theirs join prompt and completion with no ", " (quirk #1).
    """
    ctx = [c for c in row.index if c != target_col]
    rng.shuffle(ctx)
    prompt = ", ".join(f"{c} is {format_value(row[c])}" for c in ctx) + ","
    return {
        "prompt": prompt,
        "chosen": f" {target_col} is {format_value(chosen_val)}",
        "rejected": f" {target_col} is {format_value(rejected_val)}",
    }


# ------------------------------------------------------------- S76: noise gate
def noise_gate(rules, oh_pool: pd.DataFrame, *, z: float = 1.96, enabled: bool = True) -> dict:
    """S76: drop a target rule whose pool confidence sits inside its Wilson interval.

    The interval is the rule's own Wilson 95% interval on the 1,000 training
    rows (S24). A pool confidence inside it is indistinguishable from the
    target given that noise, so chasing it would train on sampling noise. A
    rule whose region the pool never shows is dropped too: there is nothing to
    measure, and raking would call it stuck.
    """
    pool = confidences(oh_pool, rules)
    kept: list[int] = []
    skipped: list[int] = []
    records: list[dict] = []
    for i, rule in enumerate(rules):
        conf = pool.iloc[i]["conf"]
        nA = int(rule.stats.get("nA_train") or 0)
        nAb = int(rule.stats.get("nAb_train") or 0)
        if nA > 0:
            lo, hi = wilson(nAb, nA, z)
        else:
            lo, hi = rule.stats.get("target_lo"), rule.stats.get("target_hi")
        entry = {
            "index": i,
            "rule": rule.name(),
            "target": rule.stats.get("target"),
            "wilson_lo": None if lo is None or not np.isfinite(lo) else float(lo),
            "wilson_hi": None if hi is None or not np.isfinite(hi) else float(hi),
            "pool_conf": None if pd.isna(conf) else float(conf),
            "pool_region_rows": int(pool.iloc[i]["nA"]),
        }
        empty = entry["pool_region_rows"] == 0
        inside = (
            enabled
            and not empty
            and entry["pool_conf"] is not None
            and entry["wilson_lo"] is not None
            and entry["wilson_hi"] is not None
            and entry["wilson_lo"] <= entry["pool_conf"] <= entry["wilson_hi"]
        )
        entry["skipped"] = bool(inside or empty)
        entry["reason"] = (
            "the rule's region is empty in the pool" if empty
            else ("pool confidence inside the rule's Wilson 95% interval (S76)" if inside
                  else None)
        )
        (skipped if entry["skipped"] else kept).append(i)
        records.append(entry)
    return {
        "enabled": bool(enabled),
        "z": float(z),
        "kept_index": kept,
        "skipped_index": skipped,
        "rules": records,
        "n_rules": len(list(rules)),
        "n_kept": len(kept),
        "n_skipped": len(skipped),
    }


# --------------------------------------------------------- S71: the pair builder
def build_calibration_pairs(
    train: pd.DataFrame,
    itemizer,
    vocab,
    rules,
    lambdas,
    *,
    beta: float = 1.0,
    combine: str = "sum",
    lam_cap: float = 3.0,
    max_pairs_per_item: int = 400,
    min_abs_lambda: float = 0.05,
    seed: int = 0,
) -> list[dict]:
    """Protocol §10.6 step 1 / S71, ported from ``reference/ar/retabsyn_calibration.py``.

    ``train`` are the real training rows (raw columns, the frame the generator
    was trained on); ``lambdas`` are the raking tilts of ``rules``, one each.

    * lambda_row > 0: the row has the consequent b. chosen = its own value b,
      rejected = an exception value seen in the dominant rule's region.
    * lambda_row < 0: the row is a real exception. chosen = its own value,
      rejected = b, taken from the dominant rule's region.
    * q = sigmoid(beta * |lambda_row|), so at the DPO optimum the conditional
      log-odds move by exactly |lambda_row| relative to the reference model.
    """
    if combine not in ("sum", "max"):
        raise CalibrateError(f"unknown combine {combine!r}; expected 'sum' or 'max'")
    train = train.reset_index(drop=True)
    rng = random.Random(seed)
    nrng = np.random.default_rng(seed)
    oh = itemizer.onehot(train, vocab)
    items = itemizer.item_frame(train)
    n = len(train)

    # Per consequent item: the summed (or largest) lambda per row, and which rule
    # dominates that row (the largest |lambda_k| whose region contains it).
    per_item: dict[str, dict] = {}
    regions: list[np.ndarray] = []
    for k, (rule, lam) in enumerate(zip(rules, lambdas)):
        a = region_mask(oh, rule.lhs)
        regions.append(a)
        lam = float(lam)
        if not np.isfinite(lam):
            continue
        box = per_item.setdefault(
            rule.rhs,
            {
                "lam": np.zeros(n),
                "dom": -np.ones(n, dtype=int),
                "dom_abs": np.zeros(n),
            },
        )
        if combine == "sum":
            box["lam"][a] += lam
        else:
            upd = a & (abs(lam) > np.abs(box["lam"]))
            box["lam"][upd] = lam
        bigger = a & ((box["dom"] < 0) | (abs(lam) > box["dom_abs"]))
        box["dom"][bigger] = k
        box["dom_abs"][bigger] = abs(lam)

    pairs: list[dict] = []
    # The iteration order is the reference module's: consequent items in the
    # order the rules first mention them, candidate rows in index order. Both
    # are deterministic, and keeping them lets the equivalence test compare the
    # two builders pair by pair.
    for rhs, box in per_item.items():
        lam_row = np.clip(box["lam"], -lam_cap, lam_cap)
        dom = box["dom"]
        col = item_column(rhs)
        has_b = items[col].to_numpy() == rhs
        values = train[col].to_numpy()
        candidates = np.flatnonzero(
            (np.abs(lam_row) >= min_abs_lambda)
            & np.where(lam_row > 0, has_b, ~has_b)
            & (dom >= 0)
        )
        if len(candidates) > max_pairs_per_item:
            candidates = nrng.choice(candidates, size=max_pairs_per_item, replace=False)
        for i in (int(c) for c in candidates):
            lam = float(lam_row[i])
            a = regions[dom[i]]
            if lam > 0:                                   # push TOWARDS the consequent
                pool = values[a & ~has_b]
                if len(pool) == 0:
                    pool = values[~has_b]
            else:                                         # push TOWARDS real exceptions
                pool = values[a & has_b]
                if len(pool) == 0:
                    pool = values[has_b]
            if len(pool) == 0:
                continue                                  # no counter-value exists at all
            chosen, rejected = values[i], nrng.choice(pool)
            pair = serialize_pair(train.iloc[i], col, chosen, rejected, rng)
            pair.update(
                pref_prob=float(1.0 / (1.0 + math.exp(-beta * abs(lam)))),
                rule_item=rhs,
                lam=lam,
            )
            pairs.append(pair)
    return pairs


def pair_summary(pairs: list[dict]) -> dict:
    """What the run records about its pairs."""
    if not pairs:
        return {"n_pairs": 0, "items": {}, "lam": None, "pref_prob": None,
                "share_chosen_exception": None}
    lam = np.array([p["lam"] for p in pairs], dtype=float)
    q = np.array([p["pref_prob"] for p in pairs], dtype=float)
    items: dict[str, int] = {}
    for p in pairs:
        items[p["rule_item"]] = items.get(p["rule_item"], 0) + 1
    return {
        "n_pairs": len(pairs),
        "n_consequent_items": len(items),
        "items": items,
        "lam": {"min": float(lam.min()), "max": float(lam.max()),
                "mean_abs": float(np.mean(np.abs(lam)))},
        "pref_prob": {"min": float(q.min()), "max": float(q.max()),
                      "mean": float(q.mean())},
        "share_chosen_exception": float(np.mean(lam < 0)),
    }


# ------------------------------------------------------------------- the loss
def soft_dpo_positive_loss(
    policy_chosen_logps,
    policy_rejected_logps,
    reference_chosen_logps,
    reference_rejected_logps,
    q,
    *,
    beta: float,
    lambda_reg: float,
):
    """Protocol §10.6 step 6 / `research_spec.md` §6: the soft-label DPO-Positive loss.

        L = -q log s(beta m) - (1-q) log s(-beta m) + lambda_reg relu(log pi_ref(c) - log pi(c))

    with m = [log pi(c) - log pi(r)] - [log pi_ref(c) - log pi_ref(r)]. With
    q = 1 this is exactly ``DPOUtils.DPOPositiveTrainer``'s loss, which
    ``tests/test_calibrate.py`` checks on a batch.
    """
    import torch
    import torch.nn.functional as F

    pc, pr = policy_chosen_logps, policy_rejected_logps
    rc, rr = reference_chosen_logps, reference_rejected_logps
    m = (pc - pr) - (rc - rr)
    q = q.to(m.device, dtype=m.dtype)
    losses = -q * F.logsigmoid(beta * m) - (1 - q) * F.logsigmoid(-beta * m)
    losses = losses + lambda_reg * torch.relu(rc - pc)        # the DPOP term, as in ReTabSyn
    return losses, beta * (pc - rc).detach(), beta * (pr - rr).detach()


# ------------------------------------------------- the collator and the trainer
_CLASSES: dict | None = None


def trainer_classes() -> dict:
    """``{"collator": SoftPreferenceCollator, "trainer": CalibratedDPOPositiveTrainer}``.

    Built on first use so that importing this module does not pull in trl,
    torch and the vanilla ``DPOUtils``.
    """
    global _CLASSES
    if _CLASSES is not None:
        return _CLASSES

    import torch
    from trl.trainer.dpo_trainer import PreferenceCollator

    if str(REPO) not in sys.path:
        sys.path.insert(0, str(REPO))
    from DPOUtils import DPOPositiveTrainer           # the vanilla trainer, unchanged

    class SoftPreferenceCollator(PreferenceCollator):
        """TRL's collator, plus the per-pair soft label."""

        def torch_call(self, examples):
            out = super().torch_call(examples)
            if "pref_prob" in examples[0]:
                out["pref_prob"] = torch.tensor([float(e["pref_prob"]) for e in examples])
            return out

    class CalibratedDPOPositiveTrainer(DPOPositiveTrainer):
        """ReTabSyn's DPO-Positive with an optional per-pair soft label ``pref_prob``.

        beta = 1.0 for the calibration stage: at the optimum beta cancels (q was
        built with the same beta), and q is then a well-separated number instead
        of ~0.5.
        """

        def _set_signature_columns_if_needed(self):
            super()._set_signature_columns_if_needed()
            if "pref_prob" not in self._signature_columns:    # keep the column through Trainer
                self._signature_columns = list(self._signature_columns) + ["pref_prob"]

        def get_batch_loss_metrics(self, model, batch, train_eval="train"):
            self._q = batch.get("pref_prob", None)
            return super().get_batch_loss_metrics(model, batch, train_eval)

        def dpo_loss(self, policy_chosen_logps, policy_rejected_logps,
                     reference_chosen_logps, reference_rejected_logps):
            q = getattr(self, "_q", None)
            if q is None:                                     # ordinary ReTabSyn behaviour
                return super().dpo_loss(
                    policy_chosen_logps, policy_rejected_logps,
                    reference_chosen_logps, reference_rejected_logps,
                )
            dev = self.accelerator.device
            return soft_dpo_positive_loss(
                policy_chosen_logps.to(dev),
                policy_rejected_logps.to(dev),
                reference_chosen_logps.to(dev),
                reference_rejected_logps.to(dev),
                q,
                beta=self.beta,
                lambda_reg=self.lambda_reg,
            )

    _CLASSES = {"collator": SoftPreferenceCollator, "trainer": CalibratedDPOPositiveTrainer}
    return _CLASSES


# ------------------------------------------------------------------- training
def completion_logprob(model, tokenizer, prompt: str, completion: str, device: str = "cpu") -> float:
    """``log pi(completion | prompt)``, summed over the completion tokens and EOS.

    The same token sequence TRL 0.13 builds: prompt and completion tokenized
    separately, concatenated, with EOS appended to the completion.
    """
    import torch

    prompt_ids = tokenizer(prompt, add_special_tokens=False)["input_ids"]
    completion_ids = tokenizer(completion, add_special_tokens=False)["input_ids"]
    completion_ids = completion_ids + [tokenizer.eos_token_id]
    ids = torch.tensor([prompt_ids + completion_ids], device=device)
    with torch.no_grad():
        logits = model(ids).logits.float()
    logprobs = torch.log_softmax(logits[:, :-1], dim=-1)
    targets = ids[:, 1:]
    picked = logprobs.gather(2, targets.unsqueeze(2)).squeeze(2)[0]
    return float(picked[len(prompt_ids) - 1:].sum())


def pair_logratio(model, tokenizer, pair: dict, device: str = "cpu") -> float:
    """``log pi(chosen | prompt) - log pi(rejected | prompt)`` for one pair."""
    return (
        completion_logprob(model, tokenizer, pair["prompt"], pair["chosen"], device)
        - completion_logprob(model, tokenizer, pair["prompt"], pair["rejected"], device)
    )


def train_pairs(
    pairs: list[dict],
    *,
    model_dir: Path,
    output_dir: Path,
    learning_rate: float,
    epochs: float,
    batch_size: int,
    beta: float,
    lambda_reg: float,
    seed: int,
    llm: str = LLM,
    logging_steps: int = 10,
    save_model: bool = True,
    extra_config: dict | None = None,
) -> dict:
    """Train C: policy = B, reference = a frozen copy of B (§10.6 step 3).

    Returns the training log history and the resolved configuration. Nothing
    here is dataset-specific: the pairs already carry every value.
    """
    from datasets import Dataset
    from transformers import AutoModelForCausalLM, AutoTokenizer
    from trl import DPOConfig

    classes = trainer_classes()
    if not pairs:
        raise CalibrateError("no calibration pairs: there is nothing to train on")

    tokenizer = AutoTokenizer.from_pretrained(llm)
    tokenizer.pad_token = tokenizer.eos_token
    policy = AutoModelForCausalLM.from_pretrained(str(model_dir))
    reference = AutoModelForCausalLM.from_pretrained(str(model_dir))      # frozen B

    dataset = Dataset.from_list([{k: p[k] for k in PAIR_FIELDS} for p in pairs])
    config = DPOConfig(
        beta=float(beta),
        output_dir=str(output_dir),
        num_train_epochs=float(epochs),
        learning_rate=float(learning_rate),
        per_device_train_batch_size=int(batch_size),
        logging_steps=int(logging_steps),
        save_strategy="no",                      # S82: no DPO checkpoints
        seed=int(seed),
        max_prompt_length=None,                  # no truncation; S46 already bounds a row
        max_completion_length=None,
        report_to=[],
        **(extra_config or {}),
    )
    trainer = classes["trainer"](
        policy,
        reference,
        args=config,
        data_collator=classes["collator"](pad_token_id=tokenizer.pad_token_id),
        train_dataset=dataset,
        processing_class=tokenizer,
        lambda_reg=float(lambda_reg),
    )
    trainer.train()
    if save_model:
        trainer.save_model(str(output_dir))
        tokenizer.save_pretrained(str(output_dir))

    history = [dict(entry) for entry in trainer.state.log_history]
    losses = [entry["loss"] for entry in history if "loss" in entry]
    train_loss = [entry["train_loss"] for entry in history if "train_loss" in entry]
    bad = [value for value in losses + train_loss if not math.isfinite(float(value))]
    return {
        "output_dir": str(output_dir),
        "model_dir": str(model_dir),
        "n_pairs": len(pairs),
        "config": {
            "beta": float(beta),
            "lambda_reg": float(lambda_reg),
            "learning_rate": float(learning_rate),
            "epochs": float(epochs),
            "batch_size": int(batch_size),
            "seed": int(seed),
            "llm": llm,
            "save_strategy": "no",
        },
        "log_history": history,
        "loss_first": float(losses[0]) if losses else None,
        "loss_last": float(losses[-1]) if losses else None,
        "train_loss": float(train_loss[-1]) if train_loss else None,
        "non_finite_losses": len(bad),
        "trainer": classes["trainer"].__name__,
    }


# --------------------------------------------------------------- the entry point
def selected_grid_point(card: Card, *, path: Path | None = None) -> dict | None:
    """The tuning grid point selected on seed 0 (§10.7), if it has been written."""
    path = Path(path) if path else results_root() / card.name / "phase2" / TUNING_SELECTION
    if not path.exists():
        return None
    # Stamped with where it was read, so C's manifest records the actual file.
    return {**json.loads(path.read_text()), "path": str(path)}


def resolve_grid_point(
    selection: dict | None,
    *,
    learning_rate: float | None = None,
    epochs: float | None = None,
    batch_size: int | None = None,
) -> tuple[dict, list[str], str]:
    """The grid point C trains with: explicit flags, else the seed-0 selection.

    This is the handoff between `assoc.tune`, which writes the selection, and
    this module, which trains C from it. A real run passes no flags, so every
    value comes from the file; a smoke test passes all three. Returns the point,
    the keys still missing, and where the values came from.
    """
    point = dict((selection or {}).get("selected") or {})
    flags = {"learning_rate": learning_rate, "epochs": epochs, "batch_size": batch_size}
    resolved = {key: (flags[key] if flags[key] is not None else point.get(key))
                for key in SELECTION_KEYS}
    missing = [key for key, value in resolved.items() if value is None]
    source = (
        "flags" if not selection or any(v is not None for v in flags.values())
        else str((selection or {}).get("path") or TUNING_SELECTION)
    )
    return resolved, missing, source


def build_pairs_for_seed(
    card: Card,
    seed: int,
    *,
    smoke: bool = False,
    rules_root: Path | None = None,
    pool_dir: Path | None = None,
    config_path: Path | None = None,
) -> dict:
    """Steps 1-4: measure, gate, rake, build pairs. CPU only."""
    phase2 = load_phase2_config(config_path)
    rules_cfg = load_rules_config()
    rule_sets = load_rule_sets(card, seed, rules_root=rules_root, smoke=smoke)
    train_path = training_csv(card, seed, smoke=smoke)
    if not train_path.exists():
        raise DataError(f"no training rows at {train_path}")
    train = read_table(train_path, card)
    pool, _, pool_stats, pool_folder = read_pool(card, seed, smoke=smoke, pool_dir=pool_dir)

    itemizer = rule_sets["itemizer"]
    vocab = rule_sets["vocabulary"]
    rules = rule_sets["groups"]["target"]
    oh_pool = itemizer.onehot(pool, vocab)

    gate = noise_gate(
        rules, oh_pool,
        z=float(phase2["noise_gate"]["z"]),
        enabled=bool(phase2["noise_gate"]["enabled"]),
    )
    kept = [rules[i] for i in gate["kept_index"]]
    targets = np.array([float(r.stats["target"]) for r in kept], dtype=float)

    if kept:
        oh_kept = oh_pool
        weights, lambdas, stuck = rake(
            oh_kept, kept, targets,
            iters=int(rules_cfg["rake"]["iters"]), tol=float(rules_cfg["rake"]["tol"]),
        )
    else:
        weights, lambdas, stuck = np.ones(len(pool)), np.array([]), np.array([], dtype=bool)

    pairs_cfg = dict(phase2["pairs"])
    pairs = build_calibration_pairs(
        train, itemizer, vocab, kept, lambdas,
        beta=float(pairs_cfg["beta"]),
        combine=str(pairs_cfg["combine"]),
        lam_cap=float(pairs_cfg["lam_cap"]),
        max_pairs_per_item=int(pairs_cfg["max_pairs_per_item"]),
        min_abs_lambda=float(pairs_cfg["min_abs_lambda"]),
        seed=int(seed),
    )
    return {
        "dataset": card.name,
        "seed": int(seed),
        "pool": str(pool_folder),
        "pool_rows": int(len(pool)),
        "pool_parse_failure_rate": pool_stats.get("parse_failure_rate"),
        "rules_folder": str(rule_sets["folder"]),
        "train_rows": int(len(train)),
        "noise_gate": gate,
        "rake": {
            "n_rules": len(kept),
            "n_stuck": int(np.sum(stuck)) if len(stuck) else 0,
            "lambdas": [
                {"rule": r.name(), "target": float(t), "lam": float(lam), "stuck": bool(s)}
                for r, t, lam, s in zip(kept, targets, lambdas, stuck)
            ],
            "ess_fraction": float((weights.sum() ** 2) / (np.sum(weights ** 2) * len(weights)))
            if len(weights) else None,
            "settings": rules_cfg["rake"],
        },
        "pairs": pairs,
        "pair_summary": pair_summary(pairs),
        "settings": {"pairs": pairs_cfg, "noise_gate": phase2["noise_gate"],
                     "loss": phase2["loss"]},
    }


def run(
    card: Card,
    seed: int,
    *,
    smoke: bool = False,
    force: bool = False,
    pairs_only: bool = False,
    rules_root: Path | None = None,
    pool_dir: Path | None = None,
    out_dir: Path | None = None,
    model_dir: Path | None = None,
    config_path: Path | None = None,
    learning_rate: float | None = None,
    epochs: float | None = None,
    batch_size: int | None = None,
    selection_path: Path | None = None,
) -> dict:
    seed = int(seed)
    phase2 = load_phase2_config(config_path)
    if not card.is_confirmed and not smoke:
        raise DataError(
            f"card {card.path} has status {card.status}; a DRAFT card is for profiling and "
            f"smoke tests only (§13 G10). Re-run with --smoke, or confirm the card."
        )
    run_dir = Path(out_dir) if out_dir else phase2_table_dir(card, seed, STAGE_C, smoke=smoke)
    if is_done(run_dir) and not force:
        print(f"[skip] {run_dir} already has DONE; nothing recomputed (CLAUDE.md).")
        return json.loads((run_dir / "c_train.json").read_text())

    built = build_pairs_for_seed(
        card, seed, smoke=smoke, rules_root=rules_root, pool_dir=pool_dir,
        config_path=config_path,
    )
    summary = built["pair_summary"]
    print(
        f"[pairs] {card.name} s{seed}: {built['noise_gate']['n_kept']} of "
        f"{built['noise_gate']['n_rules']} target rules kept by the noise gate (S76), "
        f"{summary['n_pairs']} pairs over {summary.get('n_consequent_items')} consequent items"
    )

    # The grid point: explicit flags, else the selection the seed-0 tuning wrote.
    selection = selected_grid_point(card, path=selection_path)
    resolved, missing, point_source = resolve_grid_point(
        selection, learning_rate=learning_rate, epochs=epochs, batch_size=batch_size
    )
    if missing and not pairs_only:
        raise CalibrateError(
            f"no {missing} for C: run the seed-{phase2['tuning']['seed']} tuning grid first "
            f"(`python -m assoc.tune --dataset {card.name}`), which writes "
            f"{results_root() / card.name / 'phase2' / TUNING_SELECTION}, or pass the flags "
            f"explicitly (smoke tests only)"
        )

    seeded = seed_all(seed)
    recorder = RunRecorder(
        run_dir,
        card=card,
        config={
            "seed": seed,
            "stage": STAGE_C,
            "smoke": smoke,
            "pairs_only": pairs_only,
            "pool": built["pool"],
            "rules_folder": built["rules_folder"],
            "grid_point": resolved,
            "grid_point_source": point_source,
            "settings": built["settings"],
            "label": "SMOKE" if smoke else "ACTUAL (C training)",
        },
        seeds={"seed_all": seeded, "data_seed": seed, "pair_seed": seed},
        force=True,
    )
    recorder.add_input(training_csv(card, seed, smoke=smoke))
    recorder.add_input(Path(built["pool"]) / "samples.csv")

    pairs_path = run_dir / "pairs.jsonl"
    pairs_path.parent.mkdir(parents=True, exist_ok=True)
    with open(pairs_path, "w") as fh:
        for pair in built["pairs"]:
            fh.write(json.dumps({k: pair[k] for k in PAIR_FIELDS}) + "\n")
    write_json(
        run_dir / "pair_stats.json",
        {k: v for k, v in built.items() if k != "pairs"},
    )
    recorder.add_output(pairs_path, rows=len(built["pairs"]))
    recorder.add_output(run_dir / "pair_stats.json", rows=None)

    result: dict = {
        "dataset": card.name,
        "seed": seed,
        "stage": STAGE_C,
        "label": "SMOKE" if smoke else "ACTUAL (C training)",
        "pairs": pairs_path.name,
        "pair_summary": summary,
        "noise_gate": {k: v for k, v in built["noise_gate"].items() if k != "rules"},
        "rake": {k: v for k, v in built["rake"].items() if k != "lambdas"},
        "grid_point": resolved,
        "pairs_only": pairs_only,
    }
    if not pairs_only:
        source = Path(model_dir) if model_dir else model_dir_for(card, seed, STAGE_B, smoke=smoke)
        if not source.exists():
            raise DataError(f"no B model at {source}; train stage B for seed {seed} first")
        training = train_pairs(
            built["pairs"],
            model_dir=source,
            output_dir=Path(out_dir) / "model" if out_dir else c_model_dir(card, seed, smoke=smoke),
            learning_rate=float(resolved["learning_rate"]),
            epochs=float(resolved["epochs"]),
            batch_size=int(resolved["batch_size"]),
            beta=float(phase2["loss"]["beta"]),
            lambda_reg=float(phase2["loss"]["lambda_reg"]),
            seed=seed,
        )
        if training["non_finite_losses"]:
            raise CalibrateError(
                f"C's training log has {training['non_finite_losses']} non-finite loss values"
            )
        result["training"] = training
        print(
            f"[ok] C trained: {training['n_pairs']} pairs, loss "
            f"{training['loss_first']} -> {training['loss_last']} "
            f"(train_loss {training['train_loss']}) -> {training['output_dir']}"
        )

    write_json(run_dir / "c_train.json", result)
    recorder.add_output(run_dir / "c_train.json", rows=None)
    recorder.note("pair_summary", summary)
    recorder.note("grid_point", resolved)
    if "training" in result:
        recorder.note("training", {k: v for k, v in result["training"].items()
                                   if k != "log_history"})
    recorder.finish()
    return result


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Method C: calibration DPO (protocol §10.6).")
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--pairs-only", action="store_true",
                        help="build and write the pairs, train nothing (CPU)")
    parser.add_argument("--rules", default=None)
    parser.add_argument("--pool", default=None, help="pool folder (default: the run layout)")
    parser.add_argument("--model-dir", default=None, help="B's model (default: the run layout)")
    parser.add_argument("--out", default=None)
    parser.add_argument("--config", default=None)
    parser.add_argument("--selection", default=None, help="tuning selection JSON")
    parser.add_argument("--learning-rate", type=float, default=None)
    parser.add_argument("--epochs", type=float, default=None)
    parser.add_argument("--batch-size", type=int, default=None)
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args(argv)

    card = load_card(args.dataset)
    try:
        run(
            card,
            args.seed,
            smoke=args.smoke,
            force=args.force,
            pairs_only=args.pairs_only,
            rules_root=Path(args.rules) if args.rules else None,
            pool_dir=Path(args.pool) if args.pool else None,
            out_dir=Path(args.out) if args.out else None,
            model_dir=Path(args.model_dir) if args.model_dir else None,
            config_path=Path(args.config) if args.config else None,
            selection_path=Path(args.selection) if args.selection else None,
            learning_rate=args.learning_rate,
            epochs=args.epochs,
            batch_size=args.batch_size,
        )
    except (CalibrateError, ScoreError, DataError) as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
