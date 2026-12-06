# Minivac: side brush bench test

**Nothing here has been printed or tested yet.** The pieces exist in CAD only and have been checked
against their own design numbers (see "What has been checked" at the end). Every result below is still
to be measured.

A printed side brush, its adapter onto an N20 gearmotor, and a sled that carries the two along a
wall by hand. The test is meant to settle the brush's tip circle, its arm stiffness and its speed
before a brush is drawn into the body.

The 3MF files are in `prints/fit-tests/`; `cad/out/side_brush/` holds `<name>.step`, pictures
(`<name>.png`, `_top.png`, `_bottom.png`; for each sled `_assembly.png` and `_section.png`) and
`readback.txt`, the report of the checks. Every piece lies on Z = 0 the way it prints: do not rotate it in
the slicer. None needs supports.

To rebuild after a change: `python3 cad/side_brush.py` (about 6 minutes; `--only side_brush_d59`
builds one piece). The parameters are at the top of `cad/coupon_parts/side_brush.py`. The D bore, the
insert hole, the motor pocket and the screw come from `cad/layout.py`, so a fit corrected there after
step 0 reaches these pieces when they are rebuilt.

## The pieces

| Piece | Material | Size as printed, mm | Volume, cm³ |
|---|---|---|---|
| `side_brush_d54` | TPU 95A | 53.0 × 53.3 × 15 | 2.52 |
| `side_brush_d59` | TPU 95A | 57.8 × 58.3 × 15 | 2.57 |
| `side_brush_d66` | TPU 95A | 64.5 × 65.2 × 15 | 2.63 |
| `side_brush_d59_w16` | TPU 95A | 57.9 × 58.3 × 15 | 2.69 |
| `side_brush_adapter` | PETG | 8.1 × 7.0 × 17.7 | 0.55 |
| `side_brush_sled_d54` | PETG | 82.6 × 88.8 × 38.6 | 32.0 |
| `side_brush_sled_d59` | PETG | 85.4 × 93.8 × 39.2 | 34.1 |
| `side_brush_sled_d66` | PETG | 89.0 × 100.8 × 40.1 | 37.2 |

**Brush.** Nine arms on an 18 mm hub. The number in the name is the tip circle's diameter. Each arm is
1.2 mm wide (1.6 mm in `_w16`) and 2.0 mm tall where it leaves the hub, tapering to 1.2 mm at the tip.
It is swept back 25° at the root, so each tip trails its root by about 17 to 18°. The brush turns
counter-clockwise seen from above, as a brush on the robot's right side does.

The hub's top is a smooth cone ending in a skirt ring, 1.2 mm thick and 3 mm tall. The skirt runs in a
groove in the sled, with 0.5 mm gaps all round, so that hair wound on the hub cannot reach the shaft.
The hub has a 7 mm hexagonal bore (across flats) with a snap bead 0.3 mm high near its top, so that the
brush pushes onto the adapter and pulls off by hand. The floor side is flat. It carries a countersunk
M3 hole, used only by the screw fallback below.

**Adapter.** The outside is the 7 mm hexagon, with a 0.4 mm groove for the brush's bead; the hexagon in
the brush is the same size, line to line. The upper end has the D bore for the motor's 3 mm D shaft:
the wheels' bore from `cad/layout.py` (`BORE_D` 2.9, flat 0.95 from the axis, 8.2 long), which
`coupon_bores` grades. A shaft of 10 mm bottoms on the plug at the bore's floor. The lower end has a
hole for an M3 heat-set insert (`INSERT_D` 4.2 × 8), used only by the screw fallback.

**Sled.** It holds one N20 upright, shaft down, in a pocket 12.2 × 10.3 mm, the same clearances as the
roll motor's pocket and the drive motor's cradle. The gearbox face rests on a 1.2 mm ledge. The motor
axis leans 6.8° towards the front right (`TILT`). This puts the tips on the low side 1.5 mm into the
floor (`PRELOAD`) while the arms, printed flat, stay straight.

- The plate stands on three legs with low skids.
- The right edge is a straight fence with two pads that stand 2 mm proud of it (`WALL_GAP`). With the
  pads against a wall, the fence runs 2 mm from the wall and the tips reach 3 mm past the wall's face
  (`REACH`).
- V notches in the front and rear edges mark the intake line: where the roll's intake edge would be,
  9.5 mm inboard of the brush circle's inner edge (`INTAKE_IN`).
- A 4 mm hole in the front right corner takes a pulling string.
- The block under the plate carries the groove for the brush's skirt.

`TILT` 0 also builds, but then the brush lies flat on the floor with no preload.

| Brush | Axis meets the brush's floor face at | Tips past the wall | Intake line from the wall |
|---|---|---|---|
| 54 | 1.70 mm above the floor | 3.0 mm | 60.3 mm |
| 59 | 1.99 mm | 3.0 mm | 65.3 mm |
| 66 | 2.41 mm | 3.0 mm | 72.3 mm |

The skids run on three strips of floor parallel to the wall:

- The front right and rear right skids run 2 to 8 mm from the wall. The front right one runs ahead of
  the brush.
- The rear left skid runs 20 to 26 mm inboard of the intake line (`LEFT_LEG_IN`).

Debris lying in those strips is pushed along by a skid rather than by the brush (see test (a)).

## Printing

| Piece | Material | On the bed | Supports | Notes |
|---|---|---|---|---|
| Brushes | TPU 95A | Floor side down, as in the 3MF | None | Line width 0.4 mm and layer 0.2 mm. In the slicer's preview, each arm must be whole lines along its length, three across a 1.2 mm arm and four across a 1.6 mm one, with no gap fill. Use 100 % infill (the brush is under 3 cm³). Print slowly, as usual for TPU. |
| Adapter | PETG | Motor end down (the D bore opens on the bed), hexagon up | None | Line width 0.4 mm. The D bore's floor is a 2.9 mm bridge. The hexagon's corners overhang the round neck by up to 0.5 mm. Print it with the walls and infill of `coupon_bores`, whose D-bore size it uses. |
| Sled | PETG | Upside down on the plate's top, legs up | None | Line width 0.4 mm. The ledge under the gearbox is a 10.3 mm bridge with the 5 mm shaft hole in it. |

## Motor and supply

The motor is a 12 V N20 gearmotor of 100:1 to 150:1 with a 3 mm D shaft:

- Pololu HPCB 12 V 150:1: 220 rpm with no load at 12 V.
- Pololu #3041, 100:1: 330 rpm at 12 V.
- The step 2 roll motor (#3040, 75:1, 450 rpm) also fits, at about 5 V for 200 rpm.

Pololu's shafts are 9 mm long; the adapter takes up to 10 mm.

Run the motor from the bench supply with the current limit at 0.3 A. The stall current is about 0.75 A
at 12 V, and Pololu warns that stalling can damage the gearbox. The running current is expected near
0.1 A.

The working speed is about 200 rpm. Sweep the voltage to run the brush from about 100 to 300 rpm:

| Motor | Voltage range | No-load speed |
|---|---|---|
| 150:1 | 5 to 12 V | about 90 to 220 rpm |
| 100:1 | 4 to 11 V | about 110 to 300 rpm |

Load lowers the speed, so measure the speed rather than taking it from the voltage. Use a mark on the
hub with slow-motion video, or an optical tachometer.

Wire the motor so that the brush turns counter-clockwise seen from above, with the tips trailing. Swap
the leads if it does not.

## Assembly

1. Fallback only: press an M3 heat-set insert into the adapter's lower end now, before the adapter
   goes on the shaft.
2. Put the motor in the sled's pocket from above, shaft down through the ledge's hole.
3. Press the adapter onto the shaft from below, through the block's hole, flat to flat. Hold the
   motor's back end down while you press.
   - With a 10 mm shaft, press until the shaft bottoms.
   - With a 9 mm shaft, stop when the adapter's lower end face stands 10.5 mm out from the block's
     underside. Measure it with a caliper's depth rod. This height sets the preload and the 0.5 mm
     gap over the hub. Pressed further on, the hub rubs on the block; left lower, the preload grows by
     the same amount.
4. If the motor lifts in its pocket, hold it with tape or a dab of hot glue across its back.
5. Push the brush onto the adapter's hexagon until the bead clicks into the groove. Its skirt then sits
   in the block's groove.
6. Turn the brush by hand. It must turn freely, without the skirt rubbing.

Fallback, if the snap does not hold: fix the brush with one M3 × 8 countersunk screw through the hub's
centre from the floor side into the insert. This is the same joint as the lids'.

## Setting up

- **Floor.** A flat, hard floor, such as a sheet of laminate or melamine.
- **Wall.** Something straight standing on the floor with no gap at its foot, such as a board or a
  length of skirting.
- **Intake line.** Stick a line of tape on the floor parallel to the wall, at the distance in the
  table above. The sled's notches run over it.
- **Running.** Push the sled by hand, or pull it by the string, with its pads against the wall, at
  about 150 mm/s. That is 600 mm in 4 s. Mark every 100 mm along the wall and time the run on video.

## Test (a): throw

Debris:

- long-grain rice;
- dry sand;
- flour or household dust.

For each kind:

1. Lay a thin line of it at the foot of the wall, inside the first 2 mm, over about 300 mm. Keep it out
   of the right skids' strip, 2 to 8 mm from the wall.
2. Run the sled through it once.
3. Photograph the floor from above with a ruler in view.

Record for each run:

- which brush;
- which debris;
- the measured brush speed;
- the measured push speed;
- the amount found in each place. Count rice; weigh sand, or judge it from the photo; for flour, the
  photo is the record.

Where to look:

- still at the foot of the wall;
- between the wall and the intake line (missed);
- inboard of the intake line, by distance: 0 to 20 mm, 20 to 50 mm, beyond 50 mm;
- thrown ahead of the sled, or left behind it;
- anything that struck the front right leg or piled up in front of a skid.

Runs:

- at about 150 mm/s, brush speeds of about 100, 150, 200 and 250 rpm, and 300 rpm with a 100:1 motor;
- at about 200 rpm, push speeds of about 75, 150 and 250 mm/s;
- each at least three times;
- with each tip circle, and with the 1.6 mm arms.

Estimates made when these sizes were chosen put the speed that throws a grain of rice far enough at
165 to 310 rpm for the 59 mm brush. The estimate depends on a grain-to-floor friction that was assumed,
not measured.

## Test (b): arm tip force

Use a kitchen scale, tared, to measure the force at the tip of one arm.

Setup:

1. Hold the brush on its adapter, gripped in a small vise or clamped, with the arms level and the floor
   side down.
2. Put one arm's tip over the scale's pan.
3. Raise the pan on shims until the tip just touches (the reading starts to move).
4. Add shims of measured thickness to bend the tip up by 0.5, 1.0, 1.5, 3 and 5 mm.

Read the force at each step, on three arms of each brush.

Record:

- force against deflection;
- the stiffness in mN per mm;
- the brush and its arm width.

The design preload is 1.5 mm. A beam estimate gives 3 to 19 mN per arm at that deflection, that is 0.3
to 2 g, because TPU 95A data sheets give moduli from about 9 to 67 MPa. A scale that reads only to 1 g
therefore resolves the larger deflections only; a 0.01 g scale reads all of them.

If the scale can stand on its edge, repeat with the tip pushed sideways, as the wall bends it.

The measured stiffness decides whether the arms stay at 1.2 mm or go to 1.6 mm, and whether the tilt
needs changing.

## Test (c): wall bend endurance and hair

**Endurance.** Hold the sled still with its pads against the wall, for example under a weight. Run the
brush at about 200 rpm. Each arm bends past the wall once a turn: 1,800 bends a minute, about 108,000
an hour.

Record:

- hours run;
- motor current: at the start, then hourly for the first four hours, then every few hours;
- the tip circle and the force at 1.5 mm from test (b), before and after;
- arms that no longer spring back straight;
- whitening or cracks at the roots;
- wear at the tips.

Stop at the first crack.

**Hair.** Lay long hairs across the path and along the foot of the wall, for example ten hairs 300 mm
long, or a pinch of pet hair. Make passes as in test (a).

Record:

- motor current before, during and after;
- how much hair winds round the arms' roots, on the hub's cone, and round the skirt;
- whether any gets past the skirt to the adapter or the shaft (pull the brush off to look);
- how long cleaning takes.

Repeat with the sled held still in a heap of hair for one minute.

## What has been checked (in CAD only)

`cad/side_brush.py` builds every piece and reads it back. Its report is
`cad/out/side_brush/readback.txt`. The checks:

- Every piece is one closed body on the bed.
- The bounding boxes match figures worked out without the CAD. The volumes match within 3 %: the
  brushes and the adapter exactly, the sleds within about 0.2 % of a point-sampled model.
- In each brush:
  - nine arms are counted round a circle;
  - the arm width is 1.2 or 1.6 mm, and the arm height 2.0 tapering to 1.2 mm;
  - the hexagonal bore is 7.0 mm across all three pairs of flats, and 6.4 mm at the bead.
- In the adapter:
  - the hexagon is 7.0 mm across flats, and 6.2 mm at the groove;
  - the D bore is 2.9 mm across, with its flat 0.95 mm from the axis;
  - the insert hole is 4.2 mm.
- Each sled was assembled in place with its brush, the adapter, an N20 (gearbox, can and shaft), the
  circle the arms sweep, a floor and a wall, then checked for clashes. The only overlaps are:
  - the shaft in the D bore, the press fit;
  - the tips against the floor (the preload) and against the wall (the reach).
- Read back from the assembly:
  - the preload is 1.5 mm;
  - the tips pass the wall by 3.0 mm at their underside, 3.1 mm at their top edge;
  - the intake line is 9.5 mm inboard of the circle.
- Overhangs over 45° are only those listed under Printing.

Not checked: anything physical. That includes whether the TPU arms print to size, whether the snap
holds and comes off by hand, the press fit on a real shaft, and how the sled runs.
