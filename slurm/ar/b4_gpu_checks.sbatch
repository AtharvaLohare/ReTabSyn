#!/usr/bin/env bash
#SBATCH --job-name=ar_b4_checks
#SBATCH --partition=dgxv100
#SBATCH --ntasks=1
#SBATCH --nodelist=dgx-v100-01
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=00:30:00
#SBATCH --output=slurm/ar_b4_checks-%j.out
#SBATCH --error=slurm/ar_b4_checks-%j.err
#
# The GPU check of roadmap B4: the fourth of C's four required checks
# (protocol §10.6 step 2). The dataset is an argument, so this file carries
# nothing dataset-specific (§13 G1):
#
#   sbatch slurm/ar/b4_gpu_checks.sbatch <dataset> [pairs] [epochs] [learning_rate]
#
# It overfits about 20 calibration pairs on the tiny env-check model and checks
# that log pi(chosen | prompt) - log pi(rejected | prompt) rises, which is the
# direction a positive lambda asks for. The other three checks are CPU tests in
# tests/test_calibrate.py.
#
# Everything this job writes is SMOKE, never a result.

set -euo pipefail

AR_REPO="${AR_REPO:-${SLURM_SUBMIT_DIR:-$PWD}}"
if [ -d "${AR_REPO}" ]; then AR_REPO="$(cd "${AR_REPO}" && pwd -P)"; fi
AR_COMMON="${AR_REPO}/slurm/ar/common.sh"
if [ ! -r "${AR_COMMON}" ]; then
  echo "cannot read ${AR_COMMON}: submit from the repository root, or set AR_REPO" >&2
  exit 2
fi
# shellcheck disable=SC1090
source "${AR_COMMON}"

DATASET="${1:?usage: sbatch b4_gpu_checks.sbatch <dataset> [pairs] [epochs] [learning_rate]}"
PAIRS="${2:-20}"
EPOCHS="${3:-20}"
LR="${4:-1e-4}"

ar_banner "AR B4 GPU check: ${DATASET}, ${PAIRS} pairs, ${EPOCHS} epochs, lr ${LR}"
nvidia-smi || true

cd "${REPO}"
python -m assoc.b4_checks \
  --dataset "${DATASET}" --pairs "${PAIRS}" --epochs "${EPOCHS}" --learning-rate "${LR}"
