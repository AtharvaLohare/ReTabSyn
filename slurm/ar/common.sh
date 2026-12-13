#!/usr/bin/env bash
# Shared setup for every slurm/ar job. New scripts take every home path from
# this file only (CLAUDE.md "Cluster"). Source it; do not execute it.
#
#   source "$(dirname "${BASH_SOURCE[0]}")/common.sh"

set -euo pipefail

# --- repository and run paths (the single place that knows them) -------------
# `pwd -P` on purpose: home is reachable as both /home/... and /u/..., and on
# the compute node only the physical spelling carries .cache and the conda
# environments (status.md §4.4). Every path below, and SLURM_SUBMIT_DIR for the
# jobs the pipelines submit, is therefore the physical one.
AR_COMMON_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
export REPO="$(cd "${AR_COMMON_DIR}/../.." && pwd -P)"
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
# Since the 2026-12-03 maintenance /share/apps is not mounted on the login or
# compute nodes, although `module show anaconda3/2024.02-1` still points there.
# The environment carries its own Python and no activate.d scripts, so when the
# shared conda is missing it is activated by putting its bin/ first on PATH.
AR_HAVE_CONDA=0
if [ -f "${AR_CONDA_ROOT}/etc/profile.d/conda.sh" ]; then
  # shellcheck disable=SC1091
  source "${AR_CONDA_ROOT}/etc/profile.d/conda.sh"
  AR_HAVE_CONDA=1
fi
ar_activate_prefix() {
  if [ "${AR_HAVE_CONDA}" -eq 1 ]; then
    conda activate "${1}"
  else
    export CONDA_PREFIX="${1}" CONDA_DEFAULT_ENV="${1}"
    export PATH="${1}/bin:${PATH}"
  fi
}

# An inherited AR_ENV_PREFIX is not trusted: sbatch propagates the submitting
# shell's environment, and /home/student is a symlink to /u/student that the
# compute node does not resolve, so a value that worked on the login node can
# be meaningless inside the job (job 41269). Every candidate is validated and
# then normalised to its physical path, which is the spelling that works on
# both.
if [ -n "${AR_ENV_PREFIX:-}" ] && [ ! -d "${AR_ENV_PREFIX}/conda-meta" ]; then
  echo "ignoring AR_ENV_PREFIX=${AR_ENV_PREFIX}: it is not a conda environment here" >&2
  AR_ENV_PREFIX=""
fi
if [ -z "${AR_ENV_PREFIX:-}" ]; then
  for candidate in "${HOME}/.conda/envs/${AR_ENV_NAME}" \
                   "$(dirname "${REPO}")/.conda/envs/${AR_ENV_NAME}"; do
    if [ -x "${candidate}/bin/python" ] && [ -d "${candidate}/conda-meta" ]; then
      AR_ENV_PREFIX="$(cd "${candidate}" && pwd -P)"
      break
    fi
  done
fi
if [ -n "${AR_ENV_PREFIX:-}" ]; then
  export AR_ENV_PREFIX
  ar_activate_prefix "${AR_ENV_PREFIX}"
elif [ "${AR_HAVE_CONDA}" -eq 1 ]; then
  echo "cannot find the ${AR_ENV_NAME} environment; set AR_ENV_PREFIX" >&2
  conda activate "${AR_ENV_NAME}"        # last resort: resolve by name
else
  echo "cannot find the ${AR_ENV_NAME} environment and there is no shared conda;" \
       "set AR_ENV_PREFIX" >&2
  exit 1
fi

# --- offline mode (S81) ------------------------------------------------------
# gpt2 is cached in the home volume. On dgx-v100-01 $HOME is /home/... but only
# the /u/... spelling of home carries .cache, so HF_HOME is resolved from the
# same derived candidates as the environment prefix and exported explicitly.
# Without this, transformers ignores the cache and the offline load fails.
if [ -n "${HF_HOME:-}" ] && [ ! -d "${HF_HOME}/hub" ]; then
  echo "ignoring HF_HOME=${HF_HOME}: it carries no hub/ here" >&2
  HF_HOME=""
fi
if [ -z "${HF_HOME:-}" ]; then
  for candidate in "${HOME}/.cache/huggingface" \
                   "$(dirname "${REPO}")/.cache/huggingface"; do
    if [ -d "${candidate}/hub" ]; then
      HF_HOME="$(cd "${candidate}" && pwd -P)"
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
# matplotlib (imported by feature_correlation.py) cannot write its cache under
# the non-physical spelling of home inside a job, and then rebuilds it in /tmp
# on every import. Point it at the git-ignored run tree instead.
export MPLCONFIGDIR="${MPLCONFIGDIR:-${RUNS}/.mplconfig}"
mkdir -p "${MPLCONFIGDIR}"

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

# --- one job's working directory and wall time (roadmap B5) ------------------
# Jobs run with their own folder as the working directory, so be_great's
# trainer_great/ and CatBoost's log folder land there and never in the
# repository (status.md §4.4). The folder is created if it is absent.
#
# It is NOT the folder the entry point writes its outputs to: that one is
# deleted and rebuilt whenever a run without DONE is retried (assoc/runs.py),
# which would take an open log file with it.
ar_workdir() {
  local dir="${1:?ar_workdir needs a path}"
  mkdir -p "${dir}"
  cd "${dir}"
  echo "workdir:   ${dir}"
}

# Elapsed time of the job, so the --time limits can be tightened after the
# first real run (roadmap B5). Call it last; it keeps the exit code intact.
# It also advances the one-at-a-time chain (chain_lib.sh): on exit 0 the next
# queued job is submitted, on failure the chain halts at this step.
ar_walltime() {
  local code=$?
  printf '[time] %s: wall time %d s (%d min %d s), exit %d\n' \
    "${1:-job}" "${SECONDS}" "$((SECONDS / 60))" "$((SECONDS % 60))" "${code}"
  ar_chain_on_exit "${code}" || echo "[chain] could not advance the chain" >&2
  return ${code}
}

# Run one entry point, with a smoke-only tolerance (roadmap B5).
#
#   ar_run <artifact|-> <name> <command...>
#
# With "-" the exit code is passed through unchanged, which is what every real
# run uses. With a path, a non-zero exit is tolerated when that file was
# written: in a smoke test the protocol's sizes do not hold (a table has a few
# hundred rows, never the 10,000 the preconditions require), so an outcome that
# depends on them is the expected plumbing result and the chain may continue.
# The verdict itself is never tolerated: it is read from the artifact.
ar_run() {
  local artifact="${1:?ar_run needs an artifact path or -}"; shift
  local name="${1:?ar_run needs a name}"; shift
  local code=0
  set +e
  "$@"
  code=$?
  set -e
  if [ "${code}" -ne 0 ] && [ "${artifact}" != "-" ] && [ -s "${artifact}" ]; then
    echo "[smoke] ${name} exited ${code} and wrote ${artifact}."
    echo "[smoke] A smoke test runs tiny sizes, so an outcome that depends on the protocol's"
    echo "[smoke] sizes is expected here; the plumbing is what this proves. Continuing."
    code=0
  fi
  return ${code}
}

# --- the GPU SLURM assigned, and whether it is usable (roadmap B5) ----------
# Before the 2026-12-03 maintenance the node did not isolate devices: nvidia-smi
# inside a job showed every GPU (since then a job sees only its own; checked
# 2026-12-13), and a device SLURM handed out could already be full of another
# process's memory (job 41279 got a GPU with 2.7 GB free and OOMed at the
# protocol's batch size). This reports the assigned device and stops early,
# with a clear message, when it has less free memory than the job needs, so a
# busy node looks like a busy node instead of a torch traceback.
#
#   ar_gpu_report <needed MiB>
AR_GPU_BUSY_EXIT=75                 # EX_TEMPFAIL: transient, requeue later
# A finished step recomputes nothing (CLAUDE.md), so it must not wait for, or be
# refused by, a GPU another user is holding: ask the plan before checking the
# device. Job 42926 (2026-10-25) failed 75 although its folder had DONE.
ar_skip_if_done() {
  local out
  if out="$(python -m assoc.plan --dataset "${1}" --seed "${2}" --mode done --job "${3}" \
            "${@:4}" 2>/dev/null)"; then
    echo "${out}"
    return 0
  fi
  return 1
}

ar_gpu_report() {
  local need="${1:-0}"
  echo "--- GPUs on $(hostname) ---"
  nvidia-smi --query-gpu=index,name,memory.total,memory.used,memory.free \
             --format=csv,noheader || true
  local device="${CUDA_VISIBLE_DEVICES:-}"
  echo "assigned:  CUDA_VISIBLE_DEVICES=${device:-unset}"
  if [ -z "${device}" ]; then
    echo "[warn] SLURM assigned no device; the job will run wherever torch lands" >&2
    return 0
  fi
  local first="${device%%,*}" free=""
  free="$(nvidia-smi --id="${first}" --query-gpu=memory.free \
          --format=csv,noheader,nounits 2>/dev/null || echo "")"
  if [ -z "${free}" ]; then
    echo "[warn] cannot read the free memory of device ${first}" >&2
    return 0
  fi
  echo "free:      ${free} MiB on device ${first} (this job needs about ${need} MiB)"
  if [ "${need}" -gt 0 ] && [ "${free}" -lt "${need}" ]; then
    echo "[FAIL] the GPU SLURM assigned (device ${first}) has only ${free} MiB free:" >&2
    echo "[FAIL] another process is using it. Nothing was trained; submit again when the" >&2
    echo "[FAIL] node is less busy (squeue, nvidia-smi). Nothing about the protocol changed." >&2
    exit ${AR_GPU_BUSY_EXIT}
  fi
}

# --- the one-at-a-time job chain (cluster limit since 2026-12-03) -------------
# shellcheck disable=SC1091
source "${AR_COMMON_DIR}/chain_lib.sh"
