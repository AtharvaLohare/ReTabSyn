"""D1, D2 and D3: the training-free baselines (protocol §10.3-§10.5, §7.5).

    python -m assoc.posthoc --dataset <d> --seed <s>

All three start from the same 30,000-row model-setting pool of B (§10.2) and
produce one 10,000-row table each, so they are scored by exactly the same code
as A, B and C:

* **D1, the hard filter.** Drop every row that contains a forbidden pair or
  breaks a hard rule whose target is 1.0, then take the first 10,000 kept rows.
  Some zero-exception hard rules are soft in the test split, so D1 removes some
  legitimate rows (`status.md` §2.1); that is the baseline, not a defect.
* **Raking (§10.4).** Weights that make each target rule's weighted confidence
  equal its 1,000-row target t_k. This is the same raking C uses for its
  lambdas, so D2/D3 and C apply the same correction -- after sampling, and in
  the model.
* **D2, rejection sampling.** Keep row i with probability w_i / max w.
* **D3, importance resampling.** Draw 10,000 rows with replacement, P(i) ∝ w_i.

Each folder carries ``samples.csv``, ``order.csv`` (the pool's generation order
for the rows that were kept, so §7.6 still works), ``sample_stats.json``,
``efficiency.json`` (§7.5), ``manifest.json`` and ``DONE``.

The targets are the frozen t_k from the committed rule sets; the test split is
never read here. Nothing is dataset-specific (§13 G1).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from .baselines import efficiency, hard_filter_mask, importance_resample, rake, rejection_sample
from .cards import Card, load_card
from .config import load_phase2_config, load_rules_config
from .data import DataError, read_table
from .paths import phase2_results_dir
from .rules import region_mask
from .runs import RunRecorder, is_done, seed_all, write_json
from .sample import sampling_seed
from .score import ScoreError, load_rule_sets, markdown_table
from .vanilla import D1, D2, D3, POOL, phase2_dir, phase2_table_dir

TABLES = (D1, D2, D3)


class PosthocError(ValueError):
    """A post-hoc baseline cannot be built as the protocol specifies."""


# ------------------------------------------------------------------ the pool
def read_pool(card: Card, seed: int, *, smoke: bool = False,
              pool_dir: Path | None = None) -> tuple[pd.DataFrame, pd.DataFrame | None, dict, Path]:
    """``(pool, orders, pool_stats, folder)`` for one seed (§10.2)."""
    folder = Path(pool_dir) if pool_dir else phase2_table_dir(card, seed, POOL, smoke=smoke)
    samples = folder / "samples.csv"
    if not samples.exists():
        raise DataError(
            f"no pool at {samples}; sample B in the model setting first "
            f"(`python -m assoc.sample --dataset {card.name} --seed {seed} --stage B "
            f"--setting model --n 30000 --out {folder}`)"
        )
    pool = read_table(samples, card)
    order_path = folder / "order.csv"
    orders = pd.read_csv(order_path) if order_path.exists() else None
    stats_path = folder / "sample_stats.json"
    stats = json.loads(stats_path.read_text()) if stats_path.exists() else {}
    return pool, orders, stats, folder


def _targets(rules) -> np.ndarray:
    missing = [r.name() for r in rules if r.stats.get("target") is None]
    if missing:
        raise PosthocError(f"rules without a frozen target t_k: {missing}")
    return np.array([float(r.stats["target"]) for r in rules], dtype=float)


# ------------------------------------------------------------- the three tables
def build_tables(
    pool: pd.DataFrame,
    rule_sets: dict,
    *,
    rows: int,
    rake_settings: dict,
    rng: np.random.Generator,
) -> dict:
    """D1, D2 and D3 from one pool: row indices, weights and §7.5 efficiency.

    A pure function of the pool, the rules and the settings, so the raking
    invariant can be tested directly.
    """
    itemizer = rule_sets["itemizer"]
    oh = itemizer.onehot(pool, rule_sets["vocabulary"])
    target_rules = rule_sets["groups"]["target"]
    hard_rules = rule_sets["groups"]["hard"]
    targets = _targets(target_rules)

    keep = hard_filter_mask(oh, rule_sets["forbidden"], hard_rules)
    kept = np.flatnonzero(keep)
    d1_index = kept[:rows]

    weights, lambdas, stuck = rake(
        oh, target_rules, targets,
        iters=int(rake_settings.get("iters", 200)),
        tol=float(rake_settings.get("tol", 1e-4)),
    )
    reached = raking_deviations(oh, target_rules, targets, weights)

    d2_index, acceptance = rejection_sample(weights, rows, rng)
    d3_index, duplicate_share = importance_resample(weights, rows, rng)

    return {
        "pool_rows": int(len(pool)),
        "rows_requested": int(rows),
        "weights": weights,
        "lambdas": lambdas,
        "stuck": stuck,
        "raking": reached,
        "tables": {
            D1: {
                "index": d1_index,
                "efficiency": efficiency(keep_mask=keep),
                "note": "the first kept rows of the pool, in pool order (§10.3)",
            },
            D2: {
                "index": d2_index,
                "efficiency": efficiency(
                    weights=weights, acceptance=acceptance,
                    rules_stuck=int(stuck.sum()),
                ),
                "note": "accepted with probability w_i / max w (§10.5)",
            },
            D3: {
                "index": d3_index,
                "efficiency": efficiency(
                    weights=weights, duplicate_share=duplicate_share,
                    rules_stuck=int(stuck.sum()),
                ),
                "note": "drawn with replacement, P(i) proportional to w_i (§10.5)",
            },
        },
    }


def raking_deviations(oh: pd.DataFrame, rules, targets, weights) -> dict:
    """Per rule: the weighted confidence raking reached, and its distance to t_k."""
    per_rule = []
    for rule, target in zip(rules, targets):
        a = region_mask(oh, rule.lhs)
        b = oh[rule.rhs].to_numpy() if rule.rhs in oh else np.zeros(len(oh), bool)
        wa = float(weights[a].sum())
        w1 = float(weights[a & b].sum())
        w0 = wa - w1
        empty = wa == 0 or w1 == 0 or w0 == 0
        reached = (w1 / wa) if wa > 0 else None
        per_rule.append(
            {
                "rule": rule.name(),
                "target": float(target),
                "weighted_confidence": reached,
                "deviation": None if reached is None else abs(reached - float(target)),
                "region_rows": int(a.sum()),
                "rows_with_consequent": int((a & b).sum()),
                "stuck": bool(empty),
            }
        )
    movable = [entry["deviation"] for entry in per_rule
               if not entry["stuck"] and entry["deviation"] is not None]
    return {
        "per_rule": per_rule,
        "n_rules": len(per_rule),
        "n_stuck": sum(1 for entry in per_rule if entry["stuck"]),
        "max_deviation_not_stuck": max(movable) if movable else None,
    }


# ------------------------------------------------------------------- the writer
def write_table(
    folder: Path,
    *,
    card: Card,
    seed: int,
    name: str,
    pool: pd.DataFrame,
    orders: pd.DataFrame | None,
    index: np.ndarray,
    built: dict,
    pool_stats: dict,
    pool_folder: Path,
    config: dict,
    seeds: dict,
    smoke: bool,
) -> dict:
    """Write one D folder: the rows, the order rows, the stats and the manifest."""
    entry = built["tables"][name]
    table = pool.iloc[index].reset_index(drop=True)
    recorder = RunRecorder(
        folder,
        card=card,
        config={**config, "table": name, "note": entry["note"]},
        seeds=seeds,
        force=True,                                   # the caller already honoured DONE
    )
    recorder.add_input(pool_folder / "samples.csv")
    samples_path = folder / "samples.csv"
    table.to_csv(samples_path, index=False)
    if orders is not None and len(orders) == len(pool):
        orders.iloc[index].reset_index(drop=True).to_csv(folder / "order.csv", index=False)

    stats = {
        "dataset": card.name,
        "seed": int(seed),
        "stage": name,
        "setting": "model",
        "label": "SMOKE" if smoke else "ACTUAL (post-hoc baseline on B's pool)",
        "rows": int(len(table)),
        "requested_rows": int(built["rows_requested"]),
        "short": bool(len(table) < built["rows_requested"]),
        "derived_from_pool": str(pool_folder),
        "pool_rows": int(built["pool_rows"]),
        # §7.6: these rows are the pool's rows, so the pool's sampling diagnostics
        # describe them. No new text was generated here.
        "parse_failure_rate": pool_stats.get("parse_failure_rate"),
        "sequences_generated": pool_stats.get("sequences_generated"),
        "failures": pool_stats.get("failures"),
        "generation_config": pool_stats.get("generation_config"),
        "sampling_seed": pool_stats.get("sampling_seed"),
        "augmented_frame": pool_stats.get("augmented_frame"),
        "valid_rows": int(len(table)),
        "efficiency": entry["efficiency"],
        "note": entry["note"],
    }
    write_json(folder / "sample_stats.json", stats)
    write_json(
        folder / "efficiency.json",
        {
            "dataset": card.name,
            "seed": int(seed),
            "table": name,
            "efficiency": entry["efficiency"],
            "raking": None if name == D1 else built["raking"],
            "rows": int(len(table)),
            "pool_rows": int(built["pool_rows"]),
        },
    )
    recorder.add_output(samples_path, rows=len(table))
    if (folder / "order.csv").exists():
        recorder.add_output(folder / "order.csv")
    recorder.add_output(folder / "sample_stats.json", rows=None)
    recorder.add_output(folder / "efficiency.json", rows=None)
    recorder.note("efficiency", entry["efficiency"])
    recorder.note("rows", int(len(table)))
    recorder.finish()
    print(f"[ok] {name}: {len(table)} rows -> {folder}")
    return stats


def summary_rows(result: dict) -> list[dict]:
    rows = []
    for seed in sorted(result["seeds"]):
        entry = result["seeds"][seed]
        for name in TABLES:
            table = entry["tables"][name]
            rows.append(
                {
                    "seed": seed,
                    "table": name,
                    "rows": table["rows"],
                    "short": table["short"],
                    **{k: v for k, v in table["efficiency"].items()},
                }
            )
    return rows


def to_markdown(card: Card, result: dict) -> str:
    rake_rows = [
        {
            "seed": seed,
            "target rules": entry["raking"]["n_rules"],
            "stuck": entry["raking"]["n_stuck"],
            "max deviation (not stuck)": entry["raking"]["max_deviation_not_stuck"],
            "tolerance": entry["rake_tol"],
        }
        for seed, entry in sorted(result["seeds"].items())
    ]
    return "\n".join(
        [
            f"# Post-hoc baselines D1, D2, D3: {card.name}",
            "",
            "Protocol §10.3-§10.5, with the §7.5 efficiency metrics. Every table is built from",
            "that seed's 30,000-row model-setting pool of B and has at most 10,000 rows (S44).",
            "",
            "Label: **ACTUAL** (our own code on B's samples; the rows themselves come from B).",
            "",
            "## Efficiency (§7.5)",
            "",
            markdown_table(summary_rows(result)),
            "",
            "## Raking (§10.4)",
            "",
            "A rule is *stuck* when its region in the pool has no rows with the consequent, or",
            "none without it: raking cannot create rows that were never generated. Every rule",
            "that is not stuck must end within the tolerance of its 1,000-row target.",
            "",
            markdown_table(rake_rows),
            "",
        ]
    ) + "\n"


# --------------------------------------------------------------- the entry point
def run(
    card: Card,
    seed: int,
    *,
    smoke: bool = False,
    force: bool = False,
    rules_root: Path | None = None,
    pool_dir: Path | None = None,
    out_dir: Path | None = None,
    config_path: Path | None = None,
    rows: int | None = None,
) -> dict:
    phase2 = load_phase2_config(config_path)
    rules_cfg = load_rules_config()
    rows = int(rows if rows is not None else phase2["baselines"]["rows"])
    seed = int(seed)

    rule_sets = load_rule_sets(card, seed, rules_root=rules_root, smoke=smoke)
    pool, orders, pool_stats, pool_folder = read_pool(card, seed, smoke=smoke, pool_dir=pool_dir)

    # One fixed seed per (data seed, table family), as S45 does for the sampler.
    seed_value = sampling_seed(seed, "posthoc", "model")
    seeded = seed_all(seed_value)
    rng = np.random.default_rng(seed_value)

    built = build_tables(
        pool, rule_sets,
        rows=rows, rake_settings=rules_cfg["rake"], rng=rng,
    )
    deviation = built["raking"]["max_deviation_not_stuck"]
    print(
        f"[rake] {built['raking']['n_rules']} target rules, {built['raking']['n_stuck']} stuck, "
        f"largest deviation among the rest: {deviation}"
    )

    base = Path(out_dir) if out_dir else phase2_dir(card, seed, smoke=smoke)
    tables: dict[str, dict] = {}
    for name in TABLES:
        folder = base / name
        if is_done(folder) and not force:
            print(f"[skip] {folder} already has DONE; nothing recomputed (CLAUDE.md).")
            tables[name] = json.loads((folder / "sample_stats.json").read_text())
            continue
        tables[name] = write_table(
            folder,
            card=card, seed=seed, name=name, pool=pool, orders=orders,
            index=built["tables"][name]["index"], built=built,
            pool_stats=pool_stats, pool_folder=pool_folder,
            config={
                "seed": seed, "rows": rows, "smoke": smoke,
                "pool": str(pool_folder), "rules_folder": str(rule_sets["folder"]),
                "rake": rules_cfg["rake"],
            },
            seeds={"seed_all": seeded, "posthoc_seed": seed_value, "data_seed": seed},
            smoke=smoke,
        )

    return {
        "dataset": card.name,
        "seed": seed,
        "rows": rows,
        "pool": str(pool_folder),
        "pool_rows": int(len(pool)),
        "rules_folder": str(rule_sets["folder"]),
        "posthoc_seed": seed_value,
        "raking": built["raking"],
        "rake_tol": float(rules_cfg["rake"]["tol"]),
        "lambdas": [float(v) for v in built["lambdas"]],
        "stuck": [bool(v) for v in built["stuck"]],
        "tables": {
            name: {
                "folder": str(base / name),
                "rows": int(tables[name]["rows"]),
                "short": bool(tables[name]["short"]),
                "efficiency": built["tables"][name]["efficiency"],
            }
            for name in TABLES
        },
    }


def commit(card: Card, result: dict, *, smoke: bool = False) -> Path:
    """Write the committed efficiency table (§7.5); the smoke tree for a smoke run."""
    folder = phase2_results_dir(card, smoke=smoke)
    folder.mkdir(parents=True, exist_ok=True)
    write_json(folder / "posthoc.json", result)
    pd.DataFrame(summary_rows(result)).to_csv(folder / "posthoc_efficiency.csv", index=False)
    (folder / "posthoc.md").write_text(to_markdown(card, result))
    print(f"[ok] committed {folder}")
    return folder


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Build D1, D2 and D3 (protocol §10.3-§10.5).")
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--seed", type=int, nargs="+", required=True)
    parser.add_argument("--rows", type=int, default=None)
    parser.add_argument("--rules", default=None)
    parser.add_argument("--pool", default=None, help="pool folder (default: the run layout)")
    parser.add_argument("--out", default=None, help="where D1/D2/D3 are written")
    parser.add_argument("--config", default=None)
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--commit", action="store_true",
                        help="also write results/ar/<d>/phase2/posthoc.*")
    args = parser.parse_args(argv)

    card = load_card(args.dataset)
    try:
        per_seed = {}
        for seed in args.seed:
            per_seed[seed] = run(
                card,
                seed,
                smoke=args.smoke,
                force=args.force,
                rules_root=Path(args.rules) if args.rules else None,
                pool_dir=Path(args.pool) if args.pool else None,
                out_dir=Path(args.out) if args.out else None,
                config_path=Path(args.config) if args.config else None,
                rows=args.rows,
            )
        if args.commit and not args.smoke:
            commit(card, {"dataset": card.name, "card_sha256": card.sha256, "seeds": per_seed},
                   smoke=args.smoke)
    except (PosthocError, ScoreError, DataError) as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
