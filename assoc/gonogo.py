"""The go / no-go after Phase 2, applied mechanically (protocol §11; S61, S62).

    python -m assoc.gonogo --dataset <d>

Same shape as ``assoc/gate2.py``, and for the same reason:

* :func:`check_preconditions` and :func:`apply_gonogo` are pure functions of a
  metrics structure, so their tests feed them hand-made tables. They carry the
  whole decision, including the Q4 readings the user confirmed on 2026-10-11
  (privacy not worse; beats D2/D3 on cost or on held-out rules).
* :func:`collect` rebuilds that structure from the saved samples **in this
  process** -- it re-scores every table rather than trusting a score file --
  and :func:`run` writes ``docs/ar/<d>/phase2.md`` and
  ``results/ar/<d>/phase2/gonogo.json``.

Thresholds are the §11 ones and are fixed before any result; they are the same
for every dataset (§13 G9) and are never changed for one.

**Seed quantifiers.** §11 writes "in every seed" on conditions (1), (2) and the
held-out half of (5); the remaining conditions carry no quantifier, so they are
read on the mean over seeds, with the per-seed values reported next to them
(:data:`PER_SEED_CONDITIONS` lists which is which).
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from .cards import Card, load_card
from .config import load_phase2_config, load_rules_config
from .data import DataError, read_table
from .paths import REPO, phase2_results_dir, results_root
from .runs import is_done, write_json
from .score import (
    FLOOR_LABEL,
    ScoreError,
    load_rule_sets,
    markdown_table,
    read_splits,
    score_table,
)
from .vanilla import D1, D2, D3, STAGE_B, STAGE_C, phase2_table_dir, samples_dir

# Thresholds, all from protocol §11. Fixed before any result exists.
ROWS_PER_TABLE = 10_000           # S44
PARSE_FAILURE_MAX = 0.05          # S55 (Q5)
GAP_CLOSE_FRACTION = 0.5          # (1) C must close at least half of B's gap to the floor
RETENTION_WINDOW = (0.8, 1.25)    # (2), S51
UTILITY_TOLERANCE = 0.01          # (3) C's primary utility >= B's - 0.01
PRIVACY_COPY_MARGIN = 0.01        # (4) C's exact-copy share <= B's + 0.01
PRIVACY_DCR_FACTOR = 0.95         # (4) C's median DCR >= 0.95 x B's
COST_WMAE_MARGIN = 0.01           # (5) cost: C's target wMAE <= D2's + 0.01
COST_D2_ACCEPTANCE_MAX = 0.30     # (5) cost: D2's acceptance < 30%
COST_D3_DUPLICATE_MIN = 0.05      # (5) cost: D3's duplicate share > 5%
LITTLE_WMAE_MARGIN = 0.01         # "DPO adds little": within 0.01 of C's target wMAE
LITTLE_D2_ACCEPTANCE_MIN = 0.30   # ... at acceptable cost: D2 acceptance >= 30%
LITTLE_D3_DUPLICATE_MAX = 0.05    # ... or D3 duplicates <= 5%
ABANDON_UTILITY_LOSS = 0.02       # "Abandon": losing more than 0.02 of primary utility

SETTING = "model"                 # §11: apply to the model setting (S62)
GROUP = "target"
HELDOUT = "heldout"
TABLES = (STAGE_B, STAGE_C, D1, D2, D3)
REQUIRED_TABLES = (STAGE_B, STAGE_C, D2, D3)   # D1 is reported, not a §11 input
DEFAULT_SEEDS = (0, 1, 2)
PER_SEED_CONDITIONS = ("1", "2", "5_heldout")

VERDICT_PROMISING = "Promising"
VERDICT_LITTLE = "DPO adds little"
VERDICT_ABANDON = "Abandon"
VERDICT_ASK = "Report and ask"
VERDICT_PRECONDITION = "STOP: precondition failed"


class GoNoGoError(ValueError):
    """The go / no-go cannot be evaluated."""


# --------------------------------------------------------------- small helpers
# Most §11 conditions compare a mean over seeds against a threshold, and the
# mean of three identical floats is not exactly that float (numpy gives
# 0.8000000000000002 for the mean of three 0.8s). A verdict must not depend on
# that, so every comparison treats values within EPS as equal and then applies
# §11's own inequality to the result: "at least" and "at most" include the
# boundary, "below" and "above" exclude it.
EPS = 1e-9


def at_least(value: float, threshold: float) -> bool:
    return value >= threshold - EPS


def at_most(value: float, threshold: float) -> bool:
    return value <= threshold + EPS


def strictly_below(value: float, threshold: float) -> bool:
    return value < threshold - EPS


def strictly_above(value: float, threshold: float) -> bool:
    return value > threshold + EPS


def _finite(value) -> bool:
    return value is not None and isinstance(value, (int, float)) and math.isfinite(float(value))


def _seeds(inputs: dict) -> list[int]:
    return [int(s) for s in inputs["seeds"]]


def _metric(inputs: dict, table: str, seed: int, group: str = GROUP, key: str = "wMAE"):
    try:
        return inputs["metrics"][table][str(seed)][group].get(key)
    except KeyError:
        raise GoNoGoError(f"no {group} metrics for table {table!r}, seed {seed}")


def _floor(inputs: dict, seed: int, key: str = "wMAE"):
    try:
        return inputs["floor"][str(seed)][GROUP].get(key)
    except KeyError:
        raise GoNoGoError(f"no floor metrics for seed {seed}")


def _mean(values) -> float | None:
    values = [float(v) for v in values if _finite(v)]
    return float(np.mean(values)) if values else None


def _per_seed_mean(inputs: dict, table: str, path: list) -> float | None:
    out = []
    for seed in _seeds(inputs):
        entry = inputs.get(path[0], {}).get(table, {}).get(str(seed))
        for key in path[1:]:
            entry = (entry or {}).get(key)
        out.append(entry)
    return _mean(out)


# ------------------------------------------------------------- preconditions
def check_preconditions(inputs: dict) -> dict:
    """§9.1's checks, applied to the Phase-2 tables this verdict rests on."""
    seeds = _seeds(inputs)
    problems: list[str] = []
    tables = {(t["table"], int(t["seed"])): t for t in inputs.get("tables") or []}
    expected = [(table, seed) for seed in seeds for table in REQUIRED_TABLES]

    verified = 0
    for key in expected:
        table, seed = key
        where = f"{table} seed {seed}"
        entry = tables.get(key)
        if entry is None:
            problems.append(f"{where}: table missing")
            continue
        if not entry.get("verified", True):
            problems.append(f"{where}: {entry.get('note') or 'not verified'}")
            continue
        verified += 1
        rows = entry.get("rows")
        if rows != ROWS_PER_TABLE:
            problems.append(f"{where}: {rows} rows, expected exactly {ROWS_PER_TABLE}")
        rate = entry.get("parse_failure_rate")
        if not _finite(rate):
            problems.append(f"{where}: no parse-failure rate recorded")
        elif float(rate) >= PARSE_FAILURE_MAX:
            problems.append(
                f"{where}: parse-failure rate {float(rate):.4f} is not below {PARSE_FAILURE_MAX}"
            )

    if inputs.get("lever_check", {}).get("escalate"):
        problems.append(
            "the lever check escalated (§10.1 step 3): the method was to be adapted with the "
            "user before Phase 2 ran"
        )

    return {
        "passes": not problems,
        "problems": problems,
        "tables_expected": len(expected),
        "tables_verified": verified,
        "rows_per_table": ROWS_PER_TABLE,
        "parse_failure_max": PARSE_FAILURE_MAX,
        "required_tables": list(REQUIRED_TABLES),
    }


# ------------------------------------------------------------- the conditions
def promising_conditions(inputs: dict) -> dict:
    """§11's five "Promising" conditions, with the Q4 readings."""
    seeds = _seeds(inputs)

    # (1) C closes at least half of B's gap to the floor, in every seed.
    gap = {}
    for seed in seeds:
        b = _metric(inputs, STAGE_B, seed)
        c = _metric(inputs, STAGE_C, seed)
        floor = _floor(inputs, seed)
        ok = _finite(b) and _finite(c) and _finite(floor)
        needed = (float(b) - float(floor)) * GAP_CLOSE_FRACTION if ok else None
        closed = float(b) - float(c) if ok else None
        gap[str(seed)] = {
            "B_wMAE": b, "C_wMAE": c, "floor_wMAE": floor,
            "B_gap_to_floor": None if not ok else float(b) - float(floor),
            "needed": needed, "closed": closed,
            "holds": bool(ok and at_least(closed, needed)),
        }
    condition_1 = all(entry["holds"] for entry in gap.values())

    # (2) C's exception retention inside the window, in every seed.
    low, high = RETENTION_WINDOW
    retention = {}
    for seed in seeds:
        value = _metric(inputs, STAGE_C, seed, key="exception_retention")
        retention[str(seed)] = {
            "C_retention": value,
            "holds": bool(
                _finite(value) and at_least(float(value), low) and at_most(float(value), high)
            ),
        }
    condition_2 = all(entry["holds"] for entry in retention.values())

    # (3) C's primary utility is at most UTILITY_TOLERANCE below B's (mean over seeds).
    utility_per_seed = {
        str(seed): {
            "B": (inputs.get("utility", {}).get(STAGE_B, {}) or {}).get(str(seed)),
            "C": (inputs.get("utility", {}).get(STAGE_C, {}) or {}).get(str(seed)),
        }
        for seed in seeds
    }
    b_utility = _mean([entry["B"] for entry in utility_per_seed.values()])
    c_utility = _mean([entry["C"] for entry in utility_per_seed.values()])
    condition_3 = bool(
        b_utility is not None and c_utility is not None
        and at_least(c_utility, b_utility - UTILITY_TOLERANCE)
    )

    # (4) privacy not worse (Q4): exact copies and median DCR, mean over seeds.
    privacy_per_seed = {
        str(seed): {
            table: (inputs.get("privacy", {}).get(table, {}) or {}).get(str(seed))
            for table in (STAGE_B, STAGE_C)
        }
        for seed in seeds
    }
    b_copy = _mean([(entry[STAGE_B] or {}).get("exact_copy_share") for entry in privacy_per_seed.values()])
    c_copy = _mean([(entry[STAGE_C] or {}).get("exact_copy_share") for entry in privacy_per_seed.values()])
    b_dcr = _mean([(entry[STAGE_B] or {}).get("dcr_median") for entry in privacy_per_seed.values()])
    c_dcr = _mean([(entry[STAGE_C] or {}).get("dcr_median") for entry in privacy_per_seed.values()])
    copies_ok = (
        b_copy is not None and c_copy is not None
        and at_most(c_copy, b_copy + PRIVACY_COPY_MARGIN)
    )
    dcr_ok = (
        b_dcr is not None and c_dcr is not None
        and at_least(c_dcr, PRIVACY_DCR_FACTOR * b_dcr)
    )
    condition_4 = bool(copies_ok and dcr_ok)

    # (5) C beats D2/D3 on cost or on held-out rules (Q4).
    c_wmae = _mean([_metric(inputs, STAGE_C, seed) for seed in seeds])
    d2_wmae = _mean([_metric(inputs, D2, seed) for seed in seeds])
    d2_acceptance = _per_seed_mean(inputs, D2, ["efficiency", "acceptance"])
    d3_duplicates = _per_seed_mean(inputs, D3, ["efficiency", "duplicate_share"])
    cost = bool(
        c_wmae is not None and d2_wmae is not None
        and at_most(c_wmae, d2_wmae + COST_WMAE_MARGIN)
        and d2_acceptance is not None
        and strictly_below(d2_acceptance, COST_D2_ACCEPTANCE_MAX)
        and d3_duplicates is not None
        and strictly_above(d3_duplicates, COST_D3_DUPLICATE_MIN)
    )
    heldout = {}
    for seed in seeds:
        c = _metric(inputs, STAGE_C, seed, group=HELDOUT)
        d2 = _metric(inputs, D2, seed, group=HELDOUT)
        d3 = _metric(inputs, D3, seed, group=HELDOUT)
        ok = _finite(c) and _finite(d2) and _finite(d3)
        heldout[str(seed)] = {
            "C_heldout_wMAE": c, "D2_heldout_wMAE": d2, "D3_heldout_wMAE": d3,
            "holds": bool(
                ok and strictly_below(float(c), float(d2))
                and strictly_below(float(c), float(d3))
            ),
        }
    heldout_ok = all(entry["holds"] for entry in heldout.values())
    condition_5 = bool(cost or heldout_ok)

    conditions = {
        "1": bool(condition_1),
        "2": bool(condition_2),
        "3": condition_3,
        "4": condition_4,
        "5": condition_5,
    }
    return {
        "conditions": conditions,
        "all": all(conditions.values()),
        "1_per_seed": gap,
        "2_per_seed": retention,
        "3": {
            "B_mean": b_utility, "C_mean": c_utility, "tolerance": UTILITY_TOLERANCE,
            "per_seed": utility_per_seed,
        },
        "4": {
            "B_exact_copy_share_mean": b_copy, "C_exact_copy_share_mean": c_copy,
            "copies_ok": bool(copies_ok), "copy_margin": PRIVACY_COPY_MARGIN,
            "B_dcr_median_mean": b_dcr, "C_dcr_median_mean": c_dcr,
            "dcr_ok": bool(dcr_ok), "dcr_factor": PRIVACY_DCR_FACTOR,
            "per_seed": privacy_per_seed,
        },
        "5": {
            "cost": {
                "C_wMAE_mean": c_wmae, "D2_wMAE_mean": d2_wmae,
                "margin": COST_WMAE_MARGIN,
                "D2_acceptance_mean": d2_acceptance,
                "D2_acceptance_max": COST_D2_ACCEPTANCE_MAX,
                "D3_duplicate_share_mean": d3_duplicates,
                "D3_duplicate_min": COST_D3_DUPLICATE_MIN,
                "holds": cost,
            },
            "heldout": {"per_seed": heldout, "holds": bool(heldout_ok)},
        },
    }


def adds_little(inputs: dict) -> dict:
    """§11 "DPO adds little": D2 or D3 reach C's target wMAE at acceptable cost."""
    seeds = _seeds(inputs)
    c = _mean([_metric(inputs, STAGE_C, seed) for seed in seeds])
    d2 = _mean([_metric(inputs, D2, seed) for seed in seeds])
    d3 = _mean([_metric(inputs, D3, seed) for seed in seeds])
    acceptance = _per_seed_mean(inputs, D2, ["efficiency", "acceptance"])
    duplicates = _per_seed_mean(inputs, D3, ["efficiency", "duplicate_share"])
    d2_reaches = c is not None and d2 is not None and at_most(d2, c + LITTLE_WMAE_MARGIN)
    d3_reaches = c is not None and d3 is not None and at_most(d3, c + LITTLE_WMAE_MARGIN)
    cheap_d2 = acceptance is not None and at_least(acceptance, LITTLE_D2_ACCEPTANCE_MIN)
    cheap_d3 = duplicates is not None and at_most(duplicates, LITTLE_D3_DUPLICATE_MAX)
    holds = bool((d2_reaches or d3_reaches) and (cheap_d2 or cheap_d3))
    return {
        "holds": holds,
        "C_wMAE_mean": c, "D2_wMAE_mean": d2, "D3_wMAE_mean": d3,
        "margin": LITTLE_WMAE_MARGIN,
        "D2_reaches_C": bool(d2_reaches), "D3_reaches_C": bool(d3_reaches),
        "D2_acceptance_mean": acceptance, "D2_acceptance_min": LITTLE_D2_ACCEPTANCE_MIN,
        "D3_duplicate_share_mean": duplicates, "D3_duplicate_max": LITTLE_D3_DUPLICATE_MAX,
        "acceptable_cost": bool(cheap_d2 or cheap_d3),
    }


def abandon(inputs: dict) -> dict:
    """§11 "Abandon": no reduction without a utility loss, or a sign change across seeds."""
    seeds = _seeds(inputs)
    b = _mean([_metric(inputs, STAGE_B, seed) for seed in seeds])
    c = _mean([_metric(inputs, STAGE_C, seed) for seed in seeds])
    b_utility = _mean([(inputs.get("utility", {}).get(STAGE_B, {}) or {}).get(str(s))
                       for s in seeds])
    c_utility = _mean([(inputs.get("utility", {}).get(STAGE_C, {}) or {}).get(str(s))
                       for s in seeds])
    no_reduction = b is not None and c is not None and at_least(c, b)
    utility_loss = (
        b_utility is not None and c_utility is not None
        and strictly_above(b_utility - c_utility, ABANDON_UTILITY_LOSS)
    )
    improvements = {}
    signs = set()
    for seed in seeds:
        bv, cv = _metric(inputs, STAGE_B, seed), _metric(inputs, STAGE_C, seed)
        value = float(bv) - float(cv) if _finite(bv) and _finite(cv) else None
        improvements[str(seed)] = value
        signs.add(None if value is None else int(np.sign(value)))
    known = {s for s in signs if s is not None and s != 0}
    sign_change = len(known) > 1
    return {
        "holds": bool(no_reduction or utility_loss or sign_change),
        "B_wMAE_mean": b, "C_wMAE_mean": c,
        "no_reduction": bool(no_reduction),
        "B_utility_mean": b_utility, "C_utility_mean": c_utility,
        "utility_loss": bool(utility_loss), "utility_loss_limit": ABANDON_UTILITY_LOSS,
        "improvement_per_seed": improvements,
        "sign_change_across_seeds": bool(sign_change),
    }


def apply_gonogo(inputs: dict) -> dict:
    """Protocol §11 end to end: the preconditions, then the table, top to bottom."""
    preconditions = check_preconditions(inputs)
    if not preconditions["passes"]:
        return {
            "verdict": VERDICT_PRECONDITION,
            "reasons": list(preconditions["problems"]),
            "preconditions": preconditions,
            "promising": None,
            "adds_little": None,
            "abandon": None,
            "note": "a precondition failed, so the go/no-go is not interpreted",
        }

    promising = promising_conditions(inputs)
    little = adds_little(inputs)
    gone = abandon(inputs)

    reasons: list[str] = []
    if promising["all"]:
        verdict = VERDICT_PROMISING
        reasons.append("all five §11 conditions hold")
    elif little["holds"]:
        verdict = VERDICT_LITTLE
        reasons.append(
            "D2 or D3 reach C's target wMAE within "
            f"{LITTLE_WMAE_MARGIN} at acceptable cost"
        )
    elif gone["holds"]:
        verdict = VERDICT_ABANDON
        if gone["no_reduction"]:
            reasons.append("C does not reduce B's target wMAE")
        if gone["utility_loss"]:
            reasons.append(
                f"C loses more than {ABANDON_UTILITY_LOSS} of the primary utility"
            )
        if gone["sign_change_across_seeds"]:
            reasons.append("C's improvement over B changes sign across seeds")
    else:
        verdict = VERDICT_ASK
        failed = [name for name, ok in promising["conditions"].items() if not ok]
        reasons.append(
            f"no row of §11 applies: the \"Promising\" condition(s) {failed} fail, but neither "
            f"\"DPO adds little\" nor \"Abandon\" holds. Report it and ask the user"
        )
    if verdict != VERDICT_PROMISING:
        held = [name for name, ok in promising["conditions"].items() if ok]
        reasons.append(f"\"Promising\" condition(s) that do hold: {held or 'none'}")

    return {
        "verdict": verdict,
        "reasons": reasons,
        "preconditions": preconditions,
        "promising": promising,
        "adds_little": little,
        "abandon": gone,
        "settled_questions": {
            "Q4": "privacy not worse = C's exact-copy share <= B's + 0.01 and C's median DCR "
                  ">= 0.95 x B's; beats D2/D3 on cost or on held-out rules, as §11 spells them",
            "seed_quantifiers": f"per seed: {list(PER_SEED_CONDITIONS)}; "
                                "every other condition is read on the mean over seeds",
        },
    }


# ---------------------------------------------------- rebuilding the inputs
def table_folder(card: Card, seed: int, table: str, *, smoke: bool = False) -> Path:
    """Where one Phase-2 evaluation table lives (§2.2)."""
    if table == STAGE_B:
        return samples_dir(card, seed, STAGE_B, SETTING, smoke=smoke)
    if table == STAGE_C:
        return samples_dir(card, seed, STAGE_C, SETTING, smoke=smoke)
    return phase2_table_dir(card, seed, table, smoke=smoke)


def _table_entry(folder: Path, table: str, seed: int) -> dict:
    """What the preconditions need to know about one saved table, checked on disk."""
    entry = {"table": table, "seed": int(seed), "folder": str(folder),
             "verified": True, "note": None}
    samples = folder / "samples.csv"
    stats_path = folder / "sample_stats.json"
    problems = []
    if not is_done(folder):
        problems.append("no DONE")
    if not (folder / "manifest.json").exists():
        problems.append("no manifest.json")
    if not samples.exists():
        problems.append("no samples.csv")
    if not stats_path.exists():
        problems.append("no sample_stats.json")
    if problems:
        entry.update(verified=False, note="; ".join(problems), rows=None,
                     parse_failure_rate=None)
        return entry
    stats = json.loads(stats_path.read_text())
    with open(samples, "rb") as fh:
        rows = max(sum(1 for _ in fh) - 1, 0)
    entry.update(
        rows=int(rows),
        parse_failure_rate=stats.get("parse_failure_rate"),
        efficiency=stats.get("efficiency"),
        derived_from_pool=stats.get("derived_from_pool"),
        samples=str(samples),
    )
    if int(stats.get("valid_rows", rows)) != rows:
        entry.update(
            verified=False,
            note=f"sample_stats says {stats.get('valid_rows')} rows, samples.csv has {rows}",
        )
    return entry


def collect(card: Card, seeds=DEFAULT_SEEDS, *, smoke: bool = False,
            rules_root: Path | None = None) -> dict:
    """Recompute every §11 input from the saved samples, in this process."""
    settings = load_rules_config()
    load_phase2_config()                       # fail early if the Phase-2 config is broken
    seeds = [int(s) for s in seeds]
    metrics: dict[str, dict] = {table: {} for table in TABLES}
    utility: dict[str, dict] = {table: {} for table in TABLES}
    privacy: dict[str, dict] = {table: {} for table in TABLES}
    efficiency: dict[str, dict] = {table: {} for table in TABLES}
    floor: dict[str, dict] = {}
    tables: list[dict] = []
    artifacts: dict[str, str] = {}

    for seed in seeds:
        rule_sets = load_rule_sets(card, seed, rules_root=rules_root, smoke=smoke)
        artifacts[f"rules_s{seed}"] = str(rule_sets["folder"])
        train, test, augmented = read_splits(card, seed, smoke=smoke)
        floor_scored = score_table(
            card, seed, train, test=test, train=train, rule_sets=rule_sets,
            settings=settings, label=f"{FLOOR_LABEL}_s{seed}", augmented=augmented,
        )
        floor[str(seed)] = floor_scored["association"]

        for table in TABLES:
            folder = table_folder(card, seed, table, smoke=smoke)
            entry = _table_entry(folder, table, seed)
            tables.append(entry)
            if not entry["verified"]:
                continue
            rows = read_table(folder / "samples.csv", card)
            order_path = folder / "order.csv"
            orders = pd.read_csv(order_path) if order_path.exists() else None
            stats = json.loads((folder / "sample_stats.json").read_text())
            scored = score_table(
                card, seed, rows, test=test, train=train, rule_sets=rule_sets,
                settings=settings, label=f"{table}_{SETTING}_s{seed}", orders=orders,
                sample_stats=stats, augmented=augmented,
            )
            metrics[table][str(seed)] = scored["association"]
            utility[table][str(seed)] = scored["utility"]["primary"]
            privacy[table][str(seed)] = {
                "exact_copy_share": scored["privacy"]["exact_copy_share"],
                "dcr_median": scored["privacy"]["dcr"]["median"],
                "dcr_p5": scored["privacy"]["dcr"]["p5"],
            }
            eff = stats.get("efficiency")
            if eff is None and (folder / "efficiency.json").exists():
                eff = json.loads((folder / "efficiency.json").read_text()).get("efficiency")
            efficiency[table][str(seed)] = eff
            artifacts[f"{table}_s{seed}"] = str(folder)

    lever_path = phase2_results_dir(card, smoke=smoke) / "lever_check.json"
    lever = json.loads(lever_path.read_text()) if lever_path.exists() else {}
    if lever:
        artifacts["lever_check"] = str(lever_path)

    return {
        "dataset": card.name,
        "card_sha256": card.sha256,
        "seeds": seeds,
        "setting": SETTING,
        "group": GROUP,
        "metrics": metrics,
        "floor": floor,
        "utility": utility,
        "privacy": privacy,
        "efficiency": efficiency,
        "tables": tables,
        "lever_check": {
            "escalate": lever.get("escalate"),
            "path": str(lever_path) if lever else None,
        },
        "artifacts": artifacts,
    }


# ------------------------------------------------------------------ reporting
def to_markdown(card: Card, inputs: dict, result: dict) -> str:
    seeds = _seeds(inputs)
    lines = [
        f"# Phase 2 go / no-go: {card.name}",
        "",
        f"**Verdict: {result['verdict']}**",
        "",
        "Protocol §11, applied mechanically to **target rules, model setting** (S62). The",
        "thresholds were fixed before any result and are the same for every dataset (§13 G9).",
        "The operational readings marked † in §11 are the ones the user confirmed on",
        "2026-10-11 (Q4). Conditions (1), (2) and the held-out half of (5) are required in",
        "every seed, as §11 writes; the other conditions carry no seed quantifier and are read",
        "on the mean over seeds, with the per-seed values reported next to them.",
        "",
        "## Verdict reasons",
        "",
    ]
    lines += [f"- {reason}" for reason in result["reasons"]] or ["- (none)"]
    lines += [
        "",
        "## Inputs",
        "",
        f"- dataset card: `{card.path.relative_to(REPO)}` (sha256 `{card.sha256[:16]}…`)",
        f"- seeds: {seeds}",
        "- every number below was recomputed from the saved samples by `python -m assoc.gonogo`,",
        "  not read from a score file.",
        "",
    ]
    for key in sorted(inputs["artifacts"]):
        lines.append(f"- `{key}`: `{inputs['artifacts'][key]}`")
    pre = result["preconditions"]
    lines += [
        "",
        "## Preconditions",
        "",
        f"- tables verified: {pre['tables_verified']} of {pre['tables_expected']} "
        f"({', '.join(pre['required_tables'])}), each needing exactly "
        f"{pre['rows_per_table']} rows",
        f"- parse-failure rate below {pre['parse_failure_max']} in every table (S55); the D",
        "  tables inherit the pool's rate, because their rows are the pool's rows",
        f"- **{'all preconditions hold' if pre['passes'] else 'FAILED'}**",
    ]
    lines += [f"  - {problem}" for problem in pre["problems"]]
    lines += [
        "",
        "## Tables",
        "",
        markdown_table(
            [
                {
                    "table": f"{t['table']} s{t['seed']}",
                    "rows": t.get("rows"),
                    "parse_failure_rate": t.get("parse_failure_rate"),
                    "verified": t.get("verified"),
                    "note": t.get("note") or "",
                }
                for t in inputs["tables"]
            ]
        ),
        "",
        "## Metrics (target rules, model setting)",
        "",
    ]
    rows = []
    for seed in seeds:
        floor_block = (inputs["floor"].get(str(seed)) or {}).get(GROUP) or {}
        rows.append({"table": f"floor s{seed}", "wMAE": floor_block.get("wMAE"),
                     "exaggeration": floor_block.get("exaggeration"),
                     "retention": floor_block.get("exception_retention"),
                     "heldout wMAE": ((inputs["floor"].get(str(seed)) or {}).get(HELDOUT)
                                      or {}).get("wMAE"),
                     "primary utility": None, "exact copies": None, "median DCR": None})
        for table in TABLES:
            block = (inputs["metrics"].get(table, {}).get(str(seed)) or {})
            target = block.get(GROUP) or {}
            heldout = block.get(HELDOUT) or {}
            priv = (inputs["privacy"].get(table, {}) or {}).get(str(seed)) or {}
            rows.append(
                {
                    "table": f"{table} s{seed}",
                    "wMAE": target.get("wMAE"),
                    "exaggeration": target.get("exaggeration"),
                    "retention": target.get("exception_retention"),
                    "heldout wMAE": heldout.get("wMAE"),
                    "primary utility": (inputs["utility"].get(table, {}) or {}).get(str(seed)),
                    "exact copies": priv.get("exact_copy_share"),
                    "median DCR": priv.get("dcr_median"),
                }
            )
    lines += [markdown_table(rows), "", "## Efficiency (§7.5)", "",
              markdown_table(
                  [
                      {"table": f"{table} s{seed}",
                       **{k: v for k, v in
                          ((inputs["efficiency"].get(table, {}) or {}).get(str(seed)) or {}).items()}}
                      for seed in seeds for table in (D1, D2, D3)
                  ]
              ), ""]

    if result["promising"] is None:
        lines += ["## Conditions", "", "Not evaluated: a precondition failed.", ""]
        return "\n".join(lines) + "\n"

    promising = result["promising"]
    lines += [
        '## "Promising" (§11)',
        "",
        markdown_table(
            [{"condition": name, "holds": ok} for name, ok in promising["conditions"].items()]
        ),
        "",
        "### (1) C closes at least half of B's gap to the floor, every seed",
        "",
        markdown_table(
            [{"seed": seed, **promising["1_per_seed"][str(seed)]} for seed in seeds]
        ),
        "",
        "### (2) C's exception retention inside "
        f"{list(RETENTION_WINDOW)}, every seed",
        "",
        markdown_table(
            [{"seed": seed, **promising["2_per_seed"][str(seed)]} for seed in seeds]
        ),
        "",
        f"### (3) C's primary utility at most {UTILITY_TOLERANCE} below B's (mean)",
        "",
        f"- B {promising['3']['B_mean']}, C {promising['3']['C_mean']}",
        "",
        "### (4) privacy not worse †",
        "",
        f"- exact copies: B {promising['4']['B_exact_copy_share_mean']}, "
        f"C {promising['4']['C_exact_copy_share_mean']} "
        f"(C <= B + {PRIVACY_COPY_MARGIN}: {promising['4']['copies_ok']})",
        f"- median DCR: B {promising['4']['B_dcr_median_mean']}, "
        f"C {promising['4']['C_dcr_median_mean']} "
        f"(C >= {PRIVACY_DCR_FACTOR} x B: {promising['4']['dcr_ok']})",
        "",
        "### (5) C beats D2/D3 on cost or on held-out rules †",
        "",
        f"- cost: {promising['5']['cost']['holds']} "
        f"(C {promising['5']['cost']['C_wMAE_mean']} vs D2 "
        f"{promising['5']['cost']['D2_wMAE_mean']} + {COST_WMAE_MARGIN}; D2 acceptance "
        f"{promising['5']['cost']['D2_acceptance_mean']} < {COST_D2_ACCEPTANCE_MAX}; "
        f"D3 duplicates {promising['5']['cost']['D3_duplicate_share_mean']} > "
        f"{COST_D3_DUPLICATE_MIN})",
        f"- held-out: {promising['5']['heldout']['holds']}",
        "",
        markdown_table(
            [{"seed": seed, **promising["5"]["heldout"]["per_seed"][str(seed)]}
             for seed in seeds]
        ),
        "",
        '## "DPO adds little"',
        "",
        f"- holds: **{result['adds_little']['holds']}** "
        f"(C {result['adds_little']['C_wMAE_mean']}, D2 "
        f"{result['adds_little']['D2_wMAE_mean']}, D3 "
        f"{result['adds_little']['D3_wMAE_mean']}; acceptable cost "
        f"{result['adds_little']['acceptable_cost']})",
        "",
        '## "Abandon"',
        "",
        f"- holds: **{result['abandon']['holds']}** "
        f"(no reduction {result['abandon']['no_reduction']}, utility loss "
        f"{result['abandon']['utility_loss']}, sign change "
        f"{result['abandon']['sign_change_across_seeds']})",
        "",
    ]
    if result["verdict"] != VERDICT_PROMISING:
        lines += ["Then wait for the user (§11).", ""]
    return "\n".join(lines) + "\n"


def run(card: Card, seeds=DEFAULT_SEEDS, *, smoke: bool = False,
        rules_root: Path | None = None, docs_dir: Path | None = None,
        results_dir: Path | None = None) -> dict:
    inputs = collect(card, seeds, smoke=smoke, rules_root=rules_root)
    result = apply_gonogo(inputs)

    docs = Path(docs_dir) if docs_dir else REPO / "docs" / "ar" / card.name
    docs.mkdir(parents=True, exist_ok=True)
    report = docs / "phase2.md"
    report.write_text(to_markdown(card, inputs, result))

    out_dir = Path(results_dir) if results_dir else phase2_results_dir(card, smoke=smoke)
    out_dir.mkdir(parents=True, exist_ok=True)
    payload = {
        "dataset": card.name,
        "card_sha256": card.sha256,
        "verdict": result["verdict"],
        "reasons": result["reasons"],
        "seeds": inputs["seeds"],
        "setting": inputs["setting"],
        "group": inputs["group"],
        "inputs": {
            "floor": inputs["floor"],
            "metrics": inputs["metrics"],
            "utility": inputs["utility"],
            "privacy": inputs["privacy"],
            "efficiency": inputs["efficiency"],
            "tables": inputs["tables"],
            "lever_check": inputs["lever_check"],
            "artifacts": inputs["artifacts"],
        },
        "preconditions": result["preconditions"],
        "promising": result["promising"],
        "adds_little": result["adds_little"],
        "abandon": result["abandon"],
        "settled_questions": result.get("settled_questions"),
        "report": str(report),
    }
    write_json(out_dir / "gonogo.json", payload)
    print(f"[gonogo] {card.name}: {result['verdict']}")
    for reason in result["reasons"]:
        print(f"  - {reason}")
    print(f"[gonogo] report: {report}")
    return payload


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="The Phase-2 go/no-go (protocol §11).")
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--seeds", type=int, nargs="+", default=list(DEFAULT_SEEDS))
    parser.add_argument("--rules", default=None)
    parser.add_argument("--docs-dir", default=None)
    parser.add_argument("--results-dir", default=None)
    parser.add_argument("--smoke", action="store_true")
    args = parser.parse_args(argv)

    card = load_card(args.dataset)
    try:
        payload = run(
            card,
            args.seeds,
            smoke=args.smoke,
            rules_root=Path(args.rules) if args.rules else None,
            docs_dir=Path(args.docs_dir) if args.docs_dir else None,
            results_dir=Path(args.results_dir) if args.results_dir else None,
        )
    except (GoNoGoError, ScoreError, DataError) as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 1
    # A verdict is a note beside the results, not a failure (the user, 2026-10-28):
    # the job succeeds whatever it says. Errors above still exit 1.
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
