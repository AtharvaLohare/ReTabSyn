#!/bin/bash
# DPO fine-tuning stage for any dataset.
#
#   scripts/finetune_dpo.sh <dataset> [run_id]
#
# Reads every path and hyperparameter from datasets/<dataset>/dataset.yaml,
# and writes into the same runs/<dataset>/<run_id>/ tree that pretraining
# populated, so a run's pretraining and DPO artifacts stay together.
set -e

DATASET="${1:?usage: scripts/finetune_dpo.sh <dataset> [run_id]}"
RUN_ID_ARG="${2:-}"
# FD_AWARE=1 mixes in Type III (FD-targeted, cell-scoped) preference pairs.
# Unset, the stage runs exactly as ReTabSyn shipped it.
FD_AWARE="${FD_AWARE:-}"
# RESUME=True picks up the latest checkpoint in the run's dpo_model/ after a
# crash; RESUME=<path> resumes from a specific one. Unset, training starts fresh.
RESUME="${RESUME:-}"

cd "$(dirname "$0")/.."
source scripts/_env.sh

eval "$(python scripts/config.py "$DATASET" ${RUN_ID_ARG:+--run_id "$RUN_ID_ARG"})"

for path in "$DATA_PATH" ; do
    [ -f "$path" ] || { echo "Error: $path not found. Run: python datasets/$DATASET/prepare.py"; exit 1; }
done
# Only the model is a real precondition. This used to also require
# $PRETRAIN_DIR/sample.csv as a proxy for "pretraining finished", but DPO never
# opens that file -- DPOFeatureAndTarget.py reads --data_path, the real dataset.
# Deleting a stale sample.csv therefore blocked a run that did not need it
# (job 37865). model_great/ is the artifact pretraining writes last, so it is
# the honest check.
for path in "$BASE_MODEL_PATH" "$CHECKPOINT_PATH"; do
    [ -e "$path" ] || { echo "Error: $path not found. Run: scripts/pretrain.sh $DATASET $RUN_ID"; exit 1; }
done

echo "=== DPO fine-tuning ==="
echo "  dataset : $DATASET"
echo "  run     : $RUN_DIR"
echo "  epochs  : $DPO_EPOCHS   beta: $DPO_BETA   lambda: $DPO_LAMBDA_REG"
echo "  FD-aware: ${FD_AWARE:-no (Type I/II only)}"
echo "  ckpts   : every $DPO_SAVE_STEPS steps, keeping $DPO_SAVE_TOTAL_LIMIT${RESUME:+   RESUMING from $RESUME}"

# Refuse to overwrite a finished run. config.py defaults run_id to
# phase1_baseline, so omitting it would silently write over the Phase 1
# results. Pass an explicit run_id, or set OVERWRITE=1 to reuse this one.
if [ -n "$(ls -A "$DPO_OUTPUT_DIR" 2>/dev/null)" ] && [ -z "${OVERWRITE:-}" ]; then
    echo "Error: $RUN_DIR already contains a DPO model for run_id '$RUN_ID'."
    echo "       Give this run its own name:  $0 $DATASET <run_id>"
    echo "       Or set OVERWRITE=1 to write over the existing run."
    exit 1
fi

mkdir -p "$DPO_OUTPUT_DIR" "$DPO_SYNTH_DIR"

python3 DPOFeatureAndTarget.py \
  --llm "$LLM_NAME" \
  --data_path "$DATA_PATH" \
  --test_idx "$TEST_IDX" \
  --synth_data_dir "$DPO_SYNTH_DIR" \
  --checkpoint_path "$CHECKPOINT_PATH" \
  --base_model_path "$BASE_MODEL_PATH" \
  --output_dir "$DPO_OUTPUT_DIR" \
  --max_seq_len "$DPO_MAX_SEQ_LEN" \
  --epochs "$DPO_EPOCHS" \
  --beta "$DPO_BETA" \
  --lambda_reg "$DPO_LAMBDA_REG" \
  --dpo_data "$DPO_DATA" \
  --shuffle "$DPO_SHUFFLE" \
  --pair_order "$DPO_PAIR_ORDER" \
  --N_aug "$DPO_N_AUG" \
  --perturb_target_prob "$DPO_PERTURB_TARGET_PROB" \
  --split_ratio "$DPO_SPLIT_RATIO" \
  --model_type "$DPO_MODEL_TYPE" \
  --save_steps "$DPO_SAVE_STEPS" \
  --save_total_limit "$DPO_SAVE_TOTAL_LIMIT" \
  ${RESUME:+--resume_from_checkpoint "$RESUME"} \
  ${FD_AWARE:+--fd_config "$FD_CONFIG"} \
  ${FD_AWARE:+${DPO_TYPE_PROPORTIONS:+--type_proportions "$DPO_TYPE_PROPORTIONS"}} \
  ${FD_AWARE:+${DPO_CELL_TERMINATOR:+--cell_terminator "$DPO_CELL_TERMINATOR"}} \
  ${DPO_ONPOLICY_SAMPLES:+--onpolicy_samples "$DPO_ONPOLICY_SAMPLES"} \
  ${DPO_ONPOLICY_EXCLUDE_FDS:+--onpolicy_exclude_fds "$DPO_ONPOLICY_EXCLUDE_FDS"} \
  ${DPO_RPO_ALPHA:+--rpo_alpha "$DPO_RPO_ALPHA"} \
  ${DPO_SKIP_FINAL_SAMPLE:+--skip_final_sample}

echo "DPO fine-tuning completed: $DPO_OUTPUT_DIR"
