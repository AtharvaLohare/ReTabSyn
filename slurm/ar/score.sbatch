#!/usr/bin/env bash
#SBATCH --job-name=ar_score
#SBATCH --partition=p100-standalone
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --gres=gpu:0
#SBATCH --time=03:00:00
#SBATCH --output=slurm/ar_score-%j.out
#SBATCH --error=slurm/ar_score-%j.err
#
# Scoring for one seed (CPU), protocol §7. Phase 1 scores the floor and the four
# tables of that seed; phase 2 scores D1, D2, D3 and C in both settings; a C
# variant name (C_top20) scores that variant's two tables. Only this entry point
# may read the test split (CLAUDE.md).
#
# Pipeline job convention (roadmap B5), the same for every script here:
#
#   sbatch slurm/ar/score.sbatch <dataset> <seeds> <tolerate> <1|2|C_<name>> [--smoke ...]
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

USAGE="usage: sbatch slurm/ar/score.sbatch <dataset> <seeds> <tolerate> <1|2|C_<name>> [--smoke ...]"
DATASET="${1:?${USAGE}}"
SEEDS="${2:?${USAGE}}"
TOLERATE="${3:?${USAGE}}"
shift 3
if [ "${SEEDS}" = "auto" ]; then
  SEEDS="${SLURM_ARRAY_TASK_ID:?seeds \"auto\" needs an array job}"
fi
SEED_LIST="${SEEDS//,/ }"
SEED="${SEED_LIST%% *}"
trap 'ar_walltime ar_score' EXIT

# The --smoke flag, picked out of the trailing arguments for the helper calls.
SMOKE_FLAG=()
for arg in "$@"; do
  if [ "${arg}" = "--smoke" ]; then SMOKE_FLAG=(--smoke); fi
done

PHASE="${1:?${USAGE}}"
shift 1

ar_banner "AR score: ${DATASET}, seed ${SEED}, phase ${PHASE}"
ar_workdir "${RUNS}/${DATASET}/jobs/score${PHASE}_s${SEED}"

# A failed plan call must fail the job, so its output is captured first: with
# `eval "$(...)"` the exit code would be lost.
AR_PATHS="$(python -m assoc.plan --dataset "${DATASET}" --seed "${SEED}" --mode paths \
  "${SMOKE_FLAG[@]}")"
eval "${AR_PATHS}"

if [ "${PHASE}" = "1" ]; then
  python -m assoc.score --dataset "${DATASET}" --seed "${SEED}" --floor "$@"
  for stage in A B; do
    for setting in model default; do
      python -m assoc.score --dataset "${DATASET}" --seed "${SEED}" \
        --stage "${stage}" --setting "${setting}" "$@"
    done
  done
elif [ "${PHASE}" != "2" ]; then
  # A C variant's two tables (C_<name>, e.g. C_top20), on the same rules as C.
  for setting in model default; do
    python -m assoc.score --dataset "${DATASET}" --seed "${SEED}" \
      --stage "${PHASE}" --setting "${setting}" "$@"
  done
else
  for table in D1 D2 D3; do
    eval "path=\${AR_${table}_TABLE}"
    python -m assoc.score --dataset "${DATASET}" --seed "${SEED}" \
      --table "${path}" --label "${table}" "$@"
  done
  for setting in model default; do
    python -m assoc.score --dataset "${DATASET}" --seed "${SEED}" \
      --stage C --setting "${setting}" "$@"
  done
fi
