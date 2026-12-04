# Minivac: fit-test pieces (step 0 of `PROTOTYPE.md`)

Five small pieces to print before the body. Each one holds a real bought part, or a real printed
part, against the numbers in `cad/layout.py`, so that a wrong fit number is found on a few grams
of plastic and not on 400 cm³ of body.

The 3MF files to print are in `prints/fit-tests/`. `cad/out/coupons/` holds `<name>.step`, `<name>.png` (iso
view) with `<name>_top.png` and `<name>_bottom.png` to look at. All five lie flat on Z = 0 in the
orientation to print them: do not rotate them in the slicer. None needs supports or a raft. Use a
0.4 mm nozzle, and print with the same layer height, wall count and infill that the real part will
get, because the fit depends on them. Each piece is one body.

To rebuild after a change in `cad/layout.py` or in a part generator: `python3 cad/coupons.py`
(about a minute; `--only coupon_fits,coupon_bores` builds some of them). The script also reads each
piece back and checks it: `cad/out/coupons/readback.txt` is its report. The three pieces cut from
real parts are made by running the real generator (`cad/parts/base.py`, `cad/parts/roll.py`) and
keeping a box of the result, so they change with the design by themselves.

| Piece | Material | Size, mm | Volume, cm³ |
|---|---|---|---|
| `coupon_fits` | PETG (the Base and Tank are PETG; print a second one in PLA if the Top and Lid will be PLA) | 58 × 43 × 12.6 | 11.9 |
| `coupon_bores` | PLA or PETG, as the wheels will be | 44 × 14 × 8.2 | 1.8 |
| `coupon_roll_end` | TPU, same as the roll | 24.5 × 24.5 × 16 | 2.4 |
| `coupon_motor_pocket` | PETG | 21.5 × 31 × 16 | 2.4 |
| `coupon_cradle` | PETG | 34 × 27 × 34 | 10.0 |

Things to keep in mind while trying them:

- Measure a printed hole with drill bits or pin gauges before using the real part, and write the
  measured size down. A hole prints a little smaller than drawn, and the size depends on the
  printer, so the useful number is the one that worked in your print.
- Every graded hole here points up, so it prints rounder than a hole that points sideways. The
  dowel holes and the magnet pockets in the Base's rear walls and the Tank's front faces point
  sideways in the real parts and will print slightly smaller across the height. If two sizes are
  both acceptable here, take the larger one.
- The row marks are the same on every graded piece. The marked corner is the one with the big
  chamfer. In each row the holes get bigger going away from that corner. The design value has a
  1.5 mm dimple next to it.

## 1. `coupon_fits` (rigid plastic)

A plate 3.6 mm thick under the insert and magnet rows and 7.0 mm thick under the glide and dowel
rows (a glide hole is 5.5 deep and a dowel hole 6.0 deep). The marked corner is the chamfer at the
low-X, low-Y corner. Row 1 is nearest that corner; the rows follow in the order below. A row has
as many small dots at its left end as its number.

| Row | Feature | Hole sizes from the marked corner, mm | Design value | Depth | Try this real part | Name in `cad/layout.py` |
|---|---|---|---|---|---|---|
| 1 (1 dot) | Heat-set insert hole in a free-standing round boss of 8.4 mm diameter and 9 mm height | 3.8, 4.0, **4.2**, 4.4 | 4.2 | 8.0 | M3 heat-set insert (4 mm long, 4.6 to 5.0 mm outside diameter), then an M3 × 8 screw | `INSERT_D` (boss: `INSERT_BOSS_D`, depth: `INSERT_DEPTH`) |
| 2 (2 dots) | Magnet pocket, open upward | 6.0, 6.1, **6.2**, 6.3 | 6.2 | 2.2 | disc magnet 6 × 2 mm | `MAG_D` (depth: `MAG_DEPTH`) |
| 3 (3 dots) | Hole for a glide's press-fit stem | 4.9, **5.0**, 5.1 | 5.0 | 5.5 | the stem of a printed glide (`prints/glide.3mf`, stem 5.1 mm) | `GLIDE_HOLE_D` (stem: `GLIDE_STEM_D`) |
| 4 (4 dots) | Hole for the tank's steel dowel pin | 4.1, **4.2**, 4.3 | 4.2 | 6.0 | steel dowel pin 4 × 12 mm | `DOWEL_HOLE_D` |
| Seat | M3 countersunk screw seat as the lid has it | clearance hole 3.4, countersink 6.0 at 90°, 2.0 mm of plastic under the head, boss 8.4 with a 4.2 hole 8 deep under it | the whole seat | 8.0 | M3 heat-set insert and an M3 × 8 countersunk screw | `SCREW_D`, `CS_D`, `T_LID`, `INSERT_D`, `INSERT_DEPTH`, `INSERT_BOSS_D` |

Positions (X, Y, in mm on the plate): insert holes at X 12, 23, 34, 45 and Y 8; magnet pockets at
X 12, 22, 32, 42 and Y 19; glide holes at X 12, 21, 30 and Y 29.5; dowel holes at X 12, 20, 28 and
Y 37.3. The seat is the arm that sticks out past X 44 at the high-Y end.

What to do and what "right" feels like:

- Insert row. Press an insert into each boss with a soldering iron, straight down, until it is
  flush with the top of the boss. In the right size it goes in with light pressure and a little
  melted plastic rises round it; the boss does not split and does not bulge. Too small: the boss
  splits or swells, or you have to push hard. Too large: the insert goes in with no resistance and
  turns freely or lifts out. Then drive an M3 × 8 screw in and tighten it firmly: the insert must
  not turn, and pulling on the screw with pliers must not draw the insert out. Look at the 4.4
  boss first: with the largest hole its wall is the thinnest. The design's boss is the smallest one the design uses, so
  if the design size splits it, the cure is a larger `INSERT_BOSS_D` as well as a different
  `INSERT_D`.
- Magnet row. A 6 × 2 magnet should go in with a firm fingertip push, sit about 0.2 mm below the
  surface, and stay in when the plate is turned over and tapped. Too tight: you cannot get it in
  without a tool, or the pocket bulges. Too loose: it falls out or tilts.
- Glide row. Press the stem of a real printed glide into each hole with your thumb. In the right
  size it needs a firm push, goes in the whole 5 mm so the disc lies flat on the plate, and does
  not come out when you pull the disc by hand. Too tight: you need a tool, or the plate splits.
  Too loose: it pulls out with two fingers.
- Dowel row. A 4 × 12 mm steel pin should go in the full 6 mm with a finger push and not wobble.
  The tank end of the real joint is glued, so a snug hole is fine there; the base end must let the
  pin slide in and out by hand. Too tight: you need a hammer. Too loose: it rattles.
- Seat. The boss with its hole stands under the arm and the hole opens downwards, at the bed face,
  because the arm over the boss stands for the lid and the insert cannot be put in through the lid.
  Turn the piece over (rest the main plate on a table edge so the arm hangs over it), press an
  insert into the hole until it touches the underside of the arm (4 mm in, at the end of the 8 mm
  hole), let it cool, turn the piece back, and drive an M3 × 8 countersunk screw through the arm.
  Right: the screw goes through the 3.4 hole without force, the head ends flush with the top of
  the arm (not standing proud, not sunk), the 2 mm of plastic under the head does not crack, and
  the screw grips the insert without bottoming. In the robot the insert is at the open end of its
  hole, with the lid on top; here it is at the closed end. The screw, insert and plastic above it
  are the same.
- If another size turns out right, change the name in the last column. `INSERT_D` is used for
  every insert hole. `MAG_D` is used by the Base, the Tank and the Cup. `GLIDE_HOLE_D` by the
  Base's glide pillar and the Tank. `DOWEL_HOLE_D` by the Base's rear walls and the Tank.

## 2. `coupon_bores` (rigid plastic, bore vertical as the wheel prints)

Three hubs on a strip, each with the D-shaped bore that the wheels and the roll hub use on the
gearmotor's 3 mm D shaft (the shaft is `SHAFT_D` 3.0 round with a flat 1.0 from the axis, so 2.5
across the flat). Hub outside diameter is 8.0 mm (the wheel's hub boss, `2 * WHEEL_HUB_R`) and
every bore is 8.2 mm long (the wheel's 8.0 plus its 0.2 hub boss), through the strip. The flat is on
the +Y side of every hub. The marked corner is the chamfer at low X, low Y, and the hubs get looser
going away from it.

The three sizes. The design's D outline is moved 0.05 mm inwards for the tight hub and 0.05 mm
outwards for the loose one, all round. So the diameter changes by 0.1 mm and the flat's distance
from the axis by 0.05 mm, in the same direction.

| Hub (from the marked corner) | X of its axis, mm | Bore diameter, mm | Flat distance from axis, mm | |
|---|---|---|---|---|
| 1, tight | 10 | 2.8 | 0.90 | 0.1 tighter than the design |
| 2, design | 22 | 2.9 | 0.95 | `BORE_D`, `BORE_FLAT`; marked by a 1.5 mm dimple on the strip beside it |
| 3, loose | 34 | 3.0 | 1.00 | 0.1 looser; this is the shaft's own size |

Try the real N20 gearmotor's 3 mm D shaft in each. Right: the shaft goes in with firm finger and
thumb pressure (a little twisting helps), then the hub does not turn on the shaft when you twist it
by hand against the gearmotor's gears and does not pull off with a light tug. Too tight: you need
pliers or a hammer, or the hub splits. Too loose: it turns on the shaft or slides off. If hub 1 or
3 is the right one, change `BORE_D` and `BORE_FLAT` in `cad/layout.py` by the same amounts (both
the wheel and `rollhub.py` read them). The wheel itself is a 47 mm solid disc and stiffer round the
bore than this 8 mm hub, so the real wheel feels a little tighter than hub 2 does; if hub 2 is
right but hard, take hub 3.

## 3. `coupon_roll_end` (flexible TPU, standing on its cut end as the roll stands)

The driven end of the brush roll, made by building the real roll and cutting away everything below
Y = 20 (16 mm of its 91 mm are kept). It stands on its cut face with the hexagonal socket facing
up. With TPU, print a brim of a few millimetres: the four fins are 1.0 mm thick and the base is
small. Everything is the real roll's, not redrawn.

Features from the top (Z = real Y − 20):

| Z from the bed, mm | Feature | Size, mm | Name in `cad/layout.py` |
|---|---|---|---|
| 16 to 15 | lead-in chamfer round the socket mouth, 1 × 45° | 12.0 across flats at the top | `ROLL_SOCKET_AF` plus the 1.0 chamfer in `cad/parts/roll.py` |
| 16 to 10.4 | hexagonal drive socket, two corners along ±X | 10.0 across flats, 5.6 deep; design value | `ROLL_SOCKET_AF`, `ROLL_SOCKET_Y0` |
| 10.4 to 7.5 | shaft hole for the motor shaft's tip | dia 4.0 | `ROLL_SHAFT_HOLE_D`, `ROLL_SHAFT_HOLE_Y0` |
| 6 to 0 (open at the bed) | rod bore | dia 2.9, 6 deep here (81 deep in the roll); design value | `ROLL_ROD_BORE`, `ROLL_ROD_Y1` |
| 16 to 6.5 | hub | dia 16 | `ROLL_HUB_R` |
| 6.5 to 2.5 | flare between core and hub, 45° | dia 8 to 16 | `ROLL_HUB_Y0` |
| 2.5 to 0 | core | dia 8 | `ROLL_CORE_R` |
| 0 to 16 | four fins, 1.0 thick, tangent to the core | out to 28 across at their tips (24.5 in this cut) | `ROLL_FIN_T`, `ROLL_FINS` |

Try the real printed roll hub (`prints/rollhub.3mf`; hexagon 9.6 across flats, `HUB_AF`) in the
socket. Right: the hub goes in with a light push (TPU gives a little), seats against the socket
floor, and turning the hub turns the roll end with only a small rocking play (the socket is 0.4 mm
wider across the flats than the hub, so a few degrees of play are in the design); the collar sits
against the end face. Too tight: you need a tool to get the hub in or the socket walls bulge. Too
loose: the hub rocks visibly or can slip out of the corners under load. Then push the 3 mm steel
rod into the bore. Right: it goes in with a firm push and a twist, and the piece does not slide on
the rod when you shake it or twist it by hand. Only 6 mm of rod is in this piece against 81 mm in
the roll, so a grip that is just firm here is firmer in the roll. Too tight: the rod will not go in
or the bore bulges the core. Too loose: the piece slides on the rod by itself. `ROLL_SOCKET_AF`
is the number to change for the socket, `ROLL_ROD_BORE` for the rod. If the hub is the part that is
wrong, `HUB_AF` in `cad/layout.py` is the other end of the same fit.

## 4. `coupon_motor_pocket` (rigid plastic, prints on its floor as the Base does)

The part of the Base round the brush roll's motor pocket: the pocket's roof, end wall, both side
walls with their snap fingers, the floor round them, a slab of the +Y end wall of the roll chamber
with the shaft slot in it, and a piece of the front wall at the far corner. The pocket opens at the
bed face. The guard boss that stands beside the pocket in the Base was cut off (a box cut), because
it is not part of the pocket.

| Feature | Size, mm (real Base coordinates; Z here is the real Z − 6) | Name in `cad/layout.py` |
|---|---|---|
| Pocket | 12.2 wide (X 36.6 to 48.8), Y 38.6 to 65.0, roof at Z 19.1 (13.1 here) | `RM_X0`, `RM_X1` (written as `ROLL_X ∓ 6.1`), `RM_Y1`, `RM_Z1` |
| Snap fingers | one in each side wall, 6.0 long (Y 40.6 to 46.6), 1.2 thick, hanging from the roof | `SNAP_Y0`, `SNAP_Y1`, `THIN` |
| Slits | 0.8 wide at Y 39.8 to 40.6 and 46.6 to 47.4 | `SNAP_SLIT` |
| Floor relief slot | 0.8 wide outside each wall | `SNAP_SLIT` |
| Barbs | 0.6 high on the inner face, Z 6.0 to 8.8 (0 to 2.8 here), full height 7.6 to 8.2 | `SNAP_BARB`, `SNAP_BARB_Z` |
| Wire notch through the roof | X ± 3, Y 60 to 65 | written in `cad/parts/base.py` (no name) |
| Shaft slot in the end wall | 5.0 wide, round top at the roll axis height | `RM_SLOT`, `ROLL_Z` |

The design value is the whole pocket as modelled; there is a single size. Try a real N20 gearmotor
without encoder (gearbox 12 × 10 mm). Turn the piece over so that the pocket opens upwards, put the
gearbox in with the shaft end against the end wall, and press it down. Right: it needs a moderate
push, the barbs click over the gearbox's corners, the fingers spring back, and nothing cracks or
whitens at the root of a finger. Turn the piece over: the motor stays held by the barbs and does
not fall out by itself (the printed guard backs it up in the robot). Pull the motor out and push
it in again three times: the fingers must still hold. Too stiff: the fingers whiten, crack or you
need force. Too weak: the motor drops out or rattles. If the fingers are too stiff or too weak,
change `SNAP_BARB` (barb height) first, then `SNAP_Y1 - SNAP_Y0` (finger length) or `THIN`
(thickness). If the motor does not fit the pocket at all, change `RM_X0` and `RM_X1`.

## 5. `coupon_cradle` (rigid plastic, prints on its floor as the Base does)

One drive motor's cradle cut from the Base (the +Y one): the front plate with its U slot for the
shaft, the cradle block with its channel, the two stop lugs, the two cap bosses with insert holes
and the floor round them. A strip of floor behind the cradle is kept. The Cup's magnet boss that
the Base has just behind it was cut off.

| Feature | Size, mm (real Base coordinates; Z here is the real Z − 6) | Name in `cad/layout.py` |
|---|---|---|
| Channel | 10.3 wide (X ± 5.15), from Z 19 up (13 here), Y 49.5 to 73.5 | `CRADLE_X` (is `N20_W / 2 + 0.15`), `CRADLE_Z0` |
| Walls of the cradle block | 1.6 thick, outer face X ± 6.75, top at Z 30.75 | `CRADLE_XO`, `CRADLE_Z1` |
| Two stop lugs | X 4.0 to 5.15, Y 60.5 to 64.4, Z 19 to 20.4, in the channel's bottom corners | `LUG_X0`, `LUG_Y0`, `LUG_Y1`, `LUG_Z1` |
| Two cap bosses | X 6.75 to 14.75 (and mirrored), Y 65.5 to 73.5, up to Z 30.75, insert hole 4.2 × 8 deep at X ± 10.75, Y 69.5 | `CAP_BOSS_X0`, `CAP_BOSS_Y0`, `CAP_SCREW`, `INSERT_D` |
| Front plate | 1.2 thick, Y 73.5 to 74.7, up to Z 40 | `BR_Y0`, `BR_Y1`, `BR_Z1` |
| U slot for the shaft | 5.0 wide, round bottom centred at Z 25 (19 here) | `SHAFT_SLOT_W`, `AXLE_Z` |

The design value is the whole cradle as modelled. Try the real N20 gearmotor with encoder (its
gearbox is 10 wide and 12 high; the can is round, 12 mm), the real printed motor cap
(`prints/motorcap.3mf`) and a real printed wheel (`prints/wheel.3mf`). First push two inserts
into the cap-boss holes, as in the insert row. Then drop the motor into the channel from above,
shaft first through the U slot, with its flat shaft face towards the front plate. Right: the motor
drops in by its own weight or with a light push, lies flat on the channel floor with no side to
side play, the shaft runs in the middle of the U slot without touching its sides, and the motor
cannot be pushed back (away from the plate) past the lugs, because the gearbox's square corners
stop on them while the round can passes over them. Lay the cap on the two bosses: it should rest
0.25 mm above them, and two M3 × 8 countersunk screws should pull it down onto the motor so that the
motor no longer moves. Push the wheel's D bore onto the shaft: the wheel should clear the plate (the
wheel's hub boss stands 0.3 mm off it) and turn freely. Too tight: the motor needs force to go in, or
the screws crack the cap bosses. Too loose: the motor moves in the channel or the cap does not
clamp. The width is `N20_W` (the cradle takes its width from it), the shaft slot is
`SHAFT_SLOT_W`, the height is `CRADLE_Z0`, `CAP_Z0` and `CRADLE_Z1`.
