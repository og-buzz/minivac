# Printability review (FDM, 0.4 mm nozzle, SPEC.md orientations, no supports)

> **Which design this covers:** the iteration before Minivac 0.1 (called v0.4 in the text). `REVIEW.md` lists what was changed in response, and `review-recheck.md` re-measures each finding on the 0.1 design. Scripts and data files mentioned here were working files and are not in the repository; the pictures are.

Reviewer lens: can each of the 15 printed bodies be printed as SPEC.md says, and is it geometrically sound.
Date 2026-12-02. Nothing under `cad/parts`, `cad/layout.py`, `cad/SPEC.md`, `cad/build.py`, `README.md`, `cad/build/` was touched; `build.py` was not run.

## Method (so the numbers can be reproduced)

- Each built body (`cad/build/<name>.sc`) was exported to a fine STL with `solidcraft-cli run --in build/<name>.sc --out cad/out/review_print/<name>.stl --quality fine`.
- Each STL was moved into the SPEC print orientation and sliced by my own numpy slicer (`cad/out/review_print/pa.py`, `s3.py`, `s5.py`, `s6.py`): 0.2 mm layers, 0.1 mm pixels. The STL has small cracks at some heights, so each slice is a majority vote of three slices 0.017 mm apart.
- Unsupported area = pixels of layer N that are not within 0.3 mm of layer N-1 (a 45 degree overhang moves 0.2 mm per layer). "Free span" = twice the largest distance from an unsupported pixel to the nearest supported pixel (exact, brute force).
- Thin walls: opening with a disc of diameter 1.0 mm and 0.6 mm on every fifth layer (1 mm steps), residue blobs over 0.6 mm^2. Narrow gaps: closing with diameter 0.8 mm. Thin horizontal plates: vertical runs under 1.2 mm over 1 mm^2 on every layer. Shells: vertex-welded connectivity of each STL (a second shell with negative volume is a closed void).
- Pictures are my own slice renders (grey = material, light grey = supported by the layer below, red = unsupported, blue grid = 10 mm in the print frame). All were opened and read.

Print frame sizes (bed footprint x height, mm), from the STLs: Base 141.5 x 167.1 x 46; Top 175 x 175 x 21.5; Lid 170 x 170 x 1.6; Impeller 64 x 64 x 12.9; Cup 76.2 x 86 x 22; VortexTube 60 x 60 x 28; FilterCandle 41.8 x 41.8 x 19.2; Wheel_L/Tyre_L 50 x 50 x 8; MotorCap 26 x 9.8 x 2.4; Roll 21.6 x 24 x 94; RollHub 7 x 7 x 4.5; Guard 48 x 133 x 22; Tank 59.9 x 166.1 x 47.5; Bumper 59.9 x 166.1 x 41. All fit 180 x 180. All bodies are one connected shell except the Base (one shell plus a closed void, finding 3).

## Findings

Picture paths are under `cad/out/review_print/`.

| # | Part | Where | What | Measured | Severity | Picture |
|---|------|-------|------|----------|----------|---------|
| 1 | Tank | cavity roof, Z 49.9 (print z 45.9) | Whole cavity roof is a bridge. Supports are only the outer walls, two pillars and four 1.2 mm ribs (20 long). The roof skin is 1.6 mm and must hold water. | 4050 mm^2 unsupported, largest free span 22 mm (11 mm from any support, at X -67, Y -34), ribs 22 mm apart | SHOULD FIX (near blocker: will sag; watertightness doubtful) | `tank_layers.png` (right panel red), `tank_vsec_y0.png` |
| 2 | Base | ring above the cyclone inlet, Z 50...52 (print z 44...46) | The inlet cut removes the ring from Z 26 to 50, leaving a 1.6 wide, 2 mm tall ring arc over it. It touches the duct outer wall only near X -7 and joins the ring again at X 18.7. A single-strand bridge. | 43 mm^2, free span about 17 mm, X -7.4...18.3, Y -37.5...-23.1 | SHOULD FIX | `base_unsupported_layers.png` (bottom right) |
| 3 | Base | closed void under the duct floor, X -2.3...26, Y -37.8...-22.8, Z 7.6...24.7 | The duct floor (Z 24.7...25.9) sits over a pocket sealed by the floor, both duct walls, the ring and the wheel-box wall. STL shell 2 has volume -3917 mm^3. The pocket's roof is a 1.2 mm bridge that can never be supported (no access). | void 3917 mm^3; roof 253 mm^2 unsupported, free span about 12 mm (14.3 mm wide at the widest), roof 1.2 mm thick (print z 18.7...19.9) | SHOULD FIX | `base_vsec_y-30.png` (closed box at X 10...27), `base_unsupported_layers.png` (bottom left) |
| 4 | Base | roll tunnel roof, Z 24.2...25.4 | Flat 11 mm wide roof between the 45 degree chamfers, 1.2 mm thick, 61 mm long (Y -22.8...39) and 24 mm long (Y -62.2...-37.8). The chamfers are exactly 45 degrees, so they print; the flat is a bridge. | 922 mm^2, free span 11.6 mm (largest distance 5.8 mm) | NOTE (at the limit of a clean bridge; needs good cooling) | `base_unsupported_layers.png` (top right), `base_vsec_x40.4.png` |
| 5 | Base | roll motor pocket roof, Z 16.1...17.3, X 34.3...46.5, Y 40.6...67 | Flat bridge over the pocket, 1.2 mm roof, wire notch 6 x 5 in it. | 274 mm^2, free span 12.4 mm (12.2 wide x 26.4 long) | NOTE | `base_unsupported_layers.png` (top left), `base_vsec_x40.4.png` |
| 6 | Impeller | cup wall, r 14.5...15.5, Z 51...62.4 | Wall is 1.0 mm. SPEC rule 5 says no wall under 1.2 mm. Thin-wall check flags the whole circle at r 15 (blobs 3...4.5 mm^2, nine sampled layers). The cup wall holds the end plate load on the M5 stub. | 1.0 mm (= IMP_CUP_R1 - IMP_CUP_R0) | SHOULD FIX | `impeller_vsec_y0.png` (wall at X -28 and X 2), `impeller_layers.png` |
| 7 | Impeller | cup end plate, Z 51...54, printed at the top (print z 9.9...12.9) | Stated exception: a 28.3 mm disc with a 5.2 mm hole hangs over the cup. Support inside the cup is removable from the bed side (the back plate is an open annulus, 29 mm hole on the bed). Blades (1.2) stand on the back plate only, no bridges. | 614 mm^2, free span 24 mm | NOTE (expected) | `impeller_layers.png` (right), `impeller_vsec_y0.png` |
| 8 | Roll | whole body, printed on its +Y end | 94 mm tall, TPU, six 1.6 mm blades on a 14 mm core. Bed contact is the blade ends plus the core ring. Tip-over angle about 14 degrees (CoM 47.7 mm up, footprint radius 12). | height 94, bed contact 146 mm^2, aspect 94 : 24 | SHOULD FIX (will wobble and lift in TPU; needs a brim or a split into shorter pieces) | `roll_layers.png` (left), `roll_vsec_x40.4.png` |
| 9 | Roll | blades over the two guard-rib notches, Y -25 and Y 7 (print z 33.5 and 65.5) | Where the blades start again above each 5 mm notch their underside is flat and hangs off the core. Twelve stubs. | each 5 mm radial cantilever x 1.6 wide, 7.5 mm^2, 12 stubs | SHOULD FIX (TPU cantilevers will droop; the notch top could be a 45 degree chamfer) | `roll_layers.png` (right panel red) |
| 10 | Bumper | whole body | A 1.6 mm wide curved line is the only bed contact for a wall 41 mm tall and 217 mm long. CoM (65.9, 0) is inside the arc's hull, so it will not fall over, but it has no adhesion area and will peel or wobble. | bed contact 346 mm^2, 41 mm tall, wall 1.6 | SHOULD FIX (needs brim; or print in two halves) | `bumper_layer.png` |
| 11 | FilterCandle | bottom ring Z 26...27.2 (print z 18...19.2) | Ring r 14...17 is 1.2 thick and is carried only by the six ribs (1.6 wide): six curved strands bridging between ribs. | 253 mm^2, six spans of about 14.6 mm arc x 3 mm wide, free span 15 mm | NOTE (small, strands will sag a little; ring is only a frame) | `filtercandle_layers.png` (right panel red) |
| 12 | Top | whole disc | 175 mm disc on a 180 x 180 bed leaves 2.5 mm each side, so no brim is possible. A 175 mm, 1.6 mm plate also warps. | footprint 175 x 175 | NOTE | `top_layers.png` |
| 13 | Lid | whole disc | 170 mm disc, 1.6 mm. Same remarks, less tight. | 170 x 170 x 1.6 | NOTE | `lid_layer.png` |
| 14 | Top, Lid | countersinks from the top in 1.6 mm plates | M3 countersink dia 6.4 over a 3.4 hole is 1.5 deep, leaving a 0.1 mm straight land; M2 (dia 4.4) leaves 0.5. A ring 1.1 mm wide around each hole is under 1.2 mm thick (a cone). Same at the four Lid holes. | land 0.1 mm (M3), 0.5 mm (M2) | NOTE | vertical-run list in `log5_TT.txt` (Top) and `log5_o.txt` (Lid) |
| 15 | Base | where the cyclone ring (r 39.4) meets the corridor walls, bulkhead and roll-chamber wall | Tangent contacts leave wedge slits of zero width at the tip. The ring touches the bulkhead face (X -52.8) and the chamber wall (X 26) along a line only; the corridor walls overlap it by 0.3 mm. The slicer will fuse the slits. | 8 slits, 1.2...1.7 mm^2, 1.5...3.6 mm long, whole height Z 8...52 | NOTE | `base_unsupported_layers.png` (circle outline), log `log5_Base.txt` |
| 16 | Base, Tank, Top, Guard | horizontal-axis holes | Dowels dia 4.2 x 6 deep (Base x2, Tank x2), magnet pockets dia 6.3 x 2.3 deep (Base x2, Tank x2), Tank fill port dia 10, Top camera window dia 9, charge jack dia 8.2, distance and side sensor windows 10 x 6, exhaust port 9 wide, Guard end-plate hole dia 3.3. All are cuts in 1.2...1.6 mm walls; tops are bridges of at most 10 mm over a single wall strand. | largest flat top 10 mm | NOTE | overhang clusters from `s2.py` (flat tops listed per part) |
| 17 | Base | snap groove r 37.8...38.2, Z 23.3...24.7; Cup bead 0.5 | Groove depth 0.4 mm, bead height over the wall 0.5 mm, both on 1.2...1.6 mm walls. The groove roof (0.4 mm ledge) prints; the bead underside is a 0.5 mm flat ledge. Both are about one extrusion width. | 0.4 mm, 0.5 mm | NOTE | `cup_vsec_y0.png` (bead at Z 19.6), red outline in `base_unsupported_layers.png` |
| 18 | Guard | four countersinks from below | 90 degree cones printed from the bed: wall at exactly 45 degrees, no support. | normal z -0.71...-0.73 | NOTE | `guard_layers.png` |
| 19 | Wheel_L, Roll | D bore dia 3.1 (flat 1.05) and pin hole dia 2.9 | Printed holes shrink 0.1...0.2 mm. A 3.0 mm shaft will need reaming. The pin hole (2.9) is meant to be a press fit; it may not go in at all after shrinkage. | 3.1 and 2.9 mm | NOTE | `wheel_layer.png` |
| 20 | Tyre_L | ring dia 47...50 on a 47 core | Zero interference with Wheel_L (core 47.0 = tyre bore 47.0). Not a print problem, but nothing holds the tyre on. | 0.0 mm | NOTE | n/a (STL sizes) |

No BLOCKER was found: every body slices, fits the bed and is one connected lump. Findings 1, 2, 3 and 6 are the ones I would fix before printing.

## Checked and found fine

- Wall thickness: no solid thinner than 1.0 mm anywhere except the Impeller cup wall (finding 6) and small blade-tip corners (Impeller, blobs 0.6...0.7 mm^2 at r 32, acute tips only). All 1.2 mm walls pass the 1.0 mm opening test. Base, Top, Tank, Guard, Cup, VortexTube, Roll, Bumper: no flagged thin wall on any sampled layer.
- Bed fit: all 15 fit 180 x 180; Top 175 is the tightest. Tank and Bumper (166 mm) fit across the diagonal too.
- Connectivity: Top, Lid, Impeller, Cup, VortexTube, FilterCandle, MotorCap, Roll, RollHub, Guard, Tank, Bumper, Wheel_L/Tyre_L (printed as one STL, welded at the 47 mm face) are single shells; no attachment by an edge or a thin neck was found on any layer (every island overlaps the layer below by more than a pixel, except the intended bridges listed above).
- Base: floor, corridor, cradles, bosses, front wall and chambers print upward from the bed with no overhang over 45 degrees except the bridges in findings 2...5. Roll chamber chamfers are exactly 45 degrees. Pilot holes and wire notches are vertical or tiny.
- Top: all walls (scroll 1.2, outer 1.6, trays 1.2) rise from the deck; the only overhangs are the window tops (finding 16). The scroll, exit channel, exhaust port, trays and bosses look as the spec describes (`top_layers.png`).
- Wheel_L, Tyre_L, MotorCap, RollHub, Lid, VortexTube, Cup (apart from the bead): flat bed contact, vertical holes, no overhang or bridge. VortexTube flange is 1.6 mm, tube wall 1.2, 28 mm tall, stable (`vortextube_vsec_y0.png`).
- Guard: plate, ribs (2.0 x 1.4), window and 1.6 mm end plate print from the bed; the end plate sits on solid plate (`guard_layers.png`).
- Closed voids: only the one in finding 3. The Tank cavity is open through the dia 10 fill port and two dia 1.5 outlets (the outlets will close or need drilling).

## Could not check

- No slicer was run: real bridge sag, TPU behaviour (Roll, Tyre), warping of the 175 mm discs and adhesion of the Bumper line are judged from geometry only.
- Mirrored parts (Wheel_R, Tyre_R, MotorCap_R) and the reference bodies were not examined; they are mirrors in `build.py`.
- Thin-wall tests ran on every fifth layer (1 mm steps) at 0.1 mm pixels; features under about 1 mm tall or under 0.1 mm wide could be missed. Knife edges at the 0.1 mm land of countersinks were found from the vertical-run test only.
- Hole diameters of the horizontal holes come from the spec and the slice flats, not from a feature-by-feature measurement of each cylinder.
- Whether the Base void (finding 3) is really sealed in use is read from the STL shell count and the y = -30 section, not from an airflow check.
- Fit and function (fan clearances, screw lengths, motor fit) are outside this lens.
