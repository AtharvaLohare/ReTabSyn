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

cd "$(dirname "$0")/.."
source scripts/_env.sh

eval "$(python scripts/config.py "$DATASET" ${RUN_ID_ARG:+--run_id "$RUN_ID_ARG"})"

for path in "$DATA_PATH" ; do
    [ -f "$path" ] || { echo "Error: $path not found. Run: python datasets/$DATASET/prepare.py"; exit 1; }
done
for path in "$CHECKPOINT_PATH" "$BASE_MODEL_PATH" "$SYNTH_DATA_DIR"; do
    [ -e "$path" ] || { echo "Error: $path not found. Run: scripts/pretrain.sh $DATASET $RUN_ID"; exit 1; }
done

echo "=== DPO fine-tuning ==="
echo "  dataset : $DATASET"
echo "  run     : $RUN_DIR"
echo "  epochs  : $DPO_EPOCHS   beta: $DPO_BETA   lambda: $DPO_LAMBDA_REG"
echo "  FD-aware: ${FD_AWARE:-no (Type I/II only)}"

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
  --N_aug "$DPO_N_AUG" \
  --perturb_target_prob "$DPO_PERTURB_TARGET_PROB" \
  --split_ratio "$DPO_SPLIT_RATIO" \
  --model_type "$DPO_MODEL_TYPE" \
  ${FD_AWARE:+--fd_config "$FD_CONFIG"}

echo "DPO fine-tuning completed: $DPO_OUTPUT_DIR"
