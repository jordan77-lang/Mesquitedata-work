#!/bin/bash
#SBATCH --job-name=mesquite-oracle-v3
#SBATCH --partition=htc
#SBATCH --qos=public
#SBATCH --cpus-per-task=1
#SBATCH --mem=2G
#SBATCH --time=00:08:00
#SBATCH --array=0-83%12
#SBATCH --output=sweep-v3-%A_%a.out

set -euo pipefail
cd "${SLURM_SUBMIT_DIR}"
python_bin=${MESQUITE_PYTHON:-python3}
"$python_bin" -B oracle_v3.py --task "$SLURM_ARRAY_TASK_ID" --v2-tasks inputs/v2-tasks \
    --output "results-v3/${SLURM_ARRAY_JOB_ID}/task-${SLURM_ARRAY_TASK_ID}.json"
