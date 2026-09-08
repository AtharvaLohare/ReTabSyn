#!/bin/bash
# Pretrain GReaT on any dataset.
#
#   scripts/pretrain.sh <dataset> [run_id]
#
# Every path and hyperparameter comes from datasets/<dataset>/dataset.yaml.
set -e

DATASET="${1:?usage: scripts/pretrain.sh <dataset> [run_id]}"
RUN_ID_ARG="${2:-}"

cd "$(dirname "$0")/.."
source scripts/_env.sh

eval "$(python scripts/config.py "$DATASET" ${RUN_ID_ARG:+--run_id "$RUN_ID_ARG"})"

if [ ! -f "$DATA_PATH" ]; then
    echo "Error: $DATA_PATH not found. Run: python datasets/$DATASET/prepare.py"
    exit 1
fi

echo "=== Pretraining ==="
echo "  dataset      : $DATASET"
echo "  data         : $DATA_PATH"
echo "  run          : $RUN_DIR"
echo "  epochs       : $DURATION   batch: $BATCH_SIZE   N_aug: $N_AUG"

mkdir -p "$CHECKPOINT_DIR" "$SYNTH_DATA_DIR" "$TRAINER_DIR"

python3 pretrain.py \
  --llm_name "$LLM_NAME" \
  --efficient_finetuning "$EFFICIENT_TRAINING" \
  --data_path "$DATA_PATH" \
  --test_idx "$TEST_IDX" \
  --duration "$DURATION" \
  --batch_size "$BATCH_SIZE" \
  --checkpoint_dir "$CHECKPOINT_DIR" \
  --synth_data_dir "$SYNTH_DATA_DIR" \
  --experiment_dir "$TRAINER_DIR" \
  --save_steps "$SAVE_STEPS" \
  --split_label \
  --N_aug "$N_AUG" \
  --shuffle_data

echo "Pretraining completed: $RUN_DIR"
