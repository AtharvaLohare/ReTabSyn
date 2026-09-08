#!/bin/bash
# Phase 1 FD evaluation for any dataset.
#
#   scripts/evaluate_fd.sh <dataset> [run_id]
set -e

DATASET="${1:?usage: scripts/evaluate_fd.sh <dataset> [run_id]}"
RUN_ID_ARG="${2:-}"

cd "$(dirname "$0")/.."
source scripts/_env.sh

eval "$(python scripts/config.py "$DATASET" ${RUN_ID_ARG:+--run_id "$RUN_ID_ARG"})"

if [ ! -d "$BASE_MODEL_PATH" ]; then
    echo "Error: $BASE_MODEL_PATH not found. Run: scripts/pretrain.sh $DATASET ${RUN_ID}"
    exit 1
fi

echo "=== FD evaluation ==="
echo "  dataset : $DATASET"
echo "  run     : $RUN_DIR"

python3 evaluate_fd.py \
  --dataset         "$DATASET" \
  --checkpoint      "$CHECKPOINT_PATH" \
  --base_model_path "$BASE_MODEL_PATH" \
  --data_path       "$DATA_PATH" \
  --fd_config       "$FD_CONFIG" \
  --fd_stats        "$FD_STATS" \
  --run_id          "$RUN_ID" \
  --out_dir         "$RUN_DIR" \
  --decode          legacy \
  --save_samples

echo "Evaluation completed: $RUN_DIR/metrics.json"
