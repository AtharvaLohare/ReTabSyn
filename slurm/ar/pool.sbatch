#!/usr/bin/env bash
#SBATCH --job-name=ar_pool
#SBATCH --partition=dgxv100
#SBATCH --ntasks=1
#SBATCH --nodelist=dgx-v100-01
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=06:00:00
#SBATCH --output=slurm/ar_pool-%j.out
#SBATCH --error=slurm/ar_pool-%j.err
#
# One seed's Phase-2 pool (1 GPU), protocol §10.2: rows from B in the model
# setting, written to runs/<d>/phase2/s<seed>/pool. The sampler is told the
# stage name "pool", so S45 gives it its own sampling seed and the pool is not
# the same draw as B's evaluation table.
#
# Pipeline job convention (roadmap B5), the same for every script here:
#
#   sbatch slurm/ar/pool.sbatch <dataset> <seeds> <tolerate> <rows> [--smoke ...]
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

USAGE="usage: sbatch slurm/ar/pool.sbatch <dataset> <seeds> <tolerate> <rows> [--smoke ...]"
DATASET="${1:?${USAGE}}"
SEEDS="${2:?${USAGE}}"
TOLERATE="${3:?${USAGE}}"
shift 3
if [ "${SEEDS}" = "auto" ]; then
  SEEDS="${SLURM_ARRAY_TASK_ID:?seeds \"auto\" needs an array job}"
fi
SEED_LIST="${SEEDS//,/ }"
SEED="${SEED_LIST%% *}"
trap 'ar_walltime ar_pool' EXIT

# The --smoke flag, picked out of the trailing arguments for the helper calls.
SMOKE_FLAG=()
for arg in "$@"; do
  if [ "${arg}" = "--smoke" ]; then SMOKE_FLAG=(--smoke); fi
done

ROWS="${1:?${USAGE}}"
shift 1

ar_banner "AR pool: ${DATASET}, seed ${SEED}, ${ROWS} rows"
ar_skip_if_done "${DATASET}" "${SEED}" pool "${SMOKE_FLAG[@]}" && exit 0
ar_gpu_report 4000
ar_workdir "${RUNS}/${DATASET}/jobs/pool_s${SEED}"

# A failed plan call must fail the job, so its output is captured first: with
# `eval "$(...)"` the exit code would be lost.
AR_PATHS="$(python -m assoc.plan --dataset "${DATASET}" --seed "${SEED}" --mode paths \
  "${SMOKE_FLAG[@]}")"
eval "${AR_PATHS}"
EXPECT=()
if [ -n "${AR_FRAME_HASH}" ]; then EXPECT=(--expect-frame-hash "${AR_FRAME_HASH}"); fi

python -m assoc.sample --dataset "${DATASET}" --seed "${SEED}" \
  --stage pool --setting model --n "${ROWS}" \
  --model-dir "${AR_B_MODEL}" --out "${AR_POOL_DIR}" "${EXPECT[@]}" "$@"
