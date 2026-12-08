# Rigid-plate sweep v2: unknown heading, sample age, holds, drift

Standalone, pre-pilot simulation. It sits beside the archived v1 files ([SWEEP.md](SWEEP.md)), which
remain unchanged so the archived Sol runs still reproduce. v2 imports v1's quaternion helpers and loss
process, and records the hashes of every file it uses.

The [full Sol run](runs/3417548/README.md) archives all 4,536 trials and the exact holdout audit.

## Why v2

v1 gave the estimator the pod's world frame. A pod with the magnetometer off shares gravity with
OptiTrack but has an arbitrary heading after every boot. v2 models the pod as

`pod = yaw(boot heading + drift) · plate · mount · fusion error`, with Z vertical (along gravity).

With that unknown heading, rotation about the **vertical** axis alone cannot separate heading from the
mount's vertical component. That holds even with speed changes and reversals. Rotation about a
non-vertical axis with known gravity, or multi-axis rotation, can.

## Estimator

For each candidate clock offset (coarse ±150 ms on a 5 ms grid, refined to 0.1 ms):

1. Heading in closed form from world-frame rotation increments (the rotation part of hand-eye
   `AX = XB`). This is undefined when every increment is vertical.
2. Mount = quaternion mean of the residual rotations. The heading is then re-solved in closed form,
   and the two are alternated three times.
3. Cost = calibration-window geodesic RMSE. The best offset wins.

Heading, mount and offset are then **frozen** and scored on a **different multi-axis holdout motion**.

## Identifiability score

Local Fisher information of the fit residuals with respect to (offset, heading, three mount axes),
evaluated at the fitted solution with a fixed reference noise of 0.1° per axis (white). Reported per
trial:
- the implied standard deviations
- the weakest parameter direction
- the condition number

A trial is *identifiable* when sd(offset) ≤ 2 ms, sd(heading) ≤ 0.5° and sd(mount) ≤ 0.5°. It is
*accurate* when it passes the v1-style error screen plus heading:
- offset ≤ 2 ms
- heading ≤ 0.5°
- mount ≤ 0.5°
- held-out ≤ 2°

*Recovered* means both. The Fisher score assumes white noise. It detects structural ambiguity, but it
does **not** predict error magnitude under correlated fusion error, so read accuracy separately.

## Ideal-data gate ([v2-check.json](v2-check.json), `py fixture_v2.py`)

The resend-after-loss regression check, plus four motions × four off-grid offsets (−61.73, 12.34,
37.31, 88.96 ms) × known boot headings, mount 14° about (1, 2, −1), 12 s fit, no noise. **The
regression check and all 16 cases pass.**

| Motion | Offset error | Heading / mount | Multi-axis holdout | Identifiable |
|---|---|---|---|---|
| Vertical steady turn | 1.5–234 ms | wrong by 10–171° | 30–78° | no (offset and heading degenerate) |
| Vertical reversals | ≤ 0.04 ms | wrong by 10–171° | 6–77° | no (heading ↔ mount vertical component) |
| Horizontal reversals | ≤ 0.04 ms | ≤ 0.001° | ≤ 0.004° | yes |
| Multi-axis | ≤ 0.04 ms | ≤ 0.001° | ≤ 0.004° | yes |

Vertical reversals recover timing exactly while the spatial calibration is arbitrary. The calibration
fit looks perfect, and the multi-axis holdout exposes the error. One steady-turn case landed 1.5 ms
from the true offset by chance and is still correctly flagged as not identifiable.

## Pod and pipeline model

Following `ml_mesquite/mesqsim/sim/timing.py` and `radio.py`:
- The sensor samples at its own rate (50.1–60 Hz per pod).
- Each sample is decoded 0–11 ms later. Optional stalls hold back decoding, and the newest waiting
  sample wins.
- The pod sends the newest decoded sample on a 32 Hz grid of its own clock (±ppm), and resends the
  last sample when nothing new is ready.
- Two-state burst loss is applied on the radio.
- Stamps are quantized to 1 ms.

| Pipeline | Rows the analysis sees | Stamp |
|---|---|---|
| `stock` | every send tick; lost ticks repeat the last received sample (hold-last-value) | transmit time |
| `flagged` | received samples that are new to the logger (held and lost rows dropped via sequence/`ms_lo`) | transmit time |
| `decode_stamp` | the same samples as `flagged` | decode time (firmware fix candidate) |

**Freshness is judged against the last *received* sample**, as in `ml_mesquite/mesqsim/step0.py`. A
resend whose first transmission was lost is the logger's first copy, so it is kept.
`fixture_v2.logger_rows` implements this rule. `RESEND_CASE` in `fixture_v2.py` is a regression check
run by the gate. An earlier draft compared against the last *sent* sample and wrongly dropped such
resends in `flagged` and `decode_stamp`.

The scoring truth for the offset is the *effective* offset: the mean of (acquisition − stamp) over the
fit rows. With transmit stamps this differs from the clock offset by the mean sample age.

## Metrics and how to read them

- **Coverage and accuracy together.** Dropping held rows lowers error partly by serving fewer rows.
  Each trial therefore reports:
  - `holdout_served_fraction`: rows served ÷ send ticks in the 4 s holdout
  - `holdout_new_fraction`: rows that are new to the logger ÷ send ticks
  - `heldout_rmse_deg` on the rows the pipeline served
  - `heldout_common_rmse_deg` on comparable samples (the new-to-logger rows every pipeline serves)
- **Paired comparisons** match trials by (offset, mount, seed) within a motion/duration/profile:
  - `flagged − stock` on comparable samples isolates what holds do to the calibration
  - `decode_stamp − flagged` isolates timestamp fidelity
  - Window edges can differ by one or two rows because decode stamps are earlier.
- **Timestamp fidelity, not latency.** Decode-time stamps cut the stamp-to-acquisition gap from about
  15 ms to about 4 ms. The packet still travels on the same 32 Hz radio schedule. Report this as
  timestamp fidelity, and judge it from the paired comparable-sample error.
- **Summary statistics** are over trials: `_trial_median` and `_trial_p95` of each per-trial value.
  For the RMSE metrics that is the median and 95th percentile of *trial-level RMSE*. With 54 trials
  per cell, the p95 is near the third-largest trial. Partial `--limit` runs say almost nothing about
  tails.
- **The Fisher score is a local diagnostic** for weak parameter directions. Judge performance by
  injected-error recovery and the multi-axis holdout.
- **Oracle baseline** (added after Sol job 3417548).
  - `oracle_common_rmse_deg` scores the **same fresh holdout sample IDs** as
    `heldout_common_rmse_deg`, using:
    - the optical pose at each sample's **true acquisition time**
    - the **true mount**
    - the **true heading at that instant, including drift**
  - The optical reference keeps its simulated noise, so the oracle still contains fusion and optical
    error.
  - `excess_common_rmse_deg` = fitted − oracle on those samples: **excess RMSE above the oracle**.
    It measures how much worse the fitted pipeline did on those samples. It is **not calibration error
    alone**, because the oracle also removes timestamp and sample-age error.
  - It is a paired difference and can be slightly negative.
  - Summary columns: `oracle_/excess_common_rmse_deg_trial_median` and `_trial_p95`, plus
    `paired_delta_excess_common_rmse_deg_median`.
  - Gate: oracle ≤ 0.01° on clean data (observed ≤ 0.0014°).

## Profiles (pre-pilot assumptions)

| Profile | Chip rate | Decode delay | Stalls | Clock | Loss / burst | Heading drift | Fusion error (Gauss–Markov) | Optical noise |
|---|---|---|---|---|---|---|---|---|
| ideal | 55 Hz, sampled at the stamp (no age) | 0 | none | 0 ppm | 0 | 0 | 0 | 0 |
| moderate (Danyal's defaults) | 50.1–60 Hz | 0–11 ms | none | ±50 ppm | 2% / 3 frames | ±0.2°/min | 0.5°, τ = 1 s | 0.05° |
| stress | 50.1–60 Hz | 0–11 ms | 100 ms every 3 ± 0.5 s | ±500 ppm | 15% / 6 frames | ±2.0°/min (single-pod observation) | 1.0°, τ = 2 s | 0.15° |

The clock-rate sign alternates with seed parity, and the drift sign with `(seed // 2)` parity. S01 and
the pilot packet logs replace these values.

## Grid

- **84 cells:**
  - 4 motions × 3 fit durations (6, 12, 24 s)
  - per motion and duration: {ideal/stock} plus {moderate, stress} × 3 pipelines
- **54 trials per cell:**
  - offsets −73.3, 12.7, 81.1 ms (off-grid)
  - mount 0°, 10°, 20° (axis from the seed)
  - six matched seeds (101–106), with the boot heading drawn uniformly from each seed
- **Total:** 4,536 trials.

Not modeled: optical dropout, pod reboots during a take, browser composition, and the hinge.

## Run

Python 3.8+, standard library only. Keep the v1 files in the same folder.

```sh
py fixture_v2.py                                          # ideal-data gate; exits non-zero on failure
py sweep_v2.py --task 5 --limit 3 --output check/task-5.json
sbatch --export=ALL,MESQUITE_PYTHON=<python3.8+> sweep_v2.sbatch
py summarize_v2.py results-v2/<job-id> --output summary-v2.csv
```

The Sol bundle needs `fixture.py`, `sweep.py`, `summarize.py`, `fixture_v2.py`, `sweep_v2.py`,
`summarize_v2.py` and `sweep_v2.sbatch`. Each task takes roughly 1–2 minutes. `summarize_v2.py` checks
the grid, settings, limits and source hashes, and labels partial (`--limit`) runs.

**Local check (2026-12-08, after the freshness fix):** all 84 cells × 3 trials ran and summarized
with 8 processes. That confirms the pipeline only. It is not a result.

**Reproducing archived runs.** Adding the oracle changed the hashes of `fixture_v2.py` and
`summarize_v2.py`. Sol job 3417548 predates it, so reproduce that run from its own
`runs/3417548/submitted.tar.gz`: extract it and run its `summarize_v2.py` on `runs/3417548/tasks`.
This was verified byte-identical on 2026-12-08. The current files are for the next sweep.
