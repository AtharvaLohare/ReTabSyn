#!/usr/bin/env bash
# Shared machinery for run_phase1.sh and run_phase2.sh (roadmap B5).
# Source it after common.sh; do not execute it.
#
# What it gives the two pipelines:
#   * argument parsing (--dataset, --seeds, --smoke, --dry-run);
#   * the preflight and every size, path and time limit, from `assoc.plan`, so
#     the protocol's numbers live in one place and never in a shell script;
#   * ar_pipeline_submit: one job with its time limit and its log files inside
#     the dataset's run folder. By default (AR_SUBMIT_MODE=chain) the job is
#     appended to the one-at-a-time queue (chain_lib.sh), because the cluster
#     allows one running and one pending job per user since 2026-12-03; the
#     queue order is the dependency order. AR_SUBMIT_MODE=direct restores the
#     old behaviour: submit at once, linked by --dependency=afterok;
#   * a submission record, so a chain can be followed and resumed later.
AR_SUBMIT_MODE="${AR_SUBMIT_MODE:-chain}"

# --------------------------------------------------------------- arguments
AR_DATASET_ARG=""
AR_SEED_ARGS=()
AR_SMOKE=0
AR_DRY=0
AR_EXPLORATORY=0
AR_C_SELECTION=""
AR_C_VARIANTS=()
AR_ABC_ONLY=0
AR_AFTER="-"

ar_pipeline_usage() {
  cat >&2 <<USAGE
usage: ${1} --dataset <name> [--seeds 0 1 2] [--smoke] [--dry-run] [--exploratory]

  --dataset       the card name (configs/ar/datasets/<name>.yaml)
  --seeds         the data seeds to run (default: 0 1 2, protocol S07)
  --smoke         tiny sizes under runs/<name>/smoke/, labelled SMOKE, never a result
  --dry-run       print the run matrix and every sbatch command, submit nothing
  --exploratory   run even though the preflight refuses. Every output is labelled
                  EXPLORATORY and is not a §11 verdict. The gate's own verdict is
                  left exactly as it stands.
  --c-selection   Phase 2 only: train C (and every --c-variant) with the grid point
                  in this tuning_selection.json, and skip the tuning grid
  --c-variant     Phase 2 only, repeatable: NAME=CONFIG, a C variant C_<name>
                  trained with that Phase-2 config beside C, sampled and scored
                  the same way (e.g. C_top20=configs/ar/phase2_top20.yaml)
  --abc-only      Phase 2 only: the pools, C and every --c-variant, each sampled and
                  scored; no lever check, no D1-D3, no go/no-go (the user, 2026-11-28)
  --after         Phase 2 only: a SLURM job id (e.g. Phase 1's train_B array) the
                  pools wait for with afterok, so Phase 2 can be queued before
                  Phase 1 has finished (2026-12-03). Direct mode only: in the default
                  chain mode the queue order already makes Phase 2 wait
USAGE
}

ar_pipeline_parse() {
  local who="${1}"; shift
  while [ "$#" -gt 0 ]; do
    case "${1}" in
      --dataset) AR_DATASET_ARG="${2:?--dataset needs a name}"; shift 2 ;;
      --seeds)
        shift
        while [ "$#" -gt 0 ] && [[ "${1}" =~ ^[0-9]+$ ]]; do
          AR_SEED_ARGS+=("${1}"); shift
        done
        ;;
      --smoke) AR_SMOKE=1; shift ;;
      --dry-run) AR_DRY=1; shift ;;
      --exploratory) AR_EXPLORATORY=1; shift ;;
      --c-selection) AR_C_SELECTION="${2:?--c-selection needs a path}"; shift 2 ;;
      --c-variant)
        if [[ ! "${2:-}" =~ ^C_[A-Za-z0-9]+=.+ ]]; then
          echo "--c-variant needs C_<name>=<phase-2 config>, got '${2:-}'" >&2; exit 2
        fi
        AR_C_VARIANTS+=("${2}"); shift 2 ;;
      --abc-only) AR_ABC_ONLY=1; shift ;;
      --after)
        if [[ ! "${2:-}" =~ ^[0-9]+(:[0-9]+)*$ ]]; then
          echo "--after needs a job id (or ids joined by ':'), got '${2:-}'" >&2; exit 2
        fi
        AR_AFTER="${2}"; shift 2 ;;
      -h|--help) ar_pipeline_usage "${who}"; exit 0 ;;
      *) echo "unknown argument: ${1}" >&2; ar_pipeline_usage "${who}"; exit 2 ;;
    esac
  done
  if [ -z "${AR_DATASET_ARG}" ]; then
    echo "--dataset is required" >&2
    ar_pipeline_usage "${who}"
    exit 2
  fi
  if [ "${#AR_SEED_ARGS[@]}" -eq 0 ]; then
    AR_SEED_ARGS=(0 1 2)
  fi
}

# ------------------------------------------------- preflight and the plan
# Fills AR_* (sizes, paths, time limits) from `assoc.plan --mode env`, which
# also prints the preflight report and refuses with exit 2 (§13 G7, G9, G10).
ar_pipeline_plan() {
  local phase="${1}"
  AR_SMOKE_ARGS=()
  AR_EPOCH_ARGS=()
  AR_EPOCH_ARGS_B=()
  AR_SHORT_ARGS=()
  AR_CONFIG_ARGS=()
  AR_C_POINT_ARGS=()
  AR_DOCS_ARGS=()
  if [ "${AR_SMOKE}" -eq 1 ]; then
    AR_SMOKE_ARGS=(--smoke)
  fi
  AR_EXPLORATORY_ARGS=()
  if [ "${AR_EXPLORATORY}" -eq 1 ]; then
    AR_EXPLORATORY_ARGS=(--exploratory)
  fi

  local plan_env
  if ! plan_env="$(cd "${REPO}" && python -m assoc.plan \
        --dataset "${AR_DATASET_ARG}" --phase "${phase}" --seeds "${AR_SEED_ARGS[@]}" \
        --mode env --require-rules "${AR_SMOKE_ARGS[@]}" \
        "${AR_EXPLORATORY_ARGS[@]}")"; then
    echo "" >&2
    echo "[refuse] the preflight above rejected this run; nothing was submitted." >&2
    exit 2
  fi
  eval "${plan_env}"

  if [ "${AR_SMOKE}" -eq 1 ]; then
    AR_EPOCH_ARGS=(--epochs "${AR_TRAIN_EPOCHS}")
    AR_EPOCH_ARGS_B=(--epochs "${AR_TRAIN_EPOCHS_B}")
    AR_SHORT_ARGS=(--max-batches "${AR_MAX_BATCHES}" --allow-short)
    AR_CONFIG_ARGS=(--config "${AR_PHASE2_CONFIG}")
    AR_DOCS_ARGS=(--docs-dir "${AR_SMOKE_DOCS}" --results-dir "${AR_SMOKE_RESULTS}")
    read -r -a AR_C_POINT_ARGS <<< "${AR_C_POINT}"
  fi

  AR_ARRAY="$(IFS=,; echo "${AR_SEED_ARGS[*]}")"
  AR_LOGS="${RUNS}/${AR_DATASET}"
  if [ "${AR_SMOKE}" -eq 1 ]; then AR_LOGS="${AR_LOGS}/smoke"; fi
  AR_LOGS="${AR_LOGS}/logs/phase${phase}"
  mkdir -p "${AR_LOGS}"
  AR_RECORD="${AR_LOGS}/submitted-$(date +%Y%m%dT%H%M%S).txt"
  : > "${AR_RECORD}"
}

# The artifact an evaluator writes, used only as a smoke tolerance (ar_run).
# A real run always passes "-", so its exit code is never softened.
ar_pipeline_tolerate() {
  local file="${1}"
  if [ "${AR_SMOKE}" -eq 1 ]; then
    echo "${AR_SMOKE_RESULTS}/${file}"
  else
    echo "-"
  fi
}

# The same, for an artifact whose full path the plan already knows.
ar_pipeline_tolerate_path() {
  if [ "${AR_SMOKE}" -eq 1 ]; then
    echo "${1}"
  else
    echo "-"
  fi
}

# ------------------------------------------------------------- submission
#   ar_pipeline_submit <label> <script> <time> <dependency|-> <array|-> [args...]
# Prints the job id (or a placeholder in a dry run) on stdout; everything a
# human reads goes to stderr, so `id=$(ar_pipeline_submit ...)` stays clean.
ar_pipeline_submit() {
  local label="${1}" script="${2}" timelimit="${3}" dep="${4}" array="${5}"
  shift 5

  local out="${AR_LOGS}/${label}-%j.out"
  if [ "${array}" != "-" ]; then out="${AR_LOGS}/${label}-%A_%a.out"; fi

  if [ "${AR_SUBMIT_MODE}" = "chain" ]; then
    # One queued job per seed: a multi-task array would count as several jobs
    # against the two-job limit. A one-task array keeps SLURM_ARRAY_TASK_ID,
    # which the job scripts read as the seed.
    local -a tasks=("-")
    if [ "${array}" != "-" ]; then IFS=, read -r -a tasks <<< "${array}"; fi
    local task
    for task in "${tasks[@]}"; do
      local -a cj=(--job-name="ar_${label}" --time="${timelimit}"
                   --output="${out}" --error="${out%.out}.err")
      local qlabel="${label}"
      if [ "${task}" != "-" ]; then cj+=(--array="${task}"); qlabel="${label}_s${task}"; fi
      cj+=("${REPO}/slurm/ar/${script}" "$@")
      if [ "${AR_DRY}" -eq 1 ]; then
        printf 'queue  %-26s sbatch %s\n' "${qlabel}" "${cj[*]}" >&2
        printf 'queue  %-26s sbatch %s\n' "${qlabel}" "${cj[*]}" >> "${AR_RECORD}"
      else
        ar_chain_enqueue "${AR_DATASET}:${qlabel}" "${cj[@]}"
        printf 'queued %-26s time %s\n' "${qlabel}" "${timelimit}" >&2
        printf 'queued %-26s time %-9s sbatch %s\n' "${qlabel}" "${timelimit}" "${cj[*]}" \
          >> "${AR_RECORD}"
      fi
    done
    echo "QUEUED"
    return 0
  fi

  local -a sb=(sbatch --parsable --job-name="ar_${label}" --time="${timelimit}"
               --output="${out}" --error="${out%.out}.err")
  if [ "${array}" != "-" ]; then sb+=(--array="${array}"); fi
  if [ "${dep}" != "-" ] && [ -n "${dep}" ]; then sb+=(--dependency=afterok:"${dep}"); fi
  sb+=("${REPO}/slurm/ar/${script}" "$@")

  if [ "${AR_DRY}" -eq 1 ]; then
    printf '%s\n' "${sb[*]}" >&2
    printf '%s\n' "${sb[*]}" >> "${AR_RECORD}"
    echo "DRYRUN"
    return 0
  fi

  local reply id
  reply="$(cd "${REPO}" && "${sb[@]}")"
  id="${reply##* }"                       # --parsable prints the id alone
  id="${id%%;*}"                          # ... or "id;cluster"
  printf '%-28s %-12s time %-9s dep %s\n' "${label}" "${id}" "${timelimit}" "${dep}" >&2
  printf '%-28s %-12s time %-9s dep %-18s %s\n' \
    "${label}" "${id}" "${timelimit}" "${dep}" "${sb[*]}" >> "${AR_RECORD}"
  echo "${id}"
}

ar_pipeline_join() {
  local joined=""
  local id
  for id in "$@"; do
    if [ -z "${id}" ] || [ "${id}" = "DRYRUN" ]; then id="DRYRUN"; fi
    if [ "${id}" = "QUEUED" ]; then echo "-"; return 0; fi
    if [ -z "${joined}" ]; then joined="${id}"; else joined="${joined}:${id}"; fi
  done
  echo "${joined}"
}

ar_pipeline_banner() {
  local phase="${1}"
  echo "=== AR Phase ${phase}: ${AR_DATASET} ==="
  echo "seeds:      ${AR_SEED_ARGS[*]}"
  echo "card:       ${AR_CARD_STATUS}"
  echo "rows/table: ${AR_SAMPLE_ROWS}"
  echo "row length: ${AR_MAX_LENGTH} tokens (time limits scaled x${AR_TIME_SCALE})"
  echo "logs:       ${AR_LOGS}"
  if [ "${AR_SMOKE}" -eq 1 ]; then
    echo "mode:       SMOKE (tiny sizes under runs/${AR_DATASET}/smoke/, never a result)"
  else
    echo "mode:       full run"
  fi
  if [ "${AR_DRY}" -eq 1 ]; then echo "dry run:    nothing is submitted"; fi
  echo
}

ar_pipeline_finish() {
  local phase="${1}" last="${2}"
  echo
  if [ "${AR_DRY}" -eq 1 ]; then
    echo "[dry run] nothing was submitted. The commands above are in ${AR_RECORD}"
    return 0
  fi
  if [ "${AR_SUBMIT_MODE}" = "chain" ]; then
    ar_chain_kick || true
    echo "[queued] the Phase-${phase} steps are in the one-at-a-time queue, in order;"
    echo "[queued] each job submits the next when it succeeds, and a failure halts the chain."
    echo "[queued] follow:  slurm/ar/chain.sh status   (and squeue -u \$USER)"
    echo "[queued] record:  ${AR_RECORD}"
    echo "[queued] logs:    ${AR_LOGS}"
    return 0
  fi
  echo "[submitted] the whole Phase-${phase} chain is queued; every step waits for the"
  echo "[submitted] previous one with --dependency=afterok, so a failure stops the rest."
  echo "[submitted] record:  ${AR_RECORD}"
  echo "[submitted] follow:  squeue -u \$USER"
  echo "[submitted] logs:    ${AR_LOGS}"
  echo "[submitted] last job: ${last}"
}
