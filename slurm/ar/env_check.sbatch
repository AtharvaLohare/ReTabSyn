#!/usr/bin/env bash
#SBATCH --job-name=ar_env_check
#SBATCH --partition=dgxv100
#SBATCH --ntasks=1
#SBATCH --nodelist=dgx-v100-01
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=00:30:00
#SBATCH --output=slurm/ar_env_check-%j.out
#SBATCH --error=slurm/ar_env_check-%j.err
#
# Tiny vanilla A+B run to check the locked environment (roadmap B1).
# The dataset is an argument, so this file carries nothing dataset-specific (§13 G1):
#
#   sbatch slurm/ar/env_check.sbatch <dataset> [rows]

set -euo pipefail

# SLURM copies this script into its spool directory, so BASH_SOURCE does not
# point at the repository. Locate it from the submit directory instead.
AR_REPO="${AR_REPO:-${SLURM_SUBMIT_DIR:-$PWD}}"
if [ -d "${AR_REPO}" ]; then AR_REPO="$(cd "${AR_REPO}" && pwd -P)"; fi
AR_COMMON="${AR_REPO}/slurm/ar/common.sh"
if [ ! -r "${AR_COMMON}" ]; then
  echo "cannot read ${AR_COMMON}: submit from the repository root, or set AR_REPO" >&2
  exit 2
fi
# shellcheck disable=SC1090
source "${AR_COMMON}"

DATASET="${1:?usage: sbatch env_check.sbatch <dataset> [rows]}"
ROWS="${2:-50}"

ar_banner "AR environment check: ${DATASET}, ${ROWS} rows"
nvidia-smi || true

cd "${REPO}"
python -m assoc.env_check --dataset "${DATASET}" --rows "${ROWS}" --force
