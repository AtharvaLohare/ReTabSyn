#!/bin/bash
# Phase 1 FD evaluation for any dataset.
#
#   scripts/evaluate_fd.sh <dataset> [run_id]
set -e

DATASET="${1:?usage: scripts/evaluate_fd.sh <dataset> [run_id]}"
RUN_ID_ARG="${2:-}"
# EVAL_STAGE=dpo evaluates the DPO'd model instead of the pretrained one,
# writing to <run_id>_after_dpo so both sets of numbers coexist.
EVAL_STAGE="${EVAL_STAGE:-pretrain}"

cd "$(dirname "$0")/.."
source scripts/_env.sh

eval "$(python scripts/config.py "$DATASET" ${RUN_ID_ARG:+--run_id "$RUN_ID_ARG"})"

if [ "$EVAL_STAGE" = "dpo" ]; then
    EVAL_MODEL="$DPO_OUTPUT_DIR"
    EVAL_RUN_ID="$DPO_EVAL_RUN_ID"
    EVAL_OUT_DIR="$DPO_EVAL_DIR"
    if [ ! -f "$EVAL_MODEL/model.safetensors" ] && [ ! -f "$EVAL_MODEL/pytorch_model.bin" ]; then
        echo "Error: no model in $EVAL_MODEL. Run: scripts/finetune_dpo.sh $DATASET ${RUN_ID}"
        exit 1
    fi
else
    EVAL_MODEL="$BASE_MODEL_PATH"
    EVAL_RUN_ID="$PRETRAIN_RUN_ID"
    EVAL_OUT_DIR="$PRETRAIN_DIR"
    if [ ! -d "$EVAL_MODEL" ]; then
        echo "Error: $EVAL_MODEL not found. Run: scripts/pretrain.sh $DATASET ${RUN_ID}"
        exit 1
    fi
fi

# Refuse to overwrite finished results, as finetune_dpo.sh does for models.
if [ -f "$EVAL_OUT_DIR/metrics.json" ] && [ -z "${OVERWRITE:-}" ]; then
    echo "Error: $EVAL_OUT_DIR/metrics.json already exists."
    echo "       Evaluate under a new run_id, or set OVERWRITE=1 to replace it."
    exit 1
fi

echo "=== FD evaluation ==="
echo "  dataset : $DATASET"
echo "  stage   : $EVAL_STAGE"
echo "  model   : $EVAL_MODEL"
echo "  run     : $EVAL_OUT_DIR"

python3 evaluate_fd.py \
  --dataset         "$DATASET" \
  --checkpoint      "$CHECKPOINT_PATH" \
  --base_model_path "$EVAL_MODEL" \
  --data_path       "$DATA_PATH" \
  --fd_config       "$FD_CONFIG" \
  --fd_stats        "$FD_STATS" \
  --run_id          "$EVAL_RUN_ID" \
  --out_dir         "$EVAL_OUT_DIR" \
  --decode          legacy \
  --save_samples

echo "Evaluation completed: $EVAL_OUT_DIR/metrics.json"
