#!/bin/bash
# Sample a pool of rows from a dataset's PRETRAINED model, for on-policy DPO.
#
#   scripts/sample_pool.sh <dataset> [pool_id]
#
# On-policy pairs are built from the model's own mistakes, so they need rows the
# model wrote itself -- in its own column order, violations included. This runs
# evaluate_fd.py as a sampler only (no utility, no fidelity, one IPM context) at
# a fresh seed, so the pool never repeats the evaluation samples.
#
# Writes runs/<dataset>/<pool_id>/samples/T*_raw.jsonl.gz and refuses to run if
# that folder already exists.
#
#   POOL_TEMPERATURES  default "0.9 1.0"
#   POOL_ROWS          rows per temperature, default 30000
#   POOL_SEED          base seed, default 5000 (evaluation runs use 1234)
set -e

DATASET="${1:?usage: scripts/sample_pool.sh <dataset> [pool_id]}"
POOL_ID="${2:-onpolicy_pool}"

cd "$(dirname "$0")/.."
source scripts/_env.sh

eval "$(python scripts/config.py "$DATASET")"

OUT="runs/$DATASET/$POOL_ID"
if [ -e "$OUT" ]; then
    echo "Error: $OUT already exists. Give the pool its own name: $0 $DATASET <pool_id>"
    exit 1
fi

echo "=== sampling pool ==="
echo "  model : $BASE_MODEL_PATH"
echo "  out   : $OUT"

python3 evaluate_fd.py \
  --dataset         "$DATASET" \
  --checkpoint      "$CHECKPOINT_PATH" \
  --base_model_path "$BASE_MODEL_PATH" \
  --data_path       "$DATA_PATH" \
  --fd_config       "$FD_CONFIG" \
  --fd_stats        "$FD_STATS" \
  --run_id          "$POOL_ID" \
  --out_dir         "$OUT" \
  --decode          legacy \
  --save_samples \
  --skip_utility \
  --skip_fidelity \
  --n_ipm_contexts  1 \
  --temperatures    ${POOL_TEMPERATURES:-0.9 1.0} \
  --n_eval_rows     "${POOL_ROWS:-30000}" \
  --seed            "${POOL_SEED:-5000}"

echo "Pool written: $OUT/samples"
