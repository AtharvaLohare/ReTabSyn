#!/bin/bash
#SBATCH --job-name=retabsyn
#SBATCH --partition=cse-ai-gpu-all
#SBATCH --nodelist=dgx-v100-01
#SBATCH --gres=gpu:1
#SBATCH --oversubscribe
#SBATCH --time=04:00:00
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
