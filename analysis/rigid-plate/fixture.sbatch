#!/bin/bash
#SBATCH --job-name=mesquite-fixture
#SBATCH --partition=htc
#SBATCH --qos=public
#SBATCH --cpus-per-task=1
#SBATCH --mem=256M
#SBATCH --time=00:05:00
#SBATCH --array=0-11%4
#SBATCH --output=mesquite-%A_%a.out

set -euo pipefail
cd "${SLURM_SUBMIT_DIR}"

python_bin=${MESQUITE_PYTHON:-python3}
"$python_bin" fixture.py --task "$SLURM_ARRAY_TASK_ID" \
    --output "results/${SLURM_ARRAY_JOB_ID}/task-${SLURM_ARRAY_TASK_ID}.json"
