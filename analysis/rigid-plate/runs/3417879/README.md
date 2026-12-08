# Mesquite v3 oracle sweep · Sol job 3417879

Sol completed all **84 CPU tasks** with exit code `0:0` and scored **4,536 synthetic trial records**
across the 84 cells. Each task took 2–10 seconds. The array finished 3 min 15 s after submission.
The [v3 scoring code](../../v3/SWEEP_V3.md) replayed the selected fits from [v2 job 3417548](../3417548/README.md)
using the archived v2 simulator. V3 carried forward the selected offset and heading, rebuilt the
mount at those values, and reproduced v2's calibration and fresh holdout RMSE before scoring the
new metrics.

## What changed after scoring against the oracle

- **Ideal control.** Across 648 ideal trials, the largest oracle RMSE was 0.00144° (rounded up).
  The fitted and oracle scores each used the same 90–128 fresh sample IDs per trial across the
  full sweep. In noisy trials, all three pipelines also used that same sample set.
- **Stress, multi-axis calibration.** For 6, 12 and 24 s, respectively, median excess RMSE was
  0.401°, 0.220° and 0.604° with flagged rows, and 0.359°, 0.129° and 0.549° with decode timestamps.
  At 12 s the median fitted RMSE was 1.847° and 1.811°, respectively, with a shared 1.687° oracle
  median. The stock pipeline's 12 s median excess was 0.674° on the same samples.
- **Tail and trial-to-trial variation.** In the 12 s multi-axis stress cells, the oracle itself
  reached 2.372° at the trial p95. Excess p95 at 6, 12 and 24 s was 0.632°, 0.868° and 0.904°
  with flagged rows, and 0.609°, 0.903° and 0.862° with decode timestamps. Within each filtered
  pipeline, 24 s had higher excess than 12 s in 27 of 54 matched trials. The fitted and oracle
  comparison is paired within each duration. Across durations, the same offset, mount and seed
  identify corresponding trials, and each duration has its own later holdout window.
- **Moderate profile.** With multi-axis calibration and decode timestamps, median excess was
  0.096°, 0.087° and 0.160° for 6, 12 and 24 s. With flagged rows it was 0.185°, 0.221° and 0.275°.
  Stress-profile horizontal reversals at 12 s gave median excess of 0.212° with flagged rows and
  0.142° with decode timestamps, close to multi-axis calibration.

The run supports keeping 12 s as the lead pilot window, with 6 s and 24 s still needed to
measure the trade-off on hardware. Horizontal reversals remain a candidate for simpler
calibration. The simulated profiles leave several errors coupled. Use the
[rigid-plate pilot](../../LAB_CHECKLIST.md) to measure timing, loss and drift and compare
the durations on the physical system.

## Score definition and files

Oracle RMSE retains the synthetic pod fusion error and noisy optical reference, with true
acquisition time, heading including drift, and mount. Excess RMSE is the signed difference
between fitted and oracle RMSE within a trial. Median and p95 summarize those individual
trial differences. The difference includes timestamp, sample-age and spatial estimation
effects, and individual values can be negative when errors cancel. V2's coverage and
served-row reports describe stale outputs and missing samples.

- [Summary CSV](summary-v3.csv), [task records](tasks/) and [Slurm logs](logs/).
- [Slurm accounting](slurm-accounting.psv).
- [Submitted bundle](submitted.tar.gz) SHA-256
  `212028a1db4d0f4510a8607bdc56388f05b9950463de4729c541ddbf87ccafba`.
- [Returned bundle](returned.tar.gz) SHA-256
  `c450f80efba4eff1daa57f49f54be75ca16bf902d5c54bc9f41511416ee7d198`.
- The local check validated all Slurm exit states, source and input hashes, trial keys,
  and shared sample counts, sample-ID hashes and oracle values. The summary reproduced
  byte for byte.

To reproduce the summary from this run directory, write it to a new path:

```sh
python3 -B ../../v3/summarize_v3.py tasks --v2-tasks ../3417548/tasks --output summary-v3-recheck.csv
```
