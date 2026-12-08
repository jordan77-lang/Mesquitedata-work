# Mesquite v2 sensitivity sweep · Sol job 3417548

All **84 CPU tasks completed** with exit code `0:0`. The full grid contains **4,536 synthetic
trials**, of which **4,536** were scored. The array finished 10 min 4 s
after submission. Individual Slurm tasks ran for 00:00:25 to 00:02:25. The jobs used
Python 3.12.15. The input bundle contains all seven files listed in the [v2 design](../../SWEEP_V2.md).

## Multi-axis calibration under the stress profile

The p95 columns summarize **trial-level RMSE**. Paired columns are median changes in trial RMSE
on shared new-to-logger sample IDs. Negative changes favor the first pipeline in the comparison.
Each row is a different calibration duration, with a distinct four-second multi-axis holdout.

| Fit duration | Stock served p95 | Stock fresh p95 | Flagged served coverage, mean | Flagged minus stock, paired | Decode minus flagged, exact paired |
|---|---:|---:|---:|---:|---:|
| 6 s | 8.96° | 4.94° | 88.2% | -0.631° | -0.044° |
| 12 s | 7.53° | 3.50° | 89.6% | -0.304° | -0.071° |
| 24 s | 24.78° | 3.98° | 85.3% | -0.902° | -0.062° |

The stock pipeline's served rows include stale values. The paired comparisons test how the fitted
pipelines perform on fresh IDs shared with their comparator. In these stress cells, the mean
stamp-to-acquisition gap was **13.9–14.0 ms** with flagged transmit timestamps and **4.4–4.5 ms**
with decode timestamps. The two pipelines use the same simulated delivery schedule.

The full recovery screen requires the recovery limits and the local identifiability checks.
Counts for the multi-axis stress cells are in stock, flagged, and decode order.
At 6 s the counts were 0/54, 0/54, 0/54. At 12 s the counts were 0/54, 14/54, 15/54. At 24 s the counts were 0/54, 2/54, 3/54. Six seconds remains a pilot candidate.

The original coverage metric counts rows in each pipeline's timestamp window against 128 nominal
send ticks. Clock variation and inclusive window edges can put the ratio slightly above 100%.
Read it as delivery density on that window. The paired audit checks sample identity directly.

In the ideal cells, the local identifiability screen flagged these numbers as identifiable across
all three durations: vertical steady 0/162, vertical reversals 0/162, horizontal reversals 162/162, multiaxis 162/162. Data with vertical-only excitation remain useful for
timing checks after the spatial calibration is established.

## Exact holdout audit

The [original summary](summary-v2.csv) uses each pipeline's own recorded-timestamp window.
The [supplementary paired analysis](paired-exact-holdout.csv) keeps only sample IDs present in
both pipelines' holdouts. The stock/flagged supports matched. The flagged/decode supports
differed at the boundary in 432 matched trials across the 24 noisy motion, duration,
and profile cells, with at most 2 IDs differing in a trial. Each cell contributed
54–54 matched trials. Where support differed, the audit replayed the two fits
at their recorded offsets and reproduced the saved per-pipeline errors before restricting the
holdout to the exact intersection. Fit windows retain the original pipeline rules.

These are results under the assumed simulator profiles and six matched seeds. They describe
the synthetic plate and the modeled logger policies. The [physical pilot](../../LAB_CHECKLIST.md)
will measure the lab timing, loss, drift, and usable calibration motion.

## Provenance and files

- [Task outputs](tasks/) and [original Slurm logs](logs/).
- [Slurm accounting](slurm-accounting.psv).
- [Submitted bundle](submitted.tar.gz) SHA-256
  `a916b75a476cb87fb0bb831ced363be94a37cfd9c6d5ab104d040dc0972bd73c`.
- [Returned bundle](returned.tar.gz) SHA-256
  `a7b7a4e0432704bef396b0e5f24e855a94f85d8987f937453bf49705da0682f5`.
- Local validation reproduced the original summary CSV byte for byte with the archived
  summarizer and verified all source hashes, cell assignments, trial keys, and Slurm exit states.
- [Exact holdout audit script](audit_v2_holdout.py). In this run folder, reproduce the
  supplementary CSV with
  `python3 -B audit_v2_holdout.py . --output paired-exact-recheck.csv`.
