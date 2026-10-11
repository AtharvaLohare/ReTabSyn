#!/usr/bin/env bash
# Shared setup for every slurm/ar job. New scripts take every home path from
# this file only (CLAUDE.md "Cluster"). Source it; do not execute it.
#
#   source "$(dirname "${BASH_SOURCE[0]}")/common.sh"

set -euo pipefail

# --- repository and run paths (the single place that knows them) -------------
AR_COMMON_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export REPO="$(cd "${AR_COMMON_DIR}/../.." && pwd)"
export RUNS="${REPO}/runs"
export RESULTS="${REPO}/results/ar"
export CONFIGS="${REPO}/configs/ar"
export ENV_DIR="${REPO}/env"

# --- conda environment (S80) -------------------------------------------------
# Compute nodes do not resolve the environment by name, so activate by prefix.
# Candidates are derived, never hardcoded: $HOME and the repository's parent
# (home is reachable as both /home/... and /u/...).
export AR_CONDA_ROOT="${AR_CONDA_ROOT:-/share/apps/anaconda3/2024.02-1}"
export AR_ENV_NAME="${AR_ENV_NAME:-retabsyn_ar}"
# shellcheck disable=SC1091
source "${AR_CONDA_ROOT}/etc/profile.d/conda.sh"

if [ -z "${AR_ENV_PREFIX:-}" ]; then
  for candidate in "${HOME}/.conda/envs/${AR_ENV_NAME}" \
                   "$(dirname "${REPO}")/.conda/envs/${AR_ENV_NAME}"; do
    if [ -x "${candidate}/bin/python" ]; then
      AR_ENV_PREFIX="${candidate}"
      break
    fi
  done
fi
if [ -n "${AR_ENV_PREFIX:-}" ]; then
  export AR_ENV_PREFIX
  conda activate "${AR_ENV_PREFIX}"
else
  echo "cannot find the ${AR_ENV_NAME} environment; set AR_ENV_PREFIX" >&2
  conda activate "${AR_ENV_NAME}"        # last resort: resolve by name
fi

# --- offline mode (S81) ------------------------------------------------------
# gpt2 is cached in the home volume. On dgx-v100-01 $HOME is /home/... but only
# the /u/... spelling of home carries .cache, so HF_HOME is resolved from the
# same derived candidates as the environment prefix and exported explicitly.
# Without this, transformers ignores the cache and the offline load fails.
if [ -z "${HF_HOME:-}" ]; then
  for candidate in "${HOME}/.cache/huggingface" \
                   "$(dirname "${REPO}")/.cache/huggingface"; do
    if [ -d "${candidate}/hub" ]; then
      HF_HOME="${candidate}"
      break
    fi
  done
fi
if [ -n "${HF_HOME:-}" ]; then
  export HF_HOME
else
  echo "cannot find the Hugging Face cache; set HF_HOME" >&2
fi
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
export TOKENIZERS_PARALLELISM=false

# --- keep the vanilla scripts importable and quiet ---------------------------
export PYTHONPATH="${REPO}${PYTHONPATH:+:${PYTHONPATH}}"
export PYTHONUNBUFFERED=1

ar_banner() {
  echo "=== $* ==="
  echo "host:      $(hostname)"
  echo "date:      $(date -Is)"
  echo "repo:      ${REPO}"
  echo "env:       ${CONDA_PREFIX:-unset}"
  echo "which py:  $(command -v python)"
  echo "hf_home:   ${HF_HOME:-unset}"
  echo "python:    $(python -c 'import sys; print(sys.version.split()[0])')"
  echo "job:       ${SLURM_JOB_ID:-none} on ${SLURMD_NODENAME:-$(hostname)}"
}
