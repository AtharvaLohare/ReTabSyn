#!/bin/bash
#SBATCH --job-name=retabsyn_pretrain_adult
#SBATCH --partition=cse-ai-gpu-all
#SBATCH --nodelist=dgx-v100-01
#SBATCH --gres=gpu:1
#SBATCH --oversubscribe
#SBATCH --time=02:00:00
#SBATCH --output=/u/student/2023/es23btech11010/ReTabSyn/slurm/pretrain_adult_%j.out
#SBATCH --error=/u/student/2023/es23btech11010/ReTabSyn/slurm/pretrain_adult_%j.err

echo "SLURM_JOBID=$SLURM_JOBID"
echo "SLURM_JOB_NODELIST=$SLURM_JOB_NODELIST"
echo "Hostname=$(hostname -s)"
echo "CUDA_VISIBLE_DEVICES=$CUDA_VISIBLE_DEVICES"

cd /u/student/2023/es23btech11010/ReTabSyn
bash runPretrainAdult.sh
