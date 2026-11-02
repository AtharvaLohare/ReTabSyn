"""Results summary across datasets: every metric, every seed, named as it is computed.

    python -m assoc.summary --datasets <d> [<d> ...] [--seeds 0 1 2] [--preface <md>] [--out <md>]

A report beside the protocol (the full report is phase R). Nothing is re-scored: every
number is read from a finished score run (`score.json`), the post-hoc efficiency table,
the confidence-band report and the gate files, and each table names its source. Metrics
are never pooled across datasets (protocol §11).
"""
from __future__ import annotations

import argparse
import csv
import json
import statistics
import sys
from pathlib import Path
from typing import Sequence

from .cards import load_card
from .paths import results_root
from .vanilla import scores_dir

# (score folder label, name in the tables). A label is shown only when every seed has it.
TABLES_MODEL = [
    ("floor_and_real", "Real training rows (floor)"),
    ("A_model", "A: GReaT fine-tune"),
    ("B_model", "B: ReTabSyn DPO"),
    ("C_model", "C: joint calibration DPO"),
    ("C_single_model", "C, first version (single-value pairs)"),
    ("C_top20_model", "C_top20: C raked on the 20 top-leverage target rules"),
    ("D1_", "D1: filter B's rows"),
    ("D2_", "D2: rejection sampling from B"),
    ("D3_", "D3: importance resampling of B (raking)"),
]
TABLES_DEFAULT = [
    ("A_default", "A: GReaT fine-tune"),
    ("B_default", "B: ReTabSyn DPO"),
    ("C_default", "C: joint calibration DPO"),
    ("C_single_default", "C, first version (single-value pairs)"),
    ("C_top20_default", "C_top20: C raked on the 20 top-leverage target rules"),
]
FLOOR, BASELINE = "floor_and_real", "B_model"
SAMPLED = {"A_model", "B_model", "C_model", "C_single_model", "C_top20_model"}

GLOSSARY = """\
## How to read the metrics

Every rule k is "if A_k then b_k", mined on one half of the training rows and validated on the
other half. Its **confidence** is P(b_k | A_k). c_k is the confidence on the real **test split**
(the truth), ĉ_k the same ratio on the table being scored, w_k the share of test rows inside A_k.

| metric | definition | good value |
|---|---|---|
| **wMAE** (weighted mean absolute error of rule confidence) | Σ w_k \\|ĉ_k − c_k\\| / Σ w_k | low; the floor is what the real training rows score |
| **target rules** | the rules C was calibrated on (confidence target t_k from the training rows; C_top20 was raked on 20 of them but is scored on all) | |
| **held-out rules** | validated rules C never saw; they test whether the repair carries over | |
| **hard rules** | rules with t_k ≥ 0.98 (near-certain), scored separately | |
| **share of B's gap closed** | (wMAE_B − wMAE_table) / (wMAE_B − wMAE_floor), per seed | 100% = back to the floor, 0% = no better than B, < 0 = worse than B |
| **exaggeration** | Σ w_k (ĉ_k − c_k) · sign(c_k − r_k) / Σ w_k, r_k = base rate of b_k | 0; positive = associations stronger than real |
| **hardening rate** | share of soft rules (0.70 ≤ c_k ≤ 0.97) that the table makes near-certain (ĉ_k ≥ 0.99) | 0% |
| **exception retention** | median over the same soft rules of (1 − ĉ_k) / (1 − c_k): how many of the real exceptions survive | 1.0; below 1 = exceptions erased |
| **primary utility** | mean AUROC on the test split of six classifiers trained on the table (logistic regression, naive Bayes, decision tree, random forest, XGBoost, CatBoost) | high |
| **parse-failure rate** | share of generated texts that are not a valid row | 0% |
| **exact-copy share** | share of table rows identical to a training row | low |
| **median DCR** | median distance from a table row to its closest training row | not much below the real hold-out's |
| **forbidden-pair rate** | share of rows with a value pair never seen together in real data | near the real test rate |

**Model setting** = sampling at temperature 1.0 with no top-k (the model's own distribution); all
headline tables use it. **Default setting** = temperature 0.7, top-k 50 (the library default).
"""


class SummaryError(ValueError):
    pass


# ---------------------------------------------------------------- loading
def _label_folder(root: Path, label: str, seed: int) -> Path:
    # D1-D3 folders are "D1_s0"; the others are "<label>_s0".
    return root / (f"{label}s{seed}" if label.endswith("_") else f"{label}_s{seed}")


def load_scores(card, seeds: Sequence[int]) -> dict:
    """{label: [score.json per seed]} for every label finished on every seed."""
    root = scores_dir(card)
    out = {}
    for label, _ in TABLES_MODEL + TABLES_DEFAULT:
        runs = []
        for seed in seeds:
            folder = _label_folder(root, label, seed)
            if not (folder / "DONE").exists() or not (folder / "score.json").exists():
                break
            runs.append(json.loads((folder / "score.json").read_text()))
        if len(runs) == len(seeds):
            out[label] = runs
    if FLOOR not in out or BASELINE not in out:
        raise SummaryError(f"{card.name}: the floor and B must be scored on every seed ({root})")
    return out


def _read_json(path: Path):
    return json.loads(path.read_text()) if path.exists() else None


# ---------------------------------------------------------------- metrics
def _assoc(run, group, key):
    return (run.get("association") or {}).get(group, {}).get(key)


def metric(run: dict, name: str):
    if name.startswith("assoc:"):
        _, group, key = name.split(":")
        return _assoc(run, group, key)
    return {
        "utility": lambda r: (r.get("utility") or {}).get("primary"),
        "parse": lambda r: (r.get("sampling") or {}).get("parse_failure_rate"),
        "exact_copy": lambda r: (r.get("privacy") or {}).get("exact_copy_share"),
        "dcr": lambda r: ((r.get("privacy") or {}).get("dcr") or {}).get("median"),
        "forbidden": lambda r: (r.get("forbidden") or {}).get("rate"),
    }[name](run)


def gap_closed(scores: dict, label: str, group: str) -> list:
    out = []
    for b, f, t in zip(scores[BASELINE], scores[FLOOR], scores[label]):
        vb, vf, vt = (_assoc(r, group, "wMAE") for r in (b, f, t))
        out.append(None if None in (vb, vf, vt) or vb == vf else (vb - vt) / (vb - vf))
    return out


def _mean(xs):
    xs = [x for x in xs if x is not None]
    return statistics.mean(xs) if xs else None


def _fmt(x, kind):
    if x is None:
        return "–"
    if kind == "pct":
        return f"{100 * x:.1f}%"
    if kind == "pct0":
        return f"{round(100 * x) or 0:.0f}%"           # no "-0%"
    if kind == "signed":
        return f"{x:+.3f}"
    return f"{x:.3f}"


# ---------------------------------------------------------------- tables
def metric_table(scores, tables, name, kind, seeds, *, closed_group=None, skip=()):
    head = "| table | " + " | ".join(f"seed {s}" for s in seeds) + " | mean |"
    rule = "|---|" + "---:|" * (len(seeds) + 1)
    if closed_group:
        head += " B's gap closed (" + " / ".join(f"s{s}" for s in seeds) + ") | mean closed |"
        rule += "---:|---:|"
    lines = [head, rule]
    for label, shown in tables:
        if label not in scores or label in skip:
            continue
        vals = [metric(r, name) for r in scores[label]]
        if all(v is None for v in vals):
            continue
        cells = [_fmt(v, kind) for v in vals] + [_fmt(_mean(vals), kind)]
        if closed_group:
            if label in (FLOOR, BASELINE, "A_model"):          # A is not a repair of B
                cells += ["–", "–"]
            else:
                closed = gap_closed(scores, label, closed_group)
                cells += [" / ".join(_fmt(c, "pct0") for c in closed), _fmt(_mean(closed), "pct0")]
        bold = label in ("C_model",)
        lines.append(f"| {'**' + shown + '**' if bold else shown} | " + " | ".join(cells) + " |")
    return "\n".join(lines)


def rule_counts(scores, seeds):
    lines = ["| rules | " + " | ".join(f"seed {s}" for s in seeds) + " |",
             "|---|" + "---:|" * len(seeds)]
    for group, shown in (("target", "target rules"), ("heldout", "held-out rules"), ("hard", "hard rules")):
        lines.append(f"| {shown} | " + " | ".join(
            str(_assoc(r, group, "n_rules_total")) for r in scores[FLOOR]) + " |")
    return "\n".join(lines)


def efficiency_table(card, seeds):
    path = results_root() / card.name / "phase2" / "posthoc_efficiency.csv"
    if not path.exists():
        return None, path
    rows = [r for r in csv.DictReader(path.open()) if int(r["seed"]) in set(seeds)]
    lines = ["| seed | D2 rows kept (of 10,000 wanted) | D2 acceptance | D3 effective sample size | D3 duplicate rows | rules raking cannot reach |",
             "|---|---:|---:|---:|---:|---:|"]
    by = {(int(r["seed"]), r["table"]): r for r in rows}
    for s in seeds:
        d2, d3 = by.get((s, "D2"), {}), by.get((s, "D3"), {})
        f = lambda v, k: "–" if v in (None, "") else _fmt(float(v), k)
        lines.append(f"| {s} | {d2.get('rows', '–')} | {f(d2.get('acceptance'), 'pct')} | "
                     f"{f(d3.get('ess_fraction'), 'pct')} | {f(d3.get('duplicate_share'), 'pct')} | "
                     f"{int(float(d3['rules_stuck'])) if d3.get('rules_stuck') else '–'} |")
    return "\n".join(lines), path


def bands_table(card, seeds):
    path = results_root() / card.name / "confidence_bands.json"
    data = _read_json(path)
    if not data:
        return None, path
    bands = [b for b in next(iter(next(iter(data["seeds"].values())).values()))["target"] if b != "all"]
    lines = ["| rules | band of t_k | rules (" + " / ".join(f"s{s}" for s in seeds) + ") | B wMAE (mean) | "
             "C wMAE (mean) | D3 wMAE (mean) | C closed (" + " / ".join(f"s{s}" for s in seeds)
             + ") | D3 closed (mean) |",
             "|---|---|---:|---:|---:|---:|---:|---:|"]
    for group, shown in (("target", "target"), ("heldout", "held-out")):
        for band in bands:
            def w(label):
                return [data["seeds"][str(s)].get(label, {}).get(group, {}).get(band, {}).get("wMAE") for s in seeds]
            n = [data["seeds"][str(s)][BASELINE][group][band]["n_rules"] for s in seeds]
            b, f, c, d3 = w(BASELINE), w(FLOOR), w("C_model"), w("D3")
            closed = lambda t: [None if None in (bi, fi, ti) or bi == fi else (bi - ti) / (bi - fi)
                                for bi, fi, ti in zip(b, f, t)]
            lines.append(f"| {shown} | {band} | {' / '.join(map(str, n))} | {_fmt(_mean(b), 'f')} | "
                         f"{_fmt(_mean(c), 'f')} | {_fmt(_mean(d3), 'f')} | "
                         f"{' / '.join(_fmt(x, 'pct0') for x in closed(c))} | {_fmt(_mean(closed(d3)), 'pct0')} |")
    return "\n".join(lines), path


def gate_notes(card):
    root = results_root() / card.name
    notes = []
    for shown, path, key in (("Gate 2", root / "gate2.json", "verdict"),
                             ("Lever check", root / "phase2" / "lever_check.json", "escalate"),
                             ("Go/no-go", root / "phase2" / "gonogo.json", "verdict")):
        data = _read_json(path)
        if data is None:
            continue
        value = data.get(key)
        if key == "escalate":
            value = "escalate" if value else "no escalation"
        reasons = data.get("reasons") or []
        why = f" ({len(reasons)} reasons, first: {reasons[0]})" if reasons else ""
        notes.append(f"- {shown}: {value}{why} -- noted, not blocking. `{path.relative_to(results_root().parent.parent)}`")
    sel = _read_json(root / "phase2" / "tuning_selection.json")
    if sel:
        notes.append(f"- Tuning (seed 0, training side): selected `{sel['selected_id']}` "
                     f"(training-side target wMAE {sel['selected_wMAE']:.4f}).")
    return notes


def dataset_section(card, seeds) -> tuple[str, dict]:
    scores = load_scores(card, seeds)
    src = scores_dir(card)
    rel = src.relative_to(results_root().parent.parent) if src.is_relative_to(results_root().parent.parent) else src
    parts = [f"## {card.name}", "",
             f"Label: **ACTUAL**. Test split {scores[FLOOR][0]['test_rows']:,} rows; training rows "
             f"{scores[FLOOR][0]['train_rows']:,}; synthetic tables 10,000 rows. Source: `{rel}/<table>_s<seed>/score.json`.",
             "", rule_counts(scores, seeds), ""]
    skip_sampled = {label for label, _ in TABLES_MODEL if label not in SAMPLED}
    blocks = [
        ("Target-rule wMAE (model setting)", "assoc:target:wMAE", "f", "target", ()),
        ("Held-out-rule wMAE (model setting)", "assoc:heldout:wMAE", "f", "heldout", ()),
        ("Hard-rule wMAE (model setting)", "assoc:hard:wMAE", "f", None, ()),
        ("Target-rule exaggeration (model setting)", "assoc:target:exaggeration", "signed", None, ()),
        ("Hardening rate, target rules (model setting)", "assoc:target:hardening_rate", "pct", None, ()),
        ("Exception retention, target rules (model setting)", "assoc:target:exception_retention", "f", None, ()),
        ("Primary utility: mean AUROC (model setting)", "utility", "f", None, ()),
        ("Parse-failure rate (model setting)", "parse", "pct", None, skip_sampled),
        ("Forbidden-pair rate (model setting)", "forbidden", "pct", None, ()),
        ("Exact-copy share (model setting)", "exact_copy", "pct", None, (FLOOR,)),
        ("Median DCR (model setting)", "dcr", "f", None, (FLOOR,)),
    ]
    holdout = [(((r.get("privacy") or {}).get("reference") or {}).get("holdout_dcr") or {}).get("median")
               for r in scores[BASELINE]]
    real_forbidden = [(r.get("forbidden") or {}).get("real_test_rate") for r in scores[FLOOR]]
    notes = {
        "forbidden": f"Real test split, same pairs: {' / '.join(_fmt(x, 'pct') for x in real_forbidden)}.",
        "dcr": f"Real test rows to the training rows (reference): {' / '.join(_fmt(x, 'f') for x in holdout)}. "
               "The floor is left out of both privacy tables: it is the training rows themselves.",
    }
    for title, name, kind, closed, skip in blocks:
        parts += [f"### {title}", "", metric_table(scores, TABLES_MODEL, name, kind, seeds,
                                                   closed_group=closed, skip=skip), ""]
        if name in notes:
            parts += [notes[name], ""]
    parts += ["### Target-rule wMAE (default setting)", "",
              metric_table(scores, TABLES_DEFAULT, "assoc:target:wMAE", "f", seeds), ""]
    eff, eff_path = efficiency_table(card, seeds)
    if eff:
        parts += ["### Cost of the post-hoc baselines", "",
                  f"From `{eff_path.relative_to(results_root().parent.parent)}`. D2 and D3 work on B's "
                  "30,000-row pool; raking cannot create rows B never generated.", "", eff, ""]
    bands, bands_path = bands_table(card, seeds)
    if bands:
        parts += ["### By confidence band (t_k below / at or above the threshold)", "",
                  f"From `{bands_path.relative_to(results_root().parent.parent)}`.", "", bands, ""]
    notes = gate_notes(card)
    if notes:
        parts += ["### Gate notes (checks, not deciders)", ""] + notes + [""]
    return "\n".join(parts), scores


def cross_table(all_scores: dict) -> str:
    lines = ["| dataset | target wMAE: floor / A / B / C / D3 | C: B's target gap closed | "
             "C: B's held-out gap closed | D3: target / held-out closed | hardening B → C | utility A / B / C |",
             "|---|---|---:|---:|---:|---|---|"]
    for name, sc in all_scores.items():
        m = lambda label, key: _mean([metric(r, key) for r in sc[label]]) if label in sc else None
        w = " / ".join(_fmt(m(l, "assoc:target:wMAE"), "f") for l in (FLOOR, "A_model", BASELINE, "C_model", "D3_"))
        cc = lambda label, g: _fmt(_mean(gap_closed(sc, label, g)), "pct0") if label in sc else "–"
        lines.append(f"| {name} | {w} | {cc('C_model', 'target')} | {cc('C_model', 'heldout')} | "
                     f"{cc('D3_', 'target')} / {cc('D3_', 'heldout')} | "
                     f"{_fmt(m(BASELINE, 'assoc:target:hardening_rate'), 'pct0')} → "
                     f"{_fmt(m('C_model', 'assoc:target:hardening_rate'), 'pct0')} | "
                     + " / ".join(_fmt(m(l, "utility"), "f") for l in ("A_model", BASELINE, "C_model")) + " |")
    return "\n".join(lines)


def run(datasets: Sequence[str], seeds: Sequence[int], *, preface: Path | None = None,
        out: Path | None = None) -> Path:
    sections, all_scores = [], {}
    for name in datasets:
        text, scores = dataset_section(load_card(name), seeds)
        sections.append(text)
        all_scores[name] = scores
    doc = ["# Results: " + ", ".join(datasets), "",
           "Generated by `python -m assoc.summary --datasets " + " ".join(datasets)
           + "` from the files each table names. Means are over seeds " + ", ".join(map(str, seeds))
           + "; metrics are never pooled across datasets.", ""]
    if preface:
        doc += [Path(preface).read_text().strip(), ""]
    doc += ["## Across datasets (means over seeds, model setting)", "", cross_table(all_scores), "",
            GLOSSARY] + sections
    out = Path(out) if out else results_root() / "summary.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(doc).rstrip() + "\n")
    return out


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Results summary across datasets (a report).")
    parser.add_argument("--datasets", nargs="+", required=True)
    parser.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2])
    parser.add_argument("--preface", default=None, help="markdown inserted after the title")
    parser.add_argument("--out", default=None, help="default results/ar/summary.md")
    args = parser.parse_args(argv)
    try:
        path = run(args.datasets, args.seeds, preface=args.preface, out=args.out)
    except SummaryError as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 1
    print(f"[ok] {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
