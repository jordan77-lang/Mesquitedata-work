# Work Log

Newest entries first. Each entry: what was done, what was learned, what's next.

## 2026-12-08 · GitHub Pages is the only web version

- Decision: share the protocol through https://jordan77-lang.github.io/Mesquitedata-work/ only.
  The claude.ai artifact (KymTQ6rrXHiWmxX7gkYGtQ) stays at version 5, matching commit `2b5b6f8`,
  and is no longer updated. Earlier entries below that say to update both copies are superseded.
  Maintain `index.html` alongside the lab Markdown files.

## 2026-12-08 · Repo cleanup

- Moved the Word-export build into the repo
  ([analysis/rigid-plate/export/](analysis/rigid-plate/export/)), so the .docx can be rebuilt
  without the original session's scratch files. A test rebuild from the repo paths succeeded.
- The [rigid-plate README](analysis/rigid-plate/README.md) now lists the lab materials in
  reading order, links the web page and Word file, and gives the regeneration commands. AGENTS.md
  shows the git layout and states that the lab Markdown files are the source of truth.
- Fixed two reference links that pointed into git-ignored clones. They now point to Danyal's public
  repos at the pinned commits. Added the v2 and v3 Sol runs to the references Sol section, and
  ticked the two SCOPE prerequisites that are met (sync-event protocol and pinned environment).

## 2026-12-08 · Cue sheet page 2

- Added a second page to the [cue sheet](analysis/rigid-plate/LAB_CUE_SHEET.pdf) for B01–B03,
  C01/C02, S01 and H01–H04. The sheet is now built by
  [make_cue_sheet.py](analysis/rigid-plate/make_cue_sheet.py), which needs ReportLab. Page 1 was
  rebuilt with the same content and layout.
- The checklist gives only cue windows for C, S and H takes. On page 2, each cue's first tilt starts at
  the window start and the next tilt follows 1 s later, as in the cue recipe. Confirm during rehearsal.
- Updated the same content on the GitHub Pages site (`index.html`), the claude.ai artifact and
  Appendix A of the Word file (now 23 pages).

## 2026-12-08 · Workspace under git and pushed to GitHub

- Put the workspace root under git and pushed it to
  https://github.com/jordan77-lang/Mesquitedata-work (public). It holds the project docs,
  `References/` and `analysis/`, including the archived Sol run records.
- Left out `Capture Data/` (about 1.2 GB of raw captures) and the 12 cloned repos. The README lists
  each clone's URL and commit. `.gitattributes` turns off line-ending conversion so source hashes
  and PDFs stay byte-identical.
- Open decision: whether raw captures belong on GitHub. The repo is public and the files are large.
- Hosted the protocol page with GitHub Pages from `main` at
  https://jordan77-lang.github.io/Mesquitedata-work/. [index.html](index.html) is the standalone
  version of the claude.ai artifact. It links to the PDFs and the Word file in `analysis/rigid-plate/`
  and includes a Word download. `.nojekyll` makes Pages serve the files as they are. When the protocol
  changes, update both the artifact and `index.html`.

## 2026-12-08 · Single-page pilot protocol for the lab team

- Published one combined page for the next session (private until shared):
  https://claude.ai/artifact/KymTQ6rrXHiWmxX7gkYGtQ. It covers the purpose and expected outputs,
  simulation basis, roles and kit, plate and jig build with approval checks, Motive setup and
  export, plate-tilt sync, take priorities, scripts for every take, scoring, files, closeout and next steps.
  The page has three tabs: Protocol, Cue sheet (`LAB_CUE_SHEET.pdf` rebuilt as a page) and Jig plans
  (all three sheets of `MESQUITE_JIG_PLANS.pdf` redrawn). Both PDFs are attached for printing. It was compiled from the `analysis/rigid-plate/` docs as of this entry,
  and those files stay the source of truth. Republish the page if they change.
- Word export of the same content: [RIGID_PLATE_PILOT_PROTOCOL.docx](analysis/rigid-plate/RIGID_PLATE_PILOT_PROTOCOL.docx)
  (21 pages, Letter; cue sheet as Appendix A, jig sheets as Appendix B). It opens in Google Docs via
  Drive upload. Artifacts can't serve .docx, so the file lives in the project, not on the page.

## 2026-12-08 · Printable cue sheet

- Added the [one-page cue sheet](analysis/rigid-plate/LAB_CUE_SHEET.pdf) for T00 and E01–E03.
  It includes the complete callout sequence and the timing of each plate tilt.

## 2026-12-08 · Plate-tilt sync guides aligned

- Updated the [OptiTrack setup guide](analysis/rigid-plate/OPTITRACK_SETUP.md#4-select-sync-and-run-t00)
  and [pilot protocol](analysis/rigid-plate/PILOT_PROTOCOL.md#plate-tilt-synchronization) with the
  checklist’s right-edge tilt, cue counts, and start times for T00 and E01–E03. Both use the
  first peaks of A and C for clock alignment and the first peak of B for the residual check.

## 2026-12-08 · Plate-tilt sync cues for the pilot

- Selected plate-tilt sync in the [checklist](analysis/rigid-plate/LAB_CHECKLIST.md#plate-tilt-sync-cue-recipe).
  Cue A is one short pitch tilt in T00. Each evaluation take uses one, two, and three tilts
  for A, B, and C. Align using the first peaks of A and C and use B for the timing check.

## 2026-12-08 · Square jig with recessed hinges

- Revised the [jig drawings](analysis/rigid-plate/MESQUITE_JIG_PLANS.pdf) to use three identical
  260 mm square plates above a 400 mm square base. The two hinge joints close face-to-face
  at level home. The drawings show the revised marker coordinates and hinge mortises.
- Moved the optional 0.75 in suction-cup spheres directly onto the pod tops and updated the
  setup, export labels, and pilot notes. Fit the actual hardware and check closure and sightlines
  before the first scored take.

## 2026-12-08 · Turntable and hinge jig plans

- Added [three dimensioned jig sheets](analysis/rigid-plate/MESQUITE_JIG_PLANS.pdf) with the
  centered yaw bearing, perpendicular edge hinges, plywood cut list, and pod and marker layout.
- Updated the build guide and checklist to support one-sided 30° or 45° tilt stops selected
  during rehearsal. The planned fit windows and holdouts still apply to both motion setups.

## 2026-12-08 · Existing suction-cup pod markers

- Recorded the lab’s existing 0.75 in reflective spheres and prior qualitative report of close
  correspondence with OptiTrack. Added them as auxiliary pod-front position tracks in the
  [plate build guide](analysis/rigid-plate/PLATE_BUILD.md), with attachment, visibility,
  and export checks in the pilot. The fixed M1–M4 cluster provides the orientation reference.
- The pilot will quantify sphere position stability and usable coverage if the tracks are
  available. Earlier agreement is recorded as a qualitative observation pending those measurements.

## 2026-12-08 · Lab-ready rigid-plate pilot instructions

- Turned the [lab checklist](analysis/rigid-plate/LAB_CHECKLIST.md) into a step-by-step runbook.
  Ranked the takes by necessity, repeatability, and optional scope. Added recording times and a
  shortened-session order that preserves the shared multi-axis holdout and the static drift take.
- Added the [plate build and acceptance procedure](analysis/rigid-plate/PLATE_BUILD.md) and
  [Motive setup, calibration, and export steps](analysis/rigid-plate/OPTITRACK_SETUP.md).
  The proposed plate dimensions and build checks await a dry run with the lab equipment.

## 2026-12-08 · Paper outline

- Started the [paper outline](PAPER_OUTLINE.md) for the Mesquite–OptiTrack rigid-fixture benchmark.
  The outline records completed Sol findings, open physical pilot questions, and the evidence
  needed for the confirmatory comparison.

## 2026-12-08 · Pilot protocol aligned with the lab checklist

- Updated the [pilot protocol](analysis/rigid-plate/PILOT_PROTOCOL.md) to match the 55 s calibration
  takes, the 12 s lead window, and the 6 and 24 s comparisons. Use the same fresh samples from the
  83–87 s multi-axis holdout for horizontal-reversal and multi-axis fits in each evaluation take.

## 2026-12-08 · Rigid-plate pilot checklist after the v3 sweep

- Updated the [lab checklist](analysis/rigid-plate/LAB_CHECKLIST.md) from
  [Sol job 3417879](analysis/rigid-plate/runs/3417879/README.md). Use 12 s as the lead window and
  compare 6 and 24 s for horizontal-axis, multi-axis, and timing fits.
- Extended `C01` and `C02` to 55 s to record 24 s of horizontal X-axis reversals. Score those
  heading and mount fits and the in-take multi-axis fits on the same 83–87 s multi-axis holdout
  in each evaluation take. Record coverage and fit-to-holdout time.

## 2026-12-08 · Completed oracle sweep (standalone v3, Sol job 3417879)

- [Sol job 3417879](analysis/rigid-plate/runs/3417879/README.md) completed all 84 tasks and
  scored 4,536 synthetic trial records. Saved the exact submitted and returned bundles,
  task records, Slurm logs, accounting and a locally reproduced summary.
- [V3](analysis/rigid-plate/v3/SWEEP_V3.md) replays the selected fits from archived v2 job 3417548.
  For each trial it scores fitted and acquisition-time oracle RMSE on the fresh holdout sample
  IDs shared by all available pipelines. The oracle retains simulated fusion and optical
  measurement error. Cite job 3417879 for the completed full oracle sweep.
- Under stress, 12 s had the lowest median multi-axis excess for flagged and decode-stamped
  samples (0.220° and 0.129°). Six seconds had lower excess p95 for both pipelines. The
  12 s oracle p95 was 2.372°, so the absolute 2° error limit also cuts into the simulated
  measurement error. Keep 6, 12 and 24 s and horizontal reversals in the physical pilot.

## 2026-12-08 · Live v2 oracle edits (local validation)

- The [live v2 files](analysis/rigid-plate/SWEEP_V2.md) gained oracle metrics after Sol job 3417548.
  In `analysis/rigid-plate/fixture_v2.py`, `oracle_common_rmse_deg` uses each pipeline's own fresh
  holdout sample IDs, noisy optical poses at true acquisition times, the true mount, and the
  true heading including drift. `excess_common_rmse_deg` subtracts that oracle RMSE from fitted RMSE
  for the same trial and samples. The gap includes timing, sample-age, and spatial estimation effects.
- The live `summarize_v2.py` adds trial medians, p95s, and a paired excess delta between pipelines.
  The ideal-data gate passed 16/16 plus the resend check, with a largest clean oracle of about
  0.0014°. A partial local sweep (84 × 2) validated the new columns.
- Validation of these live edits was local. The completed Sol oracle sweep used standalone v3,
  whose shared holdout can differ from the live v2 holdout at window boundaries.
- Reproduce archived v2 job 3417548 with its own `submitted.tar.gz`. Its original summary
  reproduced byte for byte using the archived source.

## 2026-12-08 · Full v2 fixture sweep

- [Sol job 3417548](analysis/rigid-plate/runs/3417548/README.md) finished all 84 tasks and saved 4,536 synthetic
  trial records. Archived the exact submitted and returned bundles, task logs, and accounting.
- Reproduced the Sol summary locally and checked paired errors on exact shared holdout sample IDs.
- The physical pilot remains the source of measured timing, loss, and drift ranges.
- **Independent check (2026-12-08):**
  - All seven archived source hashes match the frozen copies in `analysis/rigid-plate/v3/`.
  - `summary-v2.csv` and `paired-exact-holdout.csv` reproduce byte for byte (summarizer and audit
    re-run locally).
- **Failure breakdown, multi-axis calibration.**
  - *Stress, flagged/decode:*
    - 6 s fails mainly on offset (18–20/54 within 2 ms; median 3–4 ms).
    - At 24 s, held-out RMSE worsens relative to 12 s (18/54 within 2° for each filtered pipeline).
      Mount is still the least-met criterion (11/54 flagged, 12/54 decode within 0.5°).
    - Median mount error is 0.6–0.75° at every duration. The stress profile changes several factors
      together, so the sweep shows where the limits bind but **does not identify the source** of the
      mount error.
  - *Moderate (Danyal's defaults):*
    - 12 s: stock and flagged passed 54/54; decode passed 50/54, all four misses on the 2 ms offset limit.
    - 24 s: flagged and decode passed 54/54.
    - 6 s passed 23–27/54, failing mainly on offset.
  - Horizontal reversals performed about as well as multi-axis.
- Pilot plan: **12 s is the lead calibration window**; keep 6 s and 24 s. Keep horizontal reversals as
  a simpler calibration candidate and check transfer on the multi-axis holdout.
- Follow-up: the full oracle sweep completed as standalone v3 Sol job 3417879 (see above).

## 2026-12-08 · v2 review fixes (freshness, coverage, paired metrics)

- **Fixed v2 freshness:** held/new is now judged against the last *received* sample (as in
  `ml_mesquite` step0), not the last sent one. The old rule dropped a resend whose first transmission
  was lost in `flagged` and `decode_stamp`. A `RESEND_CASE` regression check is in the gate. It fails on
  the old logic and passes now. The gate passes 16/16 plus the regression check.
- **New per-trial metrics:**
  - holdout served and new-to-logger fractions
  - `heldout_common_rmse_deg` on comparable samples
- **New summary columns:**
  - `_trial_median` / `_trial_p95` (statistics over trial-level values)
  - paired matched-trial deltas: `flagged − stock` (effect of holds on calibration) and
    `decode_stamp − flagged` (timestamp fidelity)
- Wording: decode-time stamping improves timestamp fidelity (stamp-to-acquisition gap ~15 → ~4 ms).
  The radio schedule is unchanged.
- The full 4,536-trial v2 grid later completed as Sol job 3417548 (see above).

## 2026-12-08 · Sweep v2 (unknown heading) and lab corrections

- Built [sweep v2](analysis/rigid-plate/SWEEP_V2.md) beside the archived v1 files:
  - unknown boot heading (yaw about gravity) plus mount plus offset, fitted jointly
  - a distinct multi-axis holdout
  - Fisher-information identifiability
  - Danyal-style sample age, pod holds, burst loss, stalls, drift and correlated fusion error
  - three pipelines: stock hold-last-value, flagged/dropped, decode-time stamps
- [Ideal-data gate](analysis/rigid-plate/v2-check.json) passed 16/16:
  - vertical reversals recover timing (≤0.04 ms) but not heading/mount, giving 6–77° multi-axis holdout error
  - horizontal reversals and multi-axis recover everything
- A partial local run (84 cells × 3 trials) validated the pipeline end to end before
  the full v2 run on Sol (job 3417548).
- Lab checklist and pilot protocol updated: plate Z vertical along gravity; the Z-reversal block is a
  timing test only; heading + mount are fitted on `C01`/`C02` and validated on the multi-axis holdout.
- After the physical preflight, use S01 and packet-log measurements to update the simulation profiles.

## 2026-12-08 · Physical pilot lab checklist

- Added the [capture checklist](analysis/rigid-plate/LAB_CHECKLIST.md) with the common take IDs,
  timed operator cues, 6/12/24 s calibration windows, filenames, and pre-teardown checks.
- Put the cold-boot repetitions before the calibration takes so evaluation begins with the final
  boot's calibration. The physical capture is pending.

## 2026-12-08 · Broader Sol fixture sweep

- Built the [standalone sensitivity sweep](analysis/rigid-plate/SWEEP.md) beside the plate prototype
  while the branching discussion with Danyal is pending.
- [Sol job 3416649](analysis/rigid-plate/runs/3416649/README.md) completed all 27 CPU tasks and all
  1,458 synthetic trials. Archived both bundles, the full task outputs, the scheduler accounting,
  and a summary reproduced locally from the original outputs.
- Reversals and multi-axis motion each met the recovery screen in all 486 trials for that motion.
  Six seconds was the shortest calibration tested. The steady turn remained ambiguous.
- Next: run the physical plate pilot, measure timing and dropout ranges, and repeat the sweep
  with pilot-supported settings before freezing the confirmatory protocol.

## 2026-12-08 · Rigid-plate prototype and Sol smoke test

- Built the [standalone fixture prototype](analysis/rigid-plate/README.md) in the working chat and
  copied it into this project. Verified all 12 configured cases locally. Branching with Danyal
  is still to be discussed.
- Submitted three CPU tasks to Sol under job **3416522**. All completed in 2–3 seconds with exit
  code `0:0`. The [run record](analysis/rigid-plate/runs/3416522/README.md) includes the exact
  submitted bundle, JSON outputs, stdout logs, and Slurm accounting.
- The steady turn could not distinguish the simulated clock offset from mounting rotation.
  Reversals and multi-axis motion recovered the injected 37 ms offset with 0.035° held-out
  orientation RMSE. These numbers describe the synthetic run.
- Added the [rigid-plate pilot protocol](analysis/rigid-plate/PILOT_PROTOCOL.md). Identified the physical
  pilot and broader sensitivity sweep as follow-up work.

## 2026-12-08 · Simulation-led capture design

- Added the fixture simulation and short rigid-plate pilot to [SCOPE.md](SCOPE.md). The sequence is known-error
  recovery, a broad CPU sweep, a measured pilot, a revised sweep, and fresh OptiTrack evaluation with a
  frozen protocol.
- Checked Danyal's existing sweep and run naming. Added guidance to use a separate branch or fork, matched
  seeds, and explicit output paths that include the motion ID.
- Identified the virtual rigid plate and optical reference as the first build task.

## 2026-12-08 (later): corrections

- **Verified:** the Nov 20 OptiTrack skeleton is frozen. All 714 bone columns are constant across all 4 takes.
  Nov 13 CSVs contain markers only. The earlier notes calling these a "solved skeleton" were wrong and have been corrected.
- **Verified:** the 42–54° / 15–16° figures came from a Rokoko reference and are retracted in absolute terms
  (`Danyal/mesquite-mocap/system_assessment_2/RETRACTIONS.md`). Corrected in AGENTS.md and the references file.
- **Scope adopted** ([SCOPE.md](SCOPE.md)): "Where Does the Error Enter?", a staged validation
  (salvage existing data → rigid fixture → timing → error by pipeline stage → one fix at a time).
  **Decision: no IRB / human-participant studies for now.** New data comes from rigid fixtures and
  mechanical rigs captured by OptiTrack + Mesquite. Worn-suit studies are deferred.

## 2026-12-08

**Done**
- Cloned the upstream repos: `Mesquite repo/mesquite.cc`, `Pi dongle/pi-ws-server-to-serial`.
- Surveyed github.com/tejaswigowda and github.com/Danyal-0-1 for related repos. Kept the relevant ones in
  `Related repos/`. Removed out-of-scope ones (face capture, volumetric capture, SLAM, Unreal, Max/MSP,
  MediaPipe, MPU-9250 libraries, motionGLB, SAM3DBody, Surface-Aware-Slam, threejs editor).
- Literature search focused on benchmarking. It complements Danyal's existing review and is written up in
  [References/BENCHMARKING_REFERENCES.md](References/BENCHMARKING_REFERENCES.md).
- Inspected the capture data and built the take-pairing table (references file, §1).

**Learned**
- All 9 OptiTrack takes pair with a Mesquite BVH (~27 min of paired data).
- BVH filename = save/end time. Nov 20 start timestamps agree with OptiTrack to within 0.1–6 s.
- Nov 13 BVHs have no start timestamp and a hardcoded 1/30 s frame time.
- Nov 20 has no `.tak` files, so its raw markers are unavailable unless they are recovered from the OptiTrack PC.
- Unpaired BVHs: Nov 20 `13-31-28` and `13-42-40`. The second has an odd 0.0413 s frame time.

**Next**
- [ ] Recover the Nov 20 `.tak` files from the OptiTrack PC, if they exist.
- [ ] Write a loader and aligner for one paired take: parse both formats, coarse sync from timestamps,
      fine sync by cross-correlating angular-speed magnitude, per-segment offset via hand-eye / AX=XB.
- [ ] Compute the first numbers (geodesic error per segment) after (a) global and (b) per-segment alignment.
- [ ] Next capture session: rigid marker clusters on several pods; a sync event (clap/tap) at the start
      and end of each take; a static hold for Allan-variance noise characterization.
- [x] Decide whether to put the workspace root under git. Done 2026-12-08 (see the entry above).
