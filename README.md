# Mesquite vs. OptiTrack benchmarking

ASU PhD project to benchmark the Mesquite IMU motion-capture suit against OptiTrack, find where
the error enters the capture pipeline, and refine Mesquite until it matches or beats the optical
reference. The current phase uses rigid fixtures and existing captures only (no human-participant
studies).

**Rigid-plate pilot protocol (web):** https://jordan77-lang.github.io/Mesquitedata-work/
(source: [index.html](index.html), served by GitHub Pages from `main`)

## Start here

- [AGENTS.md](AGENTS.md): project brief, hardware, known defects, data facts and conventions
- [SCOPE.md](SCOPE.md): the adopted research plan
- [WORKLOG.md](WORKLOG.md): dated progress log, newest first
- [PAPER_OUTLINE.md](PAPER_OUTLINE.md): outline for the rigid-fixture benchmark paper
- [References/BENCHMARKING_REFERENCES.md](References/BENCHMARKING_REFERENCES.md): literature, data formats and the take-pairing table

## Rigid-plate pilot

[analysis/rigid-plate/](analysis/rigid-plate/README.md) holds the fixture simulation, the Sol sweep
code and archived run records, and the lab materials for the next capture session:

- [Lab checklist](analysis/rigid-plate/LAB_CHECKLIST.md) and [pilot protocol](analysis/rigid-plate/PILOT_PROTOCOL.md)
- [Plate build](analysis/rigid-plate/PLATE_BUILD.md) and [OptiTrack setup](analysis/rigid-plate/OPTITRACK_SETUP.md)
- [Cue sheet, two pages](analysis/rigid-plate/LAB_CUE_SHEET.pdf) (built by [make_cue_sheet.py](analysis/rigid-plate/make_cue_sheet.py)) and [jig plans](analysis/rigid-plate/MESQUITE_JIG_PLANS.pdf)
- [Combined protocol as a Word file](analysis/rigid-plate/RIGID_PLATE_PILOT_PROTOCOL.docx)

## Not in this repository

The raw captures (`Capture Data/`, about 1.2 GB) stay on the local machine. The upstream and
related repositories were cloned beside this work at these commits:

| Local path | Repository | Commit |
|---|---|---|
| `Mesquite repo/mesquite.cc` | https://github.com/Mesquite-Mocap/mesquite.cc | `75b833d` |
| `Pi dongle/pi-ws-server-to-serial` | https://github.com/Mesquite-Mocap/pi-ws-server-to-serial | `5b2f5c6` |
| `Related repos/Danyal/mesquite-mocap` | https://github.com/Danyal-0-1/mesquite-mocap | `7781508` |
| `Related repos/Danyal/mesquite.cc` | https://github.com/Danyal-0-1/mesquite.cc | `4487d56` |
| `Related repos/Danyal/ml_mesquite` | https://github.com/Danyal-0-1/ml_mesquite | `0984c0b` |
| `Related repos/motive-bvh-ws-py` | https://github.com/tejaswigowda/motive-bvh-ws-py | `dc724a3` |
| `Related repos/motive2bvh-ws-steam-player` | https://github.com/tejaswigowda/motive2bvh-ws-steam-player | `e2155d0` |
| `Related repos/quatro` | https://github.com/tejaswigowda/quatro | `7142cee` |
| `Related repos/rig-webCLI` | https://github.com/tejaswigowda/rig-webCLI | `5b09248` |
| `Related repos/t-watch-bno085` | https://github.com/tejaswigowda/t-watch-bno085 | `029c009` |
| `Related repos/uwbESP32` | https://github.com/tejaswigowda/uwbESP32 | `d186ec2` |
| `Related repos/webserial-imu-debug` | https://github.com/tejaswigowda/webserial-imu-debug | `4e3b63d` |
