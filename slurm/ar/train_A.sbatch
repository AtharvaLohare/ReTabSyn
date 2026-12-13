#!/usr/bin/env bash
#SBATCH --job-name=ar_train_A
#SBATCH --partition=dgxv100
#SBATCH --ntasks=1
#SBATCH --nodelist=dgx-v100-01
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=03:00:00
#SBATCH --output=slurm/ar_train_A-%j.out
#SBATCH --error=slurm/ar_train_A-%j.err
#
# Model A for one seed (1 GPU): pretrain.py with the protocol §5.3 command line
# and the §5.2 flags, wrapped by assoc/train.py for the manifest, the §5.4 log
# checks and the augmented-frame hash (S32, S33, S35).
#
# Pipeline job convention (roadmap B5), the same for every script here:
#
#   sbatch slurm/ar/train_A.sbatch <dataset> <seeds> <tolerate> [--epochs N] [--smoke]
#
#   <dataset>   the card name; this file carries nothing dataset-specific (G1)
#   <seeds>     "auto" for the array task id, or a comma-separated list
#   <tolerate>  "-" for a real run, or the artifact whose presence lets a
#               size-dependent exit code pass in a smoke test (see ar_run)
#   trailing arguments are appended to the python command (e.g. --smoke)
#
# The sizes, paths and time limits come from `python -m assoc.plan`, so the
# protocol's numbers live in one place. The job runs in its own working
# directory and prints its wall time, so the limits can be tightened later.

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

USAGE="usage: sbatch slurm/ar/train_A.sbatch <dataset> <seeds> <tolerate> [--epochs N] [--smoke]"
DATASET="${1:?${USAGE}}"
SEEDS="${2:?${USAGE}}"
TOLERATE="${3:?${USAGE}}"
shift 3
if [ "${SEEDS}" = "auto" ]; then
  SEEDS="${SLURM_ARRAY_TASK_ID:?seeds \"auto\" needs an array job}"
fi
SEED_LIST="${SEEDS//,/ }"
SEED="${SEED_LIST%% *}"
trap 'ar_walltime ar_train_A' EXIT

# The --smoke flag, picked out of the trailing arguments for the helper calls.
SMOKE_FLAG=()
for arg in "$@"; do
  if [ "${arg}" = "--smoke" ]; then SMOKE_FLAG=(--smoke); fi
done

ar_banner "AR train A: ${DATASET}, seed ${SEED}"
ar_skip_if_done "${DATASET}" "${SEED}" A "${SMOKE_FLAG[@]}" && exit 0
ar_gpu_report 8000
ar_workdir "${RUNS}/${DATASET}/jobs/A_s${SEED}"

python -m assoc.train --dataset "${DATASET}" --seed "${SEED}" --stage A "$@"
