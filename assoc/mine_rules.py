"""Entry point: mine and freeze one dataset's rule sets (protocol §4, §13 G4).

    python -m assoc.mine_rules --dataset <name> [--seeds 0 1 2]

Reads only the prepared training rows (never the test split, CLAUDE.md) and
writes, per seed, protocol §4.6's four files:

    bins.json       the frozen itemizer, including the S14 columns left out
    rules.json      every validated rule with its statistics and group
    forbidden.json  the confirmed forbidden pairs
    summary.json    all counts, the §4.8 regression row and Gate 1 (S29)

They are written under ``runs/<d>/rules/s{s}/`` with ``manifest.json`` and
``DONE``, and copied to the committed ``results/ar/<d>/rules/s{s}/`` for a
CONFIRMED card. A DRAFT card needs ``--smoke`` and stays under
``runs/<d>/smoke/`` (§13 G10).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .cards import Card, load_card
from .config import load_rules_config, rules_path
from .data import DataError, read_table
from .itemize import item_column
from .paths import results_root, runs_root
from .prepare_data import data_dir
from .rules import build_rule_sets, gate1
from .runs import RunRecorder, is_done, seed_all, write_json

DEFAULT_SEEDS = (0, 1, 2)
OUTPUT_FILES = ("bins.json", "rules.json", "forbidden.json", "summary.json")


def rules_dir(card: Card, seed: int, *, smoke: bool) -> Path:
    base = runs_root() / card.name
    base = base / "smoke" / "rules" if smoke else base / "rules"
    return base / f"s{seed}"


def committed_dir(card: Card, seed: int) -> Path:
    return results_root() / card.name / "rules" / f"s{seed}"


def _summary(rule_sets: dict, card: Card, seed: int, cfg: dict, train_rows: int,
             mining_rows: int, validation_rows: int) -> dict:
    soft_all = rule_sets["soft_all"]
    soft = rule_sets["soft"]
    targets = [r.stats["target"] for r in soft_all]
    gate = gate1(rule_sets, **(cfg.get("gate1") or {}))
    itz = rule_sets["itemizer"]

    def columns_of(rules):
        out: dict[str, int] = {}
        for r in rules:
            col = item_column(r.rhs)
            out[col] = out.get(col, 0) + 1
        return dict(sorted(out.items()))

    return {
        "dataset": card.name,
        "seed": seed,
        "card_status": card.status,
        "card_sha256": card.sha256,
        "rows": {"train": train_rows, "mining": mining_rows, "validation": validation_rows},
        "transaction_columns": list(itz.cols),
        "near_constant_excluded": itz.near_constant,
        "vocabulary_size": len(rule_sets["vocab"]),
        "counts": {
            "candidates": rule_sets["n_candidates"],
            "validated": len(rule_sets["validated"]),
            "hard": len(rule_sets["hard"]),
            "soft": len(soft_all),
            "soft_after_duplicate_removal": len(soft),
            "target": len(rule_sets["target"]),
            "heldout": len(rule_sets["heldout"]),
            "forbidden": len(rule_sets["forbidden"]),
        },
        "consequent_columns": {
            "target": columns_of(rule_sets["target"]),
            "heldout": columns_of(rule_sets["heldout"]),
        },
        "soft_target_range": (
            [min(targets), max(targets)] if targets else [None, None]
        ),
        "gate1": gate,
        "settings": cfg,
    }


def mine(
    card: Card,
    seeds=DEFAULT_SEEDS,
    *,
    smoke: bool = False,
    force: bool = False,
    config_path: str | Path | None = None,
) -> dict:
    """Mine the rule sets for every seed. Returns ``{seed: summary}``."""
    if not card.is_confirmed and not smoke:
        raise DataError(
            f"card {card.path} has status {card.status}; a DRAFT card is for profiling and "
            f"smoke tests only (§13 G10). Re-run with --smoke, or confirm the card."
        )
    cfg = load_rules_config(config_path)
    data = data_dir(card, smoke=smoke)
    if not (data / "DONE").exists():
        raise DataError(
            f"no prepared data at {data}; run `python -m assoc.prepare_data --dataset {card.name}"
            f"{' --smoke' if smoke else ''}` first"
        )

    out: dict[int, dict] = {}
    for seed in [int(s) for s in seeds]:
        run_dir = rules_dir(card, seed, smoke=smoke)
        if is_done(run_dir) and not force:
            print(f"[skip] {run_dir} already has DONE; nothing recomputed (CLAUDE.md).")
            out[seed] = json.loads((run_dir / "summary.json").read_text())
            continue

        seeded = seed_all(seed)
        recorder = RunRecorder(
            run_dir,
            card=card,
            config={"seed": seed, "smoke": smoke, "card": str(card.path),
                    "rules_config": str(config_path or rules_path()), "settings": cfg},
            seeds={"seed_all": seeded, "rule_seed": seed},
            force=True,
        )

        seed_data = data / f"s{seed}"
        train_path = seed_data / f"{card.name}_n{card.n_train}_s{seed}.csv"
        mine_idx_path = seed_data / "mine_idx.json"
        val_idx_path = seed_data / "val_idx.json"
        for path in (train_path, mine_idx_path, val_idx_path):
            recorder.add_input(path)

        train = read_table(train_path, card)
        mine_idx = json.loads(mine_idx_path.read_text())
        val_idx = json.loads(val_idx_path.read_text())
        mining = train.iloc[mine_idx].reset_index(drop=True)
        validation = train.iloc[val_idx].reset_index(drop=True)

        rule_sets = build_rule_sets(
            train,
            mining,
            validation,
            numeric_cols=card.numeric,
            target_column=card.target,
            exclude=card.transaction_exclude,
            settings=cfg,
            seed=seed,
        )
        summary = _summary(
            rule_sets, card, seed, cfg, len(train), len(mining), len(validation)
        )

        write_json(run_dir / "bins.json", rule_sets["itemizer"].to_spec())
        write_json(
            run_dir / "rules.json",
            {
                "dataset": card.name,
                "seed": seed,
                "vocabulary": rule_sets["vocab"],
                "rules": [r.to_json() for r in rule_sets["validated"]],
                "soft_after_duplicate_removal": [r.name() for r in rule_sets["soft"]],
                "target": [r.name() for r in rule_sets["target"]],
                "heldout": [r.name() for r in rule_sets["heldout"]],
                "hard": [r.name() for r in rule_sets["hard"]],
            },
        )
        write_json(run_dir / "forbidden.json", {"pairs": rule_sets["forbidden"]})
        write_json(run_dir / "summary.json", summary)
        for name in OUTPUT_FILES:
            recorder.add_output(run_dir / name, rows=None)
        recorder.note("rules", {"label": "SMOKE" if smoke else "ACTUAL (rule mining)",
                                "counts": summary["counts"], "gate1": summary["gate1"]})
        recorder.finish()

        if not smoke:
            dest = committed_dir(card, seed)
            dest.mkdir(parents=True, exist_ok=True)
            for name in OUTPUT_FILES:
                (dest / name).write_text((run_dir / name).read_text())

        counts = summary["counts"]
        print(
            f"[ok] {card.name} seed {seed}: "
            + ", ".join(f"{k}={v}" for k, v in counts.items())
            + f", gate1={summary['gate1']['count']} "
            + ("PASS" if summary["gate1"]["passes"] else "FAIL")
        )
        out[seed] = summary
    return out


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Mine a dataset's rule sets from its card.")
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--seeds", type=int, nargs="+", default=list(DEFAULT_SEEDS))
    parser.add_argument("--smoke", action="store_true", help="allow a DRAFT card; write under runs/<d>/smoke/")
    parser.add_argument("--force", action="store_true", help="recompute even if DONE exists")
    parser.add_argument("--config", default=None, help="rule settings (default: configs/ar/rules.yaml)")
    args = parser.parse_args(argv)

    card = load_card(args.dataset)
    try:
        summaries = mine(card, args.seeds, smoke=args.smoke, force=args.force, config_path=args.config)
    except DataError as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 1
    failed = [s for s, summary in summaries.items() if not summary["gate1"]["passes"]]
    if failed:
        print(f"[gate1] GATE NOTE: below the threshold for seeds {failed} (S29). "
              f"Recorded as a note; the dataset still runs.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
