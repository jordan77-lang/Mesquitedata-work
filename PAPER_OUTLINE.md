# Paper outline

**Working title**  
Where Does the Error Enter? A Rigid-Fixture Benchmark of the Mesquite Motion Capture Pipeline Against OptiTrack

**Draft status**  
The Sol simulations and preliminary review of the available November exports are complete.
The synchronized physical pilot and confirmatory benchmark are pending. [Project scope](SCOPE.md)

## Abstract

Describe the question, the simulation design, and the synchronized rigid-plate comparison.
Report the main simulated findings as design evidence. Add measured orientation error, coverage,
and the effect of each tested change when the paired hardware results are available.

## 1. Introduction

- Ask which parts of the Mesquite pipeline contribute to held-out orientation error against
  OptiTrack, and which change gives the largest repeatable improvement at usable coverage.
- Explain why the same rigid plate carries the pods and optical markers. A common plate lets
  us study timing, heading, mounting, and output processing before evaluating joint
  composition or worn-suit performance.
- Organize related work around inertial–optical agreement, synchronization, and sensor-to-fixture
  calibration. Use the project bibliography to develop this section. [Related-work notes](References/BENCHMARKING_REFERENCES.md)
- Describe the November captures as preliminary evidence about reference quality. The Nov. 13
  export has fragmented marker trajectories and no usable optical skeleton. The Nov. 20
  exported bone poses are frozen. These sessions motivate reopening a moving test export
  before collecting the benchmark. [Existing capture notes](References/BENCHMARKING_REFERENCES.md#1-what-the-capture-data-actually-looks-like)

## 2. Simulation methods and completed Sol results

**Methods.** Describe the synthetic 120 Hz optical reference and 32 Hz pod stream. Cross
motion, duration, and logging policy under the modeled timing, drift, loss, and measurement
profiles. Fit on a calibration segment and score a later multi-axis segment. Use v2 job
3417548 for recovery and logger comparisons. V3 job 3417879 replayed the archived v2 fits
across 84 cells and 4,536 trial records, using fresh sample IDs shared across available
pipelines. The two runs use the same trial grid. [V2 methods](analysis/rigid-plate/SWEEP_V2.md) · [V3 methods](analysis/rigid-plate/v3/SWEEP_V3.md)

- **Calibration motion.** In clean simulation, vertical reversals recovered offset within
  0.04 ms while leaving heading and mount ambiguous. Those fits produced 6–77° of RMSE on
  a separate multi-axis holdout. Horizontal reversals and multi-axis calibration recovered
  both spatial parameters in the clean checks. [Ideal-data checks](analysis/rigid-plate/SWEEP_V2.md)
- **Holds and timestamps.** In the 12 s multi-axis stress cell, excluding held samples during
  fitting reduced median paired RMSE by 0.304° on shared fresh samples. Decode timestamps
  added a median reduction of 0.071° and reduced the simulated timestamp-to-acquisition
  gap from about 14 ms to 4.5 ms on the same radio schedule. Report coverage and stale
  output separately from fresh-sample accuracy. [Sol job 3417548](analysis/rigid-plate/runs/3417548/README.md)
- **Window length and the oracle.** Under simulated stress, 12 s gave the lowest median
  multi-axis excess RMSE for both filtered pipelines (0.220° flagged and 0.129° decode).
  Six seconds gave lower 95th-percentile excess for both. Horizontal reversals were close
  to multi-axis at 12 s. Retain 6 s and 24 s in the pilot. [Sol job 3417879](analysis/rigid-plate/runs/3417879/README.md)
- **Interpretation.** The oracle uses true acquisition time, heading including drift, and
  mount, while retaining simulated fusion and optical error. Its 12 s stress p95 was
  2.372° across trials. Fitted RMSE minus oracle RMSE measures excess on the matched
  samples and combines timing and spatial estimation effects. The stress profile varies
  several factors together, so it leaves the cause of the simulated mount error open.
  [Oracle definition and results](analysis/rigid-plate/runs/3417879/README.md)

## 3. Physical pilot methods and open questions

Use the synchronized three-pod rigid plate, named Motive rigid body, pinned builds, and
raw packet logs. Record optical tracking quality and timestamp definitions. Measure clock
offset and drift, packet loss and holds, heading across boots, and static drift where the
logs support those estimates. Use an independent timing reference for absolute latency.
[Pilot protocol](analysis/rigid-plate/PILOT_PROTOCOL.md)

- **Does the calibration motion transfer?** Fit heading and mount from horizontal X-axis
  reversals in `C01` and `C02` and from multi-axis windows in `E01`–`E03`.
  Compare 6, 12, and 24 s with 12 s as the lead. Freeze the fits and score both methods on
  the same fresh pod samples with usable OptiTrack poses during the **83–87 s multi-axis
  holdout** of each evaluation take. Record fit-to-holdout time to help interpret drift
  between the earlier horizontal fits and the in-take fits. [Capture checklist](analysis/rigid-plate/LAB_CHECKLIST.md)
- **How well can we recover timing?** Use the Z-reversal windows to fit clock offset with
  heading and mount fixed. Compare the three durations on the **43–47 s timing holdout**.
  Report the sync residual and optical coverage so an apparent orientation error can be
  interpreted in light of the quality of the reference. [Pilot analysis](analysis/rigid-plate/PILOT_PROTOCOL.md#pilot-analysis-and-handoff)
- **Does the predicted ranking of fixes hold?** Where the raw logs support replay, compare
  stock processing, held-sample exclusion, and available timestamp choices on the same
  recordings. Report held-out error on matched fresh samples alongside coverage and served
  output error. Compare pod, browser, and BVH outputs where a common clock and coordinate
  frame can be verified. Document stages or timestamp comparisons the pilot cannot resolve.
  [Pipeline comparisons in scope](SCOPE.md#phases)

## 4. Confirmatory benchmark and results to add

- Use the pilot to replace assumed error ranges where measured and to select feasible
  motions, timing references, and processing changes. Freeze the protocol, alignments,
  quality rules, and primary endpoint before collecting the confirmatory recordings.
  Evaluate the pinned stock build and the selected changes on fresh takes.
- Make **held-out per-pod geodesic orientation RMSE in degrees** the primary endpoint.
  Report p95 angular error, valid-sample coverage, sync residual, and drift as secondary
  outcomes. Use paired comparisons and report variation across takes and sessions,
  preserving pod and boot identities. Treat frames as repeated samples within a take.
- Add the physical results in this order: usable data and sync quality, calibration motion
  and window comparison, stock agreement, and the effect of individual changes. Distinguish
  measured results from comparisons that require a later capture or a better timing reference.
  Set a task-specific agreement margin before making a claim about matching OptiTrack.
  [Outcome measures](SCOPE.md#outcome-measures)

## 5. Discussion and conclusion

Explain which predictions held on hardware and which depended on the assumed stress
profiles or capture conditions. Discuss optical tracking and synchronization uncertainty,
the difference between a change's accuracy and coverage, and the limits of transferring
a rigid-plate result to articulated or worn-suit motion. State the observed result against
OptiTrack after the confirmatory benchmark.

## Planned figures and tables

- Pipeline and rig schematic showing clock domains, the common plate, and what each log captures.
- Simulated recovery by motion, with held-out error and the v3 oracle shown as simulation results.
- Physical pilot comparison of 6, 12, and 24 s on shared holdout samples, with sample coverage.
- Confirmatory table of stock and tested changes by pipeline stage, with paired effects and
  the uncertainty supported by repeated takes and sessions.
