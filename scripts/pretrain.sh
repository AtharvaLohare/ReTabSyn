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
echo "  run          : $PRETRAIN_DIR   (shared by every DPO variant)"
echo "  epochs       : $DURATION   batch: $BATCH_SIZE   N_aug: $N_AUG"
echo "  synth rows   : ${N_SYNTH:-train-split size}"

# Refuse to overwrite a finished run. config.py defaults run_id to
# phase1_baseline, so omitting it would silently write over the Phase 1
# results. Pass an explicit run_id, or set OVERWRITE=1 to reuse this one.
# Test for the saved model itself, not for any file: a cancelled job leaves an
# empty trainer/ behind, which made this refuse to start a run that had never
# produced a model.
if [ -d "$CHECKPOINT_DIR/model_great" ] && [ -z "${OVERWRITE:-}" ]; then
    echo "Error: $PRETRAIN_DIR already contains a pretrained model."
    echo "       Pretraining runs ONCE per dataset and is reused by every DPO"
    echo "       variant, so this is almost never what you want."
    echo "       Or set OVERWRITE=1 to write over the existing run."
    exit 1
fi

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
  ${N_SYNTH:+--n_synth "$N_SYNTH"} \
  --shuffle_data

echo "Pretraining completed: $PRETRAIN_DIR"
