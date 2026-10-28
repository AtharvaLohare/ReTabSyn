"""Rule error by confidence band: a report beside the protocol, not part of it.

    python -m assoc.bands --dataset <d> [--seeds 0 1 2] [--thresholds 0.8]

The protocol mines every rule from confidence 0.5 up (S22) and gates on
[0.6, 0.97] (S29). Some readers want the strong rules on their own, so this
splits each scored table's target and held-out wMAE by the rule's frozen
1,000-row target t_k: below and at-or-above each threshold (status.md §2.25).

Nothing is re-scored. Every number comes from the per-rule table a score run
already saved (`score.json`: the test-split confidence and weight next to the
table's own confidence), so the test split is not read again, and the full
band reproduces the table's reported wMAE exactly. Hard rules (t_k >= 0.98,
S25) are their own group and are not split here.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Sequence

from .cards import load_card
from .paths import results_root
from .runs import write_json
from .vanilla import scores_dir

GROUPS = ("target", "heldout")
FLOOR = "floor_and_real"      # the real 1,000 rows (`score.py --floor`)
BASELINE = "B_model"          # B in the model setting, whose gap the methods close


class BandsError(ValueError):
    pass


def band_labels(thresholds: Sequence[float]) -> list[str]:
    cuts = sorted(float(t) for t in thresholds)
    edges = [None] + cuts + [None]
    labels = []
    for lo, hi in zip(edges[:-1], edges[1:]):
        if lo is None:
            labels.append(f"< {hi:g}")
        elif hi is None:
            labels.append(f">= {lo:g}")
        else:
            labels.append(f"[{lo:g}, {hi:g})")
    return labels


def band_of(t: float, thresholds: Sequence[float]) -> str:
    cuts = sorted(float(x) for x in thresholds)
    labels = band_labels(cuts)
    for i, cut in enumerate(cuts):
        if t < cut:
            return labels[i]
    return labels[-1]


def band_metrics(per_rule: list[dict], thresholds: Sequence[float]) -> dict:
    """Weighted MAE per band: sum w |table - test| / sum w, as `score.py` computes it."""
    out = {label: {"n_rules": 0, "n_missing": 0, "num": 0.0, "den": 0.0}
           for label in band_labels(thresholds) + ["all"]}
    for rule in per_rule:
        t = rule.get("target_train")
        if t is None:
            continue
        test = rule.get("test") or {}
        table = rule.get("table") or {}
        for label in (band_of(float(t), thresholds), "all"):
            box = out[label]
            if test.get("conf") is None or table.get("conf") is None or test.get("w") is None:
                box["n_missing"] += 1
                continue
            box["n_rules"] += 1
            box["num"] += float(test["w"]) * abs(float(table["conf"]) - float(test["conf"]))
            box["den"] += float(test["w"])
    return {label: {"n_rules": box["n_rules"], "n_missing": box["n_missing"],
                    "wMAE": box["num"] / box["den"] if box["den"] else None}
            for label, box in out.items()}


def collect(scores_root: Path, seed: int, thresholds: Sequence[float]) -> dict:
    """Every finished score run of one seed, split by band."""
    tables = {}
    for folder in sorted(Path(scores_root).glob(f"*_s{seed}")):
        score = folder / "score.json"
        if not (folder / "DONE").exists() or not score.exists():
            continue
        data = json.loads(score.read_text())
        per_rule = data.get("per_rule") or {}
        label = folder.name[: -len(f"_s{seed}")]
        tables[label] = {group: band_metrics(per_rule.get(group) or [], thresholds)
                         for group in GROUPS}
        tables[label]["source"] = str(folder)
    return tables


def gap_closed(tables: dict, group: str, band: str) -> dict:
    """Share of B's gap to the floor closed, per table, in one group and band."""
    if FLOOR not in tables or BASELINE not in tables:
        return {}
    floor = tables[FLOOR][group][band]["wMAE"]
    base = tables[BASELINE][group][band]["wMAE"]
    if floor is None or base is None or base == floor:
        return {}
    return {name: (base - t[group][band]["wMAE"]) / (base - floor)
            for name, t in tables.items()
            if name not in (FLOOR, BASELINE) and t[group][band]["wMAE"] is not None}


def to_markdown(dataset: str, result: dict) -> str:
    lines = [f"# Rule error by confidence band: {dataset}", "",
             "A report beside the protocol (`assoc/bands.py`), not a gate. Bands are on each rule's",
             "frozen 1,000-row target t_k; wMAE is against the test split, recomputed from the saved",
             "per-rule tables. \"closed\" is the share of B's gap to the floor (the real 1,000 rows) closed.",
             ""]
    bands = band_labels(result["thresholds"]) + ["all"]
    for seed, tables in result["seeds"].items():
        for group in GROUPS:
            lines += [f"## Seed {seed}, {group} rules", "",
                      "| table | " + " | ".join(f"wMAE {b} (n)" for b in bands) + " | "
                      + " | ".join(f"closed {b}" for b in bands[:-1]) + " |",
                      "|---|" + "---|" * (2 * len(bands) - 1)]
            closed = {b: gap_closed(tables, group, b) for b in bands[:-1]}
            for name, t in tables.items():
                cells = []
                for b in bands:
                    m = t[group][b]
                    cells.append("-" if m["wMAE"] is None else f"{m['wMAE']:.4f} ({m['n_rules']})")
                for b in bands[:-1]:
                    v = closed[b].get(name)
                    cells.append("-" if v is None else f"{v:.0%}")
                lines.append(f"| {name} | " + " | ".join(cells) + " |")
            lines.append("")
    return "\n".join(lines) + "\n"


def run(card, seeds: Sequence[int], thresholds: Sequence[float], *,
        scores_root: Path | None = None, out_dir: Path | None = None) -> dict:
    if not thresholds or any(not 0.0 < float(t) < 1.0 for t in thresholds):
        raise BandsError(f"thresholds must lie in (0, 1); got {list(thresholds)}")
    root = Path(scores_root) if scores_root else scores_dir(card)
    result = {"dataset": card.name, "thresholds": sorted(float(t) for t in thresholds),
              "label": "a report beside the protocol (status.md §2.25)", "seeds": {}}
    for seed in seeds:
        tables = collect(root, int(seed), thresholds)
        if not tables:
            raise BandsError(f"no finished score runs for seed {seed} under {root}")
        result["seeds"][str(seed)] = tables
    out = Path(out_dir) if out_dir else results_root() / card.name
    out.mkdir(parents=True, exist_ok=True)
    write_json(out / "confidence_bands.json", result)
    (out / "confidence_bands.md").write_text(to_markdown(card.name, result))
    return result


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Split rule error by confidence band (a report).")
    parser.add_argument("--dataset", required=True)
    parser.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2])
    parser.add_argument("--thresholds", type=float, nargs="+", default=[0.8])
    parser.add_argument("--scores", default=None, help="score runs folder (default: the run layout)")
    parser.add_argument("--out", default=None, help="where the report goes (default results/ar/<d>/)")
    args = parser.parse_args(argv)
    try:
        result = run(load_card(args.dataset), args.seeds, args.thresholds,
                     scores_root=Path(args.scores) if args.scores else None,
                     out_dir=Path(args.out) if args.out else None)
    except BandsError as exc:
        print(f"[FAIL] {exc}", file=sys.stderr)
        return 1
    n = sum(len(t) for t in result["seeds"].values())
    print(f"[ok] {n} tables over {len(result['seeds'])} seeds -> confidence_bands.{{json,md}}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
