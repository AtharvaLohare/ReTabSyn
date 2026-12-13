#!/usr/bin/env bash
#SBATCH --job-name=ar_train_B
#SBATCH --partition=dgxv100
#SBATCH --ntasks=1
#SBATCH --nodelist=dgx-v100-01
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --time=03:00:00
#SBATCH --output=slurm/ar_train_B-%j.out
#SBATCH --error=slurm/ar_train_B-%j.err
#
# Model B for one seed (1 GPU): DPOFeatureAndTarget.py from A, with the protocol
# §5.3 command line and the S34-S37 settings. assoc/train.py applies the §5.4
# checks, including that rewards/margins rises and no loss is NaN.
#
# Pipeline job convention (roadmap B5), the same for every script here:
#
#   sbatch slurm/ar/train_B.sbatch <dataset> <seeds> <tolerate> [--epochs N] [--smoke]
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

USAGE="usage: sbatch slurm/ar/train_B.sbatch <dataset> <seeds> <tolerate> [--epochs N] [--smoke]"
DATASET="${1:?${USAGE}}"
SEEDS="${2:?${USAGE}}"
TOLERATE="${3:?${USAGE}}"
shift 3
if [ "${SEEDS}" = "auto" ]; then
  SEEDS="${SLURM_ARRAY_TASK_ID:?seeds \"auto\" needs an array job}"
fi
SEED_LIST="${SEEDS//,/ }"
SEED="${SEED_LIST%% *}"
trap 'ar_walltime ar_train_B' EXIT

# The --smoke flag, picked out of the trailing arguments for the helper calls.
SMOKE_FLAG=()
for arg in "$@"; do
  if [ "${arg}" = "--smoke" ]; then SMOKE_FLAG=(--smoke); fi
done

ar_banner "AR train B: ${DATASET}, seed ${SEED}"
# Measured on 2026-10-25 (job 42774): B held 14.75 GiB and asked for 1.23 GiB
# more on a device with 16,187 MiB free, so 12 GB was too lax a guard and the
# job reached torch before failing. 20 GB is that peak plus headroom; a device
# with less is another user's, and the job exits 75 instead of crashing.
ar_skip_if_done "${DATASET}" "${SEED}" B "${SMOKE_FLAG[@]}" && exit 0
ar_gpu_report 15000
ar_workdir "${RUNS}/${DATASET}/jobs/B_s${SEED}"

python -m assoc.train --dataset "${DATASET}" --seed "${SEED}" --stage B "$@"
