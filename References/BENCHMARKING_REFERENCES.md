# Mesquite vs. OptiTrack: Benchmarking References and Data Notes

Compiled 2026-12-08. This file is meant to sit alongside Danyal's
[MESQUITE_LITERATURE_REVIEW.md](https://github.com/Danyal-0-1/mesquite-mocap/blob/7781508/litreture_review/MESQUITE_LITERATURE_REVIEW.md).
That review already covers IMU fusion, heading observability, learned sparse-IMU pose, time sync,
Bland–Altman, and geodesic rotation metrics. It is **not repeated here**. This file covers the
benchmarking side that the review leaves out:

- how accurate OptiTrack itself is
- how IMU-vs-optical validations are designed
- how to align the two systems' frames and clocks
- joint-angle standards and waveform statistics
- IMU noise characterization
- public paired datasets
- Sol HPC

Must-reads already in Danyal's review that apply directly to benchmarking:
Robert-Lachaine et al. 2017 (technology vs. model error), OpenSense 2022, Bland & Altman 1986/2007,
Huynh 2009 (rotation metrics), Chen et al. 2010 (sync/calibration error in body sensor networks).

---

## 1. What the capture data actually looks like

| | OptiTrack (Motive CSV) | Mesquite (BVH) |
|---|---|---|
| Rate | 120 Hz | ~30 Hz nominal (see notes) |
| Rotation | **Nov 13: none** (unlabeled markers only). **Nov 20: bone quaternions present but FROZEN**: all 714 bone columns are constant in every frame of all 4 takes (verified 2026-12-08) | Euler XYZ channels, **parent-local** |
| Units | meters | centimeters |
| Usable optical data | Unlabeled marker trajectories only, heavily fragmented (fill 5–64% per column). Nov 13 `.tak` originals present | 21 joints, Hips root |
| Timestamp | `Capture Start Time` in header, **local time (MST)** | Nov 20: `; MESQ_CAPTURE_START` comment, **UTC**. Nov 13: none |
| Format | CSV v1.25. Nov 13 also has `.tak` | BVH |

### Take pairing (derived from file timestamps)

MST = UTC−7. A BVH **filename is the save time (≈ end of take)**, not the start.

| Session | OptiTrack take | OT start (MST) | OT dur | Mesquite BVH | BVH start | BVH dur | Start offset |
|---|---|---|---|---|---|---|---|
| Nov 13 | Take_0 … PM.csv | 13:36:53.2 | 264 s | 13-41-17.bvh | (none) | 267 s* | end-matched |
| Nov 13 | Take_1 … _2026 | 13:41:56.9 | 47 s | 13-42-39.bvh | (none) | 43 s* | end-matched |
| Nov 13 | Take_1 … _2027 | 13:44:00.2 | 47 s | 13-44-44.bvh | (none) | 45 s* | end-matched |
| Nov 13 | Take_2 … _2028 | 13:46:30.0 | 62 s | 13-47-28.bvh | (none) | 59 s* | end-matched |
| Nov 13 | Take_2 … _2029 | 13:56:43.2 | 161 s | 13-59-24.bvh | (none) | 163 s* | end-matched |
| Nov 20 | … PM.csv | 13:44:37.27 | 64 s | 13-45-40.bvh | 20:44:37.36Z | 63 s | +0.09 s |
| Nov 20 | … _2026 | 13:46:18.68 | 169 s | 13-49-7.bvh | 20:46:17.03Z | 170 s | −1.6 s |
| Nov 20 | … _2027 | 13:50:14.09 | 190 s | 13-53-22.bvh | 20:50:08.43Z | 194 s | −5.7 s |
| Nov 20 | … _2028 | 13:59:54.64 | 619 s | 14-10-13.bvh | 20:59:54.81Z | 618 s | +0.17 s |

\* Nov 13 BVH durations assume the hardcoded `Frame Time: 0.0333` (1/30 s). Danyal measured the
true rate at ~32 Hz with ~7% time dilation (proposal defect P3), so treat these durations as approximate.

No OptiTrack partner: `13-31-28.bvh` (20:30:22Z, 66 s) and `13-42-40.bvh` (20:35:40Z, 420 s,
odd frame time 0.0413 s). These are probably calibration or test runs.

### Data caveats to fix before any comparison

1. **Wall-clock offsets are only coarse sync.** The two PCs' clocks agree to within seconds, not
   frames. Fine alignment still needs signal-based sync (§3.2) or a hardware event such as a
   clap/tap seen by both systems.
2. **There is no usable optical skeleton in either session.** The Nov 20 bone columns look valid but
   never change, so using them as reference would make a bad export look like Mesquite error.
   Nov 13 has no bone columns at all. Only unlabeled markers are usable, and Danyal's notes describe
   one marker per pod, which cannot give 3D orientation. Nov 20 has no `.tak` originals. If they
   exist on the Motive PC, re-solve and re-export them, then **check that the poses move** before trusting them.
3. **Different skeleton definitions.** Motive bone frames ≠ Mesquite BVH joint frames. A constant
   per-segment offset rotation must be estimated (§3.1) before any per-joint error means anything.
4. **Box calibration JSONs** (Nov 20, 4 files at 13:19, 13:21, 13:34, 13:56) hold per-segment
   mounting quaternions. Record which calibration applied to which take.

---

## 2. How accurate is the reference? (OptiTrack as ground truth)

OptiTrack *marker* accuracy is sub-millimeter. The **solved skeleton**, however, carries
soft-tissue artifact and solver-model error that are much larger. Report both, and never call the
skeleton "ground truth" without that caveat.

| Ref | Key finding | Use |
|---|---|---|
| **Aurand, Dufour & Marras (2017)**, *J Biomech* 58:237–240. "Accuracy map of an optical motion capture system with 42 or 21 cameras in a large measurement volume." | OptiTrack Prime 41, 135 m³ volume. ~97% of the volume < 200 µm error with 42 cameras, ~91% with 21. | Cite for OptiTrack marker-level accuracy. |
| **Topley & Richards (2020)**, *J Biomech* 106:109820. [doi:10.1016/j.jbiomech.2020.109820](https://doi.org/10.1016/j.jbiomech.2020.109820) | Current optoelectronic systems vs. FaroArm: no system > 0.5 mm mean or > 1.0 mm max error. | Cross-vendor accuracy context. |
| **Nagymáté & Kiss (2018)**, *Recent Innov. Mechatronics* 5(1). [doi:10.17667/riim.2018.1/13](https://doi.org/10.17667/riim.2018.1/13) ([open PDF](https://core.ac.uk/download/161071859.pdf)) | Systematic review of 85 OptiTrack biomechanics papers, 4 of them validations. Methods are often under-reported. | Checklist of what to report: camera count/model, rate, marker size, software version. |
| **Carse et al. (2013)**, *Physiotherapy* 99(4):347–351 | Early low-cost OptiTrack vs. Vicon: ~2% disagreement, more trajectory gaps. | Historical context. Old hardware. |
| **van der Kruk & Reijne (2018)**, *Eur J Sport Sci* 18(6):806–819 | Review of mocap accuracy across technologies for sport. | Framing the accuracy needed per application. |
| **Peters et al. (2010)**, *Gait Posture* 31(1):1–8 | Soft-tissue artifact systematic review: > 30 mm on the thigh, up to 15 mm on the tibia. | Why the optical *skeleton* has its own error floor. |
| **Camomilla, Dumas & Cappozzo (2017)**, *J Biomech* 62:1–4 | STA review from the Cappozzo group. | Same. |
| [OptiTrack CSV export docs](https://docs.optitrack.com/motive/data-export/data-export-csv), [BVH export](https://docs.optitrack.com/motive/data-export/data-export-bvh), [Rigid-body skeleton markerset](https://docs.optitrack.com/v3.2/markersets/rigid-body-skeleton-markerset) | Global vs. parent-local bone rotations; quaternion export; bone-constraint naming. OptiTrack itself says local bone rotations only "roughly" represent joint angles; use C3D + biomechanics software for precise work. | Parsing the CSVs correctly. |

**Practical upgrade for the next session:** put a small **rigid marker cluster on several Mesquite
pods** (Robert-Lachaine design). OptiTrack then measures each pod's orientation directly, which
isolates *sensor/fusion error* from *skeleton-model error*. This is the single highest-value change
to the protocol.

---

## 3. Methods for the comparison pipeline

### 3.1 Spatial alignment (frames and mounting offsets)

| Ref | Use |
|---|---|
| **Horn (1987)**, "Closed-form solution of absolute orientation using unit quaternions," *JOSA A* 4(4):629–642. [doi:10.1364/JOSAA.4.000629](https://doi.org/10.1364/JOSAA.4.000629) | Global frame alignment (rotation + translation + scale) between the two worlds. |
| **Tsai & Lenz (1989)**, *IEEE Trans. Robot. Autom.* 5(3):345–358. [doi:10.1109/70.34770](https://doi.org/10.1109/70.34770). **Park & Martin (1994)**, *IEEE TRA* 10(5):717–721 | Hand-eye **AX = XB**. Solves *both* the world-frame offset and the constant per-segment sensor-to-bone offset from paired orientation sequences. This is the right tool for Mesquite-segment vs. Motive-bone. |
| **Spatiotemporal hand-eye calibration for trajectory alignment** (RA-L 2024), [arXiv:2404.14894](https://arxiv.org/abs/2404.14894) | Joint estimation of the rigid offset **and the time offset** between an IMU-based trajectory and mocap. Closest published match to this problem. |
| **Horaud & Dornaika**, "Hand-Eye Calibration," [arXiv:2311.12655](https://arxiv.org/abs/2311.12655) | Readable tutorial on AX=XB solutions. |
| **Furgale, Rehder & Siegwart (2013)**, "Unified temporal and spatial calibration for multi-sensor systems," IROS 2013 (Kalibr) | Continuous-time spline approach to the same problem. Worth it if you need sub-frame accuracy. |
| **Markley et al. (2007)**, "Averaging Quaternions," *J. Guid. Control Dyn.* 30(4):1193–1197. [doi:10.2514/1.28949](https://doi.org/10.2514/1.28949) | Correct way to average per-frame offset estimates (eigenvector method, not component mean). |

**Important interaction with heading:** with the magnetometer off, each Mesquite sensor's yaw
reference is arbitrary (Danyal's P1). A *single* global yaw alignment will not fix per-sensor yaw
offsets. Report results both (a) after one global alignment and (b) after per-segment alignment.
The gap between the two **is** the heading problem, quantified.

### 3.2 Temporal alignment

| Ref | Use |
|---|---|
| **J Biomech 98:109429 (2020)**, modified dynamic time warping for IMU–optical gait alignment. [doi:10.1016/j.jbiomech.2019.109429](https://doi.org/10.1016/j.jbiomech.2019.109429) | Non-rigid alignment. Reported 2.65° mean RMSE after alignment. **Caution:** DTW can hide real latency and rate errors, so use it for *diagnosis* and report the warp path, not only post-warp error. |
| OpenSense (in Danyal's review) | Cross-correlation sync. Fails here (r ≈ 0.59) until the BVH timebase dilation is fixed. |

Recommended order: (1) coarse offset from wall clocks (table above) → (2) estimate offset **and
rate (skew)** by cross-correlating angular-speed magnitude, which is frame-independent → (3) resample
both to a common timebase → (4) DTW only as a diagnostic.

### 3.3 Joint-angle definitions

| Ref | Use |
|---|---|
| **Grood & Suntay (1983)**, *J Biomech Eng* 105(2):136–144. [doi:10.1115/1.3138397](https://doi.org/10.1115/1.3138397) | Knee joint coordinate system. Basis for ISB. |
| **Wu et al. (2002)**, ISB Part I: ankle, hip, spine. *J Biomech* 35(4):543–548. [PDF](https://www.ece.uvic.ca/~bctill/papers/mocap/Wu_etal_2002.pdf) | Standard anatomical joint angles. |
| **Wu et al. (2005)**, ISB Part II: shoulder, elbow, wrist, hand. *J Biomech* 38(5):981–992. [PDF](https://www.ece.uvic.ca/~bctill/papers/mocap/Wu_etal_2005.pdf) | Same, upper body. |

Comparing BVH Euler channels directly is representation-dependent and not a joint angle. Convert
both systems to ISB-style angles (needs anatomical frames from markers) **or** report geodesic
segment-orientation error (Huynh 2009) and avoid joint angles altogether.

### 3.4 Agreement statistics beyond RMSE

| Ref | Use |
|---|---|
| **Pataky (2012)**, "One-dimensional statistical parametric mapping in Python," *CMBBE* 15(3):295–301. Software: [spm1d.org](https://spm1d.org) | Tests *where in time* two waveforms differ, not just how much on average. |
| **Park & Yoon (2021)**, *Sensors* 21(11):3667, IMU gait validity via SPM. [PMC8197512](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8197512/) | Worked IMU-vs-optical SPM example. Found differences concentrated in swing phase. |
| **Ferrari, Cutti & Cappello (2010)**, "A new formulation of the coefficient of multiple correlation," *Gait Posture* 31(4):540–542 | CMC for between-system waveform similarity. Widely used. Report **with** RMSE because it is offset- and joint-dependent (Di Marco et al. 2018). |

---

## 4. Comparable IMU-vs-optical validations (benchmarks to beat)

| Ref | System | Result | Note |
|---|---|---|---|
| **Poitras et al. (2019)**, *Sensors* 19(7):1555. [doi:10.3390/s19071555](https://doi.org/10.3390/s19071555) | Systematic review of IMU joint angles | Validity is better for simple tasks and lower limbs. Procedures are not standardized. | Start here for the landscape. |
| **Zhang et al. (2013)**, *Physiol. Meas.* 34(8):N63 | Xsens MVN vs. optical, gait | CMC > 0.96 for flexion/extension. Other axes worse because of anatomical frame definitions. | Same frame-definition issue we face. |
| *Sensors* 20(15):4280 (2020). [doi:10.3390/s20154280](https://doi.org/10.3390/s20154280) | Xsens vs. Vicon, military tasks | Flexion/extension RMSE < 9° lower limb, < 15° upper limb. | Realistic target for whole-body dynamic tasks. |
| *PLOS ONE* (2022). [doi:10.1371/journal.pone.0262730](https://doi.org/10.1371/journal.pone.0262730) | Low-cost IMU suit vs. Vicon, walking/jogging | Most joints RMSE < 4°. Shoulder ab/adduction the exception. | Low-cost suit comparator. |
| *Sensors* 22(18):6954 (2022). [mdpi](https://mdpi.com/1424-8220/22/18/6954) | Perception Neuron Studio vs. **OptiTrack** | Upper body + overhead lift. | Direct analogue of our setup. Read in full. |

Commercial suits (Xsens, Perception Neuron) **use magnetometers** and proprietary fusion.
There is **no valid Mesquite-vs-optical number yet**. The often-quoted 42–54° global and 15–16°
root-relative figures came from a **Rokoko (inertial) reference**. Danyal's
`system_assessment_2/RETRACTIONS.md` keeps only the ~3× ratio and requires the absolute values to
be recomputed. The public preprint's 2–5° / <5 cm vs. OptiTrack could not be reproduced from these files.

---

## 5. Sensor characterization (ICM-20948)

| Ref | Use |
|---|---|
| **El-Sheimy, Hou & Niu (2008)**, "Analysis and modeling of inertial sensors using Allan variance," *IEEE Trans. Instrum. Meas.* 57(1):140–149. [doi:10.1109/TIM.2007.908635](https://doi.org/10.1109/TIM.2007.908635) | Method for extracting angle random walk, bias instability, and rate random walk from a static log. |
| IEEE Std 952-1997 (gyro test procedures) | Formal definition. |
| [MathWorks: Inertial sensor noise analysis using Allan variance](https://www.mathworks.com/help/nav/ug/inertial-sensor-noise-analysis-using-allan-variance.html) | Step-by-step implementation. |

No published Allan-variance study of the ICM-20948 was found. Measuring all 15 pods (multi-hour static
logs) is cheap, publishable as a characterization table, and supplies the noise model Danyal's simulator
(ml_mesquite) needs. This is also the "ten-minute static-hold experiment" his proposal lists as a
risk check, so the two pieces of work line up.

---

## 6. Public paired IMU + optical data

| Dataset | Contents | Use |
|---|---|---|
| **TotalCapture** (Trumble et al., BMVC 2017). [cvssp.org/data/totalcapture](https://cvssp.org/data/totalcapture/) | 13 Xsens IMUs + Vicon skeleton (BVH, 60 Hz) + 8 video views. 5 subjects × 12 sequences. Includes IMU-to-Vicon calibration files. Research licence; request via CVSSP. | Develop and debug the whole comparison pipeline on data with known-good sync **before** running it on Mesquite data. |
| DIP-IMU, AMASS | Covered in Danyal's review. | Synthetic training data. |

---

## 7. Sol (ASU Research Computing)

The benchmark uses local runs for file checks and the initial recovery tests, then Sol CPU job arrays for
combined sweeps. The [project scope](../SCOPE.md) defines the order of the simulation, rigid-plate pilot, and
fresh OptiTrack evaluation. [ASU Slurm job scheduling](https://docs.rc.asu.edu/schedulers/)

The first standalone smoke test completed on Sol as job **3416522**. Its inputs, exported results,
and accounting are in the [run record](../analysis/rigid-plate/runs/3416522/README.md). The
[pre-pilot sweep, job 3416649](../analysis/rigid-plate/runs/3416649/README.md), applies the same
provenance conventions to all 1,458 trials. The unknown-heading v2 sweep
([job 3417548](../analysis/rigid-plate/runs/3417548/README.md), 4,536 trials) and the v3 oracle sweep
([job 3417879](../analysis/rigid-plate/runs/3417879/README.md)) follow the same conventions.

- The first array crosses timing error, mounting error, and motion type with matched seeds. Run the broad
  sweep first, then repeat it using ranges measured in the pilot. Keep the parameter values and their
  provenance in each run's configuration or manifest.
- Record the commit, resolved configuration, motion ID, seed, and output path for every job. The default
  simulation runner uses commit, config hash, and seed in its output path. It stores the motion separately
  in the metadata, so jobs with different motions can target the same default session directory. Set an
  explicit, unique output path for every array task.
  [Simulation runner](https://github.com/Danyal-0-1/ml_mesquite/blob/0984c0b/mesqsim/pipeline.py#L49)

---

## 8. Repositories kept in this workspace

These clones are local only and git-ignored. The [README](../README.md#not-in-this-repository) lists each
repository's URL and the commit cloned.

| Repo | Why |
|---|---|
| `Mesquite repo/mesquite.cc` | Upstream web app (BVH export, calibration) |
| `Pi dongle/pi-ws-server-to-serial` | Upstream dongle code |
| `Related repos/Danyal/mesquite-mocap` | Danyal's working fork: current device code, system assessments, literature review, ML proposal |
| `Related repos/Danyal/mesquite.cc` | Danyal's fork of the upstream app |
| `Related repos/Danyal/ml_mesquite` | Suit simulator, geometric estimator, metrics |
| `Related repos/motive-bvh-ws-py` | OptiTrack **NatNet** client → BVH. Can stream OptiTrack in the same format as Mesquite |
| `Related repos/motive2bvh-ws-steam-player` | Motive → BVH streaming/player |
| `Related repos/rig-webCLI` | BVH retargeting between skeletons (useful for skeleton matching) |
| `Related repos/quatro`, `webserial-imu-debug` | IMU visualization and debugging |
| `Related repos/t-watch-bno085` | BNO085 (on-chip fusion) as a possible hardware alternative |
| `Related repos/uwbESP32` | ESP32 UWB anchor/tag. A possible route to global position and heading aiding |

Removed as out of scope: face capture, volumetric capture, WebXR SLAM, Unreal/Max-MSP servers,
MediaPipe pose, MPU-9250 libraries (older chip), motionGLB, SAM3DBody, Surface-Aware-Slam,
threejs editor.
