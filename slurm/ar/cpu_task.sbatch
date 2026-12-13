#!/usr/bin/env bash
#SBATCH --job-name=ar_cpu_task
#SBATCH --partition=p100-standalone
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=16G
#SBATCH --gres=gpu:0
#SBATCH --time=01:00:00
#SBATCH --output=slurm/ar_cpu_task-%j.out
#SBATCH --error=slurm/ar_cpu_task-%j.err
# Any light CPU command (pytest, assoc.b5_checks, a results table) as a job.
# Since the 2026-12-03 maintenance nothing computational may run on the login
# node ("HPC Manual.pdf"), so what used to run there goes through this script:
#
#   sbatch slurm/ar/cpu_task.sbatch python -m pytest -q
#   sbatch slurm/ar/cpu_task.sbatch python -m assoc.b5_checks --dataset adult --phase 1 --seeds 0 1 2
#
# Submit it from the repository root. It runs in the repository root with the
# retabsyn_ar environment active; the log is slurm/ar_cpu_task-<jobid>.out.
# Override the defaults on the command line when needed (e.g. --time=03:00:00).
set -euo pipefail

# SLURM copies this script into its spool directory; locate the repository
# from the submit directory, as the pipeline jobs do.
AR_REPO="${AR_REPO:-${SLURM_SUBMIT_DIR:-$PWD}}"
if [ -d "${AR_REPO}" ]; then AR_REPO="$(cd "${AR_REPO}" && pwd -P)"; fi
AR_COMMON="${AR_REPO}/slurm/ar/common.sh"
if [ ! -r "${AR_COMMON}" ]; then
  echo "cannot read ${AR_COMMON}: submit from the repository root, or set AR_REPO" >&2
  exit 2
fi
# shellcheck disable=SC1090
source "${AR_COMMON}"
[ "$#" -gt 0 ] || { echo "usage: sbatch slurm/ar/cpu_task.sbatch <command> [args...]" >&2; exit 2; }
trap 'ar_walltime ar_cpu_task' EXIT
ar_banner "cpu task: $*"
cd "${REPO}"
"$@"
