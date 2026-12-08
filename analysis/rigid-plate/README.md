# Mesquite rigid-plate prototype

This folder holds the rigid-plate fixture simulation (v1 prototype, v2 and v3 sweeps), the archived
Sol run records, and the lab materials for the physical pilot. The sections below describe the v1
prototype first. See [Project status](#project-status) and [Lab materials](#lab-materials) for the rest.

The v1 standalone experiment tests whether timing and a fixed mounting rotation can be recovered from
paired orientations. It uses a 120 Hz synthetic optical reference and a 32 Hz synthetic pod. Both
streams start in a common world frame. The model injects a constant clock offset and mounting
rotation. It fits them on an early window and measures pose error on a disjoint later window.

The three 12-second motions are a steady single-axis turn, a single-axis turn with speed changes and
reversals, and a multi-axis turn. The steady turn is a control for ambiguity. A clock shift and a
compensating mounting rotation can return the same pose error. The reported near-minimum offset span
uses a 5 ms grid and a 0.01° margin above the best calibration RMSE. This is an ambiguity check rather
than a confidence interval.

The prototype assumes a common world frame, ideal sample times apart from the injected offset, and
optionally small independent orientation perturbations. [Sweep v2](SWEEP_V2.md) adds unknown boot
heading, clock rate error, sample age, packet loss and holds, and drift. A simulated hinge and
lab-measured error ranges are still follow-up work.

## Run locally

Use Python 3.8 or newer. The standard library is sufficient.

```sh
python3 fixture.py
python3 fixture.py --task 0
```

The first command runs noiseless recovery checks with 37 ms and 14° injected into all three motions.
The second runs an individual array task. The array crosses two clock offsets (0 and 37 ms), two
mounting angles (0 and 14°), and the three motions with the same random seed. The task output records
fit and holdout errors, injected settings, and the source file's SHA-256.

## Run on Sol

Extract the bundle in a new directory under your Sol scratch space. Set the working directory to the
extracted `mesquite-fixture` folder. Submit the three-motion test first using your authorized Slurm
account when required.

```sh
sbatch --array=0-2%3 fixture.sbatch
```

The batch file defaults to the full 12-task array when submitted without the array override. Tasks
request one CPU, 256 MB, and at most five minutes each. Set `MESQUITE_PYTHON` before submission if
your environment uses a different Python executable.

Slurm logs are named `mesquite-<job>_<task>.out`. JSON reports are written to
`results/<job>/task-<task>.json`. The output writer refuses to replace existing JSON files.

## Project status

- [Rigid-plate lab checklist](LAB_CHECKLIST.md) and [pilot protocol](PILOT_PROTOCOL.md)
- [Local noiseless smoke test](local-smoke.json) and [Sol job 3416522](runs/3416522/README.md)
- [Standalone sensitivity sweep](SWEEP.md) and [Sol job 3416649](runs/3416649/README.md)
  (v1: registered world frames)
- [Sweep v2](SWEEP_V2.md): unknown boot heading, sample age, holds, drift, identifiability.
  [Ideal-data gate](v2-check.json) passed and [Sol job 3417548](runs/3417548/README.md) completed.
- [Sweep v3](v3/SWEEP_V3.md) and [Sol job 3417879](runs/3417879/README.md)
  (paired fitted and oracle RMSE on shared fresh holdout samples).
- [Project scope](../../SCOPE.md) and [work log](../../WORKLOG.md)

The prototype is standalone while branching is discussed with Danyal. For the verified Sol run, the
default Python was too old and the submission passed an existing Python 3.12.15 executable via
`--export=ALL,MESQUITE_PYTHON=<path>`. The exact archive and task outputs are linked in the run record.

## Lab materials

For the physical pilot, read in this order:

1. [Pilot protocol](PILOT_PROTOCOL.md): purpose, sync method, run sheet and analysis plan
2. [Plate build](PLATE_BUILD.md) and [jig plans](MESQUITE_JIG_PLANS.pdf): fixture, layout and approval checks
3. [OptiTrack setup](OPTITRACK_SETUP.md): Motive calibration, the `PLATE` asset and export settings
4. [Lab checklist](LAB_CHECKLIST.md): take order, priorities, scripts, files and closeout
5. [Cue sheet](LAB_CUE_SHEET.pdf): two pages the caller reads aloud, one copy per take

The same material is combined in one document:

- **Web page:** https://jordan77-lang.github.io/Mesquitedata-work/ ([source](../../index.html)), with
  Protocol, Cue sheet and Jig plans tabs. This is the only maintained web version. An earlier
  claude.ai artifact copy is no longer updated.
- **Word file:** [RIGID_PLATE_PILOT_PROTOCOL.docx](RIGID_PLATE_PILOT_PROTOCOL.docx). It imports into
  Google Docs through Drive.

The Markdown files above are the source of truth. After changing timings or steps, regenerate:

```sh
python make_cue_sheet.py                 # LAB_CUE_SHEET.pdf (needs reportlab)
cd export && npm install                 # Word export (needs Node, pymupdf, ImageMagick)
python figs.py && node build_docx.js     # writes ../RIGID_PLATE_PILOT_PROTOCOL.docx
```

Open the rebuilt .docx in Word, update the table of contents and save. Edit `index.html` by hand to match.
