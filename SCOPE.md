# Project Scope

**Status:** adopted 2026-12-08. The [Sol smoke test](analysis/rigid-plate/runs/3416522/README.md) and
[v1 sensitivity sweep](analysis/rigid-plate/runs/3416649/README.md) are complete. The
[v2 sensitivity sweep](analysis/rigid-plate/runs/3417548/README.md) and the [v3 oracle sweep](analysis/rigid-plate/runs/3417879/README.md) are complete. The next
design review follows the [rigid-plate pilot](analysis/rigid-plate/PILOT_PROTOCOL.md) in Phase 1.

## Working title

**Where Does the Error Enter? A Synchronized Validation of the Mesquite Wearable Motion Capture
Pipeline Against OptiTrack**

## Research question

How much does each stage of Mesquite's capture pipeline contribute to error against OptiTrack?
The stages are: pod sensor/fusion, clocks/timing, calibration, and browser/BVH export. Which fix
gives the largest repeatable improvement?

## Constraint: no human-participant studies (for now)

All new data is **OptiTrack + Mesquite recordings of rigid fixtures and mechanical rigs**. No one
wears the suit for data that goes into the paper, so no IRB protocol is needed. Worn-suit and
participant studies are deferred (see "Later" below).

## Data sources

| Source | Role | Limits |
|---|---|---|
| Existing captures (Nov 13, Nov 20) | Pilot and method development only. Document what failed. | No usable optical skeleton. Nov 20 bones are frozen, Nov 13 has markers only. Unlabeled, fragmented markers. One marker per pod, so no 3D orientation. Nov 13 has no BVH timestamps. |
| Simulated rigid-plate and hinge motion | Check recovery of known errors and choose calibration motions. | Simulated results guide the design. Fresh paired recordings test the predictions. |
| New rigid-fixture captures | **Primary evidence.** Pods + ≥3-marker optical rigid body on a common plate. | Measures sensor/timing/export error, not the body model. |
| New mechanical-rig captures | Articulated chain (hinged plates) to test joint composition and the BVH export without a person. | Simplified joints. |
| Public datasets: TotalCapture, BROAD, DIODEM | Check the analysis code against data with known-good sync before trusting it on Mesquite data. | Different hardware. |

## Phases

0. **Salvage existing data.** Look for the Nov 20 `.tak` originals on the Motive PC. Re-solve and
   re-export the Nov 13 and Nov 20 takes, and verify that the poses actually move. Reuse Danyal's
   readers in `ml_mesquite/mesqsim/real/`. Report usable coverage. The frozen-skeleton export is itself
   a methods finding worth reporting.
1. **Simulation-led experiment design.** Start before the short rigid-plate pilot and refine the design
   with pilot measurements.

   - The [standalone prototype](analysis/rigid-plate/README.md) implements rigid-plate motion with fixed
     pod mounts and a 120 Hz optical reference. It ran 12 cases locally and three on Sol. Discuss branching
     with Danyal before integrating with `ml_mesquite`. Add a two-segment hinge for joint-composition
     tests when needed.
   - The [broad CPU sweep](analysis/rigid-plate/SWEEP.md) crossed timing offset, mounting angle, motion,
     calibration duration, and hypothetical stress profiles with matched seeds. The
     [Sol run](analysis/rigid-plate/runs/3416649/README.md) retained all 1,458 trials. Both informative
     motions passed the recovery screen with 6 s calibration on this grid. Verify this in the pilot
     before selecting a confirmatory duration.
   - Use the [lab protocol](analysis/rigid-plate/PILOT_PROTOCOL.md) for a short OptiTrack–Mesquite
     plate pilot. Estimate clock offset and rate error, packet timing and loss, and optical tracking
     quality where the logs support those measurements. Keep unmeasured ranges
     labeled as assumptions. Use the pilot ranges to repeat the sweep and add optical noise or dropouts if
     they affect the comparison. Model optical delivery latency for live-performance tests.
   - Choose the shortest motion that recovers both injected errors within predefined tolerances across the
     pilot-supported ranges. Freeze the capture protocol, fitting and evaluation windows, and scoring rules
     before collecting fresh OptiTrack takes. The paired recordings supply the primary evidence and test
     whether the ranking of fixes predicted by simulation holds.

2. **Rigid-fixture characterization.** Record static holds, rotation about each axis at several speeds,
   and repeated power cycles. Fit the optical-to-pod transform on calibration sequences and score distinct
   sequences. Measure initial heading offset, drift, and speed-dependent error. Use raw gyro logs for Allan
   variance when available.
3. **Timing.** Use a shared hardware sync pulse if supported and check each pod's clock against the logger.
   Otherwise use distinct rigid-motion events at the start, middle, and end. Fit the clock map from the
   start and end and check the middle independently. Log acquisition, transmit, and arrival times where
   available, sequence numbers, and held/invalid flags. Report the sync residual. At 300°/s, a 10 ms mismatch
   can contribute about 3° of apparent error.
4. **Error by pipeline stage.** For the same motion, compare against optical at each stage the logs support:
   pod quaternion, dongle/hub output, browser pose, and exported BVH. Use the articulated rig for joint
   composition. Check root scale separately on a fixture with known translation if that test is in scope.
5. **One fix at a time** on a pinned stock build. Candidates:
   - sample-time stamping instead of `millis()` at transmit
   - explicit invalid/held-sample handling
   - exporter timing
   - a repeatable calibration procedure
   - the root-scale bug, if it reproduces

   Test each fix on **new** recordings that were not used for development.

## Outcome measures

- **Primary (fix before seeing results):** geodesic orientation error (RMSE, degrees) of each pod
  against its co-mounted optical rigid body. Use held-out sequences, a fixed motion protocol, and a
  stated alignment.
- **Secondary:**
  - heading drift rate (°/min)
  - sync residual (ms)
  - valid-sample coverage
  - 95th-percentile error
  - error added at each pipeline stage
- **Unit of uncertainty:** sequences/sessions/pods, not frames.
- **"As good as OptiTrack":** state a task-specific agreement margin before running the comparison.
  A separate advantage claim (for example, coverage under occlusion) needs its own outcome measure.

## Prerequisites

- [ ] Raw gyro and accelerometer logging for the Allan-variance and VQF work
- [x] Sync input on the dongle/hub, or a defined sync-event protocol: plate-tilt cues A/B/C
      ([cue recipe](analysis/rigid-plate/LAB_CHECKLIST.md#plate-tilt-sync-cue-recipe))
- [ ] Tagged firmware/web builds. Record which build produced each session.
- [ ] Rigid plate with pods + optical marker cluster, and a defined OptiTrack rigid body
      (designed in the [jig plans](analysis/rigid-plate/MESQUITE_JIG_PLANS.pdf); build pending)
- [x] Python environment for local checks and Sol CPU arrays with a pinned commit and unique output paths
      (this repo; Sol jobs pass `MESQUITE_PYTHON` and write exclusive-create outputs)
- [ ] Before taking any rig down: open one export and confirm the poses move and the sync events are visible

## Division of work

- **This project:** fixture simulation and combined sweeps, reference measurements, capture protocol,
  stock baseline, firmware/system fixes.
- **Danyal (`ml_mesquite`):** offline heading estimator, learned correction, core suit simulator.
  - Agree which simulator settings each person owns before changing shared defaults.
  - Share calibration and development data with him.
  - Evaluate his frozen model on sessions that neither paper used for tuning.
  - Firmware fixes change the jitter and loss statistics his simulator is calibrated on, so tell him about every build change.

## Target venues

IEEE Transactions on Instrumentation and Measurement (if the main result is a transferable measurement
method with an uncertainty analysis) or Sensors (if it's a wearable-system validation plus a measured
improvement).

## Later (out of scope for now)

- Worn-suit validation with participants (needs IRB): lower-body walking, turning, and squats; refit repeatability
- Calibration durability over long sessions
- Tracking during optical occlusion (could be piloted on the mechanical rig)
- Phone-aided room-scale root tracking
