"""A/B/C results for the ReTabSyn paper datasets (ACTUAL), written into the repo.

Reads runs/<setting>/phase1/scores/<label>_s<k>/summary.json (only folders with DONE)
and writes
    docs/ar/results/results_paper_datasets.md   mean over seeds, per-seed gap closed
    results/ar/paper_datasets_abc.csv    every number, per seed
Gap closed = (B - C) / (B - Real) on target wMAE, per seed.

Moved here from ~/.ar_watch/abc_table.py on 2026-12-13, when the old watcher was
deleted. Run it as a job (no computation on the login node):
    sbatch slurm/ar/cpu_task.sbatch python results/ar/paper_datasets_abc_table.py
"""
import csv
import json
import statistics as st
from datetime import datetime
from pathlib import Path

REPO = Path("/u/student/2023/es23btech11010/ReTabSyn")
SETTINGS = ["bean", "bean_n6000", "churn", "churn_n6000", "htru2", "htru2_n6000",
            "magic", "magic_n6000", "shoppers", "shoppers_n6000", "obesity", "wilt"]
STAGES = [("floor_and_real", "Real"), ("A_model", "GReaT (A)"), ("B_model", "ReTabSyn (B)"),
          ("C_model", "CaRTS (C, all rules)")]
METRICS = [("target_wMAE", "target-rule error (wMAE, lower better)"),
           ("heldout_wMAE", "held-out-rule error (wMAE, lower better)"),
           ("primary_utility", "utility (AUROC; macro one-vs-rest for multiclass)"),
           ("parse_failure_rate", "unreadable rows")]


def val(setting, label, key, seed):
    p = REPO / f"runs/{setting}/phase1/scores/{label}_s{seed}"
    if not (p / "DONE").exists():
        return None
    return json.loads((p / "summary.json").read_text()).get(key)


def main():
    rows = []
    for setting in SETTINGS:
        for label, name in STAGES:
            for s in range(3):
                for key, _ in METRICS:
                    v = val(setting, label, key, s)
                    if v is not None:
                        rows.append({"setting": setting, "stage": name, "label": label,
                                     "seed": s, "metric": key, "value": v})
    with open(REPO / "results/ar/paper_datasets_abc.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["setting", "stage", "label", "seed", "metric", "value"])
        w.writeheader()
        w.writerows(rows)

    out = ["# ReTabSyn paper datasets: A, B, C (ACTUAL)", "",
           f"Generated {datetime.now():%Y-%m-%d %H:%M} from `runs/<setting>/phase1/scores/<label>_s<k>/summary.json` "
           "(scored folders with `DONE` only). Mean over seeds 0-2; `(k/3)` marks a mean over fewer seeds, "
           "`--` not scored yet. Every number per seed: `results/ar/paper_datasets_abc.csv`.", "",
           "Settings: 1,000 real rows + SMOTE, and 6,000 real rows (`_n6000`). C = CaRTS calibration DPO "
           "on all target rules, adult's selected point. Gap closed = (B - C) / (B - Real) on target-rule error, per seed.", ""]
    for setting in SETTINGS:
        metric = val(setting, "floor_and_real", "utility_metric", 0) or "?"
        out += [f"## {setting}", "", "| | " + " | ".join(n for _, n in STAGES) + " |",
                "|---|" + "---|" * len(STAGES)]
        for key, name in METRICS:
            cells = []
            for label, _ in STAGES:
                if label == "floor_and_real" and key == "parse_failure_rate":
                    cells.append("n/a")
                    continue
                v = [x for x in (val(setting, label, key, s) for s in range(3)) if x is not None]
                cells.append("--" if not v else f"{st.mean(v):.3f}" + ("" if len(v) == 3 else f" ({len(v)}/3)"))
            out.append(f"| {name} | " + " | ".join(cells) + " |")
        g = []
        for s in range(3):
            b, r, c = (val(setting, l, "target_wMAE", s) for l in ("B_model", "floor_and_real", "C_model"))
            if None not in (b, r, c) and b != r:
                g.append((b - c) / (b - r))
        out.append("")
        if g:
            out.append(f"C closes **{100 * st.mean(g):.0f}%** of B's target-rule gap "
                       f"(seeds: {', '.join(f'{100 * x:.0f}%' for x in g)}). Utility metric: {metric}.")
        else:
            out.append(f"C not scored yet. Utility metric: {metric}.")
        out.append("")
    (REPO / "docs/ar/results/results_paper_datasets.md").write_text("\n".join(out))


if __name__ == "__main__":
    main()
