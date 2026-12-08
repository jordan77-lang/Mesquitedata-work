# Mesquite rigid-plate sweep · Sol job 3416649

On December 8, 2026, **all 27 CPU tasks completed** with exit code `0:0`. Each task ran for 6–29 s.
The array finished 88 s after submission and produced **1,458 scored trials**. The run used Python
3.12.15 from the same existing Sol environment as the smoke test. The standalone code is in the
[experiment design](../../SWEEP.md).

## Findings

**Six seconds was the shortest calibration duration tested.** Both the single-axis reversal profile
and the multi-axis profile passed the predefined synthetic recovery screen in every trial at that
duration. They also passed all trials at 12 s and 24 s. Each informative motion therefore passed
486 of 486 trials across the three hypothetical stress profiles. The screen required at most
2 ms clock offset error, 0.5° mounting rotation error, and 2° held-out orientation RMSE.

| Motion, 6 s calibration | High-stress trials passing | Clock offset error, p95 | Mounting error, p95 | Held-out orientation RMSE, p95 |
|---|---:|---:|---:|---:|
| Single-axis speed changes and reversals | 54/54 | 1.20 ms | 0.101° | 0.890° |
| Multi-axis rotation | 54/54 | 0.84 ms | 0.084° | 0.954° |

The steady-turn control retained a median near-minimum offset span of 140–200 ms across the
nine motion-duration profiles for that control. Some trials met the recovery screen by chance or
numerical tie-breaking. The near-minimum span shows why an apparently accurate pose fit alone does
not identify the clock and mount for this motion.

Under the high-stress profile, the fifth-percentile holdout coverage was 68.8% for the six-second
calibration cells. The error metrics use retained samples. Coverage depends on the simulated burst
loss and the sampled holdout window. The six matched seeds give a descriptive sensitivity check.
These synthetic results support testing six-second reversal sequences in the
[rigid-plate pilot](../../PILOT_PROTOCOL.md), alongside a longer reversal and a multi-axis block.
They do not determine the lab's timing, calibration length, or hardware accuracy.

## Records and verification

- [Summary CSV](summary.csv) contains all 27 cells and their coverage and error statistics.
- [Task JSON files](tasks/) retain all trials and their injected offsets, mount axes, clock-rate
  signs, seeds, source hashes, and metrics. [Original Slurm logs](logs/) and
  [Slurm accounting](slurm-accounting.psv) document all tasks.
- [Exact submitted bundle](submitted.tar.gz) SHA-256
  `0c1f68a939b947732ed25b8c379dc35624eb96d5ac45369d5d06d6c9df07e561`.
- [Exact returned bundle](returned.tar.gz) SHA-256
  `4918e25cdcd555286e0632ad9afb9794133a40970d30fd798c8bcf13ac873b80`.
- The returned archive hash matched Sol. Local verification checked the full trial grid and the
  submitted source hashes and reproduced the Sol summary CSV byte for byte.

The plate pilot will replace or bracket the hypothetical error settings with measurements. The
simulation assumes registered world frames and a constant-offset estimator, so the shortest
successful synthetic motion remains a candidate for the lab rather than a deployment setting.
