"""Emit a dataset's settings as shell variable assignments.

Bash cannot read YAML, so the run scripts source this instead of hardcoding
per-dataset values:

    eval "$(python scripts/config.py adult)"

Every value comes from datasets/<name>/dataset.yaml, which stays the single
source of truth.
"""

import argparse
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
    run_id = args.run_id or "phase1_baseline"
    run_dir = os.path.join("runs", cfg["name"], run_id)
    # pretrain.py derives checkpoint names from the data file's basename
    data_name = os.path.splitext(primary)[0]
    llm = tr.get("llm", "gpt2").replace("/", "-")
    test_idx = tr.get("test_idx", 0)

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
        "RUN_ID": run_id,
        "RUN_DIR": run_dir,
        "CHECKPOINT_DIR": os.path.join(run_dir, "checkpoints"),
        "SYNTH_DATA_DIR": os.path.join(run_dir, "synth_data"),
        "TRAINER_DIR": os.path.join(run_dir, "trainer"),
        "CHECKPOINT_PATH": os.path.join(
            run_dir, "checkpoints", f"great{llm}_checkpoint_{data_name}_{test_idx}"),
        "BASE_MODEL_PATH": os.path.join(
            run_dir, "checkpoints", f"trained_base_{llm}_{data_name}_{test_idx}"),
        # --- DPO stage (Phase 4) ---
        "DPO_OUTPUT_DIR": os.path.join(run_dir, "dpo_model"),
        # Evaluating the DPO'd model: same run tree, distinct run_id so the
        # before and after rows sit side by side in runs/all_runs.csv.
        "DPO_EVAL_RUN_ID": f"{run_id}_after_dpo",
        "DPO_EVAL_DIR": os.path.join("runs", cfg["name"], f"{run_id}_after_dpo"),
        "DPO_SYNTH_DIR": os.path.join(run_dir, "dpo_synth_data"),
        "DPO_EPOCHS": dpo.get("epochs", 3),
        "DPO_BETA": dpo.get("beta", 0.1),
        "DPO_LAMBDA_REG": dpo.get("lambda_reg", 0.1),
        "DPO_DATA": dpo.get("dpo_data", 0),
        "DPO_SHUFFLE": dpo.get("shuffle", 1),
        "DPO_N_AUG": dpo.get("n_aug", 0),
        "DPO_PERTURB_TARGET_PROB": dpo.get("perturb_target_prob", 0.5),
        "DPO_SPLIT_RATIO": dpo.get("split_ratio", 1),
        "DPO_MAX_SEQ_LEN": dpo.get("max_seq_len", 512),
        "DPO_MODEL_TYPE": dpo.get("model_type", "xgboost"),
        # One checkpoint, refreshed every 1000 steps. save_total_limit is what
        # keeps this bounded: the interval alone still scales with run length.
        "DPO_SAVE_STEPS": dpo.get("save_steps", 1000),
        "DPO_SAVE_TOTAL_LIMIT": dpo.get("save_total_limit", 1),
    }
    for k, v in out.items():
        print(f"{k}={shlex.quote(str(v))}")


if __name__ == "__main__":
    main()
