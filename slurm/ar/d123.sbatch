#!/usr/bin/env bash
#SBATCH --job-name=ar_d123
#SBATCH --partition=p100-standalone
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=16G
#SBATCH --gres=gpu:0
#SBATCH --time=03:00:00
#SBATCH --output=slurm/ar_d123-%j.out
#SBATCH --error=slurm/ar_d123-%j.err
#
# The post-hoc baselines D1, D2 and D3 for every seed (CPU), protocol
# §10.3-§10.5, with the §7.5 efficiency metrics. One process over all seeds, so
# the committed efficiency table covers them together.
#
# Pipeline job convention (roadmap B5), the same for every script here:
#
#   sbatch slurm/ar/d123.sbatch <dataset> <seeds> <tolerate> [--rows N] [--config F] [--smoke ...]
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

USAGE="usage: sbatch slurm/ar/d123.sbatch <dataset> <seeds> <tolerate> [--rows N] [--config F] [--smoke ...]"
DATASET="${1:?${USAGE}}"
SEEDS="${2:?${USAGE}}"
TOLERATE="${3:?${USAGE}}"
shift 3
if [ "${SEEDS}" = "auto" ]; then
  SEEDS="${SLURM_ARRAY_TASK_ID:?seeds \"auto\" needs an array job}"
fi
SEED_LIST="${SEEDS//,/ }"
SEED="${SEED_LIST%% *}"
trap 'ar_walltime ar_d123' EXIT

# The --smoke flag, picked out of the trailing arguments for the helper calls.
SMOKE_FLAG=()
for arg in "$@"; do
  if [ "${arg}" = "--smoke" ]; then SMOKE_FLAG=(--smoke); fi
done

ar_banner "AR D1-D3: ${DATASET}, seeds ${SEED_LIST}"
ar_workdir "${RUNS}/${DATASET}/jobs/d123"

COMMIT=(--commit)
if [ -n "${SMOKE_FLAG[*]:-}" ]; then COMMIT=(); fi

python -m assoc.posthoc --dataset "${DATASET}" --seed ${SEED_LIST} "${COMMIT[@]}" "$@"
