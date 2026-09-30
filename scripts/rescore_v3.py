"""Re-score finished runs with the metrics the 2026-09-27 audit found missing.

    python scripts/rescore_v3.py <dataset> [<dataset> ...]

Reads each runs/<dataset>/<run>/metrics.json and its saved samples, and writes
metrics_v3.json BESIDE it. metrics.json and runs/all_runs.csv are never
touched, so old and corrected numbers sit side by side. An existing
metrics_v3.json is kept unless --overwrite is given.

Per temperature it adds:

  utility_tstr    recomputed with the fixed class set (DPOUtils line ~330):
                  macro F1 over every REAL class, not just the classes the
                  synthetic sample contains. Classification targets only; a
                  regression target is unaffected by the fix and is copied.
  yield           share of ALL generated rows that are readable and break no
                  learnable FD. The violation rate alone is measured on the
                  rows that parse, so a model that makes rows unreadable looks
                  cleaner than it is (BRFSS dpo_t3_100 discarded 27.9%).
  fd_standardised violations per 10,000 rows with the per-bucket rates
                  re-weighted to the REAL test split's key-frequency mix, so a
                  model cannot improve its aggregate by generating fewer rare
                  keys.
  glued_rows      rows where a value is written onto "is" with no space
                  ("is1.0"): probability DPO displaced onto an untrained token.
"""

import argparse
import glob
import gzip
import json
import os
import re
import sys

import numpy as np
import pandas as pd
import yaml

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dataset_utils import load_split  # noqa: E402
from evaluate_fd import utility_sample, utility_target  # noqa: E402
from fd_metrics import bucket_label  # noqa: E402
from fd_spec import FDSet, canonicalize  # noqa: E402

GLUED = re.compile(r" is(?=\S)")
# Not a learnable rule: BMI is arithmetic on weight and height, ~89% violated
# in every arm. Left in the per-rule tables, left out of the yield.
UNLEARNABLE = {"wtkg_htm_to_bmi"}


def utility(cfg, train, test, df_gen, n_util, seed):
    from DPOUtils import train_and_predict
    target = utility_target(cfg, train)
    valid = {canonicalize(v) for v in train[target].unique()}
    keep = df_gen[target].map(lambda v: canonicalize(v) in valid)
    df_util = utility_sample(df_gen[keep], n_util, seed)
    _, _, _, util = train_and_predict(df_util, target, model_type="xgboost",
                                      test_df=test, return_metrics=True, task=cfg.get("task"))
    util["n_dropped_invalid_target"] = int((~keep).sum())
    return util


def standardised(fs, fd, g, test, buckets):
    sup, mp = fs.support[fd.id], fs.mappings[fd.id]
    tk = fs._keys(test, fd)
    tk = tk[tk.map(lambda k: k in mp)]
    w = tk.map(lambda k: bucket_label(sup.get(k, 0), buckets)).value_counts(normalize=True)
    mask, info = fs.violations(g, fd)
    keys = fs._keys(g, fd)
    ev = keys.map(lambda k: k in mp) & ~keys.map(lambda k: any(v is None for v in k))
    ev &= g[fd.dependent].map(canonicalize).notna()
    rate_b = mask[ev].groupby(keys[ev].map(lambda k: bucket_label(sup.get(k, 0), buckets))).mean()
    common = [b for b in w.index if b in rate_b.index]
    std = sum(w[b] * rate_b[b] for b in common) / sum(w[b] for b in common) if common else float("nan")
    return {
        "raw_per_10k": 1e4 * info["n_violations"] / max(info["n_evaluated"], 1),
        "standardised_per_10k": 1e4 * std,
        "buckets_missing_from_sample": [b for b in w.index if b not in rate_b.index],
    }


def rescore_run(run_dir, cfg, train, test, fs, overwrite):
    out_path = os.path.join(run_dir, "metrics_v3.json")
    if os.path.exists(out_path) and not overwrite:
        print(f"  skip {run_dir}: metrics_v3.json exists")
        return
    old = json.load(open(os.path.join(run_dir, "metrics.json")))
    seed = old.get("seed", 1234)
    n_util = min(len(train), int(cfg["eval"]["n_eval_rows"]))
    buckets = cfg["eval"].get("frequency_buckets", [1, 10, 100, 1000])
    classification = cfg.get("task") == "classification"
    res = {"metrics_version": 3, "source": "metrics.json", "by_temperature": {}}
    for T, blk in old["by_temperature"].items():
        csv = os.path.join(run_dir, "samples", f"T{T}.csv")
        if not os.path.exists(csv):
            continue
        g = pd.read_csv(csv)
        mal = blk["malformed"]
        readable = mal["kept"] / mal["generated_total"]
        bad = np.zeros(len(g), bool)
        per_fd = {}
        for fd in fs:
            per_fd[fd.id] = standardised(fs, fd, g, test, buckets)
            if fd.id not in UNLEARNABLE:
                bad |= fs.violations(g, fd)[0].to_numpy(bool)
        raw = os.path.join(run_dir, "samples", f"T{T}_raw.jsonl.gz")
        glued = None
        if os.path.exists(raw):
            with gzip.open(raw, "rt") as f:
                glued = sum(1 for line in f if GLUED.search(json.loads(line)["text"]))
        entry = {
            "yield": readable * (1 - bad.mean()),
            "readable": readable,
            "fd_clean_of_readable": 1 - bad.mean(),
            "fd_standardised": per_fd,
            "glued_rows": glued,
            "generated_total": mal["generated_total"],
        }
        if classification:
            print(f"  {run_dir} T={T}: utility ...", flush=True)
            entry["utility_tstr"] = utility(cfg, train, test, g, n_util, seed)
            entry["utility_tstr_v2_for_reference"] = blk.get("utility_tstr")
        else:
            entry["utility_tstr"] = blk.get("utility_tstr")
        res["by_temperature"][T] = entry
    with open(out_path, "w") as f:
        json.dump(res, f, indent=1, default=float)
    print(f"  wrote {out_path}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("datasets", nargs="+")
    p.add_argument("--overwrite", action="store_true")
    p.add_argument("--runs", nargs="*", default=None, help="run ids; default every run with metrics.json")
    args = p.parse_args()
    for ds in args.datasets:
        cfg = yaml.safe_load(open(f"datasets/{ds}/dataset.yaml"))
        train, test = load_split(f"datasets/{ds}/data/{cfg['outputs']['primary']}")
        fs = FDSet.from_config(cfg).fit(train)
        runs = args.runs or sorted(os.path.basename(os.path.dirname(m))
                                   for m in glob.glob(f"runs/{ds}/*/metrics.json"))
        for r in runs:
            rescore_run(os.path.join("runs", ds, r), cfg, train, test, fs, args.overwrite)


if __name__ == "__main__":
    main()
