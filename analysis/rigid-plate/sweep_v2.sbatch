#!/bin/bash
#SBATCH --job-name=mesquite-sweep-v2
#SBATCH --partition=htc
#SBATCH --qos=public
#SBATCH --cpus-per-task=1
#SBATCH --mem=1G
#SBATCH --time=00:20:00
#SBATCH --array=0-83%12
#SBATCH --output=sweep-v2-%A_%a.out

set -euo pipefail
cd "${SLURM_SUBMIT_DIR}"
python_bin=${MESQUITE_PYTHON:-python3}
"$python_bin" sweep_v2.py --task "$SLURM_ARRAY_TASK_ID" \
    --output "results-v2/${SLURM_ARRAY_JOB_ID}/task-${SLURM_ARRAY_TASK_ID}.json"
