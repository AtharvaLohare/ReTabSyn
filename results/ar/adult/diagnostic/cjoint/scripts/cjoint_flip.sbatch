#!/usr/bin/env bash
#SBATCH --job-name=ar_cjflip
#SBATCH --partition=cse-ai-gpu-all
#SBATCH --nodelist=dgx-v100-01
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=4
#SBATCH --time=02:00:00
#
# EXPLORATORY C-joint replication on one seed: the same two pre-declared points
# as seed 0 (lr 1e-5 x {1, 3} epochs), both reported. Usage: sbatch ... <seed>
set -euo pipefail
SEED="${1:?seed}"
REPO=/u/student/2023/es23btech11010/ReTabSyn
SB=${REPO}/runs/adult/diagnostic/scripts
source "${REPO}/slurm/ar/common.sh"
cd "${REPO}"
BASE="${REPO}/runs/adult/diagnostic/Cjoint_flip_s${SEED}"
echo "=== C-joint COIN-FLIP CONTROL seed ${SEED} (EXPLORATORY) on $(hostname) $(date) ==="
for spec in "1e-5 1 lr1e-05_ep1" "1e-5 3 lr1e-05_ep3"; do
  set -- ${spec}
  rm -rf "${BASE}/${3}"
  python "${SB}/cjoint_train_any.py" "$1" "$2" "$3" "${SEED}" Cjoint_flip
  python -m assoc.sample --dataset adult --seed "${SEED}" --stage Cjointflip \
    --model-dir "${BASE}/${3}/model" --setting model --n 10000 \
    --out "${BASE}/${3}/samples" --force
  echo "[cjoint] seed ${SEED} ${3} sampled"
done
echo "=== done $(date) ==="
