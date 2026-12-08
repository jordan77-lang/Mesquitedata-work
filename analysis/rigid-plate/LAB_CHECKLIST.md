# Lab checklist · OptiTrack–Mesquite rigid-plate pilot

**Session ID** `plate_YYYYMMDD_s01` · **Date/time zone** __________ · **Operators** __________  
**Motive operator** __________ · **Mesquite logger and cue caller** __________ · **Sync mode** plate-tilt cues

Use the [plate build and acceptance checks](PLATE_BUILD.md) to prepare the fixture. Use the
[OptiTrack setup and export steps](OPTITRACK_SETUP.md) at the Motive computer. The
[pilot protocol](PILOT_PROTOCOL.md) gives the study rationale and fit rules.
Print the [two-page operator cue sheet](LAB_CUE_SHEET.pdf): page 1 covers T00 and E01–E03, and
page 2 covers B01–B03, C01/C02, S01 and H01–H04. Rebuild it with `make_cue_sheet.py` after any timing change.

## 1. Prepare the rig and the recording session

1. **Before lab time, approve or build the plate.** Check the three pod mounts, four
   asymmetric optical markers, grip clearance and keyed home position. Label P1–P3 and
   record their actual device IDs. In the home cradle, plate +Z points up. Save the
   as-built dimensions, marker locations, photos, and acceptance checks in the session
   notes and `setup/`. Bring the wand and ground-plane square if a fresh camera calibration
   may be needed. For guided motion, use the [dimensioned jig plans](MESQUITE_JIG_PLANS.pdf)
   and qualify the selected stops before scored takes. If the 0.75 in spheres are available, follow the
   [pod-marker attachment steps](PLATE_BUILD.md#mount-the-existing-pod-top-markers-if-they-pass-preflight)
   and check them during `T00`.
2. **Assign roles.** The Motive operator watches the `PLATE` rigid body and files. The
   Mesquite operator watches incoming pod IDs, runs the cue timer, and logs event times.
   Assign one person to move the plate. The cue caller and plate operator can be the
   same person if they can reliably follow the timer and log deviations.
3. **Set up a fresh session.** Create `plate_YYYYMMDD_s01` with `setup/` and one folder
   per take under `takes/`. Set the Motive recording destination and confirm writes from
   the Mesquite logger. Record the time zone, camera setup, build IDs, logging settings,
   calibration ID, and timestamp meanings. Use the same ID in both systems. Add
   `_R01`, `_R02`, and so on for repeat attempts and log the reason.
4. **Qualify OptiTrack and set up plate-tilt sync.** Review or redo the camera
   calibration as described in the [Motive procedure](OPTITRACK_SETUP.md). Verify
   the 120 Hz setting and the optical `PLATE` asset. Set up the cue timer and
   rehearse the small pitch tilts below with both streams recording.

## 2. Choose takes by priority

| Priority | Takes or action | Recording time per take | Why it matters |
|---|---|---:|---|
| **Required preflight** | Setup and `T00` | 20 s for `T00` | Proceed only after the saved export shows a moving plate, all three pod logs are readable, and the cue appears in both systems. |
| **Required dynamic core** | One passing final-boot record, `C01`, `E01` | Boot time varies, then 55 s and 110 s | Gives one paired horizontal and multi-axis calibration comparison on the shared holdout. It is a feasibility result from one take. |
| **Required for drift** | `S01` | 620 s, including a 600 s still hold | Gives a stationary drift estimate. Preserve the full interval for the planned drift analysis. |
| **High priority** | `B02` and `B03`, `C02`, `E02` | Boot time varies, then 55 s and 110 s | Three boot records allow an initial boot-variation estimate. The second calibration and evaluation give repeat observations. Complete any extra boots **before** calibration. |
| **Nice to have** | `E03` after two passing evaluation takes | 110 s | Adds a third evaluation for repeatability. If one of the first two fails, prioritize its retake as high priority. |
| **Nice to have** | Pod-top marker trajectories | Captured during existing takes | Provides an auxiliary 3D position track per pod when the spheres pass the visibility and adhesion checks. |
| **Optional extension** | `H01`–`H04` if the hinge is ready | 44 s each | Adds two trials per hinge condition for joint-composition checks. |

For a two-hour booking **with the plate built and camera calibration ready**, use
**0–20 min** for setup and `T00`, **20–35 min** for boots and calibration,
**35–65 min** for evaluation, **65–80 min** for `S01`, and **80–105 min** for
recovery, additional coverage, or hinge work. Reserve **105–120 min** for file checks
and backup. If the lab needs a new camera calibration, book a setup block before
the session where possible. The 20-minute preflight estimate assumes a ready volume.

**If time is short**, set a stop time for new takes 15 minutes before the booking ends.
Protect one valid boot → `C01` → `E01` sequence and a 15-minute block for `S01` and its
check. The four timed core takes total **13 min 25 s** of cues and motion including
`T00`, plus boot time, setup, checks, and resets. Decide how many boots to record before
starting `C01`. If a required take fails, fix the cause and repeat it before the optional
work. Log any skipped or shortened take and which comparison is pending.

### Plate-tilt sync cue recipe

1. **Use the same pitch motion for every cue.** Start from level home. Keep yaw and
   roll at zero and lift the **right edge** about the marked **Y axis**. Put a
   temporary mark at about **10° pitch** so all cues have the same small range.
2. **One tilt takes one second.** On the caller’s beat, raise the right edge from
   level to the mark in about **0.3 s**, lower it smoothly to level in about
   **0.3 s**, and keep it still for the remaining **0.4 s**. Turn around smoothly
   at the peak. Repeat once per beat for **A = one tilt**, **B = two tilts**,
   and **C = three tilts**. Keep the plate level after the final tilt until the
   next scheduled motion.
3. **Use the first tilt’s peak for alignment.** In each saved stream, use the
   maximum angular departure from the preceding level pose during the first
   tilt of each cue. Put one row per stream in `events.csv` with the same cue
   ID. Use the target peak time for `planned_s`, and the Motive time or frame
   ID and the Mesquite pod timestamp or available logger timestamp for
   `observed_time`. Name the actual clock or stream, including pod ID where
   applicable. In evaluation takes use the first peaks of A and C to fit
   the clock map and the first peak of B to check its residual. Flag missing
   or ambiguous peaks.

## 3. Run the takes in order

For every take, enter the take ID on both systems, start recordings, confirm both are
writing, then call timer zero. Log actual cue and block boundaries. At the end stop both
recordings, check both files exist and contain data, and enter the paths and outcome in
the manifest. Keep the mount and build fixed through `C01`–`S01`. If a pod reboots or a
mount shifts, log it and collect a new calibration on the resulting boot or geometry
before continuing the paired evaluation.

1. **`T00`, test capture (20 s).** Hold level at 0–2 s. For **cue A**, start one
   right-edge tilt at **2.0 s**, reach about **10° at 2.3 s**, return to level by
   **2.6 s**, and hold level until **5 s**. Turn about X and return at 5–11 s,
   then about Y and return at 11–17 s. Hold home to 20 s.
   Export and reopen it using the Motive procedure. Verify changing `PLATE`
   orientation, visible measured marker motion, all three pod streams, and cue A
   in both systems. Fix and repeat `T00` if any of those checks fails. If the suction-cup
   spheres are installed, also check their tracks are exported and their cups still seated.
2. **`B01`, `B02`, `B03`, cold boots.** With the plate seated at home and all pods off,
   start the recording and wait 5 s. Power on P1, P2, and P3 in that order.
   Log each power-on time and first valid packet. Hold still for 20 s after the
   last pod reports. If a pod has no valid sample 60 s after its power-on, stop
   and save the attempt with the failed pod noted. Complete the planned boot
   repetitions now and use the final passing boot for calibration and evaluation.
3. **`C01` and `C02`, calibration (55 s each).** Hold home at 0–3 s and give A at
   3–6 s. At **6–30 s**, reverse about the marked horizontal **X axis**. Do one
   2 s slow and one 1 s brisk out-and-back per pair. Each out-and-back starts
   and ends at home. On the one-sided jig, use the selected 30° or 45° stop for all eight
   pairs. For hand-guided motion, alternate sides at nominal ±30°. Keep the motion setup
   consistent across `C01` and `C02` and record the actual range and speed. Give B at 30–34 s.
   Do mixed X/Y/Z turns at
   **34–48 s** for the fixed reference transform. Give C at 48–52 s and hold
   home to 55 s. The first 6, 12, and 24 s of the horizontal block are the
   three spatial fit windows.
4. **`E01`, `E02`, `E03`, evaluation (110 s each).** Use the cue script below.
   Before repeating, check `E01` for the steady and reversal motion, both holdouts,
   and A/B/C on both streams. If alignment can be checked in the lab, verify the B
   residual with A/C alone. Keep `C01`/`C02` reference transforms fixed. Use the same
   **83–87 s** multi-axis holdout for both calibration motions.
5. **`S01`, static (620 s).** Hold home at 0–5 s. Give A and settle at 5–10 s.
   Leave the plate untouched at **10–610 s**. Give C at 610–615 s and hold
   to 620 s. Record and preserve any interrupted hold as its actual length.
6. **`H01`–`H04`, hinge (44 s each, optional).** Give each segment its own labeled
   rigid body and pod. For H01/H02 fix the base and move the hinge. For H03/H04
   lock the hinge and move the assembly. Hold at 0–2 s, give A at 2–5 s, move
   slowly at 5–20 s, give B at 20–24 s, move briskly at 24–36 s, give C at
   36–40 s, and settle to 44 s. During motion cues, tilt only the part allowed
   by that condition.

### 110 s evaluation script · run for E01, E02, and E03

| Cue time | Call and action |
|---|---|
| 0–2 s | Hold home. |
| 2–5 s | **Cue A, one tilt.** Start at **2.0 s**, peak near **2.3 s**, return by **2.6 s**, then hold level until 5 s. |
| 5–8 s | Settle. |
| 8–14 s | Steady-turn control. Make one smooth, monotonic turn about Z at a comfortable pace. |
| 14–18 s | Return to home and settle. |
| 18–42 s | **Timing block.** Vertical (Z) reversals. Sweep between marked endpoints, approximately ±30°. Repeat 2 s slow out-and-back, then 1 s brisk out-and-back. Continue for 24 s. Mark the nested timing fit windows **18–30 s (lead, 12 s)**, **18–24 s (6 s)**, and **18–42 s (24 s)**. Fit the clock offset only here, with heading and mount frozen from `C01`/`C02`. Vertical-only motion cannot separate pod heading from the mount. |
| 42–47 s | Keep the reversal pattern going. Treat **42–43 s** as a gap and **43–47 s** as the timing holdout. |
| 47–50 s | Settle. |
| 50–54 s | **Cue B, two tilts.** Start at **50.0 and 51.0 s**, with peaks near **50.3 and 51.3 s**. Return to level after each tilt. Hold level from **51.6 s** until 54 s. |
| 54–58 s | Settle. |
| 58–82 s | Multi-axis turns. Repeat six-second blocks with two seconds each for X, Y, and Z. In blocks 1 and 3 use the full two seconds per axis to turn and return. In blocks 2 and 4 turn and return briskly in one second per axis, then hold for one second. Keep the markers visible. Mark the nested multi-axis fit windows **58–70 s (lead, 12 s)**, **58–64 s (6 s)**, and **58–82 s (24 s)**. |
| 82–87 s | Keep the multi-axis pattern going. Treat **82–83 s** as a gap and **83–87 s** as the multi-axis holdout. Score all horizontal-reversal and multi-axis fits here, along with the fixed `C01`/`C02` reference transforms. |
| 87–91 s | Settle. |
| 91–103 s | Speed checks. Use four-second slots for brisk out-and-back turns on X, Y, and Z. Finish the Z turn by **102.5 s** and hold level for cue C. |
| 103–106 s | **Cue C, three tilts.** Start at **103.0, 104.0, and 105.0 s**, with peaks near **103.3, 104.3, and 105.3 s**. Return to level after each tilt. Hold level from **105.6 s** through the final still block. |
| 106–110 s | Hold still, then stop and save both recordings. |

The timer times are cue targets. In `events.csv`, mark the actual fit-window boundaries, the start
and end of each holdout, and any missed cues. Measure turn speeds from the optical orientation trace.

### Fit windows and holdout scoring

- [ ] **Horizontal-axis candidate.** Fit heading and mount separately for each pod, take, and window
  in `C01` and `C02`. Use **6–18 s (lead, 12 s)**, **6–12 s (6 s)**, and **6–30 s (24 s)**.
  Freeze each fit and score it on **83–87 s in each of `E01`, `E02`, and `E03`**.
- [ ] **Multi-axis candidate.** Fit heading and mount on each marked 6, 12, and 24 s multi-axis window
  in each evaluation take. Freeze each fit and score it on that take's **83–87 s** holdout.
- [ ] **Compare on the same samples.** Use the same clock alignment for all spatial fits scored on
  an evaluation take. For each pod, compare on the same fresh Mesquite sample IDs with usable
  OptiTrack poses. Report geodesic orientation RMSE, 95th-percentile angular error, sample count,
  and coverage. Record fit and holdout take IDs and the elapsed time between fit and holdout
  so drift can be considered when comparing the earlier horizontal fits with the in-take fits.
- [ ] **Timing check.** Compare the three Z-reversal offset fits on **43–47 s** with heading and mount
  fixed. Vertical reversals constrain timing while leaving the heading–mount split ambiguous.

The [completed v3 sweep](runs/3417879/README.md) supports **12 s as the lead window**. Under simulated
stress it gave lower median excess RMSE for both filtered multi-axis pipelines. The 6 s fits had
lower 95th-percentile excess RMSE, and the 24 s fits showed whether longer calibration helped.
Horizontal reversals performed close to multi-axis calibration at 12 s. Use the lab holdout to
test these trade-offs on the physical rig.

## Save these files

| Where | File | What to save |
|---|---|---|
| Session folder | `session_notes.md` | Session ID, operators, time zone, cameras and calibration settings, build IDs, pod and mount map, setup changes, timestamp definitions, and sync mode. |
| Session folder | `capture_manifest.csv` | One row per take. Include failed and repeat takes and point to the actual filenames. |
| `setup/` | `rig_photo.jpg` or the original photo filename | A clear view of the plate axes, pod locations, marker layout, and home pose. Save a separate hinge photo if used. |
| `setup/` | Motive calibration file and asset export where supported | Use the session calibration ID, preserve the native extensions, and list filenames and calibration results in the session notes. Save the camera-calibration export after `T00`. Preserve any Mesquite calibration JSON and record when it was applied. |
| Each `takes/<take_id>/` | `optitrack.tak` | Original Motive take. If Motive assigns a different name, record it in the manifest. |
| Each take | `optitrack.csv` | Full frame range at capture rate, header enabled, meters, scale 1, native world axes, `PLATE` position and quaternions, and observed 3D marker positions. Include the pod-top sphere tracks when fitted. Keep solved constraints distinguishable from measured markers. Record any separate tracking-status export in the manifest. [Step-by-step export](OPTITRACK_SETUP.md#5-export-and-reopen-the-data) |
| Each take | `mesquite_serial_raw.bin`, or the logger's original file | Raw serial data covering the whole take. Preserve the native format and record the filename. |
| Each take | `events.csv` | Timer cues, actual observed or logged event times, stream or clock, and notes. Include power cycling, alignment changes, and dropped markers or pods. |
| Each take, when available | `mesquite_pods.csv`, `mesquite_browser.csv`, `mesquite.bvh` | Live decoded pod quaternions, sequence numbers and timestamps, browser pose timestamps, and the native BVH. Record missing outputs in the manifest. Save later decodes separately under analysis. |
| Each take, when available | `mesquite_imu.csv`, `sync_edges.csv` | Raw gyro/accelerometer and hardware sync timestamps, respectively. Preserve units, IDs, and clock semantics. |

Use these headers to start the two logs:

```csv
take_id,condition,attempt,status,calibration_id,optitrack_tak,optitrack_csv,mesquite_raw,mesquite_pods,mesquite_browser,mesquite_bvh,mesquite_imu,sync_edges,events,notes
```

```csv
event_id,planned_s,observed_time,clock_or_stream,notes
```

## 4. Verify files and sign off before teardown

1. Mark every attempted take in the manifest, including repeats, shortened runs,
   and failures. Record planned skips in the session notes. Match take IDs, pod IDs,
   build IDs, and calibration IDs to saved files.
2. Reopen the original `.tak`, pose/marker CSV, and raw Mesquite log from at least
   one passing evaluation take. Verify changing optical pose, the anchored
   43–47 s and 83–87 s holdout boundaries, and their tracking quality. Use
   **≥95% usable optical frames per scored block** as the pilot target. A usable
   frame has a valid `PLATE` pose and at least three measured, non-collinear
   fixed plate markers (M1–M4). At exactly 120 Hz, a 4 s interval nominally contains 480
   frames, so the target is at least 456 usable frames. Use the actual block
   duration and frame rate for the denominator. Confirm the recorded 6, 12, and
   24 s boundaries for each calibration take used.
3. Locate the first tilt peaks for A/B/C in both streams on each scored evaluation
   take. When the timing check is available, record B’s held-out residual after
   fitting with A and C.
   The pilot setup target is **≤10 ms**. If the residual exceeds the target or
   cannot be checked in the lab, flag the timing status, preserve the data,
   and repeat while the setup is available if the cause can be fixed.
4. If `S01` was collected, reopen it and verify a full 600 s untouched interval.
   If hinge work was captured, check both labeled rigid bodies in one take
   from each condition. Log missing files or unverified fields.
5. Copy the session to lab storage. Verify the destination file count and sizes,
   and open a copied native take and its paired raw Mesquite log before packing up.

**Motive operator initials** __________ · **Mesquite operator initials** __________
