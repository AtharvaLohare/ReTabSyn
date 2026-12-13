#!/usr/bin/env bash
# Look at, resume or empty the one-at-a-time job chain (slurm/ar/chain_lib.sh).
#
#   slurm/ar/chain.sh status          what runs, what is queued, whether it halted
#   slurm/ar/chain.sh resume          after a failure is fixed: submit the head again
#   slurm/ar/chain.sh clear --yes     drop every queued step (submits nothing)
#
# Run it on the login node. It only reads files and calls squeue / sbatch.

set -euo pipefail

AR_SELF_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck disable=SC1091
source "${AR_SELF_DIR}/common.sh"

DIR="$(ar_chain_dir)"
cmd="${1:-status}"

case "${cmd}" in
  status)
    echo "chain folder: ${DIR}"
    if [ -s "${DIR}/active" ]; then
      id="$(cut -f1 "${DIR}/active")"
      state="$(squeue -h -j "${id}" -o '%T' 2>/dev/null | head -n 1 || true)"
      echo "active:       job ${id} ($(cut -f2 "${DIR}/active")) ${state:-not in squeue}"
    else
      echo "active:       none"
    fi
    if [ -f "${DIR}/halted" ]; then
      echo "HALTED:       $(cat "${DIR}/halted")"
      echo "              fix the cause, then: slurm/ar/chain.sh resume"
    fi
    n=0; [ -f "${DIR}/queue" ] && n="$(wc -l < "${DIR}/queue")"
    echo "queued:       ${n} step(s)"
    if [ "${n}" -gt 0 ]; then cut -f1 "${DIR}/queue" | head -n 10 | sed 's/^/  next: /'; fi
    if [ -f "${DIR}/history.log" ]; then
      echo "last events:"
      tail -n 5 "${DIR}/history.log" | sed 's/^/  /'
    fi
    ;;
  resume)
    ar_chain_resume
    ;;
  clear)
    if [ "${2:-}" != "--yes" ]; then
      echo "this drops every queued step; run: slurm/ar/chain.sh clear --yes" >&2
      exit 2
    fi
    : > "${DIR}/queue"
    rm -f "${DIR}/halted"
    ar_chain_log "queue cleared by hand"
    echo "queue cleared; an active job, if any, finishes and then finds the queue empty"
    ;;
  *)
    echo "usage: slurm/ar/chain.sh status|resume|clear --yes" >&2
    exit 2
    ;;
esac
