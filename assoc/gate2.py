"""Gate 2, applied mechanically (protocol §9; S60, S62).

    python -m assoc.gate2 --dataset <d>

Two halves, kept apart on purpose:

* :func:`check_preconditions` and :func:`apply_gate2` are pure functions of a
  metrics structure. They carry the whole decision, including the Q2 answer
  (exaggeration is measured relative to the floor) and the Q3 answer (condition
  (c) applies in every seed). Their tests feed them hand-made tables.
* :func:`collect` rebuilds that structure from the saved samples in this
  process -- it re-scores every table rather than trusting a score file -- and
  :func:`run` writes ``docs/ar/<d>/gate2.md`` and ``results/ar/<d>/gate2.json``.

Gate 2 is applied to each dataset separately, with the same thresholds for
every dataset (§13 G9). No threshold here may move after a result exists.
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
from .config import load_rules_config
from .data import DataError, read_table
from .paths import REPO, results_root
from .runs import is_done, write_json
from .score import (
    FLOOR_LABEL,
    ScoreError,
    load_rule_sets,
    markdown_table,
    read_splits,
    score_table,
)
from .vanilla import SETTINGS, samples_dir

# Thresholds, all from protocol §9. Fixed before any result exists.
ROWS_PER_TABLE = 10_000           # S44
PARSE_FAILURE_MAX = 0.05          # S55 (Q5)
UTILITY_TOLERANCE = 0.01          # §9.1 utility sanity
WMAE_GO_MARGIN = 0.02             # §9.2 (a)
WMAE_NO_PROBLEM_MARGIN = 0.01     # §9.2 "STOP: no problem"
EXAGGERATION_MARGIN = 0.01        # §9.2 (b) and "STOP: no problem"
RETENTION_WINDOW = (0.8, 1.25)    # §9.2 (c), S51
STRONGEST_MARGIN = 0.02           # §9.2 "GO, strongest case"

STAGES = ("A", "B")
GATE_GROUP = "target"             # §9.2: target rules
GATE_SETTING = "model"            # §9.2: the model setting decides; default is reported
DEFAULT_SEEDS = (0, 1, 2)

VERDICT_GO = "GO"
VERDICT_NO_PROBLEM = "STOP: no problem"
VERDICT_SAMPLER = "STOP: sampler only"
VERDICT_MIXED = "Mixed"
VERDICT_PRECONDITION = "STOP: precondition failed"


class Gate2Error(ValueError):
    """Gate 2 cannot be evaluated."""


# --------------------------------------------------------------- small helpers
def _finite(value) -> bool:
    return value is not None and isinstance(value, (int, float)) and math.isfinite(float(value))


def _get(inputs: dict, setting: str, stage: str, seed: int) -> dict:
    try:
        return inputs["metrics"][setting][stage][str(seed)]
    except KeyError:
        raise Gate2Error(f"no metrics for setting {setting!r}, stage {stage!r}, seed {seed}")


def _floor(inputs: dict, seed: int) -> dict:
    try:
        return inputs["floor"][str(seed)]
    except KeyError:
        raise Gate2Error(f"no floor metrics for seed {seed}")


def _seeds(inputs: dict) -> list[int]:
    return [int(s) for s in inputs["seeds"]]


# ------------------------------------------------------------- preconditions
def check_preconditions(inputs: dict) -> dict:
    """Protocol §9.1. All of them must hold, or Gate 2 is not interpreted."""
    seeds = _seeds(inputs)
    problems: list[str] = []
    tables = {
        (t["stage"], t["setting"], int(t["seed"])): t for t in inputs.get("tables") or []
    }
    expected = [(stage, setting, seed) for seed in seeds for stage in STAGES for setting in SETTINGS]

    verified = []
    for key in expected:
        table = tables.get(key)
        stage, setting, seed = key
        where = f"{stage}/{setting} seed {seed}"
        if table is None:
            problems.append(f"{where}: table missing")
            continue
        if not table.get("verified", True):
            # An unverified folder cannot be judged further; one line is enough.
            problems.append(f"{where}: {table.get('note') or 'not verified'}")
            continue
        verified.append(where)
        rows = table.get("rows")
        if rows != ROWS_PER_TABLE:
            problems.append(f"{where}: {rows} rows, expected exactly {ROWS_PER_TABLE}")
        rate = table.get("parse_failure_rate")
        if not _finite(rate):
            problems.append(f"{where}: no parse-failure rate recorded")
        elif float(rate) >= PARSE_FAILURE_MAX:
            problems.append(
                f"{where}: parse-failure rate {float(rate):.4f} is not below {PARSE_FAILURE_MAX}"
            )

    utility = inputs.get("utility") or {}
    means = {}
    for stage in STAGES:
        values = [utility.get(stage, {}).get(str(seed)) for seed in seeds]
        if not all(_finite(v) for v in values):
            problems.append(f"{stage}: the primary utility is missing or not finite for some seed")
            means[stage] = None
        else:
            means[stage] = float(np.mean([float(v) for v in values]))
    if means.get("A") is not None and means.get("B") is not None:
        if means["B"] < means["A"] - UTILITY_TOLERANCE:
            problems.append(
                f"utility sanity: B's mean primary utility {means['B']:.4f} is more than "
                f"{UTILITY_TOLERANCE} below A's {means['A']:.4f}"
            )

    return {
        "passes": not problems,
        "problems": problems,
        "tables_expected": len(expected),
        "tables_verified": len(verified),
        "rows_per_table": ROWS_PER_TABLE,
        "parse_failure_max": PARSE_FAILURE_MAX,
        "utility_tolerance": UTILITY_TOLERANCE,
        "mean_primary_utility": means,
    }


# -------------------------------------------------------------- the conditions
def go_conditions(inputs: dict, setting: str) -> dict:
    """Protocol §9.2 conditions (a), (b) and (c) for one sampling setting.

    (b) uses the **floor-relative** exaggeration (B minus the floor), and (c)
    requires the median exception retention outside the window in **every**
    seed (Q2 and Q3, settled by the user on 2026-10-11).
    """
    seeds = _seeds(inputs)
    low, high = RETENTION_WINDOW
    per_seed = {}
    for seed in seeds:
        b = _get(inputs, setting, "B", seed)
        f = _floor(inputs, seed)
        relative = (
            float(b["exaggeration"]) - float(f["exaggeration"])
            if _finite(b.get("exaggeration")) and _finite(f.get("exaggeration"))
            else None
        )
        per_seed[seed] = {
            "wMAE": b.get("wMAE"),
            "floor_wMAE": f.get("wMAE"),
            "wMAE_minus_floor": (
                float(b["wMAE"]) - float(f["wMAE"])
                if _finite(b.get("wMAE")) and _finite(f.get("wMAE"))
                else None
            ),
            "exaggeration": b.get("exaggeration"),
            "floor_exaggeration": f.get("exaggeration"),
            "exaggeration_minus_floor": relative,
            "exception_retention": b.get("exception_retention"),
            "a": (
                _finite(b.get("wMAE")) and _finite(f.get("wMAE"))
                and float(b["wMAE"]) >= float(f["wMAE"]) + WMAE_GO_MARGIN
            ),
            "b_magnitude_ok": relative is not None and abs(relative) >= EXAGGERATION_MARGIN,
            "b_sign": None if relative is None else int(np.sign(relative)),
            "c": (
                _finite(b.get("exception_retention"))
                and not (low <= float(b["exception_retention"]) <= high)
            ),
        }

    signs = {entry["b_sign"] for entry in per_seed.values()}
    condition_b = (
        all(entry["b_magnitude_ok"] for entry in per_seed.values())
        and len(signs) == 1
        and signs != {0}
        and None not in signs
    )
    conditions = {
        "a": all(entry["a"] for entry in per_seed.values()),
        "b": bool(condition_b),
        "c": all(entry["c"] for entry in per_seed.values()),
    }
    return {
        "setting": setting,
        "conditions": conditions,
        "any": any(conditions.values()),
        "per_seed": {str(k): v for k, v in per_seed.items()},
        "thresholds": {
            "wMAE_margin": WMAE_GO_MARGIN,
            "exaggeration_margin": EXAGGERATION_MARGIN,
            "retention_window": list(RETENTION_WINDOW),
        },
    }


def strongest_case(inputs: dict, setting: str = GATE_SETTING) -> dict:
    """§9.2 "GO, strongest case": B's wMAE at least A's + 0.02 in every seed."""
    per_seed = {}
    for seed in _seeds(inputs):
        a = _get(inputs, setting, "A", seed)
        b = _get(inputs, setting, "B", seed)
        ok = (
            _finite(a.get("wMAE")) and _finite(b.get("wMAE"))
            and float(b["wMAE"]) >= float(a["wMAE"]) + STRONGEST_MARGIN
        )
        per_seed[str(seed)] = {"A_wMAE": a.get("wMAE"), "B_wMAE": b.get("wMAE"), "holds": bool(ok)}
    return {
        "holds": all(entry["holds"] for entry in per_seed.values()),
        "margin": STRONGEST_MARGIN,
        "per_seed": per_seed,
    }


def no_problem(inputs: dict, setting: str = GATE_SETTING) -> dict:
    """§9.2 "STOP: no problem", for both A and B, in every seed."""
    low, high = RETENTION_WINDOW
    per_stage = {}
    for stage in STAGES:
        per_seed = {}
        for seed in _seeds(inputs):
            m = _get(inputs, setting, stage, seed)
            f = _floor(inputs, seed)
            wmae_ok = (
                _finite(m.get("wMAE")) and _finite(f.get("wMAE"))
                and float(m["wMAE"]) <= float(f["wMAE"]) + WMAE_NO_PROBLEM_MARGIN
            )
            exaggeration_ok = (
                _finite(m.get("exaggeration")) and _finite(f.get("exaggeration"))
                and abs(float(m["exaggeration"]) - float(f["exaggeration"])) < EXAGGERATION_MARGIN
            )
            retention_ok = (
                _finite(m.get("exception_retention"))
                and low <= float(m["exception_retention"]) <= high
            )
            per_seed[str(seed)] = {
                "wMAE_within_floor_plus_margin": bool(wmae_ok),
                "exaggeration_near_floor": bool(exaggeration_ok),
                "retention_in_window": bool(retention_ok),
                "holds": bool(wmae_ok and exaggeration_ok and retention_ok),
            }
        per_stage[stage] = per_seed
    holds = all(entry["holds"] for stage in per_stage.values() for entry in stage.values())
    return {
        "holds": bool(holds),
        "per_stage": per_stage,
        "thresholds": {
            "wMAE_margin": WMAE_NO_PROBLEM_MARGIN,
            "exaggeration_margin": EXAGGERATION_MARGIN,
            "retention_window": list(RETENTION_WINDOW),
        },
    }


def apply_gate2(inputs: dict) -> dict:
    """Protocol §9 end to end: the preconditions, then the §9.2 table."""
    preconditions = check_preconditions(inputs)
    if not preconditions["passes"]:
        return {
            "verdict": VERDICT_PRECONDITION,
            "reasons": list(preconditions["problems"]),
            "preconditions": preconditions,
            "model_setting": None,
            "default_setting": None,
            "strongest_case": None,
            "no_problem": None,
            "note": "a precondition failed, so calibration is not interpreted (§9.1)",
        }

    model = go_conditions(inputs, GATE_SETTING)
    other = [s for s in SETTINGS if s != GATE_SETTING]
    default = go_conditions(inputs, other[0]) if other else None
    strongest = strongest_case(inputs, GATE_SETTING)
    quiet = no_problem(inputs, GATE_SETTING)

    reasons: list[str] = []
    if model["any"]:
        verdict = VERDICT_GO
        held = [name for name, ok in model["conditions"].items() if ok]
        reasons.append(f"GO condition(s) {held} hold in the {GATE_SETTING} setting, every seed")
        if strongest["holds"]:
            reasons.append(
                "strongest case: B's wMAE is at least A's + "
                f"{STRONGEST_MARGIN} in every seed, so ReTabSyn's DPO itself distorts "
                "association strength"
            )
    elif quiet["holds"]:
        verdict = VERDICT_NO_PROBLEM
        reasons.append(
            "for both A and B, in every seed: wMAE within the floor + "
            f"{WMAE_NO_PROBLEM_MARGIN}, floor-relative exaggeration below "
            f"{EXAGGERATION_MARGIN}, retention inside {list(RETENTION_WINDOW)}"
        )
    elif default is not None and default["any"]:
        verdict = VERDICT_SAMPLER
        held = [name for name, ok in default["conditions"].items() if ok]
        reasons.append(
            f"no GO condition holds in the {GATE_SETTING} setting, but {held} hold in the "
            f"{other[0]} setting: the effect is the sampler, not the method"
        )
    else:
        verdict = VERDICT_MIXED
        reasons.append("no row of §9.2 applies; report it and ask the user")

    return {
        "verdict": verdict,
        "reasons": reasons,
        "preconditions": preconditions,
        "model_setting": model,
        "default_setting": default,
        "strongest_case": strongest,
        "no_problem": quiet,
        "settled_questions": {
            "Q2": "exaggeration is measured relative to the floor (model - floor)",
            "Q3": "condition (c) applies in every seed",
            "Q5": f"the parse-failure precondition is {PARSE_FAILURE_MAX}",
        },
    }


# ---------------------------------------------------- rebuilding the inputs
def _table_entry(folder: Path, stage: str, setting: str, seed: int) -> dict:
    """What §9.1 needs to know about one saved table, checked on disk."""
    entry = {
        "stage": stage,
        "setting": setting,
        "seed": int(seed),
        "folder": str(folder),
        "verified": True,
        "note": None,
    }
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
        entry.update(verified=False, note="; ".join(problems), rows=None, parse_failure_rate=None)
        return entry
    stats = json.loads(stats_path.read_text())
    with open(samples, "rb") as fh:
        rows = max(sum(1 for _ in fh) - 1, 0)
    entry.update(
        rows=int(rows),
        parse_failure_rate=stats.get("parse_failure_rate"),
        sampling_seed=stats.get("sampling_seed"),
        generation_config=stats.get("generation_config"),
        augmented_frame_sha256=(stats.get("augmented_frame") or {}).get("sha256"),
        samples=str(samples),
    )
    if int(stats.get("valid_rows", rows)) != rows:
        entry.update(verified=False, note=f"sample_stats says {stats.get('valid_rows')} rows, "
                                          f"samples.csv has {rows}")
    return entry


def collect(card: Card, seeds=DEFAULT_SEEDS, *, smoke: bool = False,
            rules_root: Path | None = None) -> dict:
    """Recompute every Gate 2 input from the saved samples, in this process."""
    settings = load_rules_config()
    seeds = [int(s) for s in seeds]
    metrics: dict[str, dict] = {setting: {stage: {} for stage in STAGES} for setting in SETTINGS}
    floor: dict[str, dict] = {}
    utility: dict[str, dict] = {stage: {} for stage in STAGES}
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
        floor[str(seed)] = floor_scored["association"][GATE_GROUP]

        for setting in SETTINGS:
            for stage in STAGES:
                folder = samples_dir(card, seed, stage, setting, smoke=smoke)
                entry = _table_entry(folder, stage, setting, seed)
                tables.append(entry)
                if not entry["verified"]:
                    continue
                table = read_table(folder / "samples.csv", card)
                order_path = folder / "order.csv"
                orders = pd.read_csv(order_path) if order_path.exists() else None
                stats = json.loads((folder / "sample_stats.json").read_text())
                scored = score_table(
                    card, seed, table, test=test, train=train, rule_sets=rule_sets,
                    settings=settings, label=f"{stage}_{setting}_s{seed}", orders=orders,
                    sample_stats=stats, augmented=augmented,
                )
                metrics[setting][stage][str(seed)] = scored["association"][GATE_GROUP]
                if setting == GATE_SETTING:
                    utility[stage][str(seed)] = scored["utility"]["primary"]
                artifacts[f"{stage}_{setting}_s{seed}"] = str(folder)

    return {
        "dataset": card.name,
        "card_sha256": card.sha256,
        "seeds": seeds,
        "group": GATE_GROUP,
        "metrics": metrics,
        "floor": floor,
        "utility": utility,
        "tables": tables,
        "artifacts": artifacts,
    }


# ------------------------------------------------------------------ reporting
def _row(label: str, entry: dict | None) -> dict:
    entry = entry or {}
    return {
        "table": label,
        "wMAE": entry.get("wMAE"),
        "exaggeration": entry.get("exaggeration"),
        "exception_retention": entry.get("exception_retention"),
        "hardening_rate": entry.get("hardening_rate"),
        "n_rules": entry.get("n_rules"),
    }


def to_markdown(card: Card, inputs: dict, result: dict) -> str:
    seeds = _seeds(inputs)
    lines = [
        f"# Gate 2: {card.name}",
        "",
        f"**Verdict: {result['verdict']}**",
        "",
        "Protocol §9, applied mechanically to **target rules, model setting**, with the",
        "default setting reported alongside (§9.2). Thresholds were fixed before any result",
        "and are the same for every dataset (§13 G9). The two settled readings are used:",
        "exaggeration is measured relative to the floor (Q2), and condition (c) must hold in",
        "every seed (Q3).",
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
        "- every number below was recomputed from the saved samples by `python -m assoc.gate2`,",
        "  not read from a score file.",
        "",
    ]
    for key in sorted(inputs["artifacts"]):
        lines.append(f"- `{key}`: `{inputs['artifacts'][key]}`")
    lines += ["", "## Preconditions (§9.1)", ""]
    pre = result["preconditions"]
    lines += [
        f"- tables verified: {pre['tables_verified']} of {pre['tables_expected']}, "
        f"each needing exactly {pre['rows_per_table']} rows",
        f"- parse-failure rate below {pre['parse_failure_max']} in every table (S55)",
        f"- utility sanity: B's mean primary utility may not fall more than "
        f"{pre['utility_tolerance']} below A's. "
        f"A: {pre['mean_primary_utility'].get('A')}, B: {pre['mean_primary_utility'].get('B')}",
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
                    "table": f"{t['stage']}/{t['setting']} s{t['seed']}",
                    "rows": t.get("rows"),
                    "parse_failure_rate": t.get("parse_failure_rate"),
                    "verified": t.get("verified"),
                    "note": t.get("note") or "",
                }
                for t in inputs["tables"]
            ]
        ),
        "",
        f"## Metrics, {GATE_GROUP} rules",
        "",
    ]
    for setting in SETTINGS:
        rows = []
        for seed in seeds:
            rows.append(_row(f"floor s{seed}", inputs["floor"].get(str(seed))))
            for stage in STAGES:
                rows.append(
                    _row(
                        f"{stage} s{seed}",
                        inputs["metrics"].get(setting, {}).get(stage, {}).get(str(seed)),
                    )
                )
        lines += [f"### {setting} setting", "", markdown_table(rows), ""]

    if result["model_setting"] is None:
        lines += ["## Conditions", "", "Not evaluated: a precondition failed (§9.1).", ""]
        return "\n".join(lines) + "\n"

    lines += ["## Conditions per seed (§9.2)", ""]
    for block, title in ((result["model_setting"], "model setting"),
                         (result["default_setting"], "default setting")):
        if block is None:
            continue
        rows = []
        for seed in seeds:
            entry = block["per_seed"][str(seed)]
            rows.append(
                {
                    "seed": seed,
                    "B wMAE": entry["wMAE"],
                    "floor wMAE": entry["floor_wMAE"],
                    "(a) B >= floor + 0.02": entry["a"],
                    "B exag - floor exag": entry["exaggeration_minus_floor"],
                    "(b) |rel| >= 0.01": entry["b_magnitude_ok"],
                    "sign": entry["b_sign"],
                    "B retention": entry["exception_retention"],
                    "(c) outside [0.8, 1.25]": entry["c"],
                }
            )
        lines += [
            f"### {title}",
            "",
            markdown_table(rows),
            "",
            f"- condition (a): **{block['conditions']['a']}**",
            f"- condition (b): **{block['conditions']['b']}** (same sign in every seed, "
            f"magnitude at least {EXAGGERATION_MARGIN})",
            f"- condition (c): **{block['conditions']['c']}**",
            "",
        ]

    lines += [
        "## B versus A (model setting)",
        "",
        markdown_table(
            [
                {"seed": seed, **result["strongest_case"]["per_seed"][str(seed)]}
                for seed in seeds
            ]
        ),
        "",
        f"- strongest case (B's wMAE at least A's + {STRONGEST_MARGIN} in every seed): "
        f"**{result['strongest_case']['holds']}**",
        "",
        '## "STOP: no problem" check',
        "",
        f"- holds: **{result['no_problem']['holds']}**",
        "",
    ]
    if result["verdict"] in (VERDICT_MIXED, VERDICT_SAMPLER, VERDICT_NO_PROBLEM):
        lines += ["Then wait for the user (§9.2).", ""]
    return "\n".join(lines) + "\n"


def run(card: Card, seeds=DEFAULT_SEEDS, *, smoke: bool = False,
        rules_root: Path | None = None, docs_dir: Path | None = None,
        results_dir: Path | None = None) -> dict:
    inputs = collect(card, seeds, smoke=smoke, rules_root=rules_root)
    result = apply_gate2(inputs)

    docs = Path(docs_dir) if docs_dir else REPO / "docs" / "ar" / card.name
    docs.mkdir(parents=True, exist_ok=True)
    report = docs / "gate2.md"
    report.write_text(to_markdown(card, inputs, result))

    out_dir = Path(results_dir) if results_dir else results_root() / card.name
    out_dir.mkdir(parents=True, exist_ok=True)
    payload = {
        "dataset": card.name,
        "card_sha256": card.sha256,
        "verdict": result["verdict"],
        "reasons": result["reasons"],
        "seeds": inputs["seeds"],
        "group": inputs["group"],
        "inputs": {
            "floor": inputs["floor"],
            "metrics": inputs["metrics"],
            "utility": inputs["utility"],
            "tables": inputs["tables"],
            "artifacts": inputs["artifacts"],
        },
        "preconditions": result["preconditions"],
        "model_setting": result["model_setting"],
        "default_setting": result["default_setting"],
        "strongest_case": result["strongest_case"],
        "no_problem": result["no_problem"],
        "settled_questions": result.get("settled_questions"),
        "report": str(report),
    }
    write_json(out_dir / "gate2.json", payload)
    print(f"[gate2] {card.name}: {result['verdict']}")
    for reason in result["reasons"]:
        print(f"  - {reason}")
    print(f"[gate2] report: {report}")
    return payload


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Apply Gate 2 to one dataset (protocol §9).")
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
    except (Gate2Error, ScoreError, DataError) as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 1
    # A verdict is a note beside the results, not a failure (the user, 2026-10-28):
    # the job succeeds whatever it says. Errors above still exit 1.
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
