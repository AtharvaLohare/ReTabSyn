#!/usr/bin/env bash
# Phase 2 for one dataset, end to end on SLURM (roadmap B5; protocol §10, §11).
#
#   slurm/ar/run_phase2.sh --dataset <name> [--seeds 0 1 2] [--smoke] [--dry-run]
#
# The chain, every step waiting for the previous one with --dependency=afterok:
#
#   pools from B (array over seeds)  ->  the lever check  ->  D1, D2, D3
#                                    ->  the tuning grid on the tuning seed
#                                    ->  C for every seed, with the selected point
#                                    ->  C's two samples per seed  ->  scoring
#                                    ->  the go/no-go, which writes docs/ar/<d>/phase2.md
#
# It refuses to start unless results/ar/<d>/gate2.json says GO (§10), and the
# chain stops by itself if the lever check escalates (§10.1 step 3): that job
# exits non-zero, so nothing downstream runs. With --smoke the GO requirement
# becomes a warning, because a smoke test proves the pipeline and is never a
# result.
#
# Run it from the repository root on the login node.

set -euo pipefail

AR_SELF_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck disable=SC1091
source "${AR_SELF_DIR}/common.sh"
# shellcheck disable=SC1091
source "${AR_SELF_DIR}/pipeline.sh"

ar_pipeline_parse "slurm/ar/run_phase2.sh" "$@"
ar_pipeline_plan 2
ar_pipeline_banner 2

if [ "${AR_DRY}" -eq 1 ]; then
  (cd "${REPO}" && python -m assoc.plan --dataset "${AR_DATASET}" --phase 2 \
     --seeds "${AR_SEED_ARGS[@]}" --mode matrix "${AR_SMOKE_ARGS[@]}" \
     "${AR_EXPLORATORY_ARGS[@]}")
  echo
  echo "--- the sbatch commands this chain would submit ---" >&2
fi

# 1. the pools: rows from B in the model setting, one GPU task per seed (§10.2).
#    --after <id>: they wait for that job first (e.g. Phase 1's train_B array).
POOL="$(ar_pipeline_submit pool pool.sbatch "${AR_TIME_POOL}" "${AR_AFTER}" "${AR_ARRAY}" \
  "${AR_DATASET}" auto - "${AR_POOL_ROWS}" "${AR_SHORT_ARGS[@]}" "${AR_SMOKE_ARGS[@]}")"

# --abc-only (the user, 2026-11-28): steps 2, 3 and 7 are not submitted; C waits
# for the pools alone and is scored on its own, like a C variant.
if [ "${AR_ABC_ONLY}" -eq 1 ]; then
  echo "abc-only:   no lever check, no D1-D3, no go/no-go" >&2
  LEVER="${POOL}"
else
# 2. the lever check (§10.1). It runs first and stops the chain if it escalates.
LEVER="$(ar_pipeline_submit lever lever.sbatch "${AR_TIME_LEVER}" "${POOL}" - \
  "${AR_DATASET}" "${AR_SEEDS_CSV}" - "${AR_CONFIG_ARGS[@]}" "${AR_SMOKE_ARGS[@]}")"

# 3. D1, D2 and D3 for every seed (§10.3-§10.5, CPU).
D123="$(ar_pipeline_submit d123 d123.sbatch "${AR_TIME_D123}" "${LEVER}" - \
  "${AR_DATASET}" "${AR_SEEDS_CSV}" - "${AR_CONFIG_ARGS[@]}" "${AR_SMOKE_ARGS[@]}")"
fi

# 4. the tuning grid, on the tuning seed only (§10.7, S74). --c-selection skips
#    it and hands C an existing selection instead (user, 2026-11-02).
SELECTION_ARGS=()
if [ -n "${AR_C_SELECTION}" ]; then
  if [ ! -r "${REPO}/${AR_C_SELECTION}" ] && [ ! -r "${AR_C_SELECTION}" ]; then
    echo "[refuse] --c-selection ${AR_C_SELECTION}: no such file" >&2; exit 2
  fi
  TUNE="${LEVER}"
  # Absolute and /u/-spelled: every job runs in its own working directory (job 43943).
  SELECTION_ARGS=(--selection "$(cd "${REPO}" && realpath -m "${AR_C_SELECTION}")")
  echo "tuning:     skipped; C uses ${AR_C_SELECTION}" >&2
else
  TUNE="$(ar_pipeline_submit tune tune.sbatch "${AR_TIME_TUNE}" "${LEVER}" - \
    "${AR_DATASET}" "${AR_TUNING_SEED}" "$(ar_pipeline_tolerate_path "${AR_SMOKE_TUNING_JSON:--}")" \
    "${AR_CONFIG_ARGS[@]}" "${AR_SHORT_ARGS[@]}" "${AR_SMOKE_ARGS[@]}")"
fi

# 5. C for every seed, with the selected grid point (§10.6).
TRAIN_C="$(ar_pipeline_submit train_C train_C.sbatch "${AR_TIME_TRAIN_C}" "${TUNE}" \
  "${AR_ARRAY}" "${AR_DATASET}" auto - \
  "${AR_CONFIG_ARGS[@]}" "${SELECTION_ARGS[@]}" "${AR_C_POINT_ARGS[@]}" "${AR_SMOKE_ARGS[@]}")"

# 5b. every C variant: C trained with another Phase-2 config, in its own folder
#     beside C, then sampled and scored exactly as C is (user, 2026-11-02).
for variant in "${AR_C_VARIANTS[@]}"; do
  name="${variant%%=*}"
  config="${variant#*=}"
  # The jobs run on a compute node, which sees the repository and runs/ (NFS)
  # but not the login node's /tmp (job 43898 failed exactly that way).
  # The resolved path is what the job gets, so a /home/... spelling becomes /u/....
  config="$(cd "${REPO}" && realpath -m "${config}")"
  case "${config}" in
    "${REPO}"/*|"${RUNS}"/*) ;;
    *) echo "[refuse] --c-variant ${name}: ${config} is outside the repository and runs/;" \
            "compute nodes cannot read it" >&2; exit 2 ;;
  esac
  vid="$(ar_pipeline_submit "train_${name}" train_C.sbatch "${AR_TIME_TRAIN_C}" "${TUNE}" \
    "${AR_ARRAY}" "${AR_DATASET}" auto - \
    --stage-name "${name}" --config "${config}" \
    "${SELECTION_ARGS[@]}" "${AR_C_POINT_ARGS[@]}" "${AR_SMOKE_ARGS[@]}")"
  for seed in "${AR_SEED_ARGS[@]}"; do
    VSAMPLES=()
    for setting in model default; do
      id="$(ar_pipeline_submit "sample_${name}_${setting}_s${seed}" sample.sbatch \
        "${AR_TIME_SAMPLE}" "${vid}" - \
        "${AR_DATASET}" "${seed}" - "${name}" "${setting}" "${AR_SAMPLE_ROWS}" \
        "${AR_SHORT_ARGS[@]}" "${AR_SMOKE_ARGS[@]}")"
      VSAMPLES+=("${id}")
    done
    ar_pipeline_submit "score_${name}_s${seed}" score.sbatch "${AR_TIME_SCORE}" \
      "$(ar_pipeline_join "${VSAMPLES[@]}")" - \
      "${AR_DATASET}" "${seed}" - "${name}" "${AR_SMOKE_ARGS[@]}" > /dev/null
  done
done

# 6. C's two tables per seed, then scoring for that seed (§10.6 step 4, §7).
SCORE_IDS=()
for seed in "${AR_SEED_ARGS[@]}"; do
  SEED_SAMPLES=()
  if [ "${AR_ABC_ONLY}" -eq 0 ]; then SEED_SAMPLES=("${D123}"); fi
  for setting in model default; do
    id="$(ar_pipeline_submit "sample_C_${setting}_s${seed}" sample.sbatch \
      "${AR_TIME_SAMPLE}" "${TRAIN_C}" - \
      "${AR_DATASET}" "${seed}" - C "${setting}" "${AR_SAMPLE_ROWS}" \
      "${AR_SHORT_ARGS[@]}" "${AR_SMOKE_ARGS[@]}")"
    SEED_SAMPLES+=("${id}")
  done
  if [ "${AR_ABC_ONLY}" -eq 1 ]; then
    # C's two tables alone: score.sbatch's C-variant branch with stage C.
    id="$(ar_pipeline_submit "score_C_s${seed}" score.sbatch "${AR_TIME_SCORE}" \
      "$(ar_pipeline_join "${SEED_SAMPLES[@]}")" - \
      "${AR_DATASET}" "${seed}" - C "${AR_SMOKE_ARGS[@]}")"
  else
    id="$(ar_pipeline_submit "score2_s${seed}" score.sbatch "${AR_TIME_SCORE}" \
      "$(ar_pipeline_join "${SEED_SAMPLES[@]}")" - \
      "${AR_DATASET}" "${seed}" - 2 "${AR_SMOKE_ARGS[@]}")"
  fi
  SCORE_IDS+=("${id}")
done

if [ "${AR_ABC_ONLY}" -eq 1 ]; then
  ar_pipeline_finish 2 "$(ar_pipeline_join "${SCORE_IDS[@]}")"
  exit 0
fi

# 7. the go/no-go (§11). It re-scores every table itself and then stops.
GONOGO="$(ar_pipeline_submit gonogo gonogo.sbatch "${AR_TIME_GONOGO}" \
  "$(ar_pipeline_join "${SCORE_IDS[@]}")" - \
  "${AR_DATASET}" "${AR_SEEDS_CSV}" "$(ar_pipeline_tolerate gonogo.json)" \
  "${AR_SMOKE_ARGS[@]}" "${AR_DOCS_ARGS[@]}")"

ar_pipeline_finish 2 "${GONOGO}"
if [ "${AR_DRY}" -eq 0 ] && [ "${AR_SMOKE}" -eq 0 ]; then
  echo "[submitted] when it finishes, read docs/ar/${AR_DATASET}/phase2.md and"
  echo "[submitted] results/ar/${AR_DATASET}/phase2/gonogo.json; then wait (§11)."
fi
