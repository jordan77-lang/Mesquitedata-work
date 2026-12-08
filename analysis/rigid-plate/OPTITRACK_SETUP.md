# OptiTrack setup and export · rigid-plate pilot

The controls below follow Motive 3.3. Record the lab’s installed version, camera models and
count, wand and square models, and plate-tilt sync method in `session_notes.md`. Use the equivalent
controls in the installed release if the pane or menu names differ. The target is a calibrated
**120 Hz optical reference** and an original **`.tak` plus pose/marker CSV for each take**.

## 1. Open a dedicated session and check the cameras

1. Create `plate_YYYYMMDD_s01` with `setup/` and `takes/`. In Motive’s **Data** pane, add the
   session folder and verify that it is selected as the active recording folder. Give each take
   the checklist ID. Record Motive’s actual path in the manifest if it keeps the takes in one
   folder. Save per-take exports and Mesquite logs under `takes/<take_id>/`. [Motive session setup](https://docs.optitrack.com/v3.3/quick-start-guides/quick-start-guide-getting-started#capture-setup)
2. In **Live** mode, open the **Devices** and camera views. Check that the expected tracking
   cameras are online, aimed and focused on the work area, and reconstruct the plate at
   its working height. Set or confirm **Camera Frame Rate = 120 Hz** in the Devices pane.
   Resolve dropped cameras or an unsupported rate before taking the main runs. Record the
   actual capture rate and any departure from 120 Hz. [Devices pane and frame rate](https://docs.optitrack.com/v3.2/motive-ui-panes/devices-pane#camera-frame-rate)
3. Remove unused markers and bright reflectors from the volume. Walk the intended plate
   positions and orientations with the operator’s hands in place. Check for blocked views
   and glare. Plan storage for `S01` (620 s, roughly 74,400 optical frames at 120 Hz before
   recording lead-in and lead-out).

## 2. Qualify the current calibration or make a fresh one

1. **Decide.** Reuse a documented calibration only if the camera positions, relevant settings,
   and working volume still match, and the plate passes the `T00` checks below. Make a fresh
   project calibration if the existing calibration is unknown, a camera moved, acquisition
   settings changed materially, or optical coverage or orientation fails after fixing obvious
   occlusion and reflections. Preserve the facility’s previous calibration export if making
   changes. Save the calibration used for the pilot under its own ID. Tracking bars with a
   factory calibration follow the manufacturer’s tracking-bar procedure. [Motive calibration](https://docs.optitrack.com/v3.3/motive/calibration) · [Tracking-bar exception](https://docs.optitrack.com/v3.3/quick-start-guides/quick-start-guide-getting-started#calibration)
2. **Wand when needed.** Move the test plate and other markers out of view. In **Calibration**,
   select **New Calibration** and confirm the wand model and length. Check the camera views,
   remove or cover reflections, and mask persistent reflections only where needed. Start
   collecting wand samples. Sweep the entire intended plate volume, at low and high elevations
   and multiple wand angles. Check that every tracking camera collected samples throughout
   its portion of the volume. Motive’s quick start suggests roughly **2,500–6,000 samples per
   camera** as a starting range. Coverage and the reported calibration quality govern acceptance.
   [Wanding procedure](https://docs.optitrack.com/v3.3/quick-start-guides/quick-start-guide-getting-started#calibration-steps)
3. **Calculate and review.** Choose **Start Calculating**. Inspect the per-camera results,
   including ratings and reported mean ray and wand errors. Aim for **Excellent** or
   **Exceptional**. If a camera or region is weak, fix the view and re-wand it before proceeding.
   Save the report or a screenshot and note any unresolved weak view. [Calibration results](https://docs.optitrack.com/v3.3/motive/calibration#calibration-results)
4. **Set the world frame.** Place the correct calibration square level, with its vertex
   above the chosen origin. In the default Motive convention the short leg points toward
   world +X, the long leg toward world +Z, and world +Y points up. Select the square
   markers if detection needs help and click **Set Ground Plane**. Remove the square.
   Indicate which way plate +X and +Y point in the home cradle and verify that plate +Z
   maps upward. Retain the native Motive world axes on export and log the mapping used
   by analysis. [Ground plane and origin](https://docs.optitrack.com/v3.3/motive/calibration#ground-plane-and-origin)
5. **Save the settings used.** Assign an ID such as `CAL01`. From a take recorded with the
   selected calibration, use **File → Export Camera Calibration** to save the `.cal` file
   under `setup/` (for example `optitrack_CAL01.cal`). If a different native calibration
   format is used, keep its extension. Record the calibration ID for each take. Keep the
   camera setup, world frame and calibration fixed across the paired series. Record
   continuous calibration status and any calibration updates. If the setup changes,
   assign a new ID and repeat `T00` before collecting more scored takes. [Calibration export](https://docs.optitrack.com/v3.3/motive/data-export#camera-calibration-export)

## 3. Create the optical asset

1. Seat the loaded plate at its marked home pose in **Live** mode. Confirm that all
   four physical plate markers are reconstructed. Select those four points in the
   3D viewport and use the **Builder** pane to create a **Rigid Body**. Name it `PLATE`.
   Verify the selected points and asset ID in the Assets pane. Keep this an optical
   markers-only reference for the independently logged Mesquite pods.
2. Record the asset name, pivot, and local axis orientation in the home pose. Leave
   the pivot and asset definition fixed. Rotate the plate through the planned X/Y/Z
   motions and bring it home. Check that the body stays labeled and its orientation
   changes at each axis. Adjust operator position, marker visibility, or camera coverage
   if tracking drops. Recreate the asset if marker geometry changes.
3. If available, use **File → Export Assets** to save the asset definition under `setup/`.
   Retain the native extension. [Create a rigid body](https://docs.optitrack.com/v3.3/motive/rigid-body-tracking#creating-a-rigid-body) · [Asset export](https://docs.optitrack.com/v3.3/motive/data-export#export-assets-definition)

### If the suction-cup pod markers are installed

1. Select **only M1–M4** when defining `PLATE`. Confirm the spheres seated on the pod tops are visible
   as separate measured points. With the plate at home, identify one sphere at a time
   using its physical location. If needed, briefly shield its reflection without moving
   the sphere to confirm which point disappears.
2. Record the mapping to `P1_TOP`, `P2_TOP`, and `P3_TOP`. In Edit mode, use
   the **Labels** pane to label the individual trajectories on a copy when needed.
   Inspect continuity after occlusion. Keep uncertain track segments flagged and preserve
   the original take. [Motive manual labeling](https://docs.optitrack.com/v3.3/motive/labeling#manual-labeling)

## 4. Select sync and run T00

1. **Use plate-tilt sync for this pilot.** From level home, hold yaw and roll at zero.
   Lift the right edge about plate Y to about **10° in 0.3 s**, lower it smoothly to
   level in **0.3 s**, and hold still for **0.4 s**. Use one tilt for A, two for B, and
   three for C, starting each tilt one second apart. [Checklist cue recipe](LAB_CHECKLIST.md#plate-tilt-sync-cue-recipe)
2. **Run the 20 s `T00` test.** Set Motive to **Live** and manual recording. Start the
   Motive take and raw Mesquite log, confirm both are writing, then start the cue timer.
   Give A at **2.0 s**, peak near **2.3 s**, return to level by **2.6 s**, and hold
   level until **5 s**. Continue with the checklist’s X and Y turns. Stop after the
   20 s sequence, reopen the take in Edit mode, and export it using step 5.
   [Motive recording](https://docs.optitrack.com/v3.3/motive/data-recording#recording)
3. **Use the same cues in `E01`–`E03`.** Start A at **2.0 s**, the two B tilts at
   **50.0 and 51.0 s**, and the three C tilts at **103.0, 104.0, and 105.0 s**.
   Use the first tilt’s peak departure from the preceding level pose in each stream.
   Record the corresponding Motive time or frame ID and Mesquite timestamp and clock
   in `events.csv`. Use the first peaks of **A and C** to fit the clock map and the first
   peak of **B** to check the residual. Reserve absolute latency claims for an independent
   timing reference.
4. **Pass before proceeding.** Check that `T00` has a moving `PLATE` pose on playback and
   in the exported quaternion columns, changing measured marker coordinates, three
   readable pod streams, and the first A tilt’s peak in both recordings. A quaternion sign
   flip alone represents the same orientation. Aim for **≥95% usable optical frames**
   in the motion segments. In scored blocks, count a frame as usable when the plate
   pose is valid and at least three non-collinear fixed plate markers (M1–M4) are present.
   Preserve the failed take and repeat with a new suffix after a fix. Check A/B/C
   and the B residual separately in `E01`. `T00` checks A only.

## 5. Export and reopen the data

1. **Keep the original `.tak`.** Open the take from the **Data** pane. Verify the capture
   frame rate and that the range includes all cues. If 3D data or the asset solve
   are missing, work from a copy of the take and run reconstruction, labeling and
   asset solving as needed. Keep the original and document the processing.
   [Motive export workflow](https://docs.optitrack.com/v3.3/motive/data-export#tracking-data-export)
2. In **File → Export Tracking Data**, choose **CSV**, **Take First Frame** through
   **Take Last Frame**, the actual capture rate (target **120 Hz**), **Scale 1**,
   **meters**, **world coordinates**, the recorded native axis convention, and
   **Quaternion** rotation. Enable **Header Information**, **Rigid Body Bones**
   (the `PLATE` pose), and **Markers** (observed 3D points). Include **Misc. MoCap Data**
   if available for error fields. Save optional tracking status and data descriptions
   as separate exports. If exporting rigid-body constraints, keep those columns
   distinguishable from observed marker points. An occluded physical marker can have
   a blank observation even when its solved constraint has a position. When using the pod-top
   spheres, also enable **Unlabeled Markers** if their measured trajectories lack names. Preserve
   their mapping to pod IDs in the notes and verify they appear in the `T00` export.
   [Motive CSV fields](https://docs.optitrack.com/v3.3/motive/data-export/data-export-csv)
3. Save `optitrack.csv` in the take folder. Reopen it and verify frame/time columns,
   units, recorded and exported rates, the named rigid-body XYZ and quaternion
   fields, observed marker columns, and the moving segments. Preserve recorded gaps
   and original observations for the benchmark. Store any gap-filled derivative
   separately and label it.
4. Before teardown, perform this check for at least one scored dynamic take and for
   `S01` if collected. Confirm the static file contains the complete 600 s hold.
   Preserve each native take, the export recipe, and its manifest row so further
   exports can be reproduced from the same recording.

Return to the [lab checklist](LAB_CHECKLIST.md) for capture order, priorities, and closeout.
