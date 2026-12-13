#!/usr/bin/env bash
# One-at-a-time job chain. Sourced by common.sh; do not execute it.
#
# Why: since the 2026-12-03 maintenance the cluster lets one user have at most
# two jobs at once, one running and one pending ("HPC Manual.pdf" §5). The
# launchers used to submit a whole chain up front, linked by
# --dependency=afterok, which that limit refuses. Instead:
#
#   * run_phase1.sh / run_phase2.sh append each job, in dependency order, to a
#     queue file and submit only the head ("kick");
#   * a job that exits 0 submits the next queued job from its EXIT trap
#     (ar_walltime calls ar_chain_on_exit), so at most one job runs and one
#     waits;
#   * a job that fails stops the chain: its line goes back to the head of the
#     queue and the reason is written to `halted`. `slurm/ar/chain.sh resume`
#     submits it again once the cause is fixed. Finished steps are skipped by
#     their DONE files, as before.
#
# Queue order is the dependency order: every launcher submits a step after
# the steps it depends on, so running the queue in order satisfies every
# afterok the direct mode would have set.
#
# Files, in ${AR_CHAIN_DIR} (default runs/_chain, git-ignored with runs/):
#   queue        one job per line: <label><TAB><sbatch arguments, shell-quoted>
#   active       the job the chain is waiting for: <job id><TAB><label><TAB><line>
#   halted       why the chain stopped (absent while it runs)
#   history.log  one line per event, with a timestamp

ar_chain_dir() {
  echo "${AR_CHAIN_DIR:-${RUNS:?RUNS is not set}/_chain}"
}

ar_chain_log() {
  local dir; dir="$(ar_chain_dir)"
  mkdir -p "${dir}"
  printf '%s %s\n' "$(date -Is)" "$*" >> "${dir}/history.log"
}

# ar_chain_enqueue <label> <sbatch arguments...>
ar_chain_enqueue() {
  local label="${1:?ar_chain_enqueue needs a label}"; shift
  local dir quoted
  dir="$(ar_chain_dir)"
  mkdir -p "${dir}"
  quoted="$(printf '%q ' "$@")"
  (
    flock -w 120 9 || { echo "[chain] cannot lock ${dir}/lock" >&2; exit 1; }
    printf '%s\t%s\n' "${label}" "${quoted% }" >> "${dir}/queue"
  ) 9>"${dir}/lock"
  ar_chain_log "queued ${label}"
}

# Submit the head of the queue. Call it only with the lock held.
# Returns 0 when a job was submitted or the queue is empty, 1 on refusal.
_ar_chain_submit_head_locked() {
  local dir="${1}"
  local queue="${dir}/queue"
  if [ -f "${dir}/halted" ]; then
    echo "[chain] halted: $(cat "${dir}/halted")" >&2
    echo "[chain] fix the cause, then: slurm/ar/chain.sh resume" >&2
    return 1
  fi
  if [ ! -s "${queue}" ]; then
    rm -f "${dir}/active"
    ar_chain_log "queue empty: chain finished"
    echo "[chain] the queue is empty: the chain has finished" >&2
    return 0
  fi
  local line label args reply id
  line="$(head -n 1 "${queue}")"
  label="${line%%$'\t'*}"
  args="${line#*$'\t'}"
  local -a sb
  eval "sb=(${args})"
  # The next step is submitted from inside the job that just finished, and
  # --export=ALL would hand it that job's device and SLURM_* variables (a
  # non-array step would see the previous step's SLURM_ARRAY_TASK_ID as its
  # seed). Drop them; SLURM sets its own for the new job.
  local -a clean=(-u CUDA_VISIBLE_DEVICES -u GPU_DEVICE_ORDINAL)
  local var
  for var in $(compgen -e); do
    case "${var}" in SLURM_CONF) ;; SLURM_*) clean+=(-u "${var}") ;; esac
  done
  reply="$(cd "${REPO:?REPO is not set}" && env "${clean[@]}" \
           sbatch --parsable --export="ALL,AR_CHAIN_DIR=${dir}" "${sb[@]}" 2>&1)" || reply="${reply}"$'\n'"(sbatch exit $?)"
  # --parsable prints "<id>" or "<id>;<cluster>" on its last line.
  id="$(printf '%s\n' "${reply}" | grep -E '^[0-9]+(;.*)?$' | tail -n 1 || true)"
  id="${id%%;*}"
  if [ -z "${id}" ]; then
    printf 'submission of %s refused by sbatch: %s\n' "${label}" \
      "$(echo "${reply}" | tr '\n' ' ')" > "${dir}/halted"
    ar_chain_log "REFUSED ${label}: ${reply}"
    echo "[chain] sbatch refused ${label}: ${reply}" >&2
    return 1
  fi
  printf '%s\t%s\t%s\n' "${id}" "${label}" "${line}" > "${dir}/active"
  tail -n +2 "${queue}" > "${queue}.tmp" && mv "${queue}.tmp" "${queue}"
  ar_chain_log "submitted ${label} as job ${id}"
  echo "[chain] submitted ${label} as job ${id}; $(wc -l < "${queue}") more queued" >&2
  return 0
}

# Start the chain unless a chain job is already submitted or running.
ar_chain_kick() {
  local dir; dir="$(ar_chain_dir)"
  mkdir -p "${dir}"
  (
    flock -w 120 9 || { echo "[chain] cannot lock ${dir}/lock" >&2; exit 1; }
    if [ -s "${dir}/active" ]; then
      local id; id="$(cut -f1 "${dir}/active")"
      if [ -n "$(squeue -h -j "${id}" -o '%i' 2>/dev/null)" ]; then
        echo "[chain] job ${id} ($(cut -f2 "${dir}/active")) is still queued or running;" \
             "it submits the next step when it finishes" >&2
        exit 0
      fi
      echo "[chain] job ${id} is no longer in squeue; submitting the head of the queue" >&2
    fi
    _ar_chain_submit_head_locked "${dir}"
  ) 9>"${dir}/lock"
}

# Clear `halted` and submit the head again (slurm/ar/chain.sh resume).
ar_chain_resume() {
  local dir; dir="$(ar_chain_dir)"
  if [ -f "${dir}/halted" ]; then
    ar_chain_log "resumed after: $(cat "${dir}/halted")"
    rm -f "${dir}/halted"
  fi
  ar_chain_kick
}

# Called from every job's EXIT trap (ar_walltime). Only the chain's own active
# job advances it, so a job started by hand never touches the queue.
ar_chain_on_exit() {
  local code="${1:-1}"
  [ -n "${SLURM_JOB_ID:-}" ] || return 0
  local dir; dir="$(ar_chain_dir)"
  [ -s "${dir}/active" ] || return 0
  (
    flock -w 300 9 || { echo "[chain] cannot lock ${dir}/lock" >&2; exit 1; }
    local id label line
    IFS=$'\t' read -r id label _ < "${dir}/active"
    # An array job's own id is SLURM_ARRAY_JOB_ID; sbatch printed that one.
    if [ "${id}" != "${SLURM_ARRAY_JOB_ID:-${SLURM_JOB_ID}}" ] && [ "${id}" != "${SLURM_JOB_ID}" ]; then
      exit 0
    fi
    line="$(cut -f3- "${dir}/active")"
    if [ "${code}" -eq 0 ]; then
      ar_chain_log "finished ${label} (job ${id})"
      _ar_chain_submit_head_locked "${dir}" || true
    else
      # Put the step back at the head so `resume` retries exactly it.
      { printf '%s\n' "${line}"; cat "${dir}/queue" 2>/dev/null || true; } > "${dir}/queue.tmp"
      mv "${dir}/queue.tmp" "${dir}/queue"
      rm -f "${dir}/active"
      printf '%s (job %s) exited %s; the steps after it are still queued\n' \
        "${label}" "${id}" "${code}" > "${dir}/halted"
      ar_chain_log "FAILED ${label} (job ${id}) exit ${code}: chain halted"
      echo "[chain] ${label} failed (exit ${code}): chain halted; see $(ar_chain_dir)/halted" >&2
    fi
  ) 9>"${dir}/lock"
}
