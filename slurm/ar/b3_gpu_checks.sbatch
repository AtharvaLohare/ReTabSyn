#!/usr/bin/env bash
#SBATCH --job-name=ar_b3_checks
#SBATCH --partition=dgxv100
#SBATCH --ntasks=1
#SBATCH --nodelist=dgx-v100-01
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=00:45:00
#SBATCH --output=slurm/ar_b3_checks-%j.out
#SBATCH --error=slurm/ar_b3_checks-%j.err
#
# The two short GPU checks of roadmap B3. The dataset is an argument, so this
# file carries nothing dataset-specific (§13 G1):
#
#   sbatch slurm/ar/b3_gpu_checks.sbatch <dataset> [rows] [sample_rows]
#
# Check A (the vanilla path): re-run the tiny environment check with the
#   MODIFIED vanilla scripts and none of the new flags. It must still succeed,
#   producing the same outputs (protocol §5.2).
# Check B (the sampler): on that run's model, sample a few hundred rows in each
#   setting (S40) and confirm the logged generation config, the parse-failure
#   rate and the augmented-frame hash (protocol §6).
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

DATASET="${1:?usage: sbatch b3_gpu_checks.sbatch <dataset> [rows] [sample_rows]}"
ROWS="${2:-50}"
SAMPLE_ROWS="${3:-200}"

ar_banner "AR B3 GPU checks: ${DATASET}, ${ROWS} training rows, ${SAMPLE_ROWS} sampled rows"
nvidia-smi || true

cd "${REPO}"
python -m assoc.b3_checks \
  --dataset "${DATASET}" --rows "${ROWS}" --sample-rows "${SAMPLE_ROWS}"
