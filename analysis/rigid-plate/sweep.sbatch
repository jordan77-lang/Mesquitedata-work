#!/bin/bash
#SBATCH --job-name=mesquite-sweep
#SBATCH --partition=htc
#SBATCH --qos=public
#SBATCH --cpus-per-task=1
#SBATCH --mem=2G
#SBATCH --time=00:10:00
#SBATCH --array=0-26%12
#SBATCH --output=sweep-%A_%a.out

set -euo pipefail
cd "${SLURM_SUBMIT_DIR}"
python_bin=${MESQUITE_PYTHON:-python3}
"$python_bin" sweep.py --task "$SLURM_ARRAY_TASK_ID" \
    --output "results/${SLURM_ARRAY_JOB_ID}/task-${SLURM_ARRAY_TASK_ID}.json"
