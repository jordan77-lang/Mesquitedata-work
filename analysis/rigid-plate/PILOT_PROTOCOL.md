# OptiTrack–Mesquite rigid-plate pilot

**Status:** proposed for the next lab session. Date, hardware availability, and pilot thresholds to
confirm before capture. The project scope calls for rigid fixtures and mechanical rigs.
Use the [lab checklist](LAB_CHECKLIST.md) for step-by-step capture, take priorities, cue times,
and closeout. Prepare the [test plate](PLATE_BUILD.md) and use the
[OptiTrack setup and export procedure](OPTITRACK_SETUP.md) before starting scored takes.

## Equipment and preflight

Approve the fixture and optical reference in `T00` before proceeding. Reuse a verified camera
calibration if the lab configuration still matches. If its provenance or performance is
uncertain, use the OptiTrack procedure to make and save a fresh project calibration.

- Fasten three labeled Mesquite pods to one plate. Mark the plate axes, with Z vertical (along
  gravity) in a repeatable rest pose.
  Use four asymmetrically placed reflective markers and define one Motive rigid body
  called `PLATE`. One optical rigid body can reference all three pods after estimating each
  fixed optical-to-pod transform. If the hinge is ready, give each segment its own distinct marker
  cluster and one pod. [OptiTrack rigid-body guide](https://docs.optitrack.com/v3.1/motive/rigid-body-tracking)
- Use the lab's 120 Hz Motive setup. Save the original `.tak` and export world-coordinate rigid-body
  poses, labeled marker trajectories, and tracking status where available. Reopen a short dynamic
  export and confirm that the named plate moves. This checks for the frozen-reference failure in
  the November 20 pilot data. [Motive CSV export guide](https://docs.optitrack.com/v3.2/motive/data-export/data-export-csv)
- Record the Mesquite pod, dongle, and web build IDs, pod IDs and mounting positions, plate or hinge
  asset IDs, calibration files, Motive settings, and a shared take ID. Save the raw serial log,
  decoded pod quaternions and sequence numbers, browser poses and timestamps where available, and BVH.
  Document whether each timestamp refers to acquisition, transmission, arrival, or render time.
  Check whether extra logging changes packet delivery. Log raw gyro and accelerometer data if that
  path is ready.
- Use the plate-tilt cues below for synchronization. Place both sync cues for the static take
  outside the uninterrupted hold. Use an independent timing reference for claims about absolute latency.

## Plate-tilt synchronization

Start both recordings before calling timer zero. Use level home for each cue, with yaw and roll at
zero. Raise the right edge about plate Y to roughly **10° in 0.3 s**, lower it to level in **0.3 s**,
and rest for **0.4 s**. Start successive tilts one second apart.

- **`T00`:** Give A as one tilt starting at **2.0 s**. Peak near **2.3 s**, return to level
  by **2.6 s**, and hold level until **5 s**. Confirm this cue appears in both saved recordings.
- **`E01`–`E03`:** Give A as one tilt at **2.0 s**, B as two tilts at **50.0 and 51.0 s**,
  and C as three tilts at **103.0, 104.0, and 105.0 s**.
- Match the first tilt’s peak angular departure from the preceding level pose in each stream.
  Record the observed Motive time or frame ID and Mesquite timestamp and clock in `events.csv`.
  Fit the clock map to the first peaks of **A and C** and use the first peak of **B** to check
  the residual. [Checklist cue recipe and timing](LAB_CHECKLIST.md#plate-tilt-sync-cue-recipe)

## Two-hour run sheet

| Time | Record | Purpose |
|---|---|---|
| 0–20 min | Calibrate the volume. Verify all three pods. Rotate about two axes in a 20-second test take, log a sync event, and reopen the files. | Verify moving optical poses, readable logs, and a common event. |
| 20–35 min | Cold-boot the pods three times in the same marked rest pose and record a hold after each boot. After the final boot, record two 55 s calibration takes (`C01`, `C02`). Record horizontal reversals about plate X at 6–30 s and mixed X/Y/Z turns at 34–48 s. | Measure boot heading, fit horizontal-reversal candidates, and establish fixed reference transforms from the mixed-axis segments. |
| 35–65 min | Record three 110 s evaluation takes (`E01`–`E03`). Include the steady-turn control, vertical reversals, and multi-axis turns at slow and brisk speeds. | Compare timing fits at 43–47 s and spatial fits on the shared 83–87 s multi-axis holdout. Verify speeds from the optical trace. |
| 65–80 min | Record one uninterrupted 10-minute static hold. | Measure short-term orientation drift. Use separate raw gyro logs for Allan-deviation analysis when available. |
| 80–105 min | If the plate passes preflight and the hinge is ready, repeat two conditions: articulate the hinge with the base fixed, then move the base with the hinge locked. | Check joint motion and verify that common rigid motion leaves the joint angle constant. |
| 105–120 min | Reopen a dynamic plate take, the static take, and a hinge take if captured. Confirm take IDs, moving reference poses, timestamps, sync events, and saved files. | Catch failed imports, frozen exports, and missing streams while the setup is available. |

For a shortened session, protect a passing `T00`, one final-boot record, `C01`, `E01`,
`S01` for drift, and a 15-minute closeout. Additional boots before calibration, `C02`, and
`E02` are high-priority repeats. `E03` adds repeatability if time allows. Use the hinge
only after the core work. Keep failed takes and record the reason for each retry or skip.

## Pilot analysis and handoff

Use **12 s as the lead window** and compare **6 s and 24 s** for each motion. Fit heading and
mount jointly for each pod and spatial window, then freeze the fit before scoring.

- **Horizontal X-axis reversals.** Fit each window in both `C01` and `C02`. Use **6–18 s**
  as the lead window and **6–12 s** and **6–30 s** as comparisons. Score each frozen fit on the
  **83–87 s multi-axis holdout** in each of `E01`, `E02`, and `E03`.
- **Multi-axis calibration.** Fit within each evaluation take. Use **58–70 s** as the lead
  window and **58–64 s** and **58–82 s** as comparisons. Score each frozen fit on the same
  **83–87 s multi-axis holdout**. Include the fixed reference transforms from the **34–48 s**
  mixed-axis segments of `C01` and `C02` in the evaluation.
- **Vertical Z-axis reversals.** Fit only the clock offset, with heading and mount held fixed.
  Use **18–30 s** as the lead window and **18–24 s** and **18–42 s** as comparisons. Score
  each fit on the **43–47 s timing holdout**. With unknown boot heading, Z-only motion
  leaves heading and the mount's vertical component ambiguous. [V2 check](SWEEP_V2.md)

When the existing suction-cup spheres pass preflight, retain their measured trajectories
as a secondary check on pod-top position and mount stability. Express each observed
sphere center in the `PLATE` frame and compare it with its median position in the opening
still interval. Report displacement in millimeters and usable coverage. A change can come
from cup slip, mount movement, or optical tracking, so review the trajectory and hardware
notes together. The fixed plate cluster supplies the orientation reference. [Marker setup](PLATE_BUILD.md)

Compare spatial fits within each evaluation take using one clock alignment and the same fresh
Mesquite sample IDs with usable OptiTrack poses for each pod. Report per-pod geodesic orientation
RMSE, 95th-percentile angular error, sample count, and coverage. Record calibration and evaluation
take IDs and elapsed time between the fit and holdout so drift can be considered when comparing
the earlier horizontal fits with the in-take multi-axis fits. Also report initial heading across
boots, drift in degrees per minute, and the held-out sync residual. Compare the same windows in
the pod, browser, and BVH streams where the logs support them. Summarize by take, pod, and boot.

Proposed pilot checks are at least 95% usable optical coverage within each scored block and a
held-out alignment residual of 10 ms or less. Count an optical frame as usable when the
plate pose is valid and at least three non-collinear fixed plate markers (M1–M4) are measured. These are setup checks. At 300°/s, 10 ms can account
for about 3° of apparent error, so set the confirmatory timing tolerance from the smallest error
difference the study needs to resolve.

Under simulated stress, the 12 s multi-axis fits in Sol job 3417879 had the lowest median excess
RMSE for both filtered pipelines. The 6 s fits had lower 95th-percentile excess RMSE, and
12 s horizontal reversals performed close to 12 s multi-axis calibration. The shared holdout
tests those trade-offs on the rig. [Completed v3 sweep](runs/3417879/README.md)

Use the pilot to estimate timing, packet, and optical error ranges where measurable, then repeat
the sensitivity sweep before freezing the confirmatory motion sequence. Preserve capture data
separately from analysis outputs.
