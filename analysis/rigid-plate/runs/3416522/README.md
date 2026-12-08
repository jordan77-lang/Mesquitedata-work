# Sol rigid-plate smoke test · 3416522

**Run date:** December 8, 2026. **Result:** all three Slurm tasks completed with exit code `0:0`.
The array used the existing Python 3.12.15 environment on Sol. The preflight found that the default
`python3` was 3.6.8, so the successful submission set `MESQUITE_PYTHON` to the compatible executable.
The array override `--array=0-2%3` selected the three planned smoke-test tasks.

## Results

All three cases used a synthetic 120 Hz optical stream, a 32 Hz pod stream, a common world frame,
a 37 ms clock offset, a 14° mounting rotation, and small independent orientation perturbations
(0.015° standard deviation per axis on each stream). Each motion lasted 12 seconds. The fitted
parameters were evaluated on a later, disjoint window from the same synthetic trajectory.

| Task | Motion | Elapsed | Fitted offset | Mount error | Held-out orientation RMSE | Near-minimum offset span |
|---|---|---:|---:|---:|---:|---:|
| [0](task-0.json) | Steady single-axis turn | 2 s | −90.8 ms | 12.780018° | 0.033824° | 200 ms |
| [1](task-1.json) | Single-axis speed changes and reversals | 3 s | 37.0 ms | 0.001201° | 0.034557° | 0 ms |
| [2](task-2.json) | Multi-axis rotation | 3 s | 37.0 ms | 0.001257° | 0.034577° | 0 ms |

The steady turn fit many offsets equally well over the full −100 to +100 ms search range. Its low
orientation error hid a wrong offset and a compensating mount estimate. In this simulation,
reversals and multi-axis motion recovered both injected parameters with similar error. A reported
span of 0 ms means at most one point on the 5 ms grid was within 0.01° RMSE of the fitted minimum.
The span measures ambiguity on that grid. The experiment supplies no hardware timing or accuracy
estimate. Use the [rigid-plate pilot](../../PILOT_PROTOCOL.md) to test the motion choices and measure
real error ranges.

## Provenance

- [Slurm accounting](slurm-accounting.psv) records the job IDs, states, exit codes, and times.
- Original stdout is archived as [task 0](mesquite-3416522_0.out), [task 1](mesquite-3416522_1.out),
  and [task 2](mesquite-3416522_2.out). Each matched its JSON output byte for byte.
- [Exact submitted bundle](mesquite-fixture-sol.tar.gz) SHA-256
  `6ce8d34dfac7e392917022201e3c0f622b188bb9439e4924414d977368a4b41c`.
- [Simulation source](../../fixture.py) SHA-256
  `d3ded4d2af4e3621ae8204c649599292dbebf00484ca820b71042e60b3f3d149`.
- The 12 configured cases were verified locally. This Sol run executed tasks 0, 1, and 2.
