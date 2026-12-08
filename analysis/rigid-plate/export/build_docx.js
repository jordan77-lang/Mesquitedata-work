// Build the Word export of the rigid-plate pilot protocol (RIGID_PLATE_PILOT_PROTOCOL.docx).
// Usage: npm install && python figs.py && node build_docx.js [output.docx]
// Then open the file in Word, update the table of contents, and save, so the contents list is filled in.
const fs = require('fs');
const path = require('path');
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, ShadingType,
  AlignmentType, HeadingLevel, LevelFormat, ImageRun, PageBreak, Footer, Header, PageNumber,
  BorderStyle, TableOfContents,
} = require('docx');

const OUT = process.argv[2] || path.join(__dirname, '..', 'RIGID_PLATE_PILOT_PROTOCOL.docx');
const FIG = path.join(__dirname, 'figs');
const W = 9360; // content width in DXA (Letter, 1 in margins)
const FONT = 'Arial';
const BLUE = '1D2BD8', AMBER_T = 'FBEFD2', HEAD_T = 'E8EAF8', MUTE = '5A5764';

// Inline markup: **bold**, `code`
function runs(text, base = {}) {
  return text.split(/(\*\*[^*]+\*\*|`[^`]+`)/).filter(Boolean).map(s => {
    if (s.startsWith('**')) return new TextRun({ ...base, text: s.slice(2, -2), bold: true });
    if (s.startsWith('`')) return new TextRun({ ...base, text: s.slice(1, -1), font: 'Consolas', size: (base.size || 22) - 2 });
    return new TextRun({ ...base, text: s });
  });
}
const P = (t, o = {}) => new Paragraph({ children: runs(t, o.run || {}), spacing: { after: 120 }, ...o.para });
const small = t => P(t, { run: { size: 20, color: MUTE } });
const H1 = t => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun(t)] });
const H2 = t => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun(t)] });
const H3 = t => new Paragraph({ heading: HeadingLevel.HEADING_3, children: [new TextRun(t)] });
const bullets = items => items.map(t => new Paragraph({ numbering: { reference: 'bul', level: 0 }, children: runs(t), spacing: { after: 80 } }));
let inst = 0;
const steps = items => { inst += 1; return items.map(t => new Paragraph({ numbering: { reference: 'num', level: 0, instance: inst }, children: runs(t), spacing: { after: 80 } })); };
const brk = () => new Paragraph({ children: [new PageBreak()] });

function table(head, rows, fr, opts = {}) {
  const total = fr.reduce((a, b) => a + b, 0);
  const widths = fr.map(f => Math.floor(f / total * W));
  widths[widths.length - 1] += W - widths.reduce((a, b) => a + b, 0);
  const border = { style: BorderStyle.SINGLE, size: 4, color: 'D8D6E0' };
  const borders = { top: border, bottom: border, left: border, right: border };
  const cell = (t, i, shade, bold) => new TableCell({
    width: { size: widths[i], type: WidthType.DXA }, borders,
    margins: { top: 60, bottom: 60, left: 100, right: 100 },
    shading: shade ? { type: ShadingType.CLEAR, fill: shade, color: 'auto' } : undefined,
    children: [new Paragraph({ children: runs(String(t), { size: 20, bold }) })],
  });
  const out = [];
  if (head) out.push(new TableRow({ tableHeader: true, children: head.map((h, i) => cell(h, i, HEAD_T, true)) }));
  rows.forEach(r => {
    const shade = opts.shadeRow && opts.shadeRow(r) ? AMBER_T : undefined;
    out.push(new TableRow({ cantSplit: true, children: r.map((c, i) => cell(c, i, shade, opts.boldCol === i)) }));
  });
  return [new Table({ width: { size: W, type: WidthType.DXA }, columnWidths: widths, rows: out }), new Paragraph({ spacing: { after: 80 }, children: [] })];
}

function image(file, widthIn, caption) {
  const buf = fs.readFileSync(path.join(FIG, file));
  const w = buf.readUInt32BE(16), h = buf.readUInt32BE(20);
  const px = widthIn * 96;
  const out = [new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 60 }, children: [new ImageRun({ type: 'png', data: buf, transformation: { width: px, height: Math.round(px * h / w) }, altText: { title: caption, description: caption, name: file } })] })];
  if (caption) out.push(small(caption));
  return out;
}

const body = [
  new Paragraph({ heading: HeadingLevel.TITLE, children: [new TextRun('Rigid-plate pilot: Mesquite against OptiTrack')] }),
  P('**Status:** proposed for the next lab session.  **Session ID:** `plate_YYYYMMDD_s01`.  **Thresholds:** pilot targets, to confirm at the session.', { run: { size: 20 } }),
  P('One two-hour session records three Mesquite pods and a four-marker OptiTrack rigid body mounted on the same plate. It gives us the first clean paired optical reference for Mesquite and measures real timing, packet loss, drift and calibration error. We use those measurements to update the simulation and freeze the confirmatory protocol.', { run: { size: 24 } }),
  ...table(null, [['**2 h** one booking, with a 15 min closeout', '**13 min 25 s** timed motion in the four required takes', '**3 pods** P1–P3 on one rigid plate', '**120 Hz** optical reference, `PLATE` rigid body']], [1, 1, 1, 1]),
  P('Appendix A is the caller’s cue sheet. Appendix B is the three-sheet jig plan set.', { run: { size: 20, color: MUTE } }),
  new TableOfContents('Contents', { hyperlink: true, headingStyleRange: '1-1' }),
  brk(),

  H1('1. Why this test matters: we still have no optical ground truth'),
  P('The project’s goal is to benchmark Mesquite against OptiTrack and then improve it until it matches or beats the optical system. The November captures cannot answer that question.'),
  ...bullets([
    '**The November 20 OptiTrack bones are frozen.** All 714 bone columns are constant in every frame of all four takes. The November 13 CSVs contain unlabeled markers only, one marker per pod, so they give no 3D orientation.',
    '**A rigid plate isolates the system.** Pods and markers share one rigid body, so there is no body model, soft tissue or skeleton mismatch. Any disagreement comes from sensor fusion, timing, calibration or export. No one wears the suit, so no IRB protocol is needed.',
    '**The motion is designed around Mesquite’s known defects.** The magnetometer is off, so heading is unobservable. Pods stamp time at transmit and silently hold the last value when packets are lost. Horizontal and multi-axis motion separates heading from the mount, the tilt cues fit the clock, and sequence numbers expose losses and held samples.',
    '**It tests the simulation.** Sol sweeps chose the candidate calibration motions and windows using assumed timing, loss and drift ranges. The pilot measures those ranges on the hardware so we can rerun the sweep before freezing the protocol for the main evaluation.',
  ]),
  H3('What this pilot does not claim'),
  P('It is a feasibility session with a few takes per condition. It does not provide the confirmatory accuracy figure. Plate-tilt sync gives a relative clock map; absolute latency needs an independent timing reference. The thresholds here are setup checks, not agreement margins. Do not quote the retracted 42–54° and 15–16° figures: they were measured against a Rokoko inertial suit, not optical.'),
  H2('What we get from it'),
  ...table(['Measurement', 'From', 'Used for'], [
    ['Clock offset and rate between Mesquite and Motive; held-out sync residual in ms', 'Cues A and C fit the map, cue B checks it, in `E01`–`E03`', 'Timing tolerance and the simulated timing profile'],
    ['Heading and mount calibration accuracy: geodesic RMSE, 95th-percentile error, sample count, coverage', 'Horizontal fits in `C01`/`C02` and multi-axis fits in each evaluation take, at 6, 12 and 24 s; scored on 83–87 s', 'Choosing the calibration motion and window'],
    ['Clock-only fit from vertical reversals', '18–42 s of each evaluation take, scored on 43–47 s', 'Testing the timing fit without the heading–mount ambiguity'],
    ['Initial heading across power-ups', '`B01`–`B03`', 'How much heading changes per boot'],
    ['Stationary drift in °/min; Allan deviation when raw gyro is logged', '`S01`, 600 s untouched', 'The simulated drift profile'],
    ['Packet loss, held samples, sample age', 'Sequence numbers and timestamps in every take', 'The loss profile (defects P2 and P3)'],
    ['Optical tracking quality', 'Every take', 'Showing the reference is valid (≥95% usable frames)'],
    ['Pod-top position stability in mm', 'Optional suction-cup spheres', 'Checking that the mounts stay fixed'],
    ['Error added at each stage: pod, browser, BVH', 'Where the logs support it', 'The stock baseline for the one-fix-at-a-time phase'],
    ['Joint composition', 'Optional hinge takes `H01`–`H04`', 'The articulated-rig and BVH checks'],
  ], [4, 4, 3]),

  H1('2. Simulations favour 12 s as the lead window, keeping 6 s and 24 s'),
  P('All numbers in this section are synthetic results from the Sol sweeps, not measurements.'),
  ...bullets([
    '**Vertical reversals fix the clock only.** On ideal data they recovered timing to within 0.04 ms, but heading and the mount’s vertical part stayed ambiguous, giving 6–77° error on a multi-axis holdout. Horizontal reversals and multi-axis motion recovered everything.',
    '**12 s had the lowest median excess** above the oracle under the stress profile (Sol job 3417879, 4,536 trials). The oracle uses each sample’s true time, mount and heading but keeps simulated fusion and optical error.',
    '**6 s had the lower tail.** Excess p95 was 0.632° at 6 s against 0.868° at 12 s with flagged rows. The 12 s oracle itself reached 2.372° at p95, so a 2° limit already cuts into simulated measurement error.',
    '**Horizontal reversals at 12 s were close to multi-axis**, with median excess of 0.212° flagged and 0.142° decode-stamped. Dropping held rows improved paired holdout error by 0.30–0.90°.',
  ]),
  ...table(['Window (multi-axis, stress profile)', 'Median excess, held rows dropped (°)', 'Median excess, decode-time stamps (°)'], [
    ['6 s', '0.401', '0.359'], ['**12 s (lead)**', '**0.220**', '**0.129**'], ['24 s', '0.604', '0.549'], ['12 s, stock pipeline', '0.674', '—'],
  ], [4, 3, 3]),
  small('The stress profile changes several factors at once, so the sweep shows where limits bind, not why. The pilot tests these trade-offs on the hardware.'),

  H1('3. Session run sheet'),
  ...table(['Time', 'Block', 'What happens'], [
    ['0–20 min', '**Setup and T00**', 'Approve plate, cameras and pods. Run and reopen the 20 s test.'],
    ['20–35 min', '**Boots and calibration**', '`B01`–`B03` cold boots, then `C01` and `C02`'],
    ['35–65 min', '**Evaluation**', '`E01`, `E02`, `E03` at 110 s each'],
    ['65–80 min', '**Static drift**', '`S01`: 620 s with a 600 s untouched hold'],
    ['80–105 min', 'Retakes or hinge', 'Repeat failed required takes first, then `H01`–`H04`'],
    ['105–120 min', '**Check and back up**', 'Reopen files, verify sync and coverage, copy to storage'],
  ], [2, 3, 6]),
  small('The run sheet assumes the plate is built and the camera calibration is ready. If the lab needs a new calibration, book a setup block before the session.'),

  H1('4. Three roles and one checked kit'),
  H2('Roles'),
  ...table(['Role', 'Name', 'Responsibilities'], [
    ['Motive operator', '', 'Watches the `PLATE` rigid body, camera status and the take files.'],
    ['Mesquite logger and cue caller', '', 'Watches incoming pod IDs, runs the cue timer and logs event times.'],
    ['Plate operator', '', 'Moves the plate. Can be the cue caller if they reliably follow the timer and log deviations.'],
  ], [3, 3, 5]),
  P('Record the date, time zone, operators and sync mode (plate-tilt cues) in `session_notes.md`. OptiTrack CSV start times are in local MST (UTC−7).'),
  H2('Bring'),
  ...bullets([
    'Built jig or plate, already through the approval checks in section 5',
    'Three Mesquite pods labeled P1–P3, charged, with their device IDs written down',
    'Dongle, logging computer, Mesquite web build. Record pod, dongle and web build IDs.',
    'Four matching retroreflective spheres on short posts, plus a spare sphere and post',
    'Optional: three 0.75 in (19.05 mm) suction-cup spheres for the pod tops',
    'Calibration wand and ground-plane square, if a fresh camera calibration may be needed',
    'Angle gauge, a temporary 10° pitch mark, cue timer, camera for setup photos',
    'Storage for `S01`: about 74,400 optical frames plus lead-in and lead-out',
  ]),

  H1('5. Build a plate that stays rigid and returns to the same home'),
  P('The plate carries three pods and one independent OptiTrack marker cluster. It must behave as one rigid object through slow and brisk reversals, turns about each axis, cold boots and a 10-minute static hold. Reuse an existing plate if it passes the checks below. The dimensions and tolerances are proposed pilot targets. Full drawings are in Appendix B.'),
  ...image('jig-sheet-1.png', 6.5, 'Jig sheet 1 of 3: top plate and marker layout at level home.'),
  H2('Layout coordinates'),
  ...table(['Item', 'X (mm)', 'Y (mm)', 'Placement'], [
    ['M1', '20', '20', 'Standard post'], ['M2', '234', '26', 'Standard post'], ['M3', '218', '230', 'Standard post'],
    ['M4', '56', '218', 'Riser, sphere centre about 15 mm higher than M1–M3'],
    ['P1', '70', '73', 'Pod centre'], ['P2', '135', '152', 'Pod centre'], ['P3', '200', '76', 'Pod centre'], ['Yaw', '130', '130', 'Bearing centre'],
  ], [2, 2, 2, 6]),
  P('Axes: +X right along the near edge, +Y away along the left edge, +Z up out of the top face at level home. Origin (0, 0) at the near-left corner, operator at the near edge.'),
  H2('Cut list and hardware'),
  ...table(['Part (birch plywood, matte)', 'Size (mm)', 'Qty'], [
    ['B stationary base', '400 × 400 × 18', '1'], ['Y rotating deck', '260 × 260 × 18', '1'], ['R roll layer', '260 × 260 × 18', '1'], ['T sensor plate', '260 × 260 × 18', '1'],
  ], [5, 3, 1]),
  P('Hardware: one turntable bearing with yaw stops and a zero latch or pin; four recess-mount book hinges (two per joint) that close face-to-face; side latches and adjustable 30° or 45° travel stops; three pod cradles with hard stops and retainers; four marker posts; edge handholds; flush-head fasteners.'),
  H2('Assemble and dry-run the jig'),
  ...steps([
    '**Centre the yaw bearing** at (200, 200) on B and (130, 130) on Y, measured from each board’s near-left corner. Transfer its real hole pattern. Fit a pointer, set yaw stops at ±30° and lock 0° with a latch outside the bearing race.',
    '**Fit roll along the near edge** (X axis), joining Y to R with hinges 65 and 195 mm from the left end. Test the folded hinge on scrap first. Recess the leaves and screw heads and keep the barrels outboard and aligned.',
    '**Fit pitch along the left edge** (Y axis), joining R to T with hinges 65 and 195 mm from the near end. Keep the two screw patterns clear of each other on R. Latch each joint shut at home and set the travel limiter.',
    '**Attach the payload.** Mark the axes. Fix M1–M4 to T, recess fasteners underneath, seat the pods against their stops and draw witness lines. Leave slack for leads.',
    '**Level and check.** Level B with both tilts closed and check for rocking. Corners sweep about 184 mm from the yaw centre, so allow room for barrels, handles and hands. Keep fingers clear of closing edges.',
  ]),
  P('Lock unused axes at home for single-axis motion. Choose a one-sided 30° or 45° stop during rehearsal. Both use a 0° → stop → 0° out-and-back. Record the chosen stop, actual angle and speed.'),
  H2('Approve the plate before scoring any take'),
  ...steps([
    '**Hardware.** At home, check every fastener and witness line. Test each pod and post by hand for play. Exercise the range about X, Y and Z at both tempos, return home and recheck the witness lines.',
    '**Home pose.** Return to home three times. It should sit level in roll and pitch, with yaw set by the stop, repeatable within **0.5°**. Record the method and result.',
    '**Marker geometry in Motive.** Through the loaded rehearsal, at least three non-collinear markers must reconstruct and `PLATE` must keep its identity. For each co-visible marker pair, the p95 of absolute distance change from its still-home median should be **≤1 mm**.',
    '**Radio and export.** Run `T00` with all three pods. A post, bracket or pod that moves after scoring starts is logged. New marker geometry needs a new asset. A remount or reboot needs a new calibration before comparisons resume.',
  ]),
  P('Photograph the top with a scale, the underside and retainers, and the plate closed at home. Save the photos in `setup/` with the plate ID, real dimensions, marker heights, pod IDs and any departures from this layout.'),
  H2('Optional pod-top spheres (0.75 in suction cups)'),
  P('These give an extra 3D position track for each pod top. M1–M4 remain the orientation reference.'),
  ...steps([
    'With the pods seated and the plate at home, press one sphere onto a flat, clean, dry spot on each pod top. Check switches, ports and sightlines. Photograph from above and the side. Map each to `P1_TOP`, `P2_TOP`, `P3_TOP`.',
    'In `T00`, check visibility, identity and adhesion during the X and Y turns. Rehearse the brisk reversals. Remove any sphere that blocks a plate marker or won’t stay seated, and record which tracks remain.',
    'Keep accepted spheres fixed through the series. Log any detach, reseat or shift with take and time. A moved cup interrupts that track. If the pod or mount also moved, recalibrate.',
  ]),

  H1('6. Qualify Motive at 120 Hz before any scored take'),
  P('The controls follow Motive 3.3. Record the installed version, camera models and count, and the wand and square models. The target is a calibrated 120 Hz reference with the original `.tak` and a pose and marker CSV for every take.'),
  H2('Session and cameras'),
  ...steps([
    'Create `plate_YYYYMMDD_s01` with `setup/` and `takes/`. Set it as the active recording folder in the Data pane. Use the checklist take IDs in both systems. Add `_R01`, `_R02` for repeats and log why.',
    'In Live mode, check that all tracking cameras are online, aimed and focused on the work area and reconstruct the plate at working height. Set **Camera Frame Rate = 120 Hz** in the Devices pane and record the actual rate.',
    'Remove stray markers and reflectors. Walk the plate through its positions with hands in place and check for blocked views and glare.',
  ]),
  H2('Calibration'),
  ...steps([
    '**Reuse** a documented calibration only if cameras, settings and volume still match and `T00` passes. Otherwise make a fresh one and keep the facility’s previous export.',
    '**Wand** with the plate out of view: New Calibration, confirm wand model and length, mask only persistent reflections, sweep the whole plate volume at several heights and angles. About 2,500–6,000 samples per camera is a starting range. Coverage and the reported quality decide.',
    '**Calculate** and review per-camera results. Aim for Excellent or Exceptional. Re-wand weak regions. Save a screenshot of the report.',
    '**Ground plane.** Level the square at the origin (short leg world +X, long leg +Z, +Y up) and Set Ground Plane. Note which way plate +X and +Y point at home and check plate +Z maps upward.',
    '**Save** as `CAL01`: File → Export Camera Calibration to `setup/optitrack_CAL01.cal`. Keep the setup fixed across the series. Any change gets a new ID and a repeat of `T00`.',
  ]),
  H2('The PLATE asset'),
  ...steps([
    'Seat the loaded plate at home. Select only the four plate markers M1–M4 and create a Rigid Body named `PLATE` in the Builder pane.',
    'Record the asset name, pivot and local axes at home. Do not change them. Rotate through the planned motions and check the body stays labeled and its orientation changes on each axis.',
    'File → Export Assets to `setup/` where available. If marker geometry changes, recreate the asset.',
    'If pod-top spheres are fitted, confirm they appear as separate points. Identify each by briefly shielding it, then label `P1_TOP`–`P3_TOP` on a copy in Edit mode. Keep the original take.',
  ]),
  H2('Export every take'),
  ...steps([
    'Keep the original `.tak`. If 3D data or the solve is missing, process a copy and document it.',
    'File → Export Tracking Data → CSV: first to last frame, capture rate (120 Hz), scale 1, meters, world coordinates, native axes, Quaternion rotation. Enable Header Information, Rigid Body Bones, Markers, and Misc. MoCap Data if available. Enable Unlabeled Markers if sphere tracks lack names.',
    'Keep solved constraint columns distinguishable from observed markers. An occluded marker can be blank while its constraint has a position.',
    'Save `optitrack.csv` in the take folder. Reopen it and check frame and time columns, units, rates, the `PLATE` XYZ and quaternion fields, observed markers and moving segments. Never gap-fill the original; label any filled copy.',
  ]),

  H1('7. Sync with three identical plate tilts: A, B and C'),
  ...steps([
    '**Same pitch every cue.** From level home with yaw and roll at zero, lift the **right edge** about plate Y to the temporary **10° mark**.',
    '**One tilt per second.** Raise in about 0.3 s, turn smoothly at the peak, lower to level in about 0.3 s, hold still for 0.4 s. Cue A is one tilt, B is two, C is three. Stay level after the last tilt until the next scheduled motion.',
    '**Align on the first peak.** In each saved stream, find the peak angular departure from the preceding level pose during the first tilt of each cue. Log one row per stream in `events.csv` with the same cue ID: the target time as `planned_s`, the Motive time or frame and the Mesquite pod or logger timestamp as `observed_time`, and the clock or stream name with pod ID.',
    '**Fit and check.** In evaluation takes, fit the clock map to the first peaks of **A and C**, then check the residual at the first peak of **B**. The pilot target is **≤10 ms**. Flag missing or ambiguous peaks.',
  ]),
  ...table(['Take', 'A', 'B', 'C'], [
    ['`T00`', '2.0 s', 'none', 'none'], ['`E01`–`E03`', '2.0 s', '50.0, 51.0 s', '103.0, 104.0, 105.0 s'],
  ], [2, 2, 3, 4]),
  small('Tilt start times. Peaks fall about 0.3 s later. At 300°/s, a 10 ms mismatch looks like about 3° of orientation error, so set the confirmatory tolerance from the smallest difference the study must resolve.'),

  H1('8. Protect one boot, one calibration, one evaluation and the static hold'),
  ...table(['Priority', 'Takes', 'Length per take', 'Why it matters'], [
    ['**Required preflight**', 'Setup and `T00`', '20 s', 'Continue only after the saved export shows a moving plate, all three pod logs read, and cue A appears in both systems.'],
    ['**Required core**', 'One passing final boot, `C01`, `E01`', 'boot, 55 s, 110 s', 'One paired horizontal and multi-axis comparison on the shared holdout. A feasibility result from one take.'],
    ['**Required drift**', '`S01`', '620 s', 'Stationary drift from a full 600 s untouched hold.'],
    ['High', '`B02`, `B03`, `C02`, `E02`', 'boot, 55 s, 110 s', 'Three boots give a first boot-variation estimate. All boots come **before** calibration.'],
    ['Nice to have', '`E03`; pod-top sphere tracks', '110 s', 'A third evaluation for repeatability. If `E01` or `E02` failed, retake it first.'],
    ['Optional', '`H01`–`H04` if the hinge is ready', '44 s each', 'Two trials per hinge condition for joint composition.'],
  ], [2, 3, 2, 5]),
  H3('If time is short'),
  P('Stop starting new takes 15 minutes before the booking ends. Protect one valid boot → `C01` → `E01`, and a 15-minute block for `S01` and its check. Decide how many boots to record before starting `C01`. Fix and repeat any failed required take before optional work. Log every skipped or shortened take and the comparison left pending.'),

  H1('9. Take scripts, in recording order'),
  P('The cue caller reads from the two-page cue sheet in Appendix A, printed one copy per take. Page 1 has `T00` and `E01`–`E03`. Page 2 has the boot, calibration, static and hinge takes. The scripts below match it.'),
  H3('For every take'),
  ...steps([
    'Enter the take ID in both systems, start both recordings and confirm both are writing. Then call timer zero.',
    'Log actual cue and block boundaries and any deviation.',
    'Stop both recordings, check both files exist and hold data, and enter paths and outcome in the manifest.',
    'Keep the mounts and build fixed from `C01` through `S01`. If a pod reboots or a mount shifts, log it and calibrate again on the new boot or geometry before continuing.',
  ]),
  H2('T00 test capture, 20 s'),
  P('Hold level 0–2 s. Cue A: start the tilt at 2.0 s, peak near 2.3 s, level by 2.6 s, hold to 5 s. Turn about X and return at 5–11 s, then about Y and return at 11–17 s. Hold home to 20 s. Export and reopen it. **Pass** only if the `PLATE` orientation changes on playback and in the quaternion columns (a sign flip alone is the same orientation), measured markers move, all three pod streams are readable and cue A shows in both systems. Fix and repeat otherwise.'),
  H2('B01, B02, B03 cold boots'),
  P('Seat the plate at home with all pods off. Start recording and wait 5 s. Power on P1, P2, P3 in that order and log each power-on time and first valid packet. Hold still for 20 s after the last pod reports. If a pod has no valid sample 60 s after power-on, stop and save the attempt with the failed pod noted. Finish all boot repetitions now. Calibration and evaluation use the final passing boot.'),
  H2('C01, C02 calibration, 55 s each'),
  ...image('tl-calibration.png', 6.5, 'Calibration take at true time scale: motion, sync cues, nested fit windows and the reference-transform segment.'),
  P('Hold home 0–3 s, cue A at 3–6 s. At **6–30 s**, reverse about the marked horizontal X axis: alternate a 2 s slow and a 1 s brisk out-and-back, each starting and ending at home. On the one-sided jig use the chosen 30° or 45° stop for all eight pairs. Hand-guided, alternate sides at about ±30°. Keep the setup the same in both takes and record range and speed. Cue B at 30–34 s. Mixed X/Y/Z turns at **34–48 s** for the fixed reference transform. Cue C at 48–52 s, hold home to 55 s.'),
  H2('E01, E02, E03 evaluation, 110 s each'),
  ...image('tl-evaluation.png', 6.5, 'Evaluation take at true time scale. Amber: sync cues with tilt peaks marked. Blue: fit windows. Red: holdouts, each after a 1 s gap.'),
  ...table(['Time', 'Call and action'], [
    ['0–2 s', 'Hold home.'],
    ['2–5 s', '**Cue A, one tilt.** Start 2.0 s, peak near 2.3 s, level by 2.6 s, hold level to 5 s.'],
    ['5–8 s', 'Settle.'],
    ['8–14 s', 'Steady-turn control: one smooth, one-way turn about Z.'],
    ['14–18 s', 'Return home and settle.'],
    ['18–42 s', '**Timing block.** Z reversals between marked endpoints, about ±30°, alternating 2 s slow and 1 s brisk out-and-backs. Fit windows 18–30 s (lead), 18–24 s and 18–42 s. Fit the clock offset only, with heading and mount frozen from `C01`/`C02`.'],
    ['42–47 s', 'Keep reversing. 42–43 s is a gap, **43–47 s is the timing holdout**.'],
    ['47–50 s', 'Settle.'],
    ['50–54 s', '**Cue B, two tilts.** Start 50.0 and 51.0 s, peaks near 50.3 and 51.3 s. Level from 51.6 s.'],
    ['54–58 s', 'Settle.'],
    ['58–82 s', '**Multi-axis turns.** Six-second blocks starting at 58, 64, 70 and 76 s, two seconds each for X, Y, Z. Blocks 1 and 3: turn and return over the full 2 s. Blocks 2 and 4: turn and return briskly in 1 s, then hold 1 s. Fit windows 58–70 s (lead), 58–64 s and 58–82 s.'],
    ['82–87 s', 'Keep going. 82–83 s is a gap, **83–87 s is the multi-axis holdout** for every spatial fit.'],
    ['87–91 s', 'Settle.'],
    ['91–103 s', 'Speed checks: brisk out-and-back turns on X at 91–95 s, Y at 95–99 s and Z from 99 s. Finish Z by 102.5 s and hold level.'],
    ['103–106 s', '**Cue C, three tilts.** Start 103.0, 104.0 and 105.0 s, peaks near 103.3, 104.3 and 105.3 s. Level from 105.6 s.'],
    ['106–110 s', 'Hold still. Stop and save both recordings.'],
  ], [2, 10], { shadeRow: r => /Cue/.test(r[1]) }),
  small('Times are cue targets. In `events.csv`, mark the actual fit-window and holdout boundaries and any missed cues. Measure turn speeds from the optical trace. Before repeating, check `E01` for both holdouts and all three cues on both streams.'),
  H2('S01 static drift, 620 s'),
  P('Hold home 0–5 s. Cue A and settle at 5–10 s. **Do not touch the plate from 10 to 610 s.** Cue C at 610–615 s, hold to 620 s. If the hold is interrupted, keep the take and record its actual length.'),
  H2('H01–H04 hinge, 44 s each, optional'),
  P('Give each segment its own labeled rigid body and pod. `H01`/`H02`: base fixed, move the hinge. `H03`/`H04`: hinge locked, move the whole assembly, so the joint angle should stay constant. Hold 0–2 s, cue A at 2–5 s, move slowly 5–20 s, cue B at 20–24 s, move briskly 24–36 s, cue C at 36–40 s, settle to 44 s. During cues, tilt only the part that condition allows to move.'),

  H1('10. Freeze every fit, then score all of them on the same fresh samples'),
  ...table(['Candidate', 'Fits', 'Lead window', 'Comparisons', 'Fitted in', 'Scored on'], [
    ['**Horizontal X reversals**', 'heading + mount', '6–18 s', '6–12, 6–30 s', '`C01`, `C02`', '83–87 s in each of `E01`–`E03`'],
    ['**Multi-axis**', 'heading + mount', '58–70 s', '58–64, 58–82 s', 'each evaluation take', '83–87 s of the same take'],
    ['**Reference transform**', 'fixed optical-to-pod', '34–48 s', 'none', '`C01`, `C02`', '83–87 s in each evaluation take'],
    ['**Vertical Z reversals**', 'clock offset only', '18–30 s', '18–24, 18–42 s', 'each evaluation take', '43–47 s of the same take'],
  ], [3, 2, 2, 2, 2, 3]),
  ...bullets([
    'Fit separately for each pod, take and window, and freeze the fit before scoring.',
    'Use one clock alignment for all spatial fits scored on an evaluation take.',
    'For each pod, compare candidates on the same fresh Mesquite sample IDs that have usable OptiTrack poses.',
    'Report geodesic orientation RMSE, 95th-percentile angular error, sample count and coverage per pod. State the comparison frame and alignment.',
    'Record fit and holdout take IDs and the time between them, so drift can be weighed when comparing earlier horizontal fits with in-take fits.',
    'Vertical reversals constrain timing but leave the heading–mount split ambiguous, so they are never used for spatial calibration.',
  ]),

  H1('11. Save the native files for every take, including failures'),
  ...table(['Where', 'File', 'Contents'], [
    ['Session', '`session_notes.md`', 'Session ID, operators, time zone, cameras and calibration settings, build IDs, pod and mount map, setup changes, timestamp meanings, sync mode.'],
    ['Session', '`capture_manifest.csv`', 'One row per take, including failed and repeat takes, pointing to the actual filenames.'],
    ['`setup/`', '`rig_photo.jpg`', 'Plate axes, pod locations, marker layout and home pose. A separate hinge photo if used.'],
    ['`setup/`', 'Motive calibration and asset export', 'Native extensions, named by calibration ID. Any Mesquite calibration JSON and when it was applied.'],
    ['Each take', '`optitrack.tak`', 'The original Motive take. Record any different name in the manifest.'],
    ['Each take', '`optitrack.csv`', 'Full frame range, header on, meters, scale 1, native axes, `PLATE` position and quaternion, observed markers and sphere tracks.'],
    ['Each take', '`mesquite_serial_raw.bin`', 'Raw serial data for the whole take in its native format.'],
    ['Each take', '`events.csv`', 'Planned cues, observed times, stream or clock, and notes on power cycles, alignment changes and dropouts.'],
    ['When available', '`mesquite_pods.csv`, `mesquite_browser.csv`, `mesquite.bvh`', 'Decoded pod quaternions with sequence numbers and timestamps, browser pose timestamps, native BVH.'],
    ['When available', '`mesquite_imu.csv`, `sync_edges.csv`', 'Raw gyro and accelerometer, and hardware sync timestamps, with units and clock meanings.'],
  ], [2, 3, 6]),
  P('For each Mesquite timestamp, record whether it marks acquisition, transmission, arrival or render. Check whether extra logging changes packet delivery. Save later decodes separately under analysis.'),
  P('**Manifest header**'),
  P('`take_id,condition,attempt,status,calibration_id,optitrack_tak,optitrack_csv,mesquite_raw,mesquite_pods,mesquite_browser,mesquite_bvh,mesquite_imu,sync_edges,events,notes`', { run: { size: 18 } }),
  P('**Events header**'),
  P('`event_id,planned_s,observed_time,clock_or_stream,notes`', { run: { size: 18 } }),

  H1('12. Check the files before anything is taken down'),
  ...table(['Target', 'Check'], [
    ['**≤0.5°**', 'Home pose repeatability over three reseats'],
    ['**≤1 mm**', 'p95 marker-pair distance change'],
    ['**≥95%**', 'Usable optical frames per scored block (456 of 480 for 4 s at 120 Hz)'],
    ['**≤10 ms**', 'Held-out sync residual at cue B'],
    ['**600 s**', 'Untouched hold in `S01`'],
  ], [2, 8]),
  small('A usable frame has a valid `PLATE` pose and at least three measured, non-collinear plate markers (M1–M4). Use the actual block length and frame rate for the denominator.'),
  ...steps([
    'Mark every attempted take in the manifest, including repeats, shortened runs and failures. Record planned skips in the session notes. Match take, pod, build and calibration IDs to saved files.',
    'Reopen the `.tak`, the CSV and the raw Mesquite log of at least one passing evaluation take. Check the optical pose moves, the 43–47 s and 83–87 s holdouts are anchored and meet the coverage target, and the 6, 12 and 24 s boundaries are recorded for each calibration take used.',
    'Find the first peaks of A, B and C in both streams of each scored evaluation take. If the B residual exceeds 10 ms or can’t be checked in the lab, flag the timing status, keep the data, and repeat if the cause can be fixed while the setup is up.',
    'Reopen `S01` and confirm the full 600 s hold. If hinge takes were captured, check both rigid bodies in one take per condition. Log missing files or unverified fields.',
    'Copy the session to lab storage. Check file counts and sizes, and open one copied native take with its paired Mesquite log before packing up.',
  ]),
  P('Motive operator initials: ____________        Mesquite operator initials: ____________'),

  H1('13. After the pilot: measure the ranges, rerun the sweep, freeze the protocol'),
  H2('Report'),
  ...bullets([
    'Per-pod RMSE, p95, sample count and coverage for every candidate and window, by take, pod and boot',
    'Initial heading across boots and drift in °/min',
    'Held-out sync residual and the fitted clock rate',
    'Packet loss, held samples and sample age',
    'Pod, browser and BVH streams compared over the same windows, where logs allow',
    'Pod-top sphere displacement in mm relative to the opening still interval, with usable coverage. Cup slip, mount movement and optical error can each cause a change, so read it with the hardware notes.',
  ]),
  H2('Then'),
  ...steps([
    'Replace the assumed timing, loss, drift and optical ranges in the simulation with measured ones. Keep anything unmeasured labeled as an assumption.',
    'Rerun the Sol sweep with those ranges.',
    'Choose the shortest calibration motion and window that recovers heading, mount and offset within predefined tolerances.',
    'Freeze the motion sequence, windows and scoring rules, set the agreement margin, then collect fresh OptiTrack takes for the confirmatory comparison.',
    'Share the calibration data with Danyal for `ml_mesquite`, and tell him about any firmware or build change.',
  ]),
  small('Compiled from the project’s lab checklist, pilot protocol, plate build guide, OptiTrack setup guide, cue sheet, jig plans and the Sol run records for jobs 3417548 and 3417879, in `analysis/rigid-plate/`. Where this document and those files differ, the files are current.'),

  brk(),
  H1('Appendix A. Cue sheet'),
  P('Take ID: ________________________        Caller: ________________________'),
  ...table(null, [
    ['**Before zero**', 'Enter the same take ID. Confirm Motive and Mesquite are writing. Call zero.'],
    ['**Every tilt**', 'From level, lift the right edge about Y to 10° in 0.3 s. Lower in 0.3 s. Hold level for 0.4 s. Keep yaw and roll at zero.'],
  ], [2, 8]),
  H2('T00 · test capture (20 s)'),
  ...table(['Timer (s)', 'Call out', 'Plate motion'], [
    ['0–2', 'Hold home', 'Hold the plate level.'],
    ['2–5', 'A. One tilt', 'Start 2.0 s, peak 2.3 s, level by 2.6 s. Hold to 5 s.'],
    ['5–11', 'X turn and back', 'Turn about X and return to home.'],
    ['11–17', 'Y turn and back', 'Turn about Y and return to home.'],
    ['17–20', 'Hold. Then stop', 'Hold level. At 20 s, stop and save both.'],
  ], [2, 3, 7], { boldCol: 1, shadeRow: r => /tilt/i.test(r[1]) }),
  H2('E01–E03 · the same 110 s script for each take'),
  ...table(['Timer (s)', 'Call out', 'Plate motion'], [
    ['0–2', 'Hold home', 'Hold the plate level.'],
    ['2–5', 'A. One tilt', 'Start 2.0 s, peak 2.3 s, level by 2.6 s. Hold to 5 s.'],
    ['5–8', 'Settle', 'Stay at home.'],
    ['8–14', 'Steady Z turn', 'One smooth turn about Z in a single direction at a comfortable pace.'],
    ['14–18', 'Home and settle', 'Return to home and hold.'],
    ['18–42', 'Z reversals', 'About ±30°. Repeat 2 s slow out-and-back, then 1 s brisk out-and-back.'],
    ['42–47', 'Keep reversing', 'Continue Z. Gap 42–43 s. Timing holdout 43–47 s.'],
    ['47–50', 'Settle', 'Stay at level home before B.'],
    ['50–54', 'B. Two tilts', 'Start 50.0 and 51.0 s. Peaks 50.3 and 51.3 s. Level by 51.6 s. Hold to 54 s.'],
    ['54–58', 'Settle', 'Stay at home.'],
    ['58–82', 'X, Y, Z. Repeat', 'Block starts at 58, 64, 70 and 76 s. Use 2 s per axis. In blocks 1 and 3 turn slowly. In blocks 2 and 4 turn and return in 1 s, then hold 1 s per axis.'],
    ['82–87', 'Keep going', 'Continue X/Y/Z. Gap 82–83 s. Multi-axis holdout 83–87 s.'],
    ['87–91', 'Settle', 'Stay at home.'],
    ['91–103', 'Brisk X, Y, Z', 'X 91–95 s, Y 95–99 s, Z from 99 s. Finish Z by 102.5 s and hold level.'],
    ['103–106', 'C. Three tilts', 'Start 103.0, 104.0, 105.0 s. Peaks 103.3, 104.3, 105.3 s. Level by 105.6 s.'],
    ['106–110', 'Hold. Then stop', 'Hold level. At 110 s, stop and save both.'],
  ], [2, 3, 7], { boldCol: 1, shadeRow: r => /tilt/i.test(r[1]) }),
  P('**Preflight before scored takes.** Reopen `T00`. Check moving `PLATE` and markers, three pods, and A in both logs.', { run: { size: 20 } }),
  P('**Sync landmarks.** Log the first tilt peaks in `events.csv`. Match A and C for alignment and check B.', { run: { size: 20 } }),
  brk(),
  H2('Cue sheet, page 2: boots, calibration, static, hinge'),
  P('Take ID: ________________________        Caller: ________________________'),
  ...table(null, [
    ['**Order**', '`B01`–`B03`, then `C01`/`C02` on the final boot, `E01`–`E03` (page 1), `S01`. Hinge last.'],
    ['**Every tilt**', 'As on page 1. The first tilt starts at the start of the cue window, the next 1 s later.'],
  ], [2, 8]),
  H3('B01–B03 · cold boots (length varies)'),
  ...table(['Timer (s)', 'Call out', 'Plate motion'], [
    ['0–5', 'Pods off. Wait', 'Plate seated at home. All pods off. Recording already running.'],
    ['5', 'Power P1', 'Switch on P1. Log the power-on time and its first valid packet.'],
    ['next', 'Power P2, then P3', 'In order. Log each power-on time and first valid packet.'],
    ['+20', 'Hold. Then stop', 'Hold still 20 s after the last pod reports. Stop and save both.'],
    ['60 s rule', 'Pod silent? Stop', 'No valid sample 60 s after power-on: stop, save, note the pod.'],
  ], [2, 3, 7], { boldCol: 1 }),
  H3('C01, C02 · calibration (55 s)'),
  ...table(['Timer (s)', 'Call out', 'Plate motion'], [
    ['0–3', 'Hold home', 'Hold the plate level.'],
    ['3–6', 'A. One tilt', 'Start 3.0 s, peak 3.3 s, level by 3.6 s. Hold to 6 s.'],
    ['6–30', 'X reversals', 'About X, 8 pairs from 6 s: 2 s slow, then 1 s brisk out-and-back. Jig: chosen 30° or 45° stop. By hand: alternate sides, ±30°.'],
    ['30–34', 'B. Two tilts', 'Start 30.0 and 31.0 s. Level by 31.6 s. Hold to 34 s.'],
    ['34–48', 'Mixed X, Y, Z', 'Turn about X, Y and Z and return home. Keep markers visible.'],
    ['48–52', 'C. Three tilts', 'Start 48.0, 49.0, 50.0 s. Level by 50.6 s. Hold to 52 s.'],
    ['52–55', 'Hold. Then stop', 'Hold home. At 55 s, stop and save both.'],
  ], [2, 3, 7], { boldCol: 1, shadeRow: r => /tilt/i.test(r[1]) }),
  H3('S01 · static drift (620 s)'),
  ...table(['Timer (s)', 'Call out', 'Plate motion'], [
    ['0–5', 'Hold home', 'Hold the plate level.'],
    ['5–10', 'A. One tilt', 'Start 5.0 s, level by 5.6 s. Settle to 10 s.'],
    ['10–610', 'Hands off', 'No one touches the plate or bench. Log any disturbance and its time.'],
    ['610–615', 'C. Three tilts', 'Start 610.0, 611.0, 612.0 s. Level by 612.6 s. Hold to 615 s.'],
    ['615–620', 'Hold. Then stop', 'Hold level. At 620 s, stop and save both.'],
  ], [2, 3, 7], { boldCol: 1, shadeRow: r => /tilt/i.test(r[1]) }),
  H3('H01–H04 · hinge (44 s, optional)'),
  ...table(['Timer (s)', 'Call out', 'Plate motion'], [
    ['0–2', 'Hold home', 'Hold still. H01/H02: base fixed, move the hinge. H03/H04: hinge locked, move the assembly.'],
    ['2–5', 'A. One tilt', 'Start 2.0 s. Tilt only the part this condition allows to move.'],
    ['5–20', 'Slow motion', 'Move slowly through the range.'],
    ['20–24', 'B. Two tilts', 'Start 20.0 and 21.0 s. Level by 21.6 s.'],
    ['24–36', 'Brisk motion', 'Move briskly through the range.'],
    ['36–40', 'C. Three tilts', 'Start 36.0, 37.0, 38.0 s. Level by 38.6 s.'],
    ['40–44', 'Settle. Then stop', 'Hold still. At 44 s, stop and save both.'],
  ], [2, 3, 7], { boldCol: 1, shadeRow: r => /tilt/i.test(r[1]) }),

  brk(),
  H1('Appendix B. Jig plans'),
  small('Prototype layout. Use the stated dimensions and transfer the actual hardware hole patterns.'),
  ...image('jig-sheet-1.png', 6.5, 'Sheet 1 of 3: square top plate and marker layout.'),
  ...image('jig-sheet-2.png', 6.5, 'Sheet 2 of 3: flush stack and hinge assembly.'),
  ...image('jig-sheet-3.png', 6.5, 'Sheet 3 of 3: cut list and build sequence.'),
];

const heading = (size, before, after) => ({ run: { font: FONT, size, bold: true, color: '14110F' }, paragraph: { spacing: { before, after }, keepNext: true, keepLines: true } });
const doc = new Document({
  creator: 'Mesquite benchmarking project',
  title: 'Rigid-plate pilot: Mesquite against OptiTrack',
  description: 'Protocol for the OptiTrack–Mesquite rigid-plate pilot session',
  features: { updateFields: true },
  styles: {
    default: { document: { run: { font: FONT, size: 22 }, paragraph: { spacing: { line: 276 } } } },
    paragraphStyles: [
      { id: 'Title', name: 'Title', basedOn: 'Normal', next: 'Normal', run: { font: FONT, size: 44, bold: true, color: '14110F' }, paragraph: { spacing: { before: 0, after: 200 }, keepNext: true } },
      { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true, ...heading(30, 360, 140), paragraph: { spacing: { before: 360, after: 140 }, keepNext: true, keepLines: true, outlineLevel: 0, border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: BLUE, space: 4 } } } },
      { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true, ...heading(25, 260, 100), paragraph: { spacing: { before: 260, after: 100 }, keepNext: true, keepLines: true, outlineLevel: 1 } },
      { id: 'Heading3', name: 'Heading 3', basedOn: 'Normal', next: 'Normal', quickFormat: true, ...heading(22, 200, 80), paragraph: { spacing: { before: 200, after: 80 }, keepNext: true, keepLines: true, outlineLevel: 2 } },
    ],
  },
  numbering: {
    config: [
      { reference: 'bul', levels: [{ level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 270 } } } }] },
      { reference: 'num', levels: [{ level: 0, format: LevelFormat.DECIMAL, text: '%1.', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 360 } } } }] },
    ],
  },
  sections: [{
    properties: { page: { size: { width: 12240, height: 15840 }, margin: { top: 1440, bottom: 1440, left: 1440, right: 1440 } } },
    headers: { default: new Header({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: [new TextRun({ text: 'Rigid-plate pilot protocol · proposed', size: 16, color: MUTE })] })] }) },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ children: ['Page ', PageNumber.CURRENT, ' of ', PageNumber.TOTAL_PAGES], size: 16, color: MUTE })] })] }) },
    children: body,
  }],
});

Packer.toBuffer(doc).then(buf => { fs.writeFileSync(OUT, buf); console.log('wrote', OUT, buf.length); });
