"""The lever check: does the gap sit inside a stratum, or in the mix? (protocol §10.1)

    python -m assoc.lever_check --dataset <d> [--seeds 0 1 2]

Phase 2 starts here (`research_spec.md` §6.1). For many target rules another
context column Z nearly fixes the consequent, so the rule's confidence is mostly
the **mix** of that column (husbands versus wives). Pairs on the consequent
column cannot move such a mix, so if "mix" rules carry most of B's gap, the
method has to be adapted with the user -- a research decision, not a bug fix.

Three steps, as §10.1 spells them:

1. **Find Z.** On the **training rows only**, for each target rule A -> b, the
   column Z (neither b's column nor an LHS column) whose strata put
   P(b | A, Z=z) at >= 0.95 or <= 0.05 for the largest share of region rows,
   counting only strata with >= 5 rows. Keep Z when that share is >= 0.8.
2. **Decompose the error** on B's model-setting pool into a within-stratum part
   and a mix part. P comes from the training rows, P-hat from the pool. The two
   parts add up to the whole gap exactly (:func:`decompose`), which is checked.
3. **Classify and report.** Each rule is "within", "mix" or "no Z". When the
   "mix" rules carry more than ``escalate_gap_share`` of B's weighted gap, the
   result says ``escalate``. Since 2026-10-28 that is a note beside the results,
   not a stop (gates are checks, not deciders): the entry point exits 0 and the
   batch pipeline goes on to D1-D3 and C.

The test split is never read here: the truth for this check is the 1,000-row
target t_k, and the weights are the rules' training-side region shares.
Nothing in this module is dataset-specific (§13 G1).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from .cards import Card, load_card
from .config import load_phase2_config, load_rules_config
from .data import DataError, read_table
from .itemize import Itemizer, item_column
from .paths import phase2_results_dir, runs_root
from .rules import Rule, region_mask
from .runs import write_json
from .score import ScoreError, load_rule_sets, markdown_table
from .vanilla import POOL, phase2_table_dir, training_csv

WITHIN = "within"
MIX = "mix"
NO_Z = "no Z"
ESCALATE_EXIT = 3                 # the exit code escalation had until 2026-10-28 (read in old job records)


class LeverError(ValueError):
    """The lever check cannot run."""


# ------------------------------------------------------- step 1: the lever column
def fixing_share(
    values: np.ndarray,
    consequent: np.ndarray,
    *,
    fix_high: float = 0.95,
    fix_low: float = 0.05,
    min_stratum_rows: int = 5,
) -> float:
    """Share of region rows that sit in a stratum where Z fixes the consequent.

    ``values`` and ``consequent`` are already restricted to the rule's region.
    A stratum counts only when it has at least ``min_stratum_rows`` rows and its
    consequent rate is at least ``fix_high`` or at most ``fix_low``.
    """
    if len(values) == 0:
        return 0.0
    grouped = pd.DataFrame({"v": values, "b": consequent}).groupby("v")["b"].agg(["mean", "size"])
    fixing = grouped[
        (grouped["size"] >= min_stratum_rows)
        & ((grouped["mean"] >= fix_high) | (grouped["mean"] <= fix_low))
    ]
    return float(fixing["size"].sum() / len(values))


def determining_column(
    items: pd.DataFrame,
    oh: pd.DataFrame,
    rule: Rule,
    columns,
    *,
    fix_high: float = 0.95,
    fix_low: float = 0.05,
    min_stratum_rows: int = 5,
    min_fixed_share: float = 0.8,
) -> dict:
    """§10.1 step 1 for one rule, on the training rows."""
    region = region_mask(oh, rule.lhs)
    consequent = oh[rule.rhs].to_numpy() if rule.rhs in oh else np.zeros(len(oh), bool)
    forbidden = {item_column(rule.rhs)} | {item_column(item) for item in rule.lhs}
    best_share, best_column = 0.0, None
    shares: dict[str, float] = {}
    for col in columns:
        if col in forbidden or col not in items.columns:
            continue
        share = fixing_share(
            items[col].to_numpy()[region],
            consequent[region],
            fix_high=fix_high,
            fix_low=fix_low,
            min_stratum_rows=min_stratum_rows,
        )
        shares[col] = share
        if share > best_share:
            best_share, best_column = share, col
    keep = best_column is not None and best_share >= min_fixed_share
    return {
        "rule": rule.name(),
        "rhs_column": item_column(rule.rhs),
        "region_rows_train": int(region.sum()),
        "best_column": best_column,
        "fixed_share": best_share,
        "Z": best_column if keep else None,
        "min_fixed_share": float(min_fixed_share),
        "fixed_share_by_column": shares,
    }


# ------------------------------------------------- step 2: the error decomposition
def region_gap(b_train: np.ndarray, b_pool: np.ndarray) -> dict:
    """``t``, ``c_hat`` and the gap for one rule, with no strata involved.

    Computed for every rule, including the ones with no lever column, so that
    the escalation share in step 3 is a share of the **whole** weighted gap.
    """
    if len(b_train) == 0 or len(b_pool) == 0:
        return {"t": None, "c_hat": None, "gap": None}
    t = float(np.mean(b_train))
    c_hat = float(np.mean(b_pool))
    return {"t": t, "c_hat": c_hat, "gap": c_hat - t}


def decompose(
    z_train: np.ndarray,
    b_train: np.ndarray,
    z_pool: np.ndarray,
    b_pool: np.ndarray,
) -> dict:
    """§10.1 step 2: split ``c_hat - t`` into a within-stratum and a mix part.

    All four arrays are restricted to the rule's region. The identity

        c_hat - t = sum_z P_hat(z) [P_hat(b|z) - P(b|z)]
                  + sum_z [P_hat(z) - P(z)] P(b|z)

    is exact, because ``t = sum_z P(z) P(b|z)`` on the training rows. A stratum
    that the training region never shows has no P(b|z); it is given the region's
    own ``t``, which cannot change either side of the identity (its P(z) is 0,
    so the value cancels between the two terms).
    """
    base = region_gap(b_train, b_pool)
    n_train, n_pool = len(z_train), len(z_pool)
    if base["gap"] is None:
        return {
            **base, "within": None, "mix": None, "strata": 0,
            "note": "empty region in the training rows or in the pool",
        }
    t = base["t"]
    train = pd.DataFrame({"v": z_train, "b": b_train}).groupby("v")["b"].agg(["mean", "size"])
    pool = pd.DataFrame({"v": z_pool, "b": b_pool}).groupby("v")["b"].agg(["mean", "size"])
    within = 0.0
    mix = 0.0
    for z in sorted(set(train.index) | set(pool.index), key=str):
        p_z = float(train.loc[z, "size"] / n_train) if z in train.index else 0.0
        p_b = float(train.loc[z, "mean"]) if z in train.index else t
        q_z = float(pool.loc[z, "size"] / n_pool) if z in pool.index else 0.0
        q_b = float(pool.loc[z, "mean"]) if z in pool.index else 0.0
        within += q_z * (q_b - p_b)
        mix += (q_z - p_z) * p_b
    return {
        **base,
        "within": float(within),
        "mix": float(mix),
        "strata": int(len(set(train.index) | set(pool.index))),
        "strata_train": int(len(train)),
        "strata_pool": int(len(pool)),
        "identity_error": float(abs(within + mix - base["gap"])),
    }


def classify(entry: dict) -> str:
    """§10.1 step 3 for one rule."""
    if entry.get("Z") is None:
        return NO_Z
    within, mix = entry.get("within"), entry.get("mix")
    if within is None or mix is None:
        return NO_Z
    return WITHIN if abs(within) >= abs(mix) else MIX


# ------------------------------------------------------------- the whole check
def lever_check(
    train: pd.DataFrame,
    pool: pd.DataFrame,
    rule_sets: dict,
    *,
    settings: dict,
) -> dict:
    """§10.1 for one seed: a pure function of the rows, the rules and the settings."""
    cfg = dict(settings)
    itemizer: Itemizer = rule_sets["itemizer"]
    vocabulary = rule_sets["vocabulary"]
    rules = rule_sets["groups"]["target"]
    if not rules:
        raise LeverError(
            "this seed has no target rules, so there is no lever to check: Gate 1 should "
            "have stopped the dataset (§4.7, §13 G9)"
        )

    oh_train = itemizer.onehot(train, vocabulary)
    oh_pool = itemizer.onehot(pool, vocabulary)
    items_train = itemizer.item_frame(train)
    items_pool = itemizer.item_frame(pool)

    per_rule: list[dict] = []
    for rule in rules:
        entry = determining_column(
            items_train,
            oh_train,
            rule,
            itemizer.cols,
            fix_high=cfg["fix_high"],
            fix_low=cfg["fix_low"],
            min_stratum_rows=cfg["min_stratum_rows"],
            min_fixed_share=cfg["min_fixed_share"],
        )
        entry.pop("fixed_share_by_column")         # kept out of the file: one line per rule
        region_train = region_mask(oh_train, rule.lhs)
        region_pool = region_mask(oh_pool, rule.lhs)
        b_train = (oh_train[rule.rhs].to_numpy() if rule.rhs in oh_train
                   else np.zeros(len(oh_train), bool))
        b_pool = (oh_pool[rule.rhs].to_numpy() if rule.rhs in oh_pool
                  else np.zeros(len(oh_pool), bool))
        column = entry["Z"] or entry["best_column"]
        entry.update(region_gap(b_train[region_train], b_pool[region_pool]))
        entry.setdefault("within", None)
        entry.setdefault("mix", None)
        if column is not None:
            entry.update(
                decompose(
                    items_train[column].to_numpy()[region_train],
                    b_train[region_train],
                    items_pool[column].to_numpy()[region_pool],
                    b_pool[region_pool],
                )
            )
        entry["decomposed_on"] = column
        entry["target_train"] = rule.stats.get("target")
        entry["region_rows_pool"] = int(region_pool.sum())
        entry["weight_train"] = (
            float(region_train.sum() / len(oh_train)) if len(oh_train) else None
        )
        entry["kind"] = classify(entry)
        per_rule.append(entry)

    weighted = [
        (entry["kind"], float(entry["weight_train"]) * abs(float(entry["gap"])))
        for entry in per_rule
        if entry.get("gap") is not None and entry.get("weight_train") is not None
    ]
    total_gap = float(sum(value for _, value in weighted))
    by_kind = {
        kind: float(sum(value for k, value in weighted if k == kind))
        for kind in (WITHIN, MIX, NO_Z)
    }
    shares = {
        kind: (by_kind[kind] / total_gap if total_gap > 0 else None) for kind in by_kind
    }
    mix_share = shares[MIX]
    escalate = mix_share is not None and mix_share > float(cfg["escalate_gap_share"])
    counts = {kind: sum(1 for entry in per_rule if entry["kind"] == kind)
              for kind in (WITHIN, MIX, NO_Z)}
    identity = [entry.get("identity_error") for entry in per_rule
                if entry.get("identity_error") is not None]
    return {
        "n_target_rules": len(rules),
        "counts": counts,
        "weighted_gap_total": total_gap,
        "weighted_gap_by_kind": by_kind,
        "gap_share_by_kind": shares,
        "escalate": bool(escalate),
        "escalate_gap_share": float(cfg["escalate_gap_share"]),
        "max_identity_error": max(identity) if identity else None,
        "settings": cfg,
        "per_rule": per_rule,
    }


# --------------------------------------------------------------- the entry point
def pool_table(card: Card, seed: int, *, smoke: bool = False,
               pool_path: Path | None = None) -> tuple[pd.DataFrame, Path]:
    """B's model-setting pool for one seed (§10.2)."""
    path = Path(pool_path) if pool_path else phase2_table_dir(card, seed, POOL, smoke=smoke) / "samples.csv"
    if not path.exists():
        raise DataError(
            f"no pool at {path}; sample B in the model setting first "
            f"(`python -m assoc.sample --dataset {card.name} --seed {seed} --stage B "
            f"--setting model --n 30000 --out <pool folder>`)"
        )
    return read_table(path, card), path


def to_markdown(card: Card, result: dict) -> str:
    lines = [
        f"# Lever check: {card.name}",
        "",
        f"**{'ESCALATE: stop and ask the user' if result['escalate'] else 'No escalation'}**",
        "",
        "Protocol §10.1. Z is found on the **training rows only**; the gap is decomposed on",
        "B's model-setting pool. The weights are the rules' training-side region shares, and",
        "the truth is the 1,000-row target t_k: the test split is not read here.",
        "",
        "A rule is `mix` when the mix term is larger in absolute value than the within-stratum",
        "term. If `mix` rules carry more than "
        f"{result['escalate_gap_share']:.0%} of the weighted gap, pairs on the consequent",
        "column cannot fix the rule and the method has to be adapted with the user",
        "(`research_spec.md` §6.1).",
        "",
        "## Per seed",
        "",
        markdown_table(
            [
                {
                    "seed": seed,
                    "target rules": entry["n_target_rules"],
                    "within": entry["counts"][WITHIN],
                    "mix": entry["counts"][MIX],
                    "no Z": entry["counts"][NO_Z],
                    "mix share of gap": entry["gap_share_by_kind"][MIX],
                    "within share": entry["gap_share_by_kind"][WITHIN],
                    "no-Z share": entry["gap_share_by_kind"][NO_Z],
                    "escalate": entry["escalate"],
                }
                for seed, entry in sorted(result["seeds"].items())
            ]
        ),
        "",
        "## Inputs",
        "",
    ]
    for seed, entry in sorted(result["seeds"].items()):
        lines.append(f"- seed {seed}: pool `{entry['pool']}`, rules `{entry['rules_folder']}`")
    lines += ["", "## Rules whose error is mainly the mix", ""]
    rows = []
    for seed, entry in sorted(result["seeds"].items()):
        for rule in entry["per_rule"]:
            if rule["kind"] != MIX:
                continue
            rows.append(
                {
                    "seed": seed,
                    "rule": rule["rule"],
                    "Z": rule["Z"],
                    "fixed share": rule["fixed_share"],
                    "t": rule["t"],
                    "pool conf": rule["c_hat"],
                    "gap": rule["gap"],
                    "within": rule["within"],
                    "mix": rule["mix"],
                }
            )
    lines += [markdown_table(rows[:50]), ""]
    if len(rows) > 50:
        lines += [f"({len(rows)} such rules in all; the full list is in `lever_check.json`.)", ""]
    return "\n".join(lines) + "\n"


def run(
    card: Card,
    seeds=(0, 1, 2),
    *,
    smoke: bool = False,
    rules_root: Path | None = None,
    pool_paths: dict | None = None,
    config_path: Path | None = None,
    out_dir: Path | None = None,
) -> dict:
    phase2 = load_phase2_config(config_path)
    settings = dict(phase2["lever_check"])
    rules_cfg = load_rules_config()
    per_seed: dict[int, dict] = {}
    for seed in [int(s) for s in seeds]:
        rule_sets = load_rule_sets(card, seed, rules_root=rules_root, smoke=smoke)
        train_path = training_csv(card, seed, smoke=smoke)
        if not train_path.exists():
            raise DataError(f"no training rows at {train_path}")
        train = read_table(train_path, card)
        pool, pool_path = pool_table(
            card, seed, smoke=smoke,
            pool_path=(pool_paths or {}).get(seed) or (pool_paths or {}).get(str(seed)),
        )
        entry = lever_check(train, pool, rule_sets, settings=settings)
        entry.update(
            seed=seed,
            pool=str(pool_path),
            pool_rows=int(len(pool)),
            train_rows=int(len(train)),
            rules_folder=str(rule_sets["folder"]),
        )
        per_seed[seed] = entry
        print(
            f"[lever] {card.name} s{seed}: {entry['counts'][WITHIN]} within, "
            f"{entry['counts'][MIX]} mix, {entry['counts'][NO_Z]} no Z; "
            f"mix carries {entry['gap_share_by_kind'][MIX]} of the weighted gap"
        )

    escalate = any(entry["escalate"] for entry in per_seed.values())
    result = {
        "dataset": card.name,
        "card_sha256": card.sha256,
        "seeds": per_seed,
        "escalate": bool(escalate),
        "escalate_gap_share": float(settings["escalate_gap_share"]),
        "settings": settings,
        "rules_config": rules_cfg.get("metrics"),
        "label": "SMOKE" if smoke else "ACTUAL (CPU, on B's pool)",
    }

    folder = Path(out_dir) if out_dir else phase2_results_dir(card, smoke=smoke)
    folder.mkdir(parents=True, exist_ok=True)
    write_json(folder / "lever_check.json", result)
    (folder / "lever_check.md").write_text(to_markdown(card, result))
    print(f"[lever] {'ESCALATE' if escalate else 'no escalation'} -> {folder / 'lever_check.md'}")
    if escalate:
        print(
            "[lever] rules whose error is mainly the mix carry most of B's gap. "
            "Phase 2 stops here: adapting the method is a research decision "
            "(protocol §10.1 step 3, research_spec.md §6.1).",
            file=sys.stderr,
        )
    return result


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="The lever check (protocol §10.1).")
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2])
    parser.add_argument("--rules", default=None)
    parser.add_argument("--pool", default=None, help="pool CSV for a single seed")
    parser.add_argument("--config", default=None)
    parser.add_argument("--out", default=None)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args(argv)

    card = load_card(args.dataset)
    pool_paths = None
    if args.pool:
        if len(args.seeds) != 1:
            print("[FAIL] --pool takes one --seeds value", file=sys.stderr)
            return 1
        pool_paths = {int(args.seeds[0]): Path(args.pool)}
    try:
        result = run(
            card,
            args.seeds,
            smoke=args.smoke,
            rules_root=Path(args.rules) if args.rules else None,
            pool_paths=pool_paths,
            config_path=Path(args.config) if args.config else None,
            out_dir=Path(args.out) if args.out else None,
        )
    except (LeverError, ScoreError, DataError) as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 1
    if result["escalate"]:
        print("[note] GATE NOTE: the lever check escalates (mix share above the threshold). "
              "Noted, not blocking: D1-D3 and C still run.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
