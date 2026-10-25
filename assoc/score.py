"""Entry point: score one table against the test split (protocol §7.1-§7.6).

    python -m assoc.score --dataset <d> --seed <s> --floor
    python -m assoc.score --dataset <d> --seed <s> --stage A --setting model
    python -m assoc.score --dataset <d> --seed <s> --table <csv> --label <name>

This is the **only** module that may read the test split (CLAUDE.md): rule
selection, targets, tuning and pair building never do.

What it computes, per table:

* §7.1 association metrics for the target, held-out and hard rule sets, with a
  per-rule table (the test-split truth next to the table's own confidence);
* §7.2 the forbidden-pair violation rate, next to the real test rate;
* §7.3 utility for the card's target type, and the real-data reference;
* §7.4 DCR and exact copies, with the holdout and SMOTE references;
* §7.6 the parse-failure rate and the column-order diagnostics.

``--floor`` scores the seed's 1,000 real training rows, which is both the floor
of §7.1 and the real-data reference of §7.3.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from .augment import DYNAMIC_N_AUG, augmented_frame, vanilla_training_frame
from .cards import Card, load_card
from .config import load_rules_config
from .data import DataError, read_table
from .itemize import Itemizer, item_column
from .metrics import calibration_metrics, forbidden_violation_rate
from .mine_rules import committed_dir, rules_dir
from .paths import results_root
from .privacy import score_privacy
from .prepare_data import data_dir
from .rules import Rule, counts, region_mask
from .runs import RunRecorder, is_done, write_json
from .utility import score_utility
from .vanilla import samples_dir, scores_dir, training_csv

GROUPS = ("target", "heldout", "hard")
FLOOR_LABEL = "floor_and_real"


class ScoreError(ValueError):
    """The scorer cannot run as the protocol specifies."""


# ------------------------------------------------------------- frozen rule sets
def load_rule_sets(card: Card, seed: int, *, rules_root: Path | None = None,
                   smoke: bool = False) -> dict:
    """Read the frozen ``bins.json`` / ``rules.json`` / ``forbidden.json`` of one seed."""
    if rules_root is not None:
        folder = Path(rules_root)
    else:
        folder = committed_dir(card, seed)
        if not (folder / "rules.json").exists():
            folder = rules_dir(card, seed, smoke=smoke)
    needed = ("bins.json", "rules.json", "forbidden.json")
    missing = [name for name in needed if not (folder / name).exists()]
    if missing:
        raise ScoreError(
            f"{folder} is missing {missing}; run "
            f"`python -m assoc.mine_rules --dataset {card.name}` first"
        )
    bins = json.loads((folder / "bins.json").read_text())
    rules = json.loads((folder / "rules.json").read_text())
    forbidden = json.loads((folder / "forbidden.json").read_text())

    by_name = {entry["name"]: Rule.from_json(entry) for entry in rules["rules"]}
    groups = {}
    for group in GROUPS:
        names = rules[group]
        unknown = [n for n in names if n not in by_name]
        if unknown:
            raise ScoreError(f"{folder}/rules.json lists unknown rules in {group!r}: {unknown}")
        groups[group] = [by_name[n] for n in names]
    return {
        "folder": folder,
        "itemizer": Itemizer.from_spec(bins),
        "vocabulary": list(rules["vocabulary"]),
        "groups": groups,
        "forbidden": forbidden["pairs"],
    }


# ------------------------------------------------------------- §7.1 per rule
def rule_table(oh: pd.DataFrame, rules) -> pd.DataFrame:
    """Per rule: region size, consequent count, confidence, region share, base rate.

    The column names ``nA``, ``conf``, ``suppA`` and ``base`` are the ones
    ``metrics.calibration_metrics`` reads.
    """
    rows = []
    for rule in rules:
        nA, nAb, nB, n = counts(oh, rule.lhs, rule.rhs)
        rows.append(
            {
                "rule": rule.name(),
                "nA": nA,
                "nAb": nAb,
                "nb": nB,
                "n": n,
                "conf": (nAb / nA if nA else np.nan),
                "suppA": (nA / n if n else np.nan),
                "base": (nB / n if n else np.nan),
            }
        )
    return pd.DataFrame(
        rows, columns=["rule", "nA", "nAb", "nb", "n", "conf", "suppA", "base"]
    )


def _per_rule_records(real: pd.DataFrame, syn: pd.DataFrame, rules) -> list[dict]:
    out = []
    for i, rule in enumerate(rules):
        r, s = real.iloc[i], syn.iloc[i]
        out.append(
            {
                "rule": rule.name(),
                "rhs_column": item_column(rule.rhs),
                "target_train": rule.stats.get("target"),
                "test": {"nA": int(r.nA), "nAb": int(r.nAb), "conf": _plain(r.conf),
                         "w": _plain(r.suppA), "base": _plain(r.base)},
                "table": {"nA": int(s.nA), "nAb": int(s.nAb), "conf": _plain(s.conf)},
            }
        )
    return out


def _plain(value):
    if value is None:
        return None
    value = float(value)
    return None if np.isnan(value) else value


# ------------------------------------------------------- §7.6 column order
def order_positions(orders: pd.DataFrame, columns) -> pd.DataFrame:
    """Position of every column in each row's generation order (NaN if absent)."""
    position = pd.DataFrame(
        np.nan, index=orders.index, columns=list(columns), dtype=float
    )
    for slot, name in enumerate(orders.columns):
        written = orders[name]
        for col in columns:
            mask = (written == col).to_numpy()
            if mask.any():
                position.loc[mask, col] = float(slot)
    return position


def order_diagnostics(
    position: pd.DataFrame, oh: pd.DataFrame, real: pd.DataFrame, syn: pd.DataFrame, rules
) -> dict:
    """§7.6: per rule, the share of region rows whose consequent came last, and the
    calibration error split by that order."""
    per_rule = []
    weights_after, errors_after, weights_before, errors_before = [], [], [], []
    for i, rule in enumerate(rules):
        rhs_col = item_column(rule.rhs)
        lhs_cols = sorted({item_column(item) for item in rule.lhs})
        if rhs_col not in position.columns or any(c not in position.columns for c in lhs_cols):
            continue
        after = position[rhs_col].to_numpy() > position[lhs_cols].to_numpy().max(axis=1)
        region = region_mask(oh, rule.lhs)
        consequent = oh[rule.rhs].to_numpy() if rule.rhs in oh else np.zeros(len(oh), bool)
        entry = {"rule": rule.name(), "region_rows": int(region.sum())}
        if region.any():
            entry["after_share"] = float(after[region].mean())
        truth = _plain(real.iloc[i].conf)
        weight = _plain(real.iloc[i].suppA)
        for flag, key, weight_box, error_box in (
            (True, "conf_after", weights_after, errors_after),
            (False, "conf_before", weights_before, errors_before),
        ):
            subset = region & (after == flag)
            if subset.sum() > 0:
                conf = float(consequent[subset].sum() / subset.sum())
                entry[key] = conf
                entry[f"{key}_rows"] = int(subset.sum())
                if truth is not None and weight is not None:
                    weight_box.append(weight)
                    error_box.append(abs(conf - truth))
        per_rule.append(entry)

    def weighted(weights, errors):
        if not weights or sum(weights) == 0:
            return None
        return float(np.sum(np.array(weights) * np.array(errors)) / np.sum(weights))

    shares = [e["after_share"] for e in per_rule if "after_share" in e]
    return {
        "rules": per_rule,
        "mean_after_share": float(np.mean(shares)) if shares else None,
        "wMAE_consequent_after_lhs": weighted(weights_after, errors_after),
        "wMAE_consequent_before_lhs": weighted(weights_before, errors_before),
        "note": "shares are over the rule's region rows in this table",
    }


# -------------------------------------------------------------- the scorer
def score_table(
    card: Card,
    seed: int,
    table: pd.DataFrame,
    *,
    test: pd.DataFrame,
    train: pd.DataFrame,
    rule_sets: dict,
    settings: dict,
    label: str,
    orders: pd.DataFrame | None = None,
    sample_stats: dict | None = None,
    augmented: pd.DataFrame | None = None,
    with_utility: bool = True,
    with_privacy: bool = True,
) -> dict:
    """Protocol §7.1-§7.6 for one table."""
    itemizer: Itemizer = rule_sets["itemizer"]
    vocabulary = rule_sets["vocabulary"]
    oh_test = itemizer.onehot(test, vocabulary)
    oh_table = itemizer.onehot(table, vocabulary)
    metric_cfg = dict(settings.get("metrics") or {})

    association: dict[str, dict] = {}
    per_rule: dict[str, list] = {}
    order_info: dict[str, dict] = {}
    position = None
    if orders is not None and len(orders):
        position = order_positions(orders, card.columns)

    for group in GROUPS:
        rules = rule_sets["groups"][group]
        if not rules:
            association[group] = {"n_rules": 0, "note": "no rules in this group for this seed"}
            continue
        real = rule_table(oh_test, rules)
        syn = rule_table(oh_table, rules)
        association[group] = {
            "n_rules_total": len(rules),
            **calibration_metrics(real, syn, **metric_cfg),
        }
        per_rule[group] = _per_rule_records(real, syn, rules)
        if position is not None:
            order_info[group] = order_diagnostics(position, oh_table, real, syn, rules)

    out: dict = {
        "dataset": card.name,
        "card_sha256": card.sha256,
        "seed": int(seed),
        "label": label,
        "rows": int(len(table)),
        "test_rows": int(len(test)),
        "train_rows": int(len(train)),
        "rules_folder": str(rule_sets["folder"]),
        "association": association,
        "per_rule": per_rule,
        "forbidden": {
            "n_pairs": len(rule_sets["forbidden"]),
            "rate": _plain(forbidden_violation_rate(oh_table, rule_sets["forbidden"])),
            "real_test_rate": _plain(forbidden_violation_rate(oh_test, rule_sets["forbidden"])),
        },
        "unseen_items": {
            "table": list(oh_table.attrs.get("oov_items") or []),
            "test": list(oh_test.attrs.get("oov_items") or []),
        },
    }
    if with_utility:
        out["utility"] = score_utility(card, table, test)
    if with_privacy:
        out["privacy"] = score_privacy(card, train, table, test=test, augmented=augmented)
    diagnostics: dict = {}
    if sample_stats is not None:
        diagnostics["parse_failure_rate"] = sample_stats.get("parse_failure_rate")
        diagnostics["sequences_generated"] = sample_stats.get("sequences_generated")
        diagnostics["failures"] = sample_stats.get("failures")
        diagnostics["generation_config"] = sample_stats.get("generation_config")
    if order_info:
        diagnostics["order"] = order_info
    if diagnostics:
        out["sampling"] = diagnostics
    return out


# ----------------------------------------------------------------- the inputs
def read_splits(card: Card, seed: int, *, smoke: bool = False) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """``(train, test, augmented)``. The only place the test split is read."""
    folder = data_dir(card, smoke=smoke)
    test_path = folder / "test.csv"
    train_path = training_csv(card, seed, smoke=smoke)
    for path in (test_path, train_path):
        if not path.exists():
            raise DataError(
                f"{path} is missing; run `python -m assoc.prepare_data --dataset {card.name}` first"
            )
    test = read_table(test_path, card)
    train = read_table(train_path, card)
    augmented, _ = augmented_frame(vanilla_training_frame(train_path), seed, DYNAMIC_N_AUG)
    return train, test, augmented


# ------------------------------------------------------------------ summaries
def summary_row(scored: dict) -> dict:
    """The few numbers that go in the committed table."""
    row = {
        "dataset": scored["dataset"],
        "seed": scored["seed"],
        "label": scored["label"],
        "rows": scored["rows"],
    }
    for group in GROUPS:
        block = scored["association"].get(group) or {}
        for key in ("n_rules", "wMAE", "MAE", "exaggeration", "exception_retention",
                    "hardening_rate", "logit_slope"):
            if key in block:
                row[f"{group}_{key}"] = block[key]
    row["forbidden_rate"] = scored["forbidden"]["rate"]
    row["forbidden_real_test_rate"] = scored["forbidden"]["real_test_rate"]
    if "utility" in scored:
        row["primary_utility"] = scored["utility"]["primary"]
        row["utility_metric"] = scored["utility"]["metric"]
    if "privacy" in scored:
        row["dcr_median"] = scored["privacy"]["dcr"]["median"]
        row["dcr_p5"] = scored["privacy"]["dcr"]["p5"]
        row["exact_copy_share"] = scored["privacy"]["exact_copy_share"]
    if "sampling" in scored:
        row["parse_failure_rate"] = scored["sampling"].get("parse_failure_rate")
    return row


def _cell(value) -> str:
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return "-"
    if isinstance(value, float):
        return f"{value:.4f}"
    return str(value)


def markdown_table(rows: list[dict]) -> str:
    """A GitHub table, written by hand: ``tabulate`` is not in the locked environment."""
    if not rows:
        return "(no rows)"
    keys: list[str] = []
    for row in rows:
        for key in row:
            if key not in keys:
                keys.append(key)
    lines = ["| " + " | ".join(keys) + " |", "|" + "|".join(["---"] * len(keys)) + "|"]
    for row in rows:
        lines.append("| " + " | ".join(_cell(row.get(key)) for key in keys) + " |")
    return "\n".join(lines)


def _format_markdown(card: Card, rows: list[dict]) -> str:
    n_train = rows[0]["rows"] if rows else card.n_train
    return "\n".join(
        [
            f"# Floor and real-data reference: {card.name}",
            "",
            f"Protocol §7.1 (the floor) and §7.3 (the real-data reference): the metrics of this",
            f"dataset's own {n_train} real training rows per seed, scored against the test split.",
            "",
            "Label: **ACTUAL** (real rows, no model). The floor is what a generator that merely",
            "copied the training rows would score, so it is the baseline Gate 2 compares against.",
            "",
            markdown_table(rows),
            "",
        ]
    )


# ---------------------------------------------------------------- entry point
def run(
    card: Card,
    seed: int,
    *,
    table_path: Path | None,
    label: str,
    orders_path: Path | None = None,
    stats_path: Path | None = None,
    floor: bool = False,
    smoke: bool = False,
    rules_root: Path | None = None,
    out_dir: Path | None = None,
    config_path: Path | None = None,
    force: bool = False,
) -> dict:
    run_dir = Path(out_dir) if out_dir else scores_dir(card, smoke=smoke) / f"{label}_s{seed}"
    if is_done(run_dir) and not force:
        print(f"[skip] {run_dir} already has DONE; nothing recomputed (CLAUDE.md).")
        return json.loads((run_dir / "score.json").read_text())

    settings = load_rules_config(config_path)
    rule_sets = load_rule_sets(card, seed, rules_root=rules_root, smoke=smoke)
    train, test, augmented = read_splits(card, seed, smoke=smoke)

    if floor:
        table = train
        orders = None
        sample_stats = None
    else:
        if table_path is None:
            raise ScoreError("give --table (or --stage/--setting), or --floor")
        table = read_table(table_path, card)
        orders = pd.read_csv(orders_path) if orders_path and Path(orders_path).exists() else None
        sample_stats = (
            json.loads(Path(stats_path).read_text())
            if stats_path and Path(stats_path).exists()
            else None
        )

    scored = score_table(
        card,
        seed,
        table,
        test=test,
        train=train,
        rule_sets=rule_sets,
        settings=settings,
        label=label,
        orders=orders,
        sample_stats=sample_stats,
        augmented=augmented,
    )
    scored["table_path"] = None if table_path is None else str(table_path)
    scored["source"] = "the seed's 1,000 real training rows" if floor else str(table_path)

    recorder = RunRecorder(
        run_dir,
        card=card,
        config={
            "seed": int(seed),
            "label": label,
            "floor": floor,
            "smoke": smoke,
            "table": None if table_path is None else str(table_path),
            "rules_folder": str(rule_sets["folder"]),
            "settings": settings,
        },
        seeds={"data_seed": int(seed)},
        force=True,
    )
    for path in (table_path, orders_path, stats_path):
        if path and Path(path).exists():
            recorder.add_input(Path(path))
    recorder.add_input(data_dir(card, smoke=smoke) / "test.csv")
    recorder.add_input(training_csv(card, seed, smoke=smoke))
    write_json(run_dir / "score.json", scored)
    write_json(run_dir / "summary.json", summary_row(scored))
    recorder.add_output(run_dir / "score.json", rows=None)
    recorder.add_output(run_dir / "summary.json", rows=None)
    recorder.note("score", {"label": label, "summary": summary_row(scored)})
    recorder.finish()
    print(f"[ok] {card.name} s{seed} {label}: " + json.dumps(summary_row(scored), default=str))
    return scored


def commit_floor(card: Card, scored_by_seed: dict[int, dict]) -> Path:
    """Write the committed floor / real-data reference table (§7.1, §7.3)."""
    folder = results_root() / card.name / "phase1" / FLOOR_LABEL
    folder.mkdir(parents=True, exist_ok=True)
    for seed in sorted(scored_by_seed):
        write_json(folder / f"s{seed}.json", scored_by_seed[seed])
    # The summary is derived from every seed on disk, not only the seeds this
    # command scored: the runbook recommends running seed 0 first, and that
    # used to rewrite the committed table with one row, dropping the seeds
    # scored earlier (seen on 2026-10-25). The per-seed JSONs are the record.
    rows = []
    for path in sorted(folder.glob("s*.json"), key=lambda q: int(q.stem[1:])):
        seed = int(path.stem[1:])
        scored = scored_by_seed.get(seed) or json.loads(path.read_text())
        rows.append(summary_row(scored))
    pd.DataFrame(rows).to_csv(folder / "summary.csv", index=False)
    (folder / "summary.md").write_text(_format_markdown(card, rows))
    print(f"[ok] committed {folder}")
    return folder


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Score one table (protocol §7).")
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--seed", type=int, nargs="+", required=True)
    parser.add_argument("--floor", action="store_true",
                        help="score the seed's real training rows (the floor and the real-data reference)")
    parser.add_argument("--stage", default=None, help="derive the table from the run layout")
    parser.add_argument("--setting", default=None)
    parser.add_argument("--table", default=None)
    parser.add_argument("--label", default=None)
    parser.add_argument("--rules", default=None, help="rule folder (default: the committed one)")
    parser.add_argument("--out", default=None)
    parser.add_argument("--config", default=None)
    parser.add_argument("--smoke", action="store_true")
    parser.add_argument("--force", action="store_true", help="recompute even if DONE exists")
    args = parser.parse_args(argv)

    card = load_card(args.dataset)
    try:
        scored_by_seed: dict[int, dict] = {}
        for seed in args.seed:
            table_path = Path(args.table) if args.table else None
            orders_path = stats_path = None
            if args.floor:
                label = args.label or FLOOR_LABEL
            elif args.stage and args.setting:
                folder = samples_dir(card, seed, args.stage, args.setting, smoke=args.smoke)
                table_path = folder / "samples.csv"
                orders_path = folder / "order.csv"
                stats_path = folder / "sample_stats.json"
                label = args.label or f"{args.stage}_{args.setting}"
            else:
                if table_path is None:
                    raise ScoreError("give --floor, --stage/--setting, or --table")
                label = args.label or table_path.stem
            scored_by_seed[seed] = run(
                card,
                seed,
                table_path=table_path,
                label=label,
                orders_path=orders_path,
                stats_path=stats_path,
                floor=args.floor,
                smoke=args.smoke,
                rules_root=Path(args.rules) if args.rules else None,
                out_dir=Path(args.out) if args.out else None,
                config_path=Path(args.config) if args.config else None,
                force=args.force,
            )
        if args.floor and not args.smoke:
            commit_floor(card, scored_by_seed)
    except (ScoreError, DataError) as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
