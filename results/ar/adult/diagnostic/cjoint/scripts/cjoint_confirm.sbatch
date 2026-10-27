#!/usr/bin/env bash
#SBATCH --job-name=ar_cjconf
#SBATCH --partition=cse-ai-gpu-all
#SBATCH --nodelist=dgx-v100-01
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=4
#SBATCH --time=02:00:00
#
# EXPLORATORY: the selected C-joint tuning point trained fresh on one seed (9c195fc).
# Usage: sbatch ... <seed> <pairs dir under runs/adult/diagnostic> <lr> <epochs> <tag>
set -euo pipefail
SEED="${1:?seed}"; REL="${2:?pairs dir}"; LR="${3:?lr}"; EP="${4:?epochs}"; TAG="${5:?tag}"
REPO=/u/student/2023/es23btech11010/ReTabSyn
SB=${REPO}/runs/adult/diagnostic/scripts
source "${REPO}/slurm/ar/common.sh"
cd "${REPO}"
BASE="${REPO}/runs/adult/diagnostic/${REL}"
echo "=== C-joint tuned point, seed ${SEED}: ${REL} ${TAG} (EXPLORATORY) on $(hostname) $(date) ==="
rm -rf "${BASE}/${TAG}"
python "${SB}/cjoint_train_dir.py" "${LR}" "${EP}" "${TAG}" "${SEED}" "${REL}"
python -m assoc.sample --dataset adult --seed "${SEED}" --stage Cjointtuned \
  --model-dir "${BASE}/${TAG}/model" --setting model --n 10000 \
  --max-batches 300 --out "${BASE}/${TAG}/samples" --force
echo "[cjconf] seed ${SEED} ${TAG} sampled"
echo "=== done $(date) ==="
