"""Phase 1 evaluation CLI: measure FD compliance of a trained GReaT model.

Measurement only -- nothing in the training path is touched. Produces
<out_dir>/metrics.json and appends a flat row to runs/all_runs.csv so every
phase and dataset is directly comparable.

Normally invoked through scripts/evaluate_fd.sh <dataset>, which derives every
path from datasets/<dataset>/dataset.yaml.
"""

import argparse
import csv
import gzip
import json
import os
import random
import time

import numpy as np
import pandas as pd
import torch
import yaml
from transformers import AutoModelForCausalLM, AutoTokenizer

import fd_metrics as M
from custom_begreat import FDGReaT
from DPOUtils import calculate_max_seq_len
from dataset_utils import comma_columns, load_split
from fd_spec import FDSet, canonicalize


class NumpyEncoder(json.JSONEncoder):
    """numpy scalars and tuple dict keys are not JSON-serializable by default."""

    def default(self, o):
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, (np.floating,)):
            return float(o)
        if isinstance(o, (np.ndarray,)):
            return o.tolist()
        if isinstance(o, set):
            return sorted(o)
        return super().default(o)


def load_model(args, train):
    """Load a pretrained GReaT checkpoint into FDGReaT.

    GReaT.load_from_dir is a classmethod; DPOFeatureAndTarget.py calls it on an
    instance and discards the return value, so it does nothing there (blocker
    C.7). The weights actually arrive via from_pretrained on the saved base
    model, which is what this does explicitly.
    """
    tokenizer = AutoTokenizer.from_pretrained(args.llm)
    max_seq_len = calculate_max_seq_len(train, tokenizer)
    print(f"max_seq_len: {max_seq_len}")

    model = FDGReaT(llm=args.llm, max_length=max_seq_len)
    model.model = AutoModelForCausalLM.from_pretrained(args.base_model_path)
    cond_col = args.conditional_col or train.columns[0]
    model._update_column_information(train)
    model._update_conditional_information(train, cond_col)
    # Values containing a comma collide with the field separator when the
    # generated sentence is parsed back; naming them lets the parser tell a
    # comma inside a value from a field boundary. Empty for most datasets.
    model.multi_value_columns = comma_columns(train)
    if model.multi_value_columns:
        print(f"multi-value columns (contain ','): "
              f"{sorted(model.multi_value_columns)}")
    print(f"Loaded {args.base_model_path} (conditional_col={cond_col})")
    return model, tokenizer, max_seq_len


def utility_sample(df, n, seed):
    """At most n rows, with the index reset.

    Both utility models -- the one trained on synthetic rows and the real-data
    reference it is compared against -- must be trained on the SAME number of
    rows, or part of any difference is just training-set size. Adult generates
    20,000 rows against a 1,600-row training split: 12.5x more data is enough
    on its own to make synthetic data look as good as real.

    The index is reset because correlation_ratio in feature_correlation.py
    indexes measurements by label, and a subsample carries its parent's labels.
    """
    if len(df) <= n:
        return df.reset_index(drop=True)
    return df.sample(n=n, random_state=seed).reset_index(drop=True)


def utility_target(cfg, train):
    """The column the downstream utility model predicts.

    dataset.yaml declares it; train.columns[-1] is only a fallback. The two
    agree on all five prepared datasets because dataset_utils.move_target_last
    puts the declared target last at prep time -- but that is a convention
    enforced in a different file, not a contract. A dataset prepared without
    that call would have scored whatever happened to be the last column, with
    no error and a plausible-looking number in metrics.json.
    """
    declared = cfg.get("target")
    if not declared:
        return train.columns[-1]
    if declared not in train.columns:
        raise KeyError(
            f"dataset.yaml declares target '{declared}', which is not in the "
            f"training columns: {list(train.columns)}"
        )
    if declared != train.columns[-1]:
        print(f"   note: declared target '{declared}' is not the last column "
              f"('{train.columns[-1]}') -- using the declared one")
    return declared


def real_reference(train, test, cfg, args, n_util):
    """Fidelity floor and utility ceiling, from real data only.

    Computed once per run, not once per temperature: on BRFSS the correlation
    matrix of 314,399 training rows is the expensive part, and the figure does
    not depend on the model or the temperature.

    fidelity: real train vs real held-out test. No generated sample can beat
    it, so it says how much of a marginal or correlation delta is just sampling
    noise -- 0.0045 of university's 0.012, for instance.
    utility: a model trained on n_util REAL rows and scored on the same test
    split as every synthetic one. That is the number TSTR is a fraction of.
    """
    out = {"n_util": n_util}
    if not args.skip_fidelity:
        print(f"\n=== real reference: fidelity floor (train vs held-out test) ===")
        out["fidelity"] = {
            "marginals": M.marginal_distance(train, test),
            "correlation": M.correlation_delta(train, test),
        }
        print(f"   mean marginal distance : {out['fidelity']['marginals']['_mean']:.4f}")
        print(f"   mean |corr delta|      : {out['fidelity']['correlation']['mean_abs_corr_delta']:.4f}")
    if not args.skip_utility:
        from DPOUtils import train_and_predict
        target = utility_target(cfg, train)
        print(f"=== real reference: utility, trained on {n_util:,} real rows ===")
        try:
            _, _, _, util = train_and_predict(
                utility_sample(train, n_util, args.seed), target,
                model_type=args.utility_model, test_df=test,
                return_metrics=True, task=cfg.get("task"),
            )
            out["utility"] = util
        except Exception as e:
            print(f"   real utility failed: {e}")
            out["utility"] = {"error": str(e)}
    return out


def evaluate_temperature(model, tokenizer, fdset, train, test, cfg, args, temperature,
                         ipm_cache, n_util):
    ev = cfg["eval"]
    device = args.device

    # Sampling is stochastic, so without a seed the same model scores
    # differently on every run and no comparison between two runs can separate
    # a real change from sampling luck. One seed per temperature, recorded.
    seed = args.seed + int(round(float(temperature) * 100))
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)

    print(f"\n=== T={temperature}: sampling {ev['n_eval_rows']} rows (seed {seed}) ===")
    t0 = time.time()
    df_gen, stats = model._legacy_sample(
        n_samples=ev["n_eval_rows"],
        temperature=temperature,
        k=args.sample_k,
        max_length=args.max_length,
        device=device,
        return_stats=True,
        return_text=args.save_samples,
    )
    sample_seconds = time.time() - t0
    raw_rows = stats.pop("raw_rows", None)
    print(f"sampled {len(df_gen)} rows in {sample_seconds:.0f}s")

    out = {
        "temperature": temperature,
        "seed": seed,
        "n_generated": int(len(df_gen)),
        "sample_seconds": round(sample_seconds, 1),
        "malformed": M.malformed_summary(stats),
        "fds": {},
    }

    if args.save_samples:
        sample_dir = os.path.join(args.out_dir, "samples")
        os.makedirs(sample_dir, exist_ok=True)
        df_gen.to_csv(os.path.join(sample_dir, f"T{temperature}.csv"), index=False)
        if raw_rows is not None:
            # Every generated row as written, discarded ones included, in the
            # model's own column order -- what the parsed CSV cannot show.
            raw_path = os.path.join(sample_dir, f"T{temperature}_raw.jsonl.gz")
            with gzip.open(raw_path, "wt") as f:
                for r in raw_rows:
                    f.write(json.dumps(r) + "\n")
            print(f"wrote {len(raw_rows)} raw rows to {raw_path}")

    for fd in fdset:
        print(f"\n-- FD {fd.id} @ T={temperature}")
        res = M.fd_violation_rate(df_gen, fdset, fd)
        print(f"   violation_rate : {res['violation_rate']:.5f} "
              f"({res['n_violations']}/{res['n_evaluated']})")

        # IPM teacher-forces the model on fixed prompts, so it does not depend
        # on the sampling temperature -- computing it per temperature repeats
        # identical work. Cost scales with |dom(A)| x n_contexts, which is
        # negligible for a 16-value domain and very much not for a
        # thousand-value one, so it is computed once and reused.
        if fd.id not in ipm_cache:
            contexts = test.sample(
                n=min(ev.get("n_ipm_contexts", 500), len(test)),
                random_state=42,
            )
            ipm_cache[fd.id] = M.invalid_probability_mass(
                model.model, tokenizer, fdset, fd, contexts, list(train.columns),
                mode=ev.get("ipm_mode", "exact"), device=device,
                max_domain=ev.get("max_ipm_domain"), reference=train,
            )
        ipm = ipm_cache[fd.id]
        print(f"   IPM_raw        : {ipm['IPM_raw']:.5f}  (temperature-independent)")
        print(f"   IPM_renorm     : {ipm['IPM_renorm']:.5f}")

        support = fdset.support[fd.id]
        by_freq = M.violation_by_determinant_frequency(
            df_gen, fdset, fd, support,
            buckets=ev.get("frequency_buckets", [1, 10, 100, 1000]),
            ipm_per_key=ipm.get("per_key"),
        )
        for b in sorted(by_freq, key=lambda x: str(x)):
            d = by_freq[b]
            extra = (f"  IPM(test prompts)={d['IPM_test_prompts']:.4f}"
                     if "IPM_test_prompts" in d else "")
            print(f"   bucket {b:>9}: {d['violations']:5d}/{d['n']:<6d} generated "
                  f"= {d['violation_rate']:.5f}{extra}")

        out["fds"][fd.id] = {
            "violation": res,
            "ipm": ipm,
            "by_frequency": by_freq,
            "empirical_confidence_train": fdset.empirical_confidence[fd.id],
        }

    print(f"\n   malformed_rate : {out['malformed']['malformed_rate']:.5f} "
          f"({out['malformed']['kept']}/{out['malformed']['generated_total']} kept)")

    if not args.skip_fidelity:
        print("   computing fidelity ...")
        out["fidelity"] = {
            "marginals": M.marginal_distance(train, df_gen),
            "correlation": M.correlation_delta(train, df_gen),
        }
        print(f"   mean marginal distance : {out['fidelity']['marginals']['_mean']:.4f}")
        print(f"   mean |corr delta|      : {out['fidelity']['correlation']['mean_abs_corr_delta']:.4f}")

    if not args.skip_utility:
        print("   computing downstream utility (train on synthetic, test on real) ...")
        from DPOUtils import train_and_predict
        target = utility_target(cfg, train)
        # dataset.yaml can declare the task; otherwise it is inferred from the
        # target. Inference cannot tell a class label stored as a number from a
        # quantity: BRFSS's DIABETE4 (1.0/2.0/3.0/4.0/7.0) was scored by RMSE.
        task = cfg.get("task")
        # Rows whose target is a value the real data never had are malformed,
        # not a new class: at T=1.0 the model invents labels like 'high' and
        # 'in excess', a handful of rows each. Training a classifier on them
        # turns a 2-class problem into a 7-class one with singleton classes,
        # which is both meaningless and unfit-able. Drop them and report the
        # count -- never fold malformed rows into a quality number.
        # Only a class label can be out of domain, whether stored as text or as
        # a number. An invented label like 'high' is malformed; a regression
        # target taking a value the training split
        # happens not to contain is perfectly legitimate, and dropping those rows
        # discards the whole sample. Comparison also has to canonicalize: the
        # generator casts numeric columns to float, so a target stored as 81 in
        # training arrives as '81.0' and a raw string match rejects every row.
        if task == "regression" or (task is None and pd.api.types.is_numeric_dtype(train[target])):
            df_util, n_dropped = df_gen, 0
        else:
            valid = {canonicalize(v) for v in train[target].unique()}
            keep = df_gen[target].map(lambda v: canonicalize(v) in valid)
            df_util = df_gen[keep]
            n_dropped = int((~keep).sum())
        if n_dropped:
            bad = df_gen.loc[~keep, target].astype(str).value_counts().to_dict()
            print(f"   dropped {n_dropped} row(s) with out-of-domain target: {bad}")
        # Same training-set size as the real-data reference; see utility_sample.
        df_util = utility_sample(df_util, n_util, args.seed)
        if len(df_util) < n_util:
            print(f"   WARNING: only {len(df_util)} usable synthetic rows for utility, "
                  f"against {n_util} real rows in the reference -- not comparable")
        try:
            _, _, _, util = train_and_predict(
                df_util, target, model_type=args.utility_model,
                test_df=test, return_metrics=True, task=task,
            )
            util["n_dropped_invalid_target"] = n_dropped
            util["invalid_target_rate"] = n_dropped / len(df_gen) if len(df_gen) else float("nan")
            out["utility_tstr"] = util
        except Exception as e:
            print(f"   utility failed: {e}")
            out["utility_tstr"] = {"error": str(e), "n_dropped_invalid_target": n_dropped}

    return out


def cross_check_support(fdset, fd, args, cfg):
    """Warn if fitted support disagrees with the committed stats file.

    The JSON is the auditable record the frequency buckets were built from; if
    the data is ever regenerated and drifts, cross-phase comparisons silently
    stop being valid. Better to say so than to let it pass.
    """
    if not args.fd_stats or not os.path.exists(args.fd_stats):
        return None
    stats = json.load(open(args.fd_stats))
    if fd.id not in stats:
        return None
    key = cfg["eval"].get("support_key", os.path.basename(args.data_path))
    block = stats[fd.id].get("train_support", {})
    block = block.get(key, block) if isinstance(block, dict) else {}
    if not isinstance(block, dict) or not block:
        return None
    # dataset_utils writes multi-column determinant keys joined by " | ";
    # FDSet keys them as tuples. Normalise before comparing.
    committed = {
        tuple(canonicalize(part) for part in str(k).split(" | ")): v
        for k, v in block.items() if v > 0
    }
    fitted = fdset.support[fd.id]
    if committed == fitted:
        print(f"support cross-check OK against {args.fd_stats} [{key}]")
        return True
    print(f"WARNING: fitted support != {args.fd_stats} [{key}] -- "
          f"data may have been regenerated; bucket comparisons across phases may not be valid")
    return False


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--checkpoint", type=str, default=None,
                   help="GReaT checkpoint dir (recorded for provenance)")
    p.add_argument("--base_model_path", type=str, required=True)
    p.add_argument("--data_path", type=str, required=True)
    p.add_argument("--fd_config", type=str, required=True)
    p.add_argument("--fd_stats", type=str, default=None,
                   help="stats JSON for the support cross-check; "
                        "defaults to eval.fd_stats in the config")
    p.add_argument("--run_id", type=str, required=True)
    p.add_argument("--dataset", type=str, default=None,
                   help="dataset name, recorded in the results so a row in "
                        "all_runs.csv says which dataset it came from")
    p.add_argument("--out_dir", type=str, default=None,
                   help="where metrics.json and samples are written; "
                        "defaults to runs/<dataset>/<run_id>")
    p.add_argument("--llm", type=str, default="gpt2")
    p.add_argument("--decode", type=str, default="legacy", choices=["legacy"],
                   help="Phase 2 adds 'constrained'")
    p.add_argument("--conditional_col", type=str, default=None)
    p.add_argument("--device", type=str, default="cuda" if torch.cuda.is_available() else "cpu")
    p.add_argument("--sample_k", type=int, default=100)
    p.add_argument("--max_length", type=int, default=400)
    p.add_argument("--temperatures", type=float, nargs="*", default=None,
                   help="override eval.temperatures from the config")
    p.add_argument("--n_eval_rows", type=int, default=None)
    p.add_argument("--n_ipm_contexts", type=int, default=None)
    p.add_argument("--utility_model", type=str, default="xgboost")
    p.add_argument("--skip_fidelity", action="store_true")
    p.add_argument("--skip_utility", action="store_true")
    p.add_argument("--save_samples", action="store_true")
    p.add_argument("--seed", type=int, default=1234,
                   help="base seed; each temperature uses seed + round(100*T), "
                        "and the utility subsample uses the seed itself. "
                        "Recorded in metrics.json so a run can be repeated.")
    args = p.parse_args()

    with open(args.fd_config) as f:
        cfg = yaml.safe_load(f)
    if args.temperatures:
        cfg["eval"]["temperatures"] = args.temperatures
    if args.n_eval_rows:
        cfg["eval"]["n_eval_rows"] = args.n_eval_rows
    if args.n_ipm_contexts:
        cfg["eval"]["n_ipm_contexts"] = args.n_ipm_contexts
    if args.fd_stats is None:
        args.fd_stats = cfg["eval"].get("fd_stats")
    if args.dataset is None:
        args.dataset = cfg.get("name", "unknown")
    if args.out_dir is None:
        args.out_dir = os.path.join("runs", args.dataset, args.run_id)

    train, test = load_split(args.data_path)
    print(f"train {train.shape} / test {test.shape}")

    fdset = FDSet.from_yaml(args.fd_config).fit(train)
    for fd in fdset:
        print(f"FD {fd.id}: {fd.determinant} -> {fd.dependent}, "
              f"{len(fdset.mappings[fd.id])} keys, "
              f"empirical confidence {fdset.empirical_confidence[fd.id]:.4f}")
        cross_check_support(fdset, fd, args, cfg)

    model, tokenizer, max_seq_len = load_model(args, train)

    results = {
        "dataset": args.dataset,
        "run_id": args.run_id,
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "checkpoint": args.checkpoint,
        "base_model_path": args.base_model_path,
        "data_path": args.data_path,
        "fd_config": args.fd_config,
        "decode": args.decode,
        "llm": args.llm,
        "max_seq_len": max_seq_len,
        "n_train": int(len(train)),
        "n_test": int(len(test)),
        "config_eval": cfg["eval"],
        # Results written before this version used left-padded IPM, value
        # formatting that ignored column type, and correlation matrices typed
        # differently on each side. Their IPM and corr_delta are not comparable.
        "metrics_version": 2,
        "by_temperature": {},
    }

    # One training-set size for every utility model in this run, real or
    # synthetic: the smaller of the real training split and what we generate.
    # BRFSS trains on 314,399 rows and we generate 20,000, so there the real
    # reference is subsampled instead.
    n_util = min(len(train), int(cfg["eval"]["n_eval_rows"]))
    results["utility_n_train"] = n_util
    results["seed"] = args.seed
    results["real_reference"] = real_reference(train, test, cfg, args, n_util)

    ipm_cache = {}
    for T in cfg["eval"]["temperatures"]:
        results["by_temperature"][str(T)] = evaluate_temperature(
            model, tokenizer, fdset, train, test, cfg, args, T, ipm_cache, n_util
        )

    os.makedirs(args.out_dir, exist_ok=True)
    out_path = os.path.join(args.out_dir, "metrics.json")
    with open(out_path, "w") as f:
        json.dump(results, f, indent=2, cls=NumpyEncoder)
    print(f"\nWrote {out_path}")

    append_flat_rows(results, args)


def append_flat_rows(results, args):
    """One row per (run, temperature, fd) in runs/all_runs.csv.

    One table across every dataset and phase, so rows are directly comparable.
    """
    path = "runs/all_runs.csv"
    # utility_rmse and the real_* columns exist because a regression target --
    # university's tot_cred -- has neither an f1 nor an auroc, so its utility
    # was computed, written to metrics.json and then dropped from this table
    # entirely. The real_* columns carry the reference each figure is only
    # meaningful against: the fidelity floor and the same-sized real-data model.
    fields = [
        "dataset", "run_id", "timestamp", "decode", "data_path", "temperature", "fd_id",
        "violation_rate", "violation_ci_lo", "violation_ci_hi",
        "n_violations", "n_evaluated", "n_unseen_determinant",
        "IPM_raw", "IPM_raw_ci_lo", "IPM_raw_ci_hi", "IPM_renorm",
        "malformed_rate", "malformed_ci_lo", "malformed_ci_hi", "n_generated",
        "marginal_mean", "corr_delta_mean",
        "real_marginal_mean", "real_corr_delta_mean",
        "utility_f1", "utility_auroc", "utility_rmse", "utility_n_train",
        "real_utility_f1", "real_utility_auroc", "real_utility_rmse",
        "seed", "metrics_version",
    ]
    rows = []
    ref = results.get("real_reference", {}) or {}
    ref_fid = ref.get("fidelity", {}) or {}
    ref_util = ref.get("utility", {}) or {}
    for T, block in results["by_temperature"].items():
        fid_util = block.get("utility_tstr", {}) or {}
        for fd_id, r in block["fds"].items():
            rows.append({
                "dataset": results["dataset"],
                "run_id": results["run_id"],
                "timestamp": results["timestamp"],
                "decode": results["decode"],
                "data_path": results["data_path"],
                "temperature": T,
                "fd_id": fd_id,
                "violation_rate": r["violation"]["violation_rate"],
                "violation_ci_lo": r["violation"]["violation_rate_ci95"][0],
                "violation_ci_hi": r["violation"]["violation_rate_ci95"][1],
                "n_violations": r["violation"]["n_violations"],
                "n_evaluated": r["violation"]["n_evaluated"],
                "n_unseen_determinant": r["violation"]["n_unseen_determinant"],
                "IPM_raw": r["ipm"]["IPM_raw"],
                "IPM_raw_ci_lo": r["ipm"].get("IPM_raw_ci95", [None, None])[0],
                "IPM_raw_ci_hi": r["ipm"].get("IPM_raw_ci95", [None, None])[1],
                "IPM_renorm": r["ipm"]["IPM_renorm"],
                "malformed_rate": block["malformed"]["malformed_rate"],
                "malformed_ci_lo": block["malformed"]["malformed_rate_ci95"][0],
                "malformed_ci_hi": block["malformed"]["malformed_rate_ci95"][1],
                "n_generated": block["n_generated"],
                "marginal_mean": block.get("fidelity", {}).get("marginals", {}).get("_mean"),
                "corr_delta_mean": block.get("fidelity", {}).get("correlation", {}).get("mean_abs_corr_delta"),
                "real_marginal_mean": ref_fid.get("marginals", {}).get("_mean"),
                "real_corr_delta_mean": ref_fid.get("correlation", {}).get("mean_abs_corr_delta"),
                "utility_f1": fid_util.get("f1"),
                "utility_auroc": fid_util.get("auroc"),
                "utility_rmse": fid_util.get("rmse"),
                "utility_n_train": fid_util.get("n_train"),
                "real_utility_f1": ref_util.get("f1"),
                "real_utility_auroc": ref_util.get("auroc"),
                "real_utility_rmse": ref_util.get("rmse"),
                "seed": results.get("seed"),
                "metrics_version": results.get("metrics_version"),
            })

    os.makedirs("runs", exist_ok=True)
    exists = os.path.exists(path)

    if exists:
        # Appending rows of a different width than the header silently shifts
        # every value: adding the dataset column mid-project left three 18-field
        # rows under an 18-field header while later runs wrote 19, so every
        # value in the newer rows read one column to the left. Refuse instead.
        with open(path, newline="") as f:
            header = next(csv.reader(f), [])
        if header and header != fields:
            raise RuntimeError(
                f"{path} has a stale header with {len(header)} columns; this run "
                f"writes {len(fields)}. Appending would misalign every row. "
                f"Migrate the file (add the missing columns) or move it aside.\n"
                f"  on disk : {header}\n  expected: {fields}"
            )

    # Re-running the same (dataset, run_id) must REPLACE its rows, not append
    # beside them. Appending would leave two sets of results for one run in the
    # table with nothing to say which is current, and any groupby would average
    # a superseded run together with its replacement.
    existing = []
    replaced = 0
    if exists:
        with open(path, newline="") as f:
            for row in csv.DictReader(f):
                if (row.get("dataset"), row.get("run_id")) == (results["dataset"], results["run_id"]):
                    replaced += 1
                else:
                    existing.append(row)

    if replaced:
        print(f"replacing {replaced} existing row(s) for "
              f"{results['dataset']}/{results['run_id']} in {path}")
        with open(path, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fields)
            w.writeheader()
            w.writerows(existing)
            w.writerows(rows)
    else:
        with open(path, "a", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fields)
            if not exists:
                w.writeheader()
            w.writerows(rows)
    print(f"Appended {len(rows)} row(s) to {path}")


if __name__ == "__main__":
    main()
