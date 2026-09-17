#!/bin/bash
#SBATCH --job-name=retabsyn
#SBATCH --partition=cse-ai-gpu-all
# No --nodelist pin: the partition has two nodes, and pinning to dgx-v100-01
# means queueing behind whatever holds its single V100 -- job 37146 died with
# CUDA OOM because a long-running session there had ~31GB of its 31.7GB.
# dgx-p100-01 has 8 GPUs, so letting Slurm choose finds a free one.
#SBATCH --gres=gpu:1
#SBATCH --oversubscribe
# Full-size runs need this. BRFSS is 314,406 training rows and then
# generates 349,341 synthetic ones; 4 hours killed it mid-generation.
# The partition's own MaxTime is infinite, so 24h costs nothing.
#SBATCH --time=24:00:00
#SBATCH --output=/u/student/2023/es23btech11010/ReTabSyn/slurm/%x_%j.out
#SBATCH --error=/u/student/2023/es23btech11010/ReTabSyn/slurm/%x_%j.err

# Generic wrapper.  Usage:
#   sbatch --job-name=pretrain_adult   slurm/job.sbatch pretrain    adult
#   sbatch --job-name=eval_university  slurm/job.sbatch evaluate_fd university phase1_baseline

STAGE="${1:?usage: sbatch slurm/job.sbatch <pretrain|evaluate_fd> <dataset> [run_id]}"
DATASET="${2:?dataset required}"
RUN_ID="${3:-}"

echo "SLURM_JOBID=$SLURM_JOBID  node=$(hostname -s)  stage=$STAGE  dataset=$DATASET"

cd /u/student/2023/es23btech11010/ReTabSyn
bash "scripts/${STAGE}.sh" "$DATASET" $RUN_ID
