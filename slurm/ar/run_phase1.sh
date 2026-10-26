#!/usr/bin/env bash
# Phase 1 for one dataset, end to end on SLURM (roadmap B5; protocol §8).
#
#   slurm/ar/run_phase1.sh --dataset <name> [--seeds 0 1 2] [--smoke] [--dry-run]
#
# The chain, every step waiting for the previous one with --dependency=afterok:
#
#   data and rules  ->  A (array over seeds)  ->  B (array over seeds)
#                   ->  4 sampling tasks per seed  ->  scoring per seed
#                   ->  the Gate 2 evaluator, which writes docs/ar/<d>/gate2.md
#
# It refuses to start when the card is not CONFIRMED, when Gate 1 failed for
# any seed, or when S42's max_length does not fit GPT-2's context (§13 G7, G9,
# G10). With --smoke the first two become warnings, because a smoke test proves
# the pipeline and is never a result.
#
# Run it from the repository root on the login node. It submits jobs; it never
# trains or samples itself.

set -euo pipefail

AR_SELF_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck disable=SC1091
source "${AR_SELF_DIR}/common.sh"
# shellcheck disable=SC1091
source "${AR_SELF_DIR}/pipeline.sh"

ar_pipeline_parse "slurm/ar/run_phase1.sh" "$@"
ar_pipeline_plan 1
ar_pipeline_banner 1

if [ "${AR_DRY}" -eq 1 ]; then
  (cd "${REPO}" && python -m assoc.plan --dataset "${AR_DATASET}" --phase 1 \
     --seeds "${AR_SEED_ARGS[@]}" --mode matrix "${AR_SMOKE_ARGS[@]}" \
     "${AR_EXPLORATORY_ARGS[@]}")
  echo
  echo "--- the sbatch commands this chain would submit ---" >&2
fi

# 1. data and rules, then the preflight again inside the job (CPU).
PREPARE="$(ar_pipeline_submit prepare prepare.sbatch "${AR_TIME_PREPARE}" - - \
  "${AR_DATASET}" "${AR_SEEDS_CSV}" - "${AR_SMOKE_ARGS[@]}")"

# 2. A, one GPU task per seed (S32).
TRAIN_A="$(ar_pipeline_submit train_A train_A.sbatch "${AR_TIME_TRAIN_A}" "${PREPARE}" \
  "${AR_ARRAY}" "${AR_DATASET}" auto - "${AR_EPOCH_ARGS[@]}" "${AR_SMOKE_ARGS[@]}")"

# 3. B, one GPU task per seed, from A (S34).
TRAIN_B="$(ar_pipeline_submit train_B train_B.sbatch "${AR_TIME_TRAIN_B}" "${TRAIN_A}" \
  "${AR_ARRAY}" "${AR_DATASET}" auto - "${AR_EPOCH_ARGS_B[@]}" "${AR_SMOKE_ARGS[@]}")"

# 4. the four tables per seed: {A, B} x {model, default} (§8.2, S40, S44).
SCORE_IDS=()
for seed in "${AR_SEED_ARGS[@]}"; do
  SEED_SAMPLES=()
  for stage in A B; do
    if [ "${stage}" = "A" ]; then dep="${TRAIN_A}"; else dep="${TRAIN_B}"; fi
    for setting in model default; do
      id="$(ar_pipeline_submit "sample_${stage}_${setting}_s${seed}" sample.sbatch \
        "${AR_TIME_SAMPLE}" "${dep}" - \
        "${AR_DATASET}" "${seed}" - "${stage}" "${setting}" "${AR_SAMPLE_ROWS}" \
        "${AR_SHORT_ARGS[@]}" "${AR_SMOKE_ARGS[@]}")"
      SEED_SAMPLES+=("${id}")
    done
  done
  # 5. scoring for that seed: the floor and its four tables (§7, CPU).
  id="$(ar_pipeline_submit "score_s${seed}" score.sbatch "${AR_TIME_SCORE}" \
    "$(ar_pipeline_join "${SEED_SAMPLES[@]}")" - \
    "${AR_DATASET}" "${seed}" - 1 "${AR_SMOKE_ARGS[@]}")"
  SCORE_IDS+=("${id}")
done

# 6. Gate 2 (§9). It re-scores every table itself and then stops for the user.
GATE2="$(ar_pipeline_submit gate2 gate2.sbatch "${AR_TIME_GATE2}" \
  "$(ar_pipeline_join "${SCORE_IDS[@]}")" - \
  "${AR_DATASET}" "${AR_SEEDS_CSV}" "$(ar_pipeline_tolerate gate2.json)" \
  "${AR_SMOKE_ARGS[@]}" "${AR_DOCS_ARGS[@]}")"

ar_pipeline_finish 1 "${GATE2}"
if [ "${AR_DRY}" -eq 0 ] && [ "${AR_SMOKE}" -eq 0 ]; then
  echo "[submitted] when it finishes, read docs/ar/${AR_DATASET}/gate2.md and"
  echo "[submitted] results/ar/${AR_DATASET}/gate2.json before anything else runs."
fi
