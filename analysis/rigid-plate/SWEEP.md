# Rigid-plate sensitivity sweep

This standalone, pre-pilot simulation extends the fixture smoke test. It
reuses its orientation generator, quaternion interpolation, and constant-offset/mount
estimator. The synthetic plate has a common registered world frame, a 120 Hz optical pose
stream, and a 32 Hz pod stream.

## Design

The full grid has 27 cells and 54 trials per cell, for 1,458 trials. Each cell combines one
motion, one calibration duration, and one stress profile. Within a cell, cross all clock offsets
and mount angles with six matched seeds.

| Factor | Values |
|---|---|
| Motion | Steady single-axis turn, single-axis speed changes and reversals, multi-axis rotation |
| Calibration duration | 6, 12, 24 s |
| Clock offset at calibration midpoint | −75, 0, +75 ms |
| Fixed mounting rotation | 0°, 10°, 20° with the axis drawn from each seed |
| Replication | Six matched seeds, reused across cells and offset/mount settings |

The profiles are **pre-pilot assumptions**. The clock-rate sign alternates by seed. Timestamp
jitter is a Gaussian draw clipped at three standard deviations. The two-state loss process
starts at its stationary loss probability. Pod and optical orientation noise are independent
small rotation-vector perturbations with the listed per-axis standard deviations.

| Profile | Clock-rate magnitude | Timestamp jitter SD | Pod loss fraction | Mean burst | Pod noise SD | Optical noise SD |
|---|---:|---:|---:|---:|---:|---:|
| Ideal | 0 ppm | 0 ms | 0% | — | 0° | 0° |
| Moderate | 100 ppm | 1 ms | 5% | 3 frames | 0.10° | 0.05° |
| Stress | 500 ppm | 4 ms | 15% | 6 frames | 0.35° | 0.15° |

For each trial, fit a constant offset and fixed mount on the specified calibration window.
After a 0.5 s gap, evaluate on a 4 s holdout from the same synthetic trajectory. Missing
pod samples are omitted and coverage is retained. The estimator fits a constant offset, so
clock-rate error is a stressor. It also assumes the world frames have already been registered.
The model does not yet simulate optical dropout, packet holds, a rig hinge, or hardware-specific
correlations. Each profile changes several effects together. Compare motion or duration within
a profile. Differences between profiles measure the combined effect of their settings.

The pre-run recovery screen is **≤2 ms offset error, ≤0.5° mounting error, and ≤2° held-out
orientation RMSE**. Report the share passing all three, 95th-percentile errors, fifth-percentile
holdout coverage, and median span of near-minimum offset points. These criteria are for the
synthetic comparison. Capture timing and motion tolerances for the lab study come after the pilot.
The steady turn is a known ambiguity control. Independent noise can make a numerical minimum
appear in that control even though the ideal motion is uninformative about the clock offset.

## Run

Use Python 3.8 or newer. The standard library is sufficient. Keep the companion `fixture.py` beside `sweep.py`. Each task records the exact source hashes.

```sh
python3 sweep.py --task 1 --limit 3 --output check/task-1.json
sbatch sweep.sbatch
python3 summarize.py results/<job-id> --output summary.csv
```

On Sol, select an existing compatible Python by setting `MESQUITE_PYTHON` before submission.
Submit from the extracted bundle directory with the appropriate Slurm account. The array is
throttled to 12 concurrent tasks. Results use job ID and task ID in their paths. The summary
validates the full grid, task identities, settings, and source hashes before reporting it.
