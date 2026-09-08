# Shared environment activation, sourced by every run script.
#
# Activation must happen before any "conda"-availability check: a
# non-interactive sbatch job does not source the login profile that normally
# puts conda on PATH, so `command -v conda` can fail here even though conda
# works fine once sourced.
export HOME=/u/student/2023/es23btech11010
source /share/apps/anaconda3/2024.02-1/etc/profile.d/conda.sh
conda deactivate 2>/dev/null || true
conda activate retabsyn

if ! command -v conda &> /dev/null; then
    echo "Error: conda is not installed or not in PATH"
    exit 1
fi

python -c "import torch; print('CUDA available:', torch.cuda.is_available())"
