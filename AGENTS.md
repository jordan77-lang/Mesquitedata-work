# Mesquite vs. OptiTrack Benchmarking: Project Guide for AI Assistants

Read this first. Then read [SCOPE.md](SCOPE.md) for the adopted research plan (**no human-participant
studies for now**: rigid fixtures, mechanical rigs, and existing captures only),
[WORKLOG.md](WORKLOG.md) for recent progress, and
[References/BENCHMARKING_REFERENCES.md](References/BENCHMARKING_REFERENCES.md) for the literature and
the detailed data notes.

## Goal

ASU PhD project. **Benchmark, compare, and ultimately refine the Mesquite IMU motion-capture suit
until it matches or beats OptiTrack** (optical, marker-based, industry reference). Both systems record
the same movement at the same time, so Mesquite output can be compared directly against optical
ground truth.

## People and division of work

- **This workspace (PhD student):** the benchmark. Owns fixture simulation, alignment, synchronization,
  metrics, capture protocol, and validation results. Keep the fixture sweep standalone while branching
  is discussed with Danyal. Use the rigid-plate pilot to refine the simulation ranges before freezing
  the protocol for fresh OptiTrack evaluation.
- **Danyal Khorami (partner, GitHub `Danyal-0-1`):** ML post-processing that corrects Mesquite output
  (heading correction, gap filling, simulator). Lives in `Related repos/Danyal/ml_mesquite`. **Do not
  duplicate his work. Build on it.**
- **Upstream / advisor repos:** github.com/Mesquite-Mocap, github.com/tejaswigowda.
- **Compute:** use ASU **Sol** CPU job arrays for fixture simulation sweeps. See the references file, §7,
  for output naming and run provenance. The [standalone prototype](analysis/rigid-plate/README.md)
  stays in this workspace while branching is discussed with Danyal.

## The hardware (current)

- About 15 body-worn pods: ESP32 + **ICM-20948** 9-axis IMU. **The magnetometer is deliberately off**
  (6-axis fusion), so per-sensor heading (yaw) is unobservable and arbitrary.
- Pods → ESP-NOW → USB/WebSerial dongle → browser web app (`mesquite.cc`) → BVH export.
- OptiTrack: Motive software, 120 Hz, skeleton solve, CSV export (v1.25) and `.tak` files.

## Known Mesquite defects (measured by Danyal; don't re-derive them)

From `Related repos/Danyal/mesquite-mocap/ML_PROJECT_PROPOSAL.md`:
- **P1** Heading is unobservable. Global joint error is about 3× root-relative error, and the heading
  offset flips sign between sessions. **The 42–54° / 15–16° absolutes were measured against a Rokoko
  (inertial) suit, not optical, and are retracted** (see `system_assessment_2/RETRACTIONS.md`).
  Do not quote them as accuracy figures.
- **P2** Packet loss is silent. Missing samples hold the last value.
- **P3** Timing is corrupted. About 7% time dilation, a hardcoded 1/30 s frame time, and unreconciled node clocks.
- **P4** Corrupt quaternions (zero or non-unit) pass through unchecked.

## Workspace layout

```
README.md, AGENTS.md, SCOPE.md, WORKLOG.md, PAPER_OUTLINE.md   Project docs (in git)
index.html               Rigid-plate pilot protocol web page (GitHub Pages)
analysis/rigid-plate/    Simulation and sweeps (v1-v3), Sol run records in runs/, lab materials,
                         cue sheet generator, Word export (export/). See its README.
References/              Literature + data-format notes + take-pairing table
Capture Data/            Raw paired captures. READ-ONLY. Never modify or overwrite. (local only)
  Nov_13_2026/           5 OptiTrack CSV+.tak, 5 Mesquite BVH
  Nov_20_2026/           4 OptiTrack CSV (no .tak), 6 Mesquite BVH, 4 box-calibration JSON
Mesquite repo/mesquite.cc        Upstream web app (local clone)
Pi dongle/pi-ws-server-to-serial Upstream dongle code (local clone)
Related repos/           Supporting repos (see the references file, §8). Danyal's work is in Danyal/ (local clones)
```

The lab Markdown files are the source of truth for the pilot. The cue sheet PDF, the Word export and
`index.html` are derived from them; regenerate or edit them together (see `analysis/rigid-plate/README.md`).

Note: the workspace root is a git repo (https://github.com/jordan77-lang/Mesquitedata-work, public).
`Capture Data/`, the cloned repos and `.claude/` are git-ignored; each clone keeps its own history,
and the README lists their URLs and commits. `.gitattributes` disables line-ending conversion so
the hashed sweep sources and PDFs stay byte-identical.

## Data facts that trip people up

- **No usable optical skeleton exists yet.** The Nov 20 CSV bone quaternions/positions are **frozen**
  (constant in every frame). Nov 13 CSVs contain unlabeled markers only. Only fragmented, unlabeled
  marker trajectories are usable. Danyal's `ml_mesquite/mesqsim/real/` already parses these.
- OptiTrack CSV: 120 Hz, meters, start time in **local MST (UTC−7)**.
- Mesquite BVH: ~30 Hz nominal, **parent-local Euler XYZ**, centimeters, 21 joints.
  - Nov 20 files carry a `; MESQ_CAPTURE_START <UTC ISO>` comment.
  - Nov 13 files have no start time, and the frame time is wrong.
- **BVH filename = save time (end of take), not start.**
- All 9 OptiTrack takes have a Mesquite partner. The pairing table is in the references file, §1.
- The two skeletons have different bone frames. Estimate the per-segment offset rotations before
  comparing anything.

## Working conventions

- Treat `Capture Data/` as immutable. Write derived outputs to a separate folder (for example `analysis/`).
- Report rotation error as a geodesic angle (degrees). State the comparison frame (world, root-relative,
  or segment) and the alignment applied (none, global, or per-segment).
- Always record *which* take pair, calibration file, and alignment produced a number.
- Append a dated entry to [WORKLOG.md](WORKLOG.md) at the end of any session that changes something.
