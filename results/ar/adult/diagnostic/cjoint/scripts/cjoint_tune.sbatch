#!/usr/bin/env bash
#SBATCH --job-name=ar_cjtune
#SBATCH --partition=cse-ai-gpu-all
#SBATCH --nodelist=dgx-v100-01
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=4
#SBATCH --time=02:30:00
#
# EXPLORATORY C-joint tuning, seed 0 (grid fixed in 9c195fc). One pair set and one
# learning rate per job, 1 and 3 epochs. Usage: sbatch ... <p4000|p12000> <lr> <lrtag>
set -euo pipefail
PTAG="${1:?pairs tag}"; LR="${2:?lr}"; LRTAG="${3:?lr tag}"
REPO=/u/student/2023/es23btech11010/ReTabSyn
SB=${REPO}/runs/adult/diagnostic/scripts
source "${REPO}/slurm/ar/common.sh"
cd "${REPO}"
REL="Cjoint_tune_s0/${PTAG}"; BASE="${REPO}/runs/adult/diagnostic/${REL}"
echo "=== C-joint tuning ${PTAG} lr ${LR} (EXPLORATORY) on $(hostname) $(date) ==="
for EP in 1 3; do
  TAG="${LRTAG}_ep${EP}"
  rm -rf "${BASE}/${TAG}"
  python "${SB}/cjoint_train_dir.py" "${LR}" "${EP}" "${TAG}" 0 "${REL}"
  python -m assoc.sample --dataset adult --seed 0 --stage Cjointtune \
    --model-dir "${BASE}/${TAG}/model" --setting model --n 10000 \
    --max-batches 300 --allow-short --out "${BASE}/${TAG}/samples" --force
  echo "[cjtune] ${PTAG} ${TAG} sampled"
done
echo "=== done $(date) ==="
