#!/bin/bash

# Exit on any error
set -e

echo "Starting Phase 1 FD evaluation (Adult)..."

# Activate conda environment.
# Note: this must happen before any "conda"-availability check -- a non-interactive
# sbatch job does not source the login profile that normally puts conda on PATH,
# so `command -v conda` can fail here even though conda works fine once sourced.
echo "Activating conda environment..."
export HOME=/u/student/2023/es23btech11010
source /share/apps/anaconda3/2024.02-1/etc/profile.d/conda.sh
conda deactivate 2>/dev/null || true
conda activate retabsyn

if ! command -v conda &> /dev/null; then
    echo "Error: conda is not installed or not in PATH"
    exit 1
fi

python -c "import torch; print('CUDA available:', torch.cuda.is_available())"

CHECKPOINT="checkpoints_adult/greatgpt2_checkpoint_adult_2k_0"
BASE_MODEL="checkpoints_adult/trained_base_gpt2_adult_2k_0"
DATA_PATH="csv/adult/adult_2k.csv"
FD_CONFIG="configs/adult_fd.yaml"
RUN_ID="${RUN_ID:-phase1_baseline}"

python3 evaluate_fd.py \
  --checkpoint      "$CHECKPOINT" \
  --base_model_path "$BASE_MODEL" \
  --data_path       "$DATA_PATH" \
  --fd_config       "$FD_CONFIG" \
  --run_id          "$RUN_ID" \
  --decode          legacy \
  --save_samples

echo "Phase 1 evaluation completed successfully!"
