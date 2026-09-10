#!/bin/bash
#SBATCH --job-name=real_baseline
#SBATCH --partition=cse-ai-gpu-all
#SBATCH --oversubscribe
#SBATCH --cpus-per-task=16
#SBATCH --time=02:00:00
#SBATCH --output=/u/student/2023/es23btech11010/ReTabSyn/slurm/%x_%j.out
#SBATCH --error=/u/student/2023/es23btech11010/ReTabSyn/slurm/%x_%j.err
cd /u/student/2023/es23btech11010/ReTabSyn
source scripts/_env.sh
python3 scripts/real_baseline.py
