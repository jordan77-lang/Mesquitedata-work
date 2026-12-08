# Rigid-plate sweep v3 · acquisition-time oracle

V3 is a standalone scoring extension to [v2 Sol job 3417548](../runs/3417548/README.md).
It replays the full 84-cell, 4,536-trial grid using the exact archived v2 trial inputs and
simulator source. It carries forward each selected v2 clock offset and heading, reconstructs
the final mount just as v2 did, and checks the archived calibration and holdout RMSE before
reporting new scores. The expensive offset search has already been completed by v2.
The companion v2 files in this directory are the exact copies from that run.

## The two scores

For each trial, use the intersection of the fresh, new-to-logger sample IDs in all three
pipelines' v2 holdout windows. The ideal cell has one stock pipeline, so it uses that
pipeline's fresh samples. V3 records the sample count and hashes the sorted IDs.

- **Fitted RMSE** uses each pipeline's saved fit and retained timestamps on those sample IDs.
- **Oracle RMSE** compares the same observed orientations to the noisy optical reference at
  each sample's exact acquisition time. It uses the true mounting rotation and the true
  heading at acquisition, including the simulated drift. Optical interpolation and simulated
  fusion and optical error remain in this baseline.
- **Excess RMSE above oracle** is fitted RMSE minus oracle RMSE for each matched trial.
  It is signed. Interpolation, noise, and error cancellation can make it negative.

Excess measures the gap to a reference that has correct timing and geometry. It includes the
effects of timestamp error, sample age, and estimated spatial parameters. The difference of
two RMSEs does not allocate errors to individual stages. A matched fresh-sample score also
does not measure how much stale data stock emits or what each pipeline's coverage is. Use
the original v2 served-row and coverage metrics for those questions.

## Run and verify

Python 3.8 or newer, standard library only. In the project, run from this v3 folder.

```sh
python3 -B oracle_v3.py --task 0 --v2-tasks ../runs/3417548/tasks --output check/task-0.json
python3 -B summarize_v3.py results-v3/<job-id> --v2-tasks ../runs/3417548/tasks --output summary-v3.csv
```

The Sol bundle contains the seven v2 source files, the three v3 executable files, and the
84 original synthetic task JSONs under `inputs/v2-tasks/`. Submit `sweep_v3.sbatch` from
the unpacked bundle with a compatible `MESQUITE_PYTHON`. Each result records all source
hashes and the archived input hash. The summarizer checks the full grid and requires
matching sample ID hashes, counts, and oracle scores across pipelines.

The moderate and stress profiles remain pre-pilot assumptions. Use the physical plate
pilot to determine the accuracy and usable calibration duration on the actual system.
