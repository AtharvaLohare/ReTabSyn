"""Emit a dataset's settings as shell variable assignments.

Bash cannot read YAML, so the run scripts source this instead of hardcoding
per-dataset values:

    eval "$(python scripts/config.py adult)"

Every value comes from datasets/<name>/dataset.yaml, which stays the single
source of truth.
"""

import argparse
import json
import os
import shlex
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dataset_utils import load_dataset_config  # noqa: E402


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dataset")
    p.add_argument("--run_id", default=None)
    args = p.parse_args()

    cfg = load_dataset_config(args.dataset)
    d = cfg["_dir"]
    tr = cfg.get("train", {})
    dpo = cfg.get("dpo", {})
    primary = cfg["outputs"]["primary"]
    # Pretraining happens ONCE per dataset; DPO happens many times against it.
    # So the pretrained model lives at runs/<dataset>/pretrain/ and each DPO
    # variant is a sibling: runs/<dataset>/<run_id>/. run_id therefore names the
    # DPO recipe, not the whole experiment.
    run_id = args.run_id or "dpo"
    run_dir = os.path.join("runs", cfg["name"], run_id)
    # pretrain.py derives checkpoint names from the data file's basename
    data_name = os.path.splitext(primary)[0]
    llm = tr.get("llm", "gpt2").replace("/", "-")
    test_idx = tr.get("test_idx", 0)

    # DPO recipe. dpo_variants is keyed by run_id, so the run directory name IS
    # the recipe: no editing dataset.yaml between arms of an experiment, and
    # runs/all_runs.csv records which recipe produced which numbers. A run_id
    # with no entry falls back to sampling.type_proportions.
    sampling = cfg.get("sampling") or {}
    variants = cfg.get("dpo_variants") or {}
    variant = variants.get(run_id) or {}
    if args.run_id and variants and run_id not in variants:
        print(f"# note: run_id '{run_id}' names no dpo_variants entry; "
              f"using sampling.type_proportions", file=sys.stderr)
    # Naming a dpo_variants entry IS the request for FD-aware pairs, so turn it
    # on rather than making the caller remember FD_AWARE=1 (jobs 37867 and 37871
    # silently ran as plain Type I/II because it was missing). A control arm
    # still needs this: type3=0 WITH an fdset is not the same as no fdset --
    # create_perturbed_dataset draws from a separate RNG stream when an fdset is
    # present, so only the former is a matched control.
    type_props = variant.get("type_proportions") or sampling.get("type_proportions")
    cell_terminator = variant.get("cell_terminator", sampling.get("cell_terminator", ","))

    pretrain_dir = os.path.join("runs", cfg["name"], "pretrain")
    dpo_dir = run_dir

    out = {
        "DATASET": cfg["name"],
        "DATA_PATH": os.path.join(d, "data", primary),
        "DATA_NAME": data_name,
        "FD_CONFIG": os.path.join(d, "dataset.yaml"),
        "FD_STATS": os.path.join(d, "fd_stats.json"),
        "LLM_NAME": tr.get("llm", "gpt2"),
        "EFFICIENT_TRAINING": tr.get("efficient_finetuning", ""),
        "DURATION": tr.get("epochs", 50),
        "BATCH_SIZE": tr.get("batch_size", 32),
        "TEST_IDX": test_idx,
        "SAVE_STEPS": tr.get("save_steps", 30000),
        "N_AUG": tr.get("n_aug", 0),
        # Synthetic row count. Other generators emit one row per REAL row, so
        # comparisons need the full dataset size rather than the train split.
        "N_SYNTH": tr.get("n_synth", ""),
        # Generation temperature. An exported TEMPERATURE wins over the yaml, so
        # one job can regenerate at a new temperature without editing config:
        #   sbatch --export=ALL,OVERWRITE=1,TEMPERATURE=0.8 ... pretrain BRFSS
        "TEMPERATURE": os.environ.get("TEMPERATURE") or tr.get("temperature", ""),
        "RUN_ID": run_id,
        "RUN_DIR": run_dir,
        "PRETRAIN_DIR": pretrain_dir,
        "CHECKPOINT_DIR": pretrain_dir,
        "SYNTH_DATA_DIR": pretrain_dir,
        "TRAINER_DIR": os.path.join(pretrain_dir, "trainer"),
        "CHECKPOINT_PATH": os.path.join(pretrain_dir, "model_great"),
        "BASE_MODEL_PATH": os.path.join(pretrain_dir, "model"),
        # --- DPO stage ---
        "DPO_DIR": dpo_dir,
        "DPO_OUTPUT_DIR": os.path.join(dpo_dir, "model"),
        "DPO_SYNTH_DIR": dpo_dir,
        # The DPO evaluation writes beside the DPO model rather than into a
        # parallel "<run>_after_dpo" folder -- both stages of one run belong in
        # one run directory. run_id keeps the suffix so the two sets of rows
        # stay distinguishable in runs/all_runs.csv.
        # run_id in all_runs.csv: "pretrain" for the shared baseline, the DPO
        # recipe's own name for each variant. No "_after_dpo" suffix -- the
        # name already says which stage it is.
        "PRETRAIN_RUN_ID": "pretrain",
        "DPO_EVAL_RUN_ID": run_id,
        "DPO_EVAL_DIR": dpo_dir,
        # A variant may set its own epoch count (on-policy pairs are ~40x
        # fewer than perturbation pairs, so they need more passes).
        "DPO_EPOCHS": variant.get("epochs", dpo.get("epochs", 3)),
        "DPO_BETA": dpo.get("beta", 0.1),
        "DPO_LAMBDA_REG": dpo.get("lambda_reg", 0.1),
        "DPO_DATA": dpo.get("dpo_data", 0),
        "DPO_SHUFFLE": dpo.get("shuffle", 1),
        "DPO_PAIR_ORDER": dpo.get("pair_order", "random"),
        "DPO_N_AUG": dpo.get("n_aug", 0),
        "DPO_PERTURB_TARGET_PROB": dpo.get("perturb_target_prob", 0.5),
        "DPO_SPLIT_RATIO": dpo.get("split_ratio", 1),
        "DPO_MAX_SEQ_LEN": dpo.get("max_seq_len", 512),
        "DPO_MODEL_TYPE": dpo.get("model_type", "xgboost"),
        # One checkpoint, refreshed every 1000 steps. save_total_limit is what
        # keeps this bounded: the interval alone still scales with run length.
        "DPO_SAVE_STEPS": dpo.get("save_steps", 1000),
        "DPO_SAVE_TOTAL_LIMIT": dpo.get("save_total_limit", 1),
        # JSON so the shell can carry it as one opaque word; empty means
        # "leave it to the defaults in DPOFeatureAndTarget".
        "DPO_TYPE_PROPORTIONS": json.dumps(type_props) if type_props else "",
        "DPO_CELL_TERMINATOR": cell_terminator,
        "FD_AWARE": "1" if variant else os.environ.get("FD_AWARE", ""),
        # On-policy recipe (onpolicy_pairs.py). Empty means off, so every
        # existing variant runs exactly as before.
        "DPO_ONPOLICY_SAMPLES": ",".join(variant.get("onpolicy_samples") or []),
        "DPO_ONPOLICY_EXCLUDE_FDS": ",".join(variant.get("exclude_fds") or []),
        "DPO_RPO_ALPHA": variant.get("rpo_alpha", ""),
        "DPO_SKIP_FINAL_SAMPLE": "1" if variant.get("skip_final_sample") else "",
    }
    for k, v in out.items():
        print(f"{k}={shlex.quote(str(v))}")


if __name__ == "__main__":
    main()
