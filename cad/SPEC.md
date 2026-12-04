# Minivac 0.1 printed parts: build spec

All numbers come from `cad/layout.py` (names in `CODE`; the value follows in brackets where
it helps). Frame: X forward, Y left, Z up, floor at Z = 0. Angles about Z from +X towards
+Y. "Mirrored" means the same feature at −Y as well. "About the axis" means about the
cyclone and fan axis `CYC_C` = `FAN_C` = (−13.1, 0), which is not the origin. "The roll
axis" is the line along Y through X = `ROLL_X` (42.7), Z = `ROLL_Z` (14).

How it works: debris passes under the nose through a 12 mm high mouth to a brush roll
lying across the front. The roll turns with its underside moving rearward and carries dirt
under itself and up its rear side. Its chamber is open upward into a collector of the same
section all along the roll. From the collector the air
goes rearward through a short duct into the cyclone chamber tangentially on the −Y side,
spins, and leaves upward through the vortex tube (past a coarse filter frame) into the fan
directly above. Dust drops into a cup that pulls out downwards.

Fasteners: every printed joint is an M3 × 8 countersunk screw into an M3 heat-set insert.
An "insert hole" is dia `INSERT_D` (4.2), `INSERT_DEPTH` (8) deep unless a depth is given.
A "countersunk hole" is dia `SCREW_D` (3.4) with a 90° countersink of dia `CS_D` (6.0).

## Rules for every part generator

1. One file per part: `cad/parts/<name>.py`. It starts with
   `import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))`,
   then `from layout import *`. It defines `steps()` returning the list of SolidCraft
   command steps (`{"command": id, "params": {...}}`), and when run as a script writes
   them to `cad/build/<name>.json`.
2. Build every body where it sits in the robot (the coordinates below), with exactly the
   body name given. Prefix every sketch and feature name with the part name.
3. Numbers are computed in Python from `layout.py` and written as plain numbers. Do not
   edit `layout.py`. If a number here cannot be built, build the nearest thing that works
   and say so in your report.
4. Every cut and join names its own body in `targets`, so the script still works when
   other bodies are present. `solid.hole` needs both `depth` and `targets`: its default is
   through all, and in the assembly that drills on through the parts underneath.
5. FDM rules: prints without supports in the stated orientation (the impeller's cup is the
   one exception), no wall under 1.2 mm (the roll's TPU fins, 1.0 mm, are the one
   exception), no fillets needed.
6. Build and check with the command line only, from `cad/`:
   `solidcraft-cli run build/<name>.json --save build/<name>.sc --out out/<name>.step --out ../prints/<name>.3mf`,
   `solidcraft-cli eval build/<name>.sc` for volume and bounding box, and
   `solidcraft-cli snapshot build/<name>.sc --out out/<name>_iso.png --view iso` (also a
   top view and one `--section z=N`). Open the pictures and look at them.
   Do not build through the SolidCraft MCP batch/call tools: that session is shared.
   `solidcraft-cli commands <word> --schemas` shows command shapes; the MCP tools
   `skill_reference` (skill `solidcraft-modeling`) and `find_commands` are fine to read.
7. A part is done when: the bounding box matches the one given to 0.05 mm, the volume is
   within 3 % of a figure you worked out independently from the features (give both),
   every hole and cut changed the volume, and the pictures show what the spec describes.
8. Mark the print face with `body.print_face` (a point on the stated face).

## Base — body `Base`, prints on its underside (Z = 6)

Bounding box: X −53.4…83.5, Y ±83.55, Z 6…52.

Build in the order given. Every wall is Z 7.6…52 unless a height is given.

1. Floor, Z `Z_GND`…`Z_F`: the disc R `R_OUT` kept where −27.2 ≤ X ≤ `BUMP_ZONE_X`
   (27.2), plus the disc R `R_FR_OUT` (83.5) where X ≥ 27.2 (draw it as one outline: do
   not make it by trimming a larger disc against the front wall's face), plus the corridor
   strip |Y| ≤ `COR_Y1` back to X = `BULK_X0`. Ahead of X = 27.2 nothing of the Base may
   lie outside R 83.5: the bumper's face, at R 87.5, has to stand 4 mm proud of it.
   Cut through the floor:
   - wheel slots |X| ≤ `BOX_X`, Y from `BR_Y1` (74.7) outward past the rim, mirrored;
   - the cup hole, radius `CYC_R` about the axis.
2. Corridor walls: Y `COR_Y0`…`COR_Y1`, X `BULK_X0`…`CH_X0` (−53.4…27.2), mirrored.
   Bulkhead: X `BULK_X0`…`BULK_X1`, |Y| ≤ `COR_Y1`.
3. Wheel-box end walls: X 26…27.2 and X −27.2…−26, from Y = `COR_Y1` out to the rim
   R `R_OUT`, mirrored.
4. Drive, mirrored (the N20 gearmotor lies along Y at X 0, Z `AXLE_Z`, its gearbox face
   against the front plate, and is dropped in from above):
   - front plate: Y `BR_Y0`…`BR_Y1` (73.5…74.7), X −26…26, Z 7.6…`BR_Z1`, with a U slot
     `SHAFT_SLOT_W` (5.0) wide centred on X = 0, semicircular bottom centred at
     Z = `AXLE_Z`, open to the top of the plate;
   - cradle: a solid block |X| ≤ `CRADLE_XO` (6.75), Y `M_Y0`…`BR_Y0` (49.5…73.5),
     Z 7.6…`CRADLE_Z1` (30.75), with a channel |X| ≤ `CRADLE_X` (5.15) cut in it over its
     full length from Z `CRADLE_Z0` (19) upward;
   - two cap bosses beside the block: X `CAP_BOSS_X0`…`CAP_BOSS_X1` (6.75…14.75) and the
     mirror in X, Y `CAP_BOSS_Y0`…`CAP_BOSS_Y1` (65.5…73.5, they run into the front plate),
     Z 7.6…`CRADLE_Z1`, each with an insert hole from the top at `CAP_SCREW` (±10.75, 69.5).
   - two stop lugs in the bottom corners of the channel, behind the gearbox: boxes
     X `LUG_X0`…`CRADLE_X` (4.0…5.15) and the mirror in X, Y `LUG_Y0`…`LUG_Y1`
     (60.5…64.4), Z `CRADLE_Z0`…`LUG_Z1` (19…20.4). The motor's round can passes over
     them; the square corners of its gearbox cannot, so the motor cannot slide inward.
   The space behind the block (Y 40.3…49.5) stays empty: it is for the motor's encoder.
5. Corner bosses in the wheel boxes: X `BOSS_X0`…`BOSS_X1` (18.5…26) and the mirror in X,
   Y `BOSS_Y0`…`BOSS_Y1` (46.6…55.4) and the mirror in Y (four in all), each with an
   insert hole from the top at (±22.5, ±51.0). The two front bosses (X = +22.5) also get
   an insert hole from below (starting at Z = 6, through the floor), for the guard.
   Into the two rear wheel-box walls from behind (from the face X = −27.2, along +X), at
   Y = ±`PIN_Y` (51.0): a dowel hole dia 4.2, 6 deep at Z = `PIN_Z`, and a magnet pocket
   dia `MAG_D`, `MAG_DEPTH` deep at Z = `MAG_Z`. They run into the rear corner bosses.
6. Front wall: annulus R `R_FR_IN`…`R_FR_OUT` (81.9…83.5) kept where X ≥ 26 (its ends run
   into the front wheel-box walls).
7. Cyclone ring: annulus r `CYC_R`…`CYC_RO` about the axis. Then the inlet: cut the ring
   away inside the box X −13.1…`CYC_IN_X1` (19.9), Y `CYC_IN_Y0`…`CYC_IN_Y1`, from
   Z `CYC_IN_Z0` (26) to the top. Make this cut straight after the ring, before the walls
   of item 8 exist, so that it removes ring material only. (There is no snap groove.)
8. Inlet duct:
   - outer wall: Y −39.4…−37.8, X −13.1…`CH_X0` (27.2), Z 7.6…`Z_SEAL1` (51.5);
   - inner wall: Y −22.8…−21.6, X `DUCT_IN_X0` (18.73)…`CH_X0`, Z 7.6…`Z_SEAL1`;
   - duct floor: plate X −13.1…`CH_XR` (26.0), Y −37.8…−22.8,
     Z `DUCT_FLOOR_Z0`…`DUCT_FLOOR_Z1` (24.7…25.9); then cut away whatever of that plate
     lies inside r < `CYC_R` about the axis (cylinder cut from 0.2 below the plate to 0.2
     above it), so that nothing stands inside the cyclone chamber.
   - vent: a hole dia `VENT_D` (6) through the floor at `VENT` (19, −30), Z 5.8…7.8. It
     opens the space under the duct floor to the underside, so the Base has no sealed
     void. It is outside the air path.
9. Roll chamber and collector: one section along Y, open at the bottom and at the top.
   - shell: extrude the section `chamber_outer()` from `layout.py` (X–Z points:
     (26, 7.6), (60.4, 7.6), (60.4, 21.33), (43.9, 37.83), (43.9, 51.5), (26, 51.5)) along
     Y from `CH_Y0O` (−57.6) to `CH_Y1O` (38.6), as a solid. Trim away whatever of it lies
     outside R `R_FR_OUT`;
   - rear wall: box X `CH_XR`…`CH_X0` (26…27.2), Y `CH_Y0O`…`COR_Y1` (−57.6…40.3),
     Z 7.6…`Z_SEAL1` (51.5). Where the −Y wheel-box end wall of item 3 stands in the same
     place (Y −57.6…−40.3), cut that wall down to Z `Z_SEAL1` as well;
   - end block: box X `CH_XR`…`CH_XF` (26…60.4), Y `CH_BLOCK_Y0`…`CH_Y0O` (−66…−57.6),
     Z 7.6…`CH_BLOCK_Z1` (22). Trim away whatever of it lies outside R `R_FR_OUT`;
   - air space: cut the section `chamber_inner()` (X–Z points: (27.2, 5), (59.2, 5),
     (59.2, 20.83), (42.7, 37.33), (42.7, 52.5), (27.2, 52.5)) along Y from `CH_Y0` (−56)
     to `CH_Y1` (37). Its bottom edge is below the floor, so the floor is opened under the
     roll; its top edge is above the walls, so the collector is open upward (the deck
     closes it);
   - duct opening in the rear wall: cut the box X 25.5…27.5, Y `CYC_IN_Y0`…`CYC_IN_Y1`
     (−37.8…−22.8), from Z `DUCT_FLOOR_Z1` (25.9) to Z 53. It must cut the rear wall only;
   - shaft slot in the +Y end wall: |X − `ROLL_X`| ≤ `RM_SLOT` (2.5), Y `CH_Y1`…`CH_Y1O`
     (37…38.6), from Z = 5 up, with a semicircular top of radius 2.5 centred at
     Z = `ROLL_Z`;
   - rod slot in the −Y end wall and the end block: |X − `ROLL_X`| ≤ 1.65,
     Y `ROD_SLOT_Y0`…`CH_Y0` (−61.5…−56), from Z = 5 up, with a semicircular top of radius
     1.65 centred at Z = `ROLL_Z`;
   - insert hole from below (starting at Z = 6) at (33.0, −61.5), for the guard.
   The roof is a 45° slope from the top of the front wall up to the collector's front wall;
   nothing in this item is a bridge.
10. (not used)
11. Debris mouth and raised nose floor:
   - mouth cut: box X `MOUTH_X0` (59.2)…90, Y `CH_Y0`…`CH_Y1` (−56…37), Z 5…`MOUTH_Z1`
     (12). It removes the bottom of the chamber's front wall, the floor ahead of the roll
     and the bottom of the front wall, across the roll's width;
   - raised floor: plate Z `MOUTH_Z1`…`NOSE_Z1` (12…13.6), X `CH_XF` (60.4)…the rim,
     Y −57.2…38.2, kept inside R `R_FR_OUT` (83.5);
   - side walls of the mouth: Y −57.2…−56.0 and Y 37.0…38.2, X `CH_XF`…the rim (inside
     R `R_FR_OUT`), Z 6…`NOSE_Z1`;
   - fins: for each Y in `FIN_Y`, a wall `THIN` thick centred on that Y, X `MOUTH_X0`…the
     rim (inside R `R_FR_OUT`), Z 6…`MOUTH_Z1`. They stand on the print bed and carry the
     raised floor and the chamber's front wall;
   - front glide pillar: cylinder dia `GLIDE_PILLAR_D` at `GLIDE_F` (72, −0.1),
     Z 6…`GLIDE_PILLAR_Z1` (19.6), with a hole dia `GLIDE_HOLE_D`, 5.5 deep, from below;
   - drop-sensor windows dia `CLIFF_D` through the raised floor at
     `pol(CLIFF_R, ±CLIFF_A)` and at `CLIFF_C`.
12. Roll motor pocket (an N20 goes in from below, 12 mm side across, and snaps in; the
    guard backs it up):
   - block: box X 35.4…50.0 (`RM_X0` − 1.2…`RM_X1` + 1.2), Y `CH_Y1O`…66.2
     (`RM_Y1` + 1.2), Z 7.6…20.3 (`RM_Z1` + 1.2). Trim away whatever lies outside
     R `R_FR_OUT`;
   - pocket: cut the box X `RM_X0`…`RM_X1` (36.6…48.8), Y `CH_Y1O`…`RM_Y1` (38.6…65.0),
     Z 5…`RM_Z1` (19.1). This opens the floor;
   - wire notch through the pocket roof: X `ROLL_X` ± 3, Y 60…65, Z 19…20.5;
   - two snap fingers, one in each side wall of the pocket. For the −X wall
     (X 35.4…36.6):
     · two slits through the wall and the floor under it: X 35.3…36.7,
       Y 39.8…40.6 (`SNAP_Y0` − `SNAP_SLIT`…`SNAP_Y0`) and Y 46.6…47.4
       (`SNAP_Y1`…`SNAP_Y1` + `SNAP_SLIT`), Z 5…`SNAP_Z1` (19.1, the pocket roof);
     · a relief slot through the floor just outside the wall: X 34.6…35.4, Y 39.8…47.4,
       Z 5…7.7;
     · a barb on the inner face: extrude the section `snap_barb(-1)` (X–Z points:
       (36.6, 6.0), (37.2, 7.6), (37.2, 8.2), (36.6, 8.8)) along Y `SNAP_Y0`…`SNAP_Y1`
       (40.6…46.6) and join it.
     For the +X wall (X 48.8…50.0) the same, mirrored about X = `ROLL_X`: slits
     X 48.7…50.1, relief slot X 50.0…50.8, barb `snap_barb(+1)`.
     Each finger is then a strip of wall (and of the floor under it) 6 wide that hangs
     from the pocket roof, free on its other three sides, standing on the print bed.
13. Guard boss: cylinder dia `INSERT_BOSS_D` at `GUARD_BOSS` (55.2, 46.5), Z 7.6…16, with an
    insert hole from below (starting at Z = 6).
14. Cup magnet bosses: cylinders dia `CUP_MAG_BOSS_D` at (−13.1, ±`CUP_MAG_Y`),
    Z 7.6…`CUP_MAG_BOSS_Z1` (10.8), each with a pocket dia `MAG_D`, `MAG_DEPTH` deep, from
    below (Z 6…8.2).
15. Bumper keyholes through the front wall, mirrored, cut along X with a box
    X `BUMP_SLOT_X0`…76 (61.5…76): it must cut the front wall only, and nothing of the roll
    chamber or the guard boss. The narrow part |Y| `BUMP_SLOT_Y0`…`BUMP_SLOT_Y1`
    (45.9…52.7), Z `BUMP_SLOT_Z0`…`BUMP_SLOT_Z1` (22.8…32.2); the wide part
    |Y| `BUMP_SLOT_YW`…`BUMP_SLOT_Y1` (37.9…52.7), Z `BUMP_SLOT_Z1`…`BUMP_SLOT_Z2`
    (32.2…44). The bumper's necks rest on the flat bottoms of the narrow parts.
16. Lip notches in the top of the front wall: for each angle a in `BUMP_LIP_A` (0°, 48°,
    −48° about the origin), cut through the front wall (take R 81…84.5) the arc `NOTCH_W`
    (14) long centred on a (`arc_span(NOTCH_W, R_FR_IN, a)` gives its two angles, 4.9°
    either side), from Z `NOTCH_Z0` (45) to above the wall's top.
17. Flange recess, last of all: cut away everything of the Base within r < `CYC_RO` of
    the axis from Z `RING_Z1` (50.0) upward. This lowers the ring's top to 50 and notches
    the walls that touch it; the vortex tube's flange drops into the recess.

What must be true at the end:
- The roll chamber is open from Y −56 to 37, open downward through the floor and upward
  to Z 51.5. Ahead of X 59.2 and below Z 12, between Y −56 and 37, nothing of the Base
  remains except the four fins and the glide pillar. Its other openings are the duct
  opening in its rear wall, the shaft slot and the rod slot.
- Air can pass from the chamber up its rear half, through the opening in the rear wall,
  between the two duct walls above the duct floor, into the ring inlet. Nothing else
  opens into that path below Z 51.5.
- The inside of the cyclone chamber (r < 37.8 about the axis) is empty from the floor
  hole to Z 50, and r < 39.4 is empty above Z 50.
- Each snap finger is joined to the rest of the Base only at its top.
- Ahead of X = 27.2 nothing of the Base lies outside R 83.5.
- The keyhole cuts leave the roll chamber's walls and roof whole.

## Top — body `Top`, prints on its underside (Z = 52)

Bounding box: X −87.5…85, Y ±87.5, Z 52…73.5. Fan axis at `FAN_C`. Every wall is
Z 53.6…73.5 unless a height is given.

1. Deck plate, Z 52…53.6: the disc R `R_OUT` where X ≤ `BUMP_ZONE_X` (27.2), and the
   disc R `R_UP` (85.0) where X ≥ 27.2 (draw it as one outline: do not make it by trimming
   a larger disc against the outer wall's face). Ahead of X = 27.2 nothing of the Top may
   lie outside R 85: the bumper's face, at R 87.5, has to stand 2.5 mm proud of it. Cut
   through:
   - eye dia `EYE_D` about the axis;
   - motor wire slots |X| ≤ `MOTOR_SLOT_X`, Y `MOTOR_SLOT_Y0`…`MOTOR_SLOT_Y1`, mirrored;
   - wire slots X `WIRE_X0`…`WIRE_X1`, |Y| `WIRE_Y0`…`WIRE_Y1` (55…61, 22…36), mirrored.
   Screw pads: cylinders dia `DECK_PAD_D` at (±22.5, ±51.0), Z 53.6…54.6, each with a
   countersunk hole through pad and deck, countersunk from the pad's top.
2. Outer wall: annulus R `R_UP_IN`…`R_UP` (83.4…85), all round.
3. Scroll wall, Z 53.6…`Z_SEAL2` (73.0): 1.2 thick, lying outside the curve
   r(φ) = `SCROLL_R0` + (`SCROLL_R1` − `SCROLL_R0`)·φ/360 about the axis, φ counter-clockwise
   from the tongue at `SCROLL_A0` (90°). Use `scroll_pts()` from `layout.py`.
4. Exit channel, Z 53.6…`Z_SEAL2`: two walls 1.2 thick whose air-side faces start at the
   scroll's two ends, (−13.1, 35.2) and (−13.1, 45.2), and run towards −X to the outer
   wall. The inner wall is straight: air side Y = `SCROLL_R0`, material Y 34…35.2 (it
   leaves 2.0 mm to the rotor, r 32, at the tongue). The outer wall's air side is
   Y = `exit_outer_y(X)`: straight at Y 45.2 as far as X = `EXIT_DIV_X` (−35.5), then
   swinging outward at slope `EXIT_SLOPE` to the outer wall, so the channel widens like a
   diffuser. Wall material lies outside the air. Where the first few millimetres of the
   scroll wall would cross the channel, trim them away.
5. Exhaust port through the outer wall where the channel meets it: the outer wall between
   the two air-side faces, less 0.5 at each side, Z 54.6…72.0.
6. Lid bosses dia `LID_BOSS_D` at the eight points of `lid_bosses()`, Z 53.6…73.5, each
   with an insert hole from the top. Four of them stand against the outside of the scroll
   wall and overlap it; their holes must stay outside the scroll's air.
7. Cell trays, Z 53.6…`TRAY_Z1` (63.0). `tray_rects()` gives the three inner rectangles
   (A: X −34.3…34.3, Y 55.9…74.6; B: its mirror; C: X −73.1…−54.4, Y −35.8…32.8). Each
   tray is a wall `THIN` thick all round the outside of its rectangle. Trim off whatever
   of a tray wall falls outside R `R_UP`. Tray C's +Y end wall lies against the exit
   channel's inner wall; let them merge. Wire notches, 6 wide, from Z 58 to the top of
   the tray wall, in the long wall that faces the fan, one starting 2 mm in from each end
   of that wall (two per tray).
8. Board bosses dia `INSERT_BOSS_D` at `PCB_BOSS` (four), Z 53.6…`PCB_BOSS_Z1` (59.6),
   each with an insert hole 5.5 deep from the top.
9. Through the outer wall at the front, as cuts along X: camera window dia 9 at Y = 0,
   Z = 64; distance-sensor window 10 (Y) × 6 (Z) centred Y = −20, Z = 64. As radial cuts:
   side sensor window 10 (along X) × 6 (Z) at Y = −R, centred X = 0, Z = 64; charge-jack
   hole dia 8.2 at `JACK_A` (325°), Z = 63. Each must cut the outer wall only.
10. Wire notch in the top of the scroll wall at 0° about the axis: 3 wide,
    Z 70.0…`Z_SEAL2`.

What must be true at the end: the fan chamber (inside the scroll and the exit channel) is
closed below Z 73 except for the eye, the exhaust port and the wire notch; no tray wall,
boss, pad or insert hole lies in it.

## Lid — body `Lid`, prints flat

Disc R `R_UP`, Z 73.5…75.5. Countersunk holes from the top at the eight points of
`lid_bosses()`. Fan-motor pattern about the axis: countersunk holes from the top at
(±`FANMOTOR_M3_X`/2, 0) and (0, ±`FANMOTOR_M3_Y`/2), that is (±8, 0) and (0, ±8), from the axis, and a plain hole dia 7 on the axis. (These four take
M3 × 5 countersunk screws: the motor's threads are shallow.)

## Impeller — body `Impeller`, prints back plate down (its top face), supports inside the cup only

About the axis. Bounding box: 64 square about the axis, Z 51…63.9.

1. Back plate: annulus r `IMP_CUP_R0`…`IMP_R`, Z `IMP_Z_BP0`…`IMP_Z_BP1`.
2. Cup: wall r `IMP_CUP_R0`…`IMP_CUP_R1`, Z `IMP_Z_END0`…`IMP_Z_BP1`; end plate
   r ≤ `IMP_CUP_R1`, Z `IMP_Z_END0`…`IMP_Z_END1`, with a centre hole dia 5.2.
3. Blades: `N_BLADES`, Z `IMP_Z_BL0`…`IMP_Z_BL1`, `IMP_BLADE_T` thick. `impeller_blade()`
   gives one blade's centre line as (r, angle) pairs about the axis; blade k is that line
   turned by k·360/`N_BLADES`. Give it thickness by offsetting it 0.6 to each side,
   closing the ends. The angle falls as r grows: the rotor turns counter-clockwise seen
   from above and the tips trail. They join the back plate only.

## Cup — body `Cup`, prints on its underside (Z = 2.8)

About the axis. Bounding box: X −52.6…25.6, Y ±49, Z 2.8…26.

1. Cup: outer radius `CUP_RO`, inner `CUP_RI`, Z `CUP_Z0`…`CUP_Z1`, floor `CUP_FLOOR` thick.
2. Sealing flange: annulus r `CUP_RO`…`CUP_FLANGE_R` (39.5) about the axis,
   Z `CUP_Z0`…`Z_GND` (2.8…6.0), with whatever lies at X > `CUP_FLANGE_X1` (25.6) cut off.
   Its top face seats against the underside of the Base floor round the cup hole.
3. Two ears, mirrored: within `CUP_EAR_X` (6) of the axis in X, from the flange out to
   |Y| = `CUP_EAR_Y` (49), Z 2.8…6.0; each with a magnet pocket dia `MAG_D`, `MAG_DEPTH`
   deep, from its top face, at (−13.1, ±`CUP_MAG_Y`).

## VortexTube — body `VortexTube`, prints flange down (its top face, Z = 51.5)

About the axis. Bounding box: 78.4 square about the axis, Z 20…51.5. No screws: the
flange lies in the Base's recess on top of the cyclone ring and the deck clamps it.

1. Tube: r `VT_RI`…`VT_RO`, Z `VT_Z0`…`VT_FLANGE_Z1`.
2. Flange: annulus r `VT_RI`…`VT_FLANGE_R` (39.2), Z `VT_FLANGE_Z0`…`VT_FLANGE_Z1`
   (50.0…51.5).
3. Three locating ribs under the flange: annular sectors r `VT_RIB_R0`…`VT_RIB_R1`
   (36.4…37.6), Z `VT_RIB_Z0`…`VT_FLANGE_Z0` (48.8…50.0), each `VT_RIB_SPAN`° wide,
   centred at the angles `VT_RIB_A` about the axis.
4. Three stop tabs inside the top of the tube, at the angles `VT_TAB_A`: each a block
   `VT_TAB_W` (8) wide across, from r `VT_TAB_R0` (19.4) out into the tube wall,
   Z `VT_FLANGE_Z0`…`VT_FLANGE_Z1`. They stop the filter frame rising.

## FilterCandle — body `FilterCandle`, prints top ring down (Z = 49.8 face)

About the axis. A frame that a coarse filter mesh wraps round; it stands on the cup floor
and reaches up inside the vortex tube. Bounding box: 41.8 square about the axis,
Z 4.3…49.8.

1. Top ring: annulus r `FC_R_IN`…`FC_R_TOP` (14…20.9), Z `FC_TOP_Z0`…`FC_TOP_Z1`.
2. `FC_RIBS` (10) ribs: each `FC_RIB_W` wide, spanning r `FC_R_IN`…`FC_R_RIB` (14…17),
   Z `FC_BASE_Z1`…`FC_TOP_Z0` (27.2…48.6), every 36° about the axis.
3. Cone, closing the frame's bottom: revolve about the axis the section (r, Z)
   (`FC_R_RIB`, `FC_BASE_Z1`), (`FC_CONE_R1`, `FC_CONE_Z1`),
   (`FC_CONE_R1` − `FC_CONE_T`, `FC_CONE_Z1`), (`FC_R_RIB` − `FC_CONE_T`, `FC_BASE_Z1`),
   that is (17, 27.2), (4.5, 14.7), (1.5, 14.7), (14, 27.2): a hollow 45° cone, open at
   the top, on whose rim the ribs stand.
4. Post: cylinder r `FC_POST_R` (4.0), Z `FC_POST_Z0`…`FC_CONE_Z1` (4.3…14.7). It closes
   the cone's bottom.

Printed top ring down, the cone's rim bridges the ten 9 mm gaps between the ribs; above
that the cone narrows as it rises and the post caps a 3 mm hole. No air may pass from outside the frame to inside it except between the
ribs: check that the cone and post leave no opening.

## Baffle — body `Baffle`, prints disc down

About the axis. Bounding box: 48 square about the axis, Z 4.3…14.7.

1. Disc: annulus r `BAFFLE_HOLE_R`…`BAFFLE_R` (4.1…24), Z `BAFFLE_Z0`…`BAFFLE_Z1`
   (13.1…14.7).
2. Sleeve under it: annulus r `BAFFLE_HOLE_R`…`BAFFLE_SLEEVE_R` (4.1…5.6),
   Z `FC_POST_Z0`…`BAFFLE_Z0` (4.3…13.1).

It slips over the filter frame's post. The sleeve stands on the cup floor (0.3 clear of
it as modelled, like the post) and holds the disc up against the step under the cone; the disc shields the dust in the bottom of the
cup from the vortex.

## Wheel — bodies `Wheel_L` and `Tyre_L`, print on a side face

Axis along Y through (0, ·, `AXLE_Z`).

1. `Wheel_L`: cylinder dia `WHEEL_CORE_D`, Y `WHEEL_Y0`…`WHEEL_Y1` (75.2…83.2), plus a hub
   boss r `WHEEL_HUB_R` on its inner face, Y 75.0…75.2 (`WHEEL_HUB_T` thick). Bore right
   through both along Y: a dia `BORE_D` (2.9) circle with one flat `BORE_FLAT` (0.95) from
   the axis, on the +Z side: a press fit on the motor's 3 mm D shaft.
2. `Tyre_L`: ring dia `TYRE_ID`…50 (46.4…50) over Y `WHEEL_Y0`…`WHEEL_Y1` (TPU). It
   overlaps the wheel by 0.3 on the radius: a stretch fit.

## MotorCap — body `MotorCap_L`, prints flat on its underside (Z = 31)

A strap that clamps the left drive motor into its cradle; `build.py` mirrors it to
`MotorCap_R`. Bounding box: X ±15, Y 64.5…73.3, Z 31…34.

1. Box |X| ≤ `CAP_X`, Y `CAP_Y0`…`CAP_Y1`, Z `CAP_Z0`…`CAP_Z0` + `CAP_T`.
2. Two countersunk holes through it, countersunk from the top, at `CAP_SCREW`
   (±10.75, 69.5).

It sits 0.25 above the cap bosses of the Base: the screws bend it down to clamp the motor.

## Roll — body `Roll`, prints standing on its −Y end with a brim (TPU)

About the roll axis: everything lies inside the tip circle r `ROLL_R` (14), Y −55…36.
Seen from the −Y end looking along +Y (X to the right, Z up) it turns clockwise.

1. Core: cylinder r `ROLL_CORE_R` (4), Y `ROLL_Y0`…`ROLL_HUB_Y0` (−55…26.5).
2. Hub end: cylinder r `ROLL_HUB_R` (8), Y `ROLL_HUB_Y0`…`ROLL_Y1` (26.5…36), and a flare
   joining it to the core: a cone about the roll axis from r 4 at Y 22.5 to r 8 at Y 26.5.
3. Fins: `ROLL_FINS` (4) flat fins `ROLL_FIN_T` (1.0) thick, each tangent to the core and
   trailing the rotation. `roll_fin_poly(k)` in `layout.py` gives fin k's section as four
   corners in X–Z; it starts inside the core and runs 0.6 past the tip circle. Extrude
   each along Y `ROLL_FIN_Y0`…`ROLL_FIN_Y1` (−55…36) and join it. Then trim away
   everything outside r `ROLL_R` about the roll axis.
4. Drive socket in the +Y end: a regular hexagon `ROLL_SOCKET_AF` (10.0) across flats,
   centred on the roll axis, two corners on the line Z = `ROLL_Z` (that is, pointing
   along ±X), cut from Y `ROLL_SOCKET_Y0` to `ROLL_Y1` (30.4…36), with a 1 mm × 45°
   lead-in chamfer round its mouth at Y 36 (the mouth is 12.0 across flats there).
5. Shaft hole: dia `ROLL_SHAFT_HOLE_D` (4.0) along the axis from the socket's floor on to
   Y `ROLL_SHAFT_HOLE_Y0` (27.5).
6. Rod bore: dia `ROLL_ROD_BORE` (2.9) along the axis from the −Y end, Y −55…26
   (81 deep). The TPU grips the 3 mm steel rod.

With the −Y end on the bed the fins and core start on the bed, the flare is a 45° overhang
and the socket opens upward: nothing bridges except the 2.9 mm bore's end.

## RollHub — body `RollHub`, prints collar down

It presses onto the roll motor's shaft, drives the roll through the hexagonal socket and
centres the roll's end. Bounding box: X 35.7…49.7, Y 30.6…36.8, Z 7…21 (the collar).

1. Hexagon: a regular hexagon `HUB_AF` (9.6) across flats centred on the roll axis, two
   corners on the line Z = `ROLL_Z` (pointing along ±X), Y `HUB_Y0`…`HUB_Y1` (30.6…36.1),
   with a 0.6 mm × 45° chamfer round its −Y end.
2. Collar: cylinder dia `HUB_COLLAR_D` (14) about the roll axis, Y `HUB_Y1`…`HUB_COLLAR_Y1`
   (36.1…36.8). The roll's end runs against it.
3. D bore right through along Y: a dia `BORE_D` (2.9) circle with one flat `BORE_FLAT`
   (0.95) from the axis on the +Z side: a press fit on the 3 mm D shaft.

## Guard — body `Guard`, prints on its underside (Z = 1.2)

A C-shaped plate screwed under the floor: a rail behind the roll and a pad at each end,
nothing ahead of the roll. It carries the end of the roll's rod and backs up the roll
motor. Bounding box: X 18.5…59.7, Y −65.5…67.5, Z 1.2…16.

1. Plate, Z `GUARD_Z0`…`GUARD_Z1`: the union of
   - the rear rail X `GUARD_X0`…33.0 (25.9…33.0), Y `GUARD_Y0`…`GUARD_Y1` (−65.5…67.5);
   - the −Y pad X 25.9…`GUARD_PAD_X1_N` (50), Y −65.5…−56.2;
   - the +Y pad X 25.9…`GUARD_PAD_X1_P` (59.7), Y 37.2…67.5;
   - two tabs X 18.5…25.9, |Y| 46…56.
   Trim away whatever lies outside R `GUARD_R` (82.5).
2. Ramp behind the roll: between the pads (Y −56.2…37.2) the rail's section in X–Z must
   be exactly `GUARD_RAIL`: (25.9, 1.2), (33.0, 1.2), (33.0, 2.0), (30.9, 4.0),
   (29.4, 6.0), (25.9, 6.0). Cut away the polygon (33.0, 2.0), (30.9, 4.0), (29.4, 6.0),
   (29.4, 6.5), (33.5, 6.5), (33.5, 2.0): all three of the first points matter. The top
   face is then 3.5 wide (X 25.9…29.4), followed by two sloped faces down to a front edge
   0.8 high. Check it on a section picture: there must be no vertical step at X 30.9.
3. Rod post on the −Y pad: box |X − `ROLL_X`| ≤ 1.5, Y −61.3…−56.2,
   Z 6…`GUARD_POST_Z1` (12.2). It fills the Base's rod slot under the rod.
4. Motor cradle on the +Y pad: box |X − `ROLL_X`| ≤ `GUARD_CRADLE_X` (5),
   Y `GUARD_CRADLE_Y0`…`GUARD_CRADLE_Y1` (39…62), Z 6…`GUARD_CRADLE_Z1` (8.9). It passes
   between the Base's snap barbs and stops 0.1 under the roll motor.
5. Motor stop wall on the +Y pad: box |X − `ROLL_X`| ≤ 5.9,
   Y `GUARD_STOP_Y0`…`GUARD_STOP_Y1` (62.8…64.8), Z 6…`GUARD_STOP_Z1` (16), less a notch
   |X − `ROLL_X`| ≤ 3.7, Z 9.5…16 for the motor's terminals. It stands behind the motor.
6. Four countersunk holes through the plate, countersunk from below, at `GUARD_SCREWS`.

## Glides — bodies `Glide_F` and `Glide_R`, print on their undersides (`cad/parts/glide.py`)

Each is a disc dia `GLIDE_D` with a 1 mm × 45° chamfer round its bottom edge and a stem
dia `GLIDE_STEM_D` (5.1), `GLIDE_STEM` (5) long, on top, with a 0.5 mm × 45° chamfer
round the stem's top edge. The stem is a press fit in a dia 5.0 hole.

- `Glide_F` at `GLIDE_F` (72, −0.1): disc Z `GLIDE_Z0`…6.0 (0.3…6.0), stem Z 6…11. It
  presses into the Base's glide pillar.
- `Glide_R` at `GLIDE_R` (−79, 0): disc Z `GLIDE_Z0`…4.0, stem Z 4…9. It presses into the
  Tank.

## Tank — body `Tank`, prints on its underside (Z = 4)

A horseshoe wrapped round the rear of the base. Bounding box: X −87.5…−27.6, Y ±83.03,
Z 4…51.5.

1. Outside: the part of disc R `R_OUT` with X ≤ `TANK_X1`, less the corridor block
   X ≥ `TANK_NOTCH_X` (−53.8), |Y| ≤ `TANK_NOTCH_Y`; Z `TANK_Z0`…`TANK_Z1`.
2. Cavity (closed): the same shape 1.6 smaller on every face (disc R 85.9, X ≤ −29.2,
   less the block X ≥ −55.4, |Y| ≤ 42.3; Z 5.6…49.9), less the solids left standing in it:
   - pin pillars X −35.2…−29.2, Y 47…55, mirrored, full cavity height;
   - the ribs of `tank_ribs()`: each `THIN` thick, centred on its Y (mirrored when
     Y > 0), from its front X to its rear X, full cavity height;
   - the glide boss: cylinder dia 9 at `GLIDE_R`, from the cavity floor (Z 5.6) to Z 12.
3. Into the two front faces (X = −27.6) along −X at Y = ±`PIN_Y`: dowel hole dia 4.2,
   6 deep at Z = `PIN_Z`; magnet pocket dia `MAG_D`, `MAG_DEPTH` deep at Z = `MAG_Z`.
4. Fill port dia 10 through the curved wall on the −X axis at Z = 44. Two outlet holes
   dia 1.5 through the bottom at `TANK_OUTLET` (−78, ±7). Glide hole dia `GLIDE_HOLE_D`
   from below at `GLIDE_R`, 5.5 deep (Z 4…9.5); it must end inside the glide boss and not
   break into the cavity.

## Bumper — body `Bumper`, prints on its bottom edge with a brim

Bounding box: X 30.4…87.5, Y ±82.05, Z 13.8…50. Its face stands 4 mm proud of the Base
and 2.5 mm proud of the Top, and it can move back `BUMP_STROKE` (2.4) until the band meets
the front wall. Nothing lies under the band: the bumper rests on the flat undersides of
its two necks, which lie on the bottoms of the keyholes in the Base's front wall.

1. Band: annulus R `R_IN`…`R_OUT` kept where X ≥ `BUMP_X0`, Z `BUMP_Z0`…`BUMP_Z1`.
2. Two hooked tabs, mirrored (described for +Y). They pass through the keyholes: the
   bumper is offered up 10 mm high, pushed back, and dropped.
   - neck: box X `BUMP_HEAD_X0`…`BUMP_NECK_X1` (62.7…73.0), Y `BUMP_TAB_Y` ± 3,
     Z `BUMP_NECK_Z0`…`BUMP_NECK_Z1` (23…31); trim away whatever lies outside R `R_OUT`.
     Its underside is flat (there is no gusset under it);
   - leg under the neck's inner end, for printing only: the plan outline `bumper_leg(+1)`
     ((63.2, 46.3), (64.8, 46.3), (64.8, 49.3), (63.2, 51.3)) extruded
     Z `BUMP_Z0`…`BUMP_NECK_Z0` (13.8…23). It stands on the print bed, and the neck
     bridges from the band to it. `bumper_leg(-1)` is the −Y one (it ends 0.2 above the
     Base's nose floor; the legs may be cut off after printing);
   - hook: the part of the annulus R `BUMP_HOOK_R0`…`BUMP_HOOK_R1` (79.2…81.6) with
     Y from `BUMP_HEAD_Y0` (38.3) to the neck's inner side (46.3), Z 23…31, less
     everything below the plane Z = 23 − `BUMP_HOOK_DROP` + (46.3 − Y): its underside is
     flat for 2 mm next to the neck and then slopes up at 45° to a tip 2 mm thick.
3. Three lips on the inside of the band's top edge, at the angles `BUMP_LIP_A` (0°, 48°,
   −48° about the origin). Each is the annular sector R `BUMP_LIP_R0`…`R_IN` (83.9…85.9)
   over an arc `BUMP_LIP_W` (8) long centred on its angle
   (`arc_span(BUMP_LIP_W, R_IN, a)`), Z `BUMP_LIP_Z0`…`BUMP_Z1` (46…50), less everything
   below the 45° cone through (R 85.9, Z 46) and (R 83.9, Z 48): the underside slopes up
   from the band's face to the lip's inner edge, so it prints without support. The lips
   lie in notches in the top of the Base's front wall and under the Top's deck plate,
   which stops the bumper lifting more than 2 mm.

## Reference bodies (bought parts, for fit checks only) — `cad/parts/refs.py`

- `Ref_Motor_L` (drive N20 with encoder allowance), about the motor axis (along Y through
  X 0, Z `AXLE_Z`): gearbox box X ±5, Z 19…31, Y `M_YG`…`M_Y1` (64.5…73.5); motor can: the
  part of a cylinder r 6 about the motor axis that lies within |X| ≤ 5, Y `M_Y0`…`M_YG`
  (49.5…64.5); encoder allowance box X ±`N20_TAIL_X` (7), Z 17…33, Y `M_YT`…`M_Y0`
  (40.5…49.5); shaft dia 3 along Y from 73.5 to `SHAFT_Y1` (83.5), with its flat: the part
  of the shaft above Z = 26.0 is cut away over its whole length. `build.py` mirrors it to
  `Ref_Motor_R`.
- `Ref_RollMotor` (N20, no encoder), about the roll axis: gearbox box X `ROLL_X` ± 6,
  Z 9…19, Y 38.6…47.6; motor can: the part of a cylinder r 6 about the roll axis that lies
  within |Z − `ROLL_Z`| ≤ 5, Y 47.6…62.6; tail box X `ROLL_X` ± 3.5, Z `ROLL_Z` ± 3.5,
  Y 62.6…64.6; shaft dia 3 along Y from 28.6 to 38.6, with its flat: the part above
  Z = `ROLL_Z` + 1.0 cut away.
- `Ref_Pin`: the roll's steel rod, dia 3 along Y from `ROLL_ROD_Y0` to `ROLL_ROD_Y1`
  (−61…26) on the roll axis.
- `Ref_Cell_A`, `Ref_Cell_B`, `Ref_Cell_C`: dia `CELL_D`, axis height `CELL_Z`. A: axis
  along X from −34 to 34 at Y = `CELL_A_Y`; B: the same at Y = −`CELL_A_Y`; C: axis along
  Y from `CELL_C_Y0` to `CELL_C_Y1` at X = `CELL_C_X`.
- `Ref_FanMotor`, about the axis: bell r 13.95, Z 54…69.5; base r 14, Z 69.5…73.5;
  stub dia 5, Z 46…54; nut dia 9, Z 46.5…51.
- `Ref_Cam`: box X 76.5…83, |Y| ≤ 4, Z 60…68 (camera lens module).

Overlaps the clash check should report, and no others; each is a deliberate fit: `Roll`
with `Ref_Pin` (the rod in its bore), each wheel with its tyre (stretch fit) and with its
motor (shaft in the D bore), `RollHub` with `Ref_RollMotor` (shaft in the D bore),
`Glide_F` with `Base` and `Glide_R` with `Tank` (stems).
