#!/usr/bin/env bash
#SBATCH --job-name=ar_sample
#SBATCH --partition=dgxv100
#SBATCH --ntasks=1
#SBATCH --nodelist=dgx-v100-01
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=03:00:00
#SBATCH --output=slurm/ar_sample-%j.out
#SBATCH --error=slurm/ar_sample-%j.err
#
# One evaluation table (1 GPU), protocol §6: the seeded sampler in the given
# setting (S40), stopping at the requested number of parsed rows (S44). The
# augmented-frame hash recorded by training is passed in, so a sampler that
# rebuilt a different frame fails instead of being compared (§6 step 1).
#
# Pipeline job convention (roadmap B5), the same for every script here:
#
#   sbatch slurm/ar/sample.sbatch <dataset> <seeds> <tolerate> <stage> <setting> <rows> [--smoke ...]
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

USAGE="usage: sbatch slurm/ar/sample.sbatch <dataset> <seeds> <tolerate> <stage> <setting> <rows> [--smoke ...]"
DATASET="${1:?${USAGE}}"
SEEDS="${2:?${USAGE}}"
TOLERATE="${3:?${USAGE}}"
shift 3
if [ "${SEEDS}" = "auto" ]; then
  SEEDS="${SLURM_ARRAY_TASK_ID:?seeds \"auto\" needs an array job}"
fi
SEED_LIST="${SEEDS//,/ }"
SEED="${SEED_LIST%% *}"
trap 'ar_walltime ar_sample' EXIT

# The --smoke flag, picked out of the trailing arguments for the helper calls.
SMOKE_FLAG=()
for arg in "$@"; do
  if [ "${arg}" = "--smoke" ]; then SMOKE_FLAG=(--smoke); fi
done

STAGE="${1:?${USAGE}}"
SETTING="${2:?${USAGE}}"
ROWS="${3:?${USAGE}}"
shift 3

ar_banner "AR sample: ${DATASET}, seed ${SEED}, ${STAGE}/${SETTING}, ${ROWS} rows"
ar_skip_if_done "${DATASET}" "${SEED}" sample --stage "${STAGE}" --setting "${SETTING}" "${SMOKE_FLAG[@]}" && exit 0
ar_gpu_report 4000
ar_workdir "${RUNS}/${DATASET}/jobs/sample_${STAGE}_${SETTING}_s${SEED}"

# A failed plan call must fail the job, so its output is captured first: with
# `eval "$(...)"` the exit code would be lost.
AR_PATHS="$(python -m assoc.plan --dataset "${DATASET}" --seed "${SEED}" --mode paths \
  "${SMOKE_FLAG[@]}")"
eval "${AR_PATHS}"
EXPECT=()
if [ -n "${AR_FRAME_HASH}" ]; then
  EXPECT=(--expect-frame-hash "${AR_FRAME_HASH}")
else
  echo "[warn] no training manifest recorded an augmented-frame hash for this seed yet"
fi

python -m assoc.sample --dataset "${DATASET}" --seed "${SEED}" \
  --stage "${STAGE}" --setting "${SETTING}" --n "${ROWS}" "${EXPECT[@]}" "$@"
