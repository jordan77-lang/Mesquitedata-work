# Build and qualify the rigid test plate

Use one plate to carry **three Mesquite pods and one independent OptiTrack marker cluster**.
It must behave as one rigid object during slow and brisk reversals, controlled turns about
each axis, cold boots, and a 10-minute static hold. Reuse an existing plate if it passes the
checks below. Build this version if the existing fixture cannot keep the pods and markers
fixed, visible, and repeatable. These dimensions and tolerances are proposed pilot targets.

## Turntable and two-hinge jig

Use the [dimensioned jig plans](MESQUITE_JIG_PLANS.pdf) for the square, hand-operated prototype.
Cut three **260 × 260 × 18 mm** moving layers and one **400 × 400 × 18 mm** stationary base.
Center the yaw bearing at (200, 200) mm on the base and (130, 130) mm on the rotating deck,
using the near-left corner of each board as its origin. Use the X-axis roll joint at the near
edge and the Y-axis pitch joint at the left edge. Place two hinges at 65 and 195 mm along
each edge and transfer the actual hole patterns.

Recess the leaves and screw heads into the mating faces. Keep the barrels just outside the
edges so the panels can meet face-to-face at level home. Set mortise depth with the actual
folded hinges on scrap. On the middle board, lay out both screw patterns so they clear each
other and keep all fasteners clear of the closing faces. Level the base with both joints shut
and check for rocking. Use side latches to hold zero and stops or limit straps for upward travel.
[Mortising box hinges](https://www.woodmagazine.com/woodworking-how-to/doors-drawers/mortising-perfect-fit-box-hinges)

Lock unused axes at the level home position for single-axis motions. Select a one-sided
30° or 45° tilt stop during rehearsal. Both use a 0° → selected angle → 0° out-and-back.
Check stops, hardware clearance, cup seating, and marker visibility before scoring.
Record the chosen setup, actual angle, and speed. Rehearse the full multi-axis sequence.

## 1. Select parts and check fit

- One flat **260 × 260 × 18 mm** sheet of birch plywood for the sensor plate with a matte, nonreflective finish.
  Round or deburr the edges. A different rigid sheet is acceptable if it passes the same checks.
- Three hard-backed pod cradles or screw-mounted brackets. Each needs a positive stop and a
  mechanical retainer that prevents the enclosure from rotating or sliding. Measure the three
  actual enclosures, switches, ports, and mounting features before drilling. Use their intended
  mount points or a shaped cradle. Keep power access and antennas clear.
- Four matching passive retroreflective spheres on short, secure posts. Use the lab’s
  camera-appropriate marker size and log the diameter. Use a spare sphere and post if available.
- Two matte edge handholds or equivalent grips, with hands outside marker sightlines.
  Keep the closing faces flat. Use flush fasteners on the underside of the sensor plate.
  For hand-guided use, use a stable, keyed home cradle that returns the plate to the same pose.

## 2. Lay out the plate

View the marked square from above with the operator at the near edge. Mark the near-left
corner as the layout origin. Mark **+X** right along the near edge, **+Y** away along the
left edge, and **+Z** out of the top face. At level home **+Z points up**. Mark the yaw-zero
position on the base or the matching orientation on the home cradle.

| Item | X from origin (mm) | Y from origin (mm) | Placement |
|---|---:|---:|---|
| M1 | 20 | 20 | Standard post |
| M2 | 234 | 26 | Standard post |
| M3 | 218 | 230 | Standard post |
| M4 | 56 | 218 | Short rigid riser, sphere center about 15 mm higher than M1–M3 |
| P1 | 70 | 73 | Nominal pod center |
| P2 | 135 | 152 | Nominal pod center |
| P3 | 200 | 76 | Nominal pod center |

1. Mark the marker centers in plan view. Keep the wide asymmetric pattern. Set M1–M3
   to the same nominal sphere-center height and record all four actual heights above
   the top face. Keep the posts short enough that they cannot wobble.
2. Dry-fit the pods, grips, cradle, and markers. Leave room for the operator’s hands,
   cables, ports, and batteries. Adjust pod centers for the measured footprints. If
   a pod or hand hides a marker in the working range, move the marker or grip before
   creating the Motive asset, then measure and record the new layout.
3. Fit the hardware. Seat the pods against their hard stops and mark the enclosure
   orientation and bracket position with witness lines. Mark P1/P2/P3 on the plate
   and log the actual radio or device ID for each position. Label M1–M4 beside their
   posts. Verify the operator can reach all power switches without reseating the pods.
4. Photograph the top with dimensions or a scale, the underside and retention hardware,
   and the plate closed at level home in the jig or seated in its cradle. Save the photos under `setup/`. Record the plate ID,
   actual material and dimensions, X/Y/Z convention, marker-center coordinates including
   height, post configuration, pod positions and orientations, and any departures from
   this layout in `session_notes.md`.

## Mount the existing pod-top markers if they pass preflight

The existing suction-cup spheres are nominally **0.75 in (19.05 mm) in diameter**. Use them
as auxiliary position tracks for the top of each pod. The fixed M1–M4 cluster provides
the `PLATE` orientation reference.

1. With the pods seated in their cradles and the plate at home, suction one sphere directly to
   a flat, clean, dry area on top of each enclosure. Check switch, port and marker visibility.
   Photograph the sphere positions from above and from the side. Record nominal or measured
   diameter and map each sphere to `P1_TOP`, `P2_TOP`, or `P3_TOP`.
2. During `T00` check sphere visibility, identity, and adhesion during the X and Y turns.
   Recheck the cup contact and the pod witness lines when the plate returns home. Rehearse the
   planned brisk reversals before the scored series. If a sphere blocks a plate marker or
   will not stay seated, remove that sphere before scored takes and record which position
   tracks are available.
3. Keep the accepted attachments fixed through the series. Log any detach, reseat, or shift
   with its take and time. If a cup moves, treat the affected auxiliary trajectory as
   interrupted. If the pod or plate mount also moves, follow the main calibration recovery
   steps below.

## 3. Approve the plate before scoring a take

1. **Check hardware.** In the home position, check every fastener and witness line.
   Support the plate or latch the jig at home and gently test each pod and post by hand.
   Check for play. Exercise the selected range about X/Y/Z at both tempos and return
   the plate to home. Recheck the witness lines.
2. **Check the home pose.** Return to the home stops or reseat the plate three times. Verify that it sits level
   in roll and pitch, with yaw set by the keyed stop. Aim for repeatability within
   **0.5°** by comparing settled OptiTrack poses or measuring with a suitable instrument.
   Record the method and observed repeatability.
3. **Check marker geometry in Motive.** Start with all four observed markers.
   In the loaded rehearsal, verify that at least three non-collinear physical markers
   can be reconstructed through the working motion and that `PLATE` keeps its identity.
   For a pair of measured markers, track the distance between them at home and through
   the motion. As a pilot target, aim for the 95th percentile of the absolute
   distance change to be **≤1 mm** for each co-visible pair, relative to its median
   during the still home segment. Use measured marker points. If this check fails,
   inspect the hardware, labeling, and camera geometry before attributing movement
   to the plate. [Motive rigid-body tracking](https://docs.optitrack.com/v3.3/motive/rigid-body-tracking)
4. **Check radio and export.** Run `T00` with all three pods installed. Confirm readable
   streams for all three, a changing optical orientation about X and Y, and the same
   cue in both recordings. If any post, bracket, or pod moves after scoring starts,
   log it. A new marker geometry requires a new asset definition. A remount or reboot
   requires calibration for the resulting geometry or boot before resuming comparisons.

Use the [OptiTrack setup procedure](OPTITRACK_SETUP.md) for the optical checks and the [lab checklist](LAB_CHECKLIST.md) to run `T00`.
