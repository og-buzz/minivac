# Minivac 0.1: final check of the revised design

> **Which design this covers:** the second revision towards Minivac 0.1, one revision before the release. Its findings F1 to F4 were fixed afterwards and re-measured in `review-final-addendum.md`; `REVIEW.md` has the summary.

Reviewer: Claude (independent check), 2026-12-02.

What was checked: the earlier findings N1 to N14 and S4 of `docs/review-recheck.md` against the
rebuilt assembly `cad/out/minivac_assembly.sc` (30 bodies, built 18:25) and the per-part files in
`cad/build/`, and whatever the revision may have broken. `cad/SPEC.md` and `cad/layout.py` were read for
intent only; every number below marked [M] was measured on the model, every number marked [E] is an
estimate. Nothing under `cad/parts`, `cad/layout.py`, `cad/SPEC.md`, `cad/build.py` or `cad/build/` was
changed, no file in `cad/out/` or `docs/` was overwritten, and the assembly was never saved: every test
ran on copies inside `solidcraft-cli run --in`.

Frame: X forward, Y left, Z up, floor Z 0, wheel axle X 0 Z 25, cyclone and fan axis (−13.1, 0), roll
axis X 42.7 Z 14. As modelled the fin tips sit at 57 to 61°, 147 to 151°, 237 to 241° and 327 to 331°
(from +X towards +Z; `rotsign.py`), so where the angle matters the tip circle r 14 or a turned copy was
used.

## Evidence

All scripts and results are in `cad/out/review_final/`. Large raw point lists were deleted once their
summaries were written; running a script recreates them.

| Evidence | Script → result | Method |
|---|---|---|
| Overlaps and near contacts, all 30 bodies | `clash.py` → `clash_result.json` | `inspect.interference` (all pairs) and `inspect.clearance` (exact faces, pairs closer than 0.5 mm) |
| Fit sizes | `fits.py` → `fits_result.json` | cylinder radii and flat positions from `model.faces` |
| Mass, centre of mass, water | `mass.py`, `tankcav.py` → `mass_result.json`, `tankcav_result.json` | volumes and centres from `solidcraft-cli eval`; water = tank envelope less the Tank body |
| Rest poses | `balance.py` → `balance_result.json` | lowest centre of mass with every support at or above the floor (method of the re-check) |
| Motion tests | `moves.py`, `moves2.py`, `moves3.py` → `moves_out.txt`, `moves2_out.txt`, `moves3_out.txt` | a copy moved (or turned) in steps, then `inspect.interference` against its neighbours |
| Swept envelopes | `sweep.py` → `sweep_result.json` | cylinders of the swept radius (tips 14, core 4, hub end 7, tang 6.708, collar 4), `inspect.clearance` |
| Wall positions, slits, gaps | `probes.py`, `probes2.py`, `probes3.py`, `wirepath.py`, `rim.py` → `*_result.json`, `probes_out.txt` | lines of points 0.05 mm apart, `inspect.classify_points` |
| Bumper against an obstacle | `wall.py` → `wall_result.json` | a flat wall box brought to R 87.45 from 19 directions, `inspect.interference` |
| Bumper tabs pushed in | `tabs_roof.py`, `seal_tabs.py` → `tabs_roof_result.json`, `seal_tabs_result.json` | bumper copy cut to its tabs, `inspect.clearance` |
| Open areas | `stations.py`, `stations2.py` → `stations_result.json`, `stations2_result.json` | 0.2 mm slab across the passage, every blocking body cut out, area = volume / 0.2 |
| Seal faces under the deck | `seal_tabs.py` | Base at Z 51.4 less a copy of the Base moved down 0.3 |
| Debris through the roll | `pocket.py` → `pocket_result.json` | 2D section normal to the roll axis: largest circle a pocket between two fins carries at each roll angle |
| Air throats past the roll | `airgaps.py` → `airgaps_result.json` | 2D: each fin tip's clearance to the walls, averaged over a quarter turn [E] |
| Fan against system | `fan_system.py`, `chart.py` → `fan_system_out.txt`, `fig_fan_vs_system.png` | same fan model, K values and items as `cad/out/review_recheck/fan_system.py`; pickup re-modelled as a small network |
| Insert walls | `inserts.py` → `inserts_result.json` | radial probes every 5° at three depths, 0.05 mm steps |
| Printability | `print/` (`export.py`, `s3.py`, `lay.py`, `bed.py`, `log_*.txt`, `bed_result.json`) | the earlier slicer on fresh fine STLs exported from the assembly, in the SPEC orientations, 0.2 mm layers, no supports |

Pictures (all opened and read):

- `sec_y0_roll_guard.png`: section Y 0 seen from −Y, front to the right. Roll with its four tangent
  fins, rear wall, front wall and 45° roof, the guard rail (green) with its ramp and the vertical step
  at X 30.9.
- `sec_y-49.3_keyhole.png`: section Y −49.3. The chamber roof ends at X 58 and the chamber front wall
  is missing from Z 14 up: the keyhole cut has opened the chamber into the nose cavity; bumper gusset
  and band on the right.
- `sec_z7.9_snap_fingers.png`: plan section Z 7.9 at the roll-motor pocket. The two fingers with their
  barbs, slits and floor relief slots, the guard cradle between the barbs, the stop wall, the guard
  boss.
- `print_filtercandle_cone_rim.png`: FilterCandle at print z 22.5 / 22.7 / 23.1. Ribs, then the cone's
  rim bridging between them (red), then the cone.
- `print_base_nose_layers.png`, `print_base_roof_pocket_layers.png`: Base in print orientation at the
  raised nose floor (red bays) and at the roll-motor pocket roof and the 45° roof (nothing red).
- `fig_fan_vs_system.png`: fan against system.

---

## 1. The earlier findings

Counts: 15 findings: 9 fixed, 2 partly fixed, 4 not fixed (three of them on parts the revision did not
touch), none worse.

| Id | Finding (re-check) | Verdict | Measurement behind it |
|---|---|---|---|
| N1 | Roll lifts the drive wheels | **FIXED** | Tip circle r 14 about Z 14 reaches Z 0.000, the same height as the tyre bottoms [M]; glides at Z 0.300 [M]. No pose lifts the wheels with rigid fins. Tank on: wheels + Glide_R, tips 0.154 above the floor. Tank off: wheels 606 g + roll 80 g. Margin is small: 0.15 mm (section 3) |
| N2 | Debris over 4 mm cannot pass the roll | **FIXED, at the limit** | Largest rigid sphere a pocket carries under the core: 10.0 mm with a tip on the floor, 10.1 in the rest pose (`pocket.py`). Set by core r 4 at 10 mm above the floor. No margin (section 4) |
| N3 | Bumper hangs 3.45 low | **FIXED** | Drops 0.20 (free at −0.20, contact at −0.21) onto the nose floor's edge and the two rest ribs (section 5). But see new finding F1 |
| N4 | Most air goes round the mouth | **FIXED [E]** | Rear slot share now 14 to 17 % (was 38 %), mouth 76 to 81 %; pickup loss 99 / 140 / 240 Pa (was 186 / 426 / 806). A new 55 mm² hole into the chamber takes 5 to 8 % (F2) |
| N5 | Roll motor falls out with the guard off | **FIXED** | Guard off: motor + hub free down to 0.30, contact at 0.35 on both barbs, held (overlap 9.1 mm³ at 3 to 10 mm down). Fingers free on three sides, joined only above Z 17.1 (section 7) |
| N6 | Filter frame base: 28 mm round bridge | **FIXED** | No round bridge. Ten short arc bridges where the cone's rim spans between the ribs: 22.5 mm² each, span 8.8 mm, 225 mm² in all. The SPEC's "no bridge" is not quite true |
| N7 | Tunnel roof ledge 5 to 11 mm | **FIXED** | 45° roof; slicer finds nothing unsupported between print z 13.3 and 18.9 (the old ledge, 820 mm² at z 18.3, is gone) |
| N8 | Glide stems with clearance | **FIXED** | Stems r 2.55 in holes r 2.50: 0.05 radial interference; overlap 3.59 mm³ each, Z 6.0 to 10.55 (front), 4.0 to 8.55 (rear) |
| N9 | Vortex-tube flange on a bare seat, foam the only barrier | **NOT FIXED** | Parts unchanged; not re-measured |
| N10 | Tube entry past the cone 477.5 mm² | **NOT FIXED** | Cone now hollow, outside unchanged: 540.5 mm² at Z 26.6 [M], 477.5 at the rib foot (Z 27.2, r 17 to 21) |
| N11 | 0.9 mm slivers at the flange recess | **NOT FIXED** | Slicer flags the same four places, print z 44.1 to 45.1; rear wall top 0.9 wide over 9.7 mm at the ring |
| N12 | Lid countersink land 0.7; M3 × 8 into the fan motor | **PARTLY FIXED** | SPEC now asks for M3 × 5 in the four fan-motor holes. Lid unchanged since the re-check (land 0.7, not re-measured) |
| N13 | Dry COM behind the axle | **NOT FIXED** (now harmless) | Dry COM X −1.27 (was −1.02): 12.4 g on Glide_R, rocks forward above 0.28 m/s² of braking. It now rocks 0.2° onto a fin tip or Glide_F, both within 0.55 mm of the floor |
| N14 | Roll prints on 68 mm², tip-over 8° | **PARTLY FIXED** | 97.2 mm² on the bed, tip-over 13.1° (COM 44.0 high, hull edge 10.2 from it); the stance is the 1.0 mm TPU fin ends. Still needs the brim |
| S4 | Drive motor slides inward | **FIXED** | −Y 0.10 free, 0.12 contact on the stop lugs (Y 64.4, Z 19 to 20.4), before the encoder allowance reaches the corridor wall (0.25). Lowering from above past the lugs: free |

---

## 2. Clash table (question 1)

Overlaps: exactly eight, each a deliberate fit where intended [M]:

| Pair | Overlap mm³ | Where | Size of the fit |
|---|---|---|---|
| Wheel_L / Tyre_L, Wheel_R / Tyre_R | 352.1 each | Y ±75.2 to 83.2, r 23.2 to 23.5 | tyre ID 46.4 on rim 47.0: 0.3 radial |
| Wheel_L / Ref_Motor_L, Wheel_R / Ref_Motor_R | 3.68 each | Y ±75.0 to 83.2, Z 23.5 to 26.0 | D bore r 1.45 with flat 0.95 on D shaft r 1.50 with flat 1.00: 0.05 on the round and on the flat (0.449 mm² × 8.2 mm) |
| Roll / Ref_Pin | 37.53 | Y −55 to 26 on the roll axis | bore r 1.45 on rod r 1.50: 0.05 radial, 81 mm engaged |
| RollHub / Ref_RollMotor | 2.38 | Y 31.5 to 36.8 | same D fit as the wheels, 5.3 mm long |
| Base / Glide_F | 3.59 | (72, −0.1), Z 6.0 to 10.55 | stem r 2.55 in hole r 2.50: 0.05 radial |
| Glide_R / Tank | 3.59 | (−79, 0), Z 4.0 to 8.55 | same |

A 0.05 mm radial interference (0.1 on the diameter) is smaller than the usual FDM error on a 3 to 5 mm
hole (often 0.1 to 0.2 undersize) [E]: whether these grip, slide or refuse to go together is set by the
printer, not the model.

Contacts at 0 mm (seats, all intended): Base–Top, Base–Cup (flange), Base–VortexTube (flange on ring),
Base–Guard, gearbox faces on the front plates and on the roll pocket's end wall, MotorCap on each motor,
Top–Lid, Lid and Impeller on the fan motor, Baffle under the cone. Nearest non-contacts: Guard cradle
0.10 under the roll motor, roll end 0.10 from the hub collar, rod 0.15 below the rod slot's top, bumper
0.20 above the nose floor, collar 0.20 from the end wall, rod 0.30 above the guard post, cup flange 0.30
from the guard. Nothing touches that should not. The clash table does not show three real problems
found below (F1 bumper flush with the robot, F2 hole in the chamber, F3 guard step 0.26 from the fins).

---

## 3. Balance and the roll on the floor (question 2, N1)

Same assumptions as the re-check (printed parts solid, PLA 1.24 g/cm³, TPU 1.21 for the roll and tyres,
N20 × 3 at 10 g, 18650 × 3 at 46 g, drone motor 30 g, electronics 60 g at X 55 Z 62), plus the
3 × 87 mm steel rod (4.83 g at X 42.7 Z 14) and the roll motor at its new place. Water as measured: full
cavity 179.3 ml at X −58.5 Z 27.8; to the fill-port lip (Z 39) 135.0 ml at X −58.4 Z 22.3 [M].

| State | Mass, g | COM X | COM Z | Re-check |
|---|---|---|---|---|
| Printed parts | 504.2 | −3.13 | 36.8 | 521.4, −2.25 |
| Dry | 767.0 | −1.27 | 43.8 | 779.4, −1.02 |
| Filled to the port lip (135 ml) | 902.0 | −9.82 | 40.6 | 914.4, −9.50 |
| Full (179 ml) | 946.3 | −12.11 | 40.8 | 958.7, −11.77 |
| Tank and Glide_R off, dry | 686.3 | +4.97 | 45.7 | 698.8, +5.12 |

Electronics at X 40 or 70 instead of 55: dry COM −2.44 or −0.09.

Supports [M]: tyres r 25 about (0, 25); roll tip circle r 14 about (42.7, 14) (rigid fins, any tip may
point down); Glide_F and Glide_R flat Ø8 at Z 0.300, chamfered to Ø10 at Z 1.3; tank rear edge
(−87.5, 4.0); cup Z 2.8; guard Z 1.2; base floor Z 6.

| State | Roll | Stands on | Pitch (+ nose up) | Loads, g | Clear of the floor, mm |
|---|---|---|---|---|---|
| Dry | rigid, any tip down | wheels + Glide_R | +0.207° | wheels 754.6, Glide_R 12.4 | tip circle 0.154, Glide_F 0.546, guard 1.27, cup 2.61, tank edge 3.68 |
| Dry | tips at ±45° | wheels + Glide_R | +0.207° | same | roll 3.88, Glide_F 0.546 |
| Lip 135 ml | rigid, any tip down | wheels + Glide_R | +0.207° | wheels 794.5, Glide_R 107.5 | tip circle 0.154, Glide_F 0.546 |
| Full 179 ml | rigid, any tip down | wheels + Glide_R | +0.207° | wheels 807.4, Glide_R 138.9 | tip circle 0.154, Glide_F 0.546 |
| Tank off | rigid, a tip down | wheels + roll | 0.000° | wheels 606.5, roll 79.8 | Glide_F 0.300, guard 1.2, cup 2.8 |
| Tank off | tips at ±45°, or fins folding | wheels + Glide_F | −0.226° | wheels 640.6, Glide_F 45.7 | roll 3.56, guard 0.96 |

- **Can any pose lift the wheels with rigid fins?** No. The tips reach exactly the tyres' floor line and
  both glides are 0.3 higher, so any line through two supports that excludes the wheels passes above
  the tyre contact (roll tip to Glide_R: 0.10 above it at X 0). The roll can share load with the wheels
  (tank off), never take it from them.
- **Margins are tenths of a millimetre.** Tank on, the tips clear a hard floor by 0.154 mm. Two effects
  of the same size are not in the model [E]: a TPU tyre stretched 0.3 mm onto its rim stands about
  0.29 mm proud of its modelled Ø50 (lifts the roll further); tyre squash under 3.8 N per wheel takes
  some of that back.
- **Load on the roll.** Static: 0 with the tank fitted; 79.8 g (0.78 N) tank off with a tip down.
  Dynamic [E]: dry robot braking at 0.3 g rocks forward and puts about 210 g (2.1 N) on a downward tip.
  **Glide_F takes over after 0.169 mm of fin give** (from wheels + roll to wheels + Glide_F).
- **Fin stiffness [E].** A fin is 1.0 thick, 90 wide, 11.2 free from core to tip, leaning 13.2° from
  radial at the tip (tangent to r 3.2). A radial tip load is 97 % along the fin and 23 % across it.
  Radial compliance ≈ L³ sin²13.2°/(3EI) + L cos²13.2°/(EA) = 3.4/E mm/N (E in MPa). For printed TPU
  95A, E 12 / 26 / 50 MPa: **about 3.5 / 7.7 / 15 N/mm**. It folds (Euler, fixed-free) at
  π²EI/(4L²) ≈ 1.8 / 3.8 / 7.3 N. So the tank-off 0.78 N bends a tip about 0.10 mm (0.05 to 0.22):
  usually less than the 0.169 that brings Glide_F down. Glide_F takes over above about 1.3 N.
- **"The fins bend rather than prop" is only partly credible.** Under 1 N a downward fin props like a
  stiff spring (≈ 8 N/mm). It gives way only above about 4 N. With the tips level with the tyres it no
  longer matters for traction.
- Dry, the robot rocks forward at braking above 0.28 m/s² (lip 2.38, full 2.91). It now rocks 0.2°
  onto a fin tip or Glide_F.

---

## 4. Debris path (question 3, N2)

Largest rigid sphere at each stage, from the floor ahead of the bumper to the cup:

| Stage | Limiting opening | Largest sphere, mm | Evidence |
|---|---|---|---|
| Floor ahead of the robot, under the nose | raised nose floor's underside Z 12.0, out to R 87.5; the band (Z 13.8, resting 13.6) is above it | 12.0 | `probes.py`: nose floor Z 12.0 to 13.6 at X 62 to 86 |
| Mouth lanes | Z 0 to 12; lanes 17.6 (Y −56..−38.4), 17.7, 17.6, 17.7, 17.6 (19.4..37); beside the glide disc 13.2 (Z 0.3 to 6), beside the pillar 14.2 (Z 6 to 12) | 12.0 | probes X 60 to 86; slab X 70: 1036.9 mm² |
| Into the chamber | front-wall opening Z 0 to 12, Y −56 to 37 | 12.0 | slab X 59.8: 1117.2 mm² |
| Into a pocket (pocket facing the mouth) | open front | 12.8 to 15.1 | `pocket.py` |
| **Under the roll** (pocket passing the bottom) | **core r 4 to the floor: 10.0 with a tip on the floor, 10.15 in the rest pose** | **10.0 to 10.1** (best angle 12.8 to 12.9) | `pocket.py`: worst at pocket middle −70 to −77.5° |
| Up the guard's ramp | ramp face 1.38 from the tip circle; the pocket between ramp and core | 11.2 | `pocket.py`, as-built guard section |
| Up the rear wall into the collector | tip circle 1.5 from the wall; pocket core to wall | 11.3 to 12.9, then the pocket opens upward (≥ 13.5) | `pocket.py` |
| Collector | X 27.2 to 42.7 (15.5) × Z 28 to 51.5, 375.5 mm² at Y 20, −10, −45 | 15.5 | slabs |
| Duct opening and duct | 15 × 25.6 (opening), 15 × 26.1 (duct) | 15.0 | slabs: 384 + 7.5 (foam gap), 391.5 mm² |
| Inlet, annulus, into the cup | 15 × 24; r 22.2 to 37.8; r 22.2 to 36.4 | 15.0, 15.6, 14.2 | parts unchanged since the re-check |
| Past the baffle | baffle edge r 24 to the cup wall r 36.4 | 12.4 | (the baffle is not held at its height, F5) |

The pocket calculation uses the real tangent-fin section (four fins 1.0 thick, centre lines tangent to
r 3.2, trailing, trimmed at r 14; checked against the model's tip angles). The walls are as built
(guard rail with its step, rear wall from Z 6, front wall from Z 12, 45° roof), and the floor is 0 or
0.154 below the tip circle. A sphere counts as carried only if its centre stays inside the tip circle.

**A 10 mm rigid sphere just passes, with 0 to 0.15 mm to spare.** The tightest place is the core-to-floor
gap under the roll. Every other stage passes 11.2 mm or more. A core printed 0.1 mm oversize, or the
drive end sagging onto the floor (F4), brings it under 10.

---

## 5. Bumper (question 4, N3)

Free travel, against every other body (`moves.py`):

| Direction | Free | Contact at | Stopped by |
|---|---|---|---|
| +X (pulled forward) | 0.30 | 0.35 | the hooks on the front wall's inner face |
| −X (the working stroke) | 2.40 | 2.42 | the band on the front wall at Y 0 to ±11 |
| ±Y | 0.40 | 0.42 | the neck against the side of its keyhole |
| +Z | 2.00 | 2.05 | the band's top on the Top's deck |
| −Z (dropping) | **0.20** | 0.21 | the band's edge on the raised nose floor's edge (Y −57.2 to 38.2) and on the two rest ribs (±48 to 52°) |
| +Z 1.9 then +X 0.5 to 3 | 0 | 0.5 | hooks on the wall: it cannot leave with the deck on |

Resting on the nose floor (−Z 0.19) the stroke, side play and forward play are unchanged (2.40, 0.40,
0.30).

**Fitting as SPEC describes:** offered 10 mm high from X +10, it is free at every step to X 0. Dropped
from +9 to 0 it is free throughout. The hooks pass the wide part of the keyhole only between +9.5 and
+11.0 (contact at +9.0 on the slot's bottom at Z 32.2, at +11.5 on its top at Z 42). "About 10 mm" works,
inside a 1.5 mm window.

**Pushed fully in** (−X 2.40, resting): the −Y neck's rear-bottom corner is **1.05 mm** from the chamber
roof. The nearest point is the edge of the hole that the keyhole cut leaves in the roof (F2), so the uncut
roof would be 1.57 as the layout says. The +Y neck is over the roll-motor block, more than 8 mm from it.
The gussets stay above the keyhole bottoms (the layout's 14.79 at the wall over a 14.0 bottom). The guard
boss is 6.6 mm from the +Y gusset. Rest ribs and nose floor are under the band, 0.2 below. The bumper's
nearest other bodies are the deck (2.19 above the band) and the tyre (3.0).

**But the bumper cannot be pushed by an obstacle (F1).** Its outer face is R 87.5. At R 87.4 the model has
the following (`rim.py`):

- Top deck plate (Z 52 to 53.6): all round.
- Base floor rim (Z 6 to 7.6): from 25.5 to 72.5° and −40 to −72.5°.
- Raised nose floor (Z 12 to 13.6): −40.5 to 25.5°.
- Fins and mouth side walls (Z 6 to 12): at their angles.
- Rest ribs: ±48 to 52°.

A flat wall brought to R 87.45 from any direction between −55° and +60° touches the Base, the Bumper and
the Top together (`wall.py`). The band therefore never moves through its 2.4 mm stroke against a wall,
skirting or chair leg, and the switches behind it cannot trip.

---

## 6. Air path at the roll (question 5, N4)

Open areas [M] (slabs, `stations.py`, `stations2.py`):

| Place | Area, mm² | Note |
|---|---|---|
| Mouth at X 86 / 80 / 70 / 64 (Z 0 to 12, less fins, glide and pillar) | 1168.8 / 1154.4 / 1036.9 / 1117.2 | X 70 is where the glide pillar stands |
| Side inlets under the mouth side walls (Z 0 to 6), each side | 165.6, 165.1 | the side walls stop at the floor's underside |
| Front-wall opening, X 59.8 | 1117.2 | |
| Gap tip circle to front wall, Z 16 (inside the chamber) | 265.5 | 2.64 mm × 90 of fins + the fin-free end bands |
| Roof to tip circle | 2.5 mm (probes: roof inner face X + Z = 80.03) | 225 over 90 mm of fins |
| Gap tip circle to rear wall, Z 14 | 149.4 | 1.5 mm × 90 + bands |
| Ramp level Z 3 (ramp to tip circle, horizontal) | 205.3 | 2.1 mm horizontal; 1.38 normal to the ramp |
| Rail top level Z 6.1 (rail to tip circle) | 375.2 | but the step corner (30.9, 6.0) is **0.256** from the tip circle (`sweep.py`) |
| Slot under the guard rail, X 32.9 and 29.0 | 111.6, 111.6 | 1.2 × 93 |
| Under the roll | bottom tip 0 to 0.154 from the floor (swept) | through the bottom pockets otherwise |
| Fin-free end bands | −Y: 2 mm (Y −56 to −54, core r 4 on half of it); +Y: 1 mm (Y 36 to 37, collar and tang) | about 25 + 9.5 effective [E] |
| Round the guard's pads | 0 | pads seat on the floor's underside (contact 0.0) |
| Collector section (X 27.2 to 44, Z 28 to 51.5), at Y 20 / −10 / −45 | 375.5 / 375.5 / 375.5 | constant; about 408 with the roof's corner ahead of X 44 |
| Collector opening above the tips (Z 28.2) | 2309 | |
| Duct opening in the rear wall | 384 (+7.5 foam gap) | |
| Duct between its walls, X 22 | 391.5 (384 to Z 51.5) | |
| **Hole into the chamber from the −Y keyhole (F2)** | **about 55** (6.8 × 8; slab 53.9 through the wall at X 59.8, 8.4 through the roof) | not in the SPEC |

Time-averaged throats past the turning roll (`airgaps.py`) [E]. With four fins 90° apart only one tip
at a time stands in each narrow arc:

| Route | Throat, mean (min to max), mm | Area × 90 mm |
|---|---|---|
| Over the top (front wall and roof) | 3.11 (2.50 to 5.46) | 280 |
| Rear (rear wall 1.5, ramp 1.38, step corner 0.26) | 1.89 (0.26 to 4.32) | 170 |
| Under the roll (bottom tip to floor, rest pose) | 1.67 (0.15 to 5.68) | 150 |

Pickup model: the K values of the re-check (mouth 0.5, a fin tip 2.0 / 2.4 / 2.8, rail slot 1.5, end
bands 1.0) on a network. Mouth → in front of the roll → over the top to the collector, or under the roll
to behind it. The rail slot also feeds the space behind the roll, which reaches the collector past the
rear tip. The keyhole hole is counted at half its area (downstream of the front tip about half the time)
[E]:

| | Low loss | Central | High loss |
|---|---|---|---|
| Pickup loss at 5 L/s, Pa | 99 | 140 | 240 |
| without the keyhole hole | 110 | 159 | 282 |
| Share through the mouth (of it under the roll) | 0.81 (0.15) | 0.79 (0.14) | 0.76 (0.12) |
| Share through the rail slot | 0.14 | 0.15 | 0.17 |
| Share through the keyhole hole | 0.05 | 0.06 | 0.08 |

The re-check's own pickup structure, fed the same new gaps, gives 85 / 121 / 208 Pa and 77 to 80 % at
the front, so the change is not an artefact of the network.

Whole path at 5 L/s [E], items and coefficients of `cad/out/review_recheck/fan_system.py` (low / central
/ high, Pa):

| Item | Low | Central | High | Re-check central |
|---|---|---|---|---|
| Pickup (above) | 99 | 140 | 240 | 426 |
| Collector and tee into the duct (K 1.2 / 1.5 / 2.0 on 12.8 m/s) | 128 | 167 | 237 | 167 |
| Duct and contraction into the inlet | 10 | 20 | 30 | 20 |
| Cyclone (Shepherd–Lapple to Muschelknautz) | 378 | 520 | 660 | 520 |
| Tube entry past the cone (477.5 mm²) | 20 | 33 | 66 | 33 |
| Filter, coarse mesh on 1951 mm² | 14 | 28 | 56 | 28 |
| Frame top and path to the eye | 49 | 74 | 98 | 74 |
| Exhaust jet (port 278 mm²) | 194 | 269 | 303 | 269 |
| **Total** | **892** | **1251** | **1690** | 1537 (979 to 2256) |

Fan against system (same fan model: blades 25.8° / 39.9°, 9 blades, slip 0.828, hydraulic efficiency
0.45 / 0.55 / 0.65):

| rpm | Flow, pessimistic / central / optimistic, L/s | Re-check |
|---|---|---|
| 10 000 | 2.6 / 3.3 / 4.2 | 2.3 / 3.0 / 4.0 |
| 15 000 | **3.9 / 5.0 / 6.3** | 3.4 / 4.5 / 6.1 |
| 20 000 | 5.2 / 6.6 / 8.4 | 4.6 / 6.0 / 8.1 |

**5 L/s needs about 15 050 rpm and 12.6 W into the air** on the central figures (11 870 to 19 110 rpm,
7.6 to 20.8 W across the band). The re-check needed 16 600 rpm and 15.5 W.

How sure: the open areas are measured to a few percent. The pickup term is a lumped, static estimate for
a turning, flexing roll. It leaves out the pockets' pumping (the four pockets sweep about 47 ml per turn
[E], i.e. 0.8 L/s at 1000 rpm, in both directions) and floor or carpet, and could be off by a factor of
two either way. The cyclone models disagree by ±30 % and the fan efficiency is a band. The comparison
with the re-check is fair (same items and coefficients); the absolute flow is good to perhaps ±30 %.
Most of the gain is in the pickup, which is the least certain term.

---

## 7. Roll motor and roll service (question 6, N5)

| Test | Steps | Result [M] |
|---|---|---|
| Guard off: Ref_RollMotor + RollHub straight down | 0.1 to 14 mm | free to 0.30; **0.35: both barbs** (Z 8.65 to 8.7, X 36.7 to 37.2 and 48.2 to 48.7); held at 3 to 10 mm (9.1 mm³ = full barb overlap) |
| Motor + hub with the guard on: −Z / +Z / ±X / +Y / −Y | | 0.1 (cradle) / 0.1 (pocket roof) / 0.1 (pocket walls) / 0.2 (end wall for the hub; stop wall horns for the can) / 0 (gearbox face on the end wall) |
| Guard straight down, everything else in place | 0.1 to 16 mm | free: cradle 0.5 inside each barb (X 37.7 to 47.7 against 37.2 and 48.2), stop wall horns 0.2 either side of the motor's tail, post 0.3 under the rod |
| Guard off: Roll + Ref_Pin straight down, drive slot vertical as modelled | 0.5 to 30 mm | free at every step |
| Roll + pin along +Y / −Y | | +Y 0.10 free, 0.12 the roll's end face on the hub collar; −Y 0.6 free, 0.8 the rod's end on the end of the rod slot (Y −61.6); at 1.1 the roll's end on the end wall. **Axial float 0.7** |
| Roll + pin up / down at the −Y end (guard on) | | +0.15 (rod in the slot's top), −0.3 (post) |

Snap fingers (`probes.py`):

- Each finger is the pocket wall X 35.4 to 36.6 (−X side) or 48.8 to 50.0 (+X side), plus the floor
  under it.
- It spans Y 40.6 to 46.6 and Z 6.0 to 17.1.
- Slits Y 39.6 to 40.6 and 46.6 to 47.6 are open through wall and floor from Z 6 to 17.1.
- Relief slots X 34.4 to 35.4 and 50.0 to 51.0 run through the floor.
- Beside the finger there is nothing above the floor; the guard boss is 1.82 mm beyond the +X finger.
- Material is continuous across the slits only from Z 17.1 up.

They are free on three sides and joined only at the top.

Barbs: 0.6 deep at Z 7.6 to 8.2, lead-in 20.6° from vertical below, retaining face 45° above. The 12.0
gearbox in the 12.2 pocket overlaps each barb by 0.5. To pass, each finger bends 0.5 (0.6 if the motor
is 0.1 off-centre) at 9.2 mm from its root (Z 17.1 to the barb's middle). Estimates [E], PLA E 3 GPa,
I = 6 × 1.2³/12:

- Stiffness about 10 N/mm per finger: 5 N each to pass.
- Push-in about 8 N, pull-out about 19 N (45° face, μ 0.3), against the motor's 0.1 N weight.
- Root strain 1.06 to 1.28 %, bending across the print layers at the square end of a slit (F6).

Swept clearances (`sweep.py`):

| Swept body | Nearest | Clearance, mm |
|---|---|---|
| Tip circle r 14 | **Guard: corner of the rail's step at (30.9, 6.0)** | **0.256** |
| Tip circle | Guard ramp (33, 2) to (30.9, 4) | 1.38 |
| Tip circle | Base: end walls (axial) / rear wall / front wall / roof | 1.0 / 1.5 / 2.5 / 2.5 |
| Core r 4 | Base (axial, −Y end wall) / Guard post (axial) | 1.0 / 1.2 |
| Hub end r 7 | Base (axial) / Guard | 1.0 / 1.56 |
| Tang r 6.708 | Base (end wall, axial) / Guard | 0.90 / 1.70 |
| Collar r 4 | Roll (thrust face) / Base (end wall) / Guard | 0.10 / 0.20 / 2.46 |

**The roll's drive end is not located radially (F4, `moves2.py`).** The drive slot runs right across the
hub end, so the tang holds the +Y end only across the slot:

- **Slot vertical** (as modelled), the roll + pin turned about the rod's support:
  - The +Y end is free to drop **2.5 mm**; at 3.0 the roll's end face meets the hub collar.
  - On a hard floor it drops until the fin tips rest on the floor.
- **Slot horizontal** (roll and hub turned 90°):
  - Rearward: free 2.0 mm; at 2.5 a fin tip hits the guard.
  - Forward: free 2.5 mm; at 3.0 it meets the collar.
  - Turning, the tips reach the rear wall after 1.5.

Removing the roll still needs the slot vertical, and its angle is set by the motor and hub: the roll has
to be turned against the N20 gearbox, or the motor pulled off its snaps first.

---

## 8. Drive motor (question 7, S4)

| Test | Result [M] |
|---|---|
| Ref_Motor_L along −Y | 0.10 free, **0.12: the gearbox's two lower corners on the stop lugs** (X ±4.0 to 5.0, Y 64.4, Z 19 to 20.4); 0.25: the encoder allowance on the corridor wall as well (Y 40.25) |
| Lugs as built | X ±4.0 to 5.15 (1.15 wide, against the channel walls), Y 63.2 to 64.4, Z 19.0 to 20.4; contact 1.0 × 1.4 mm per corner |
| Motor can over the lugs | 0.13 (can's underside Z 20.53 at X 4 over the lug top 20.4; layout) |
| Lowered in from above (cap off), alone and with wheel and tyre | free from +30 to +0.5 |
| Encoder allowance to the corridor wall | 0.20 as before; the lugs stop the motor 0.10 short of it |

---

## 9. Printability (question 8, N6, N7)

Slicer of `cad/out/review_recheck/print/` on fresh STLs (`print/export.py`, fine quality, exported from
the assembly), SPEC orientations, 0.2 mm layers, unsupported = more than 0.3 mm outside the layer below;
span = twice the largest distance to supported material.

| Part | Feature | Measured | Verdict |
|---|---|---|---|
| Base | 45° roof and collector walls | nothing unsupported (print z 13.3 to 18.9 clear) | OK (N7 fixed) |
| Base | Raised nose floor bays (Z 12, world) | 1870 mm² bridged between the fins in five bays (241.5, 380.5, 379.6, 425.6, 442.9); spans 17.8 to 19.6, with a free edge at the rim (the front wall's bottom is cut away by the mouth) | NOTE: the −Y bay (19.6) is over the layout's own 19 limit (was 2033 mm², 21) |
| Base | Roll-motor pocket roof (Z 19.1) | 271 mm² bridge, span 12.2 | NOTE |
| Base | Snap fingers and barbs | nothing unsupported; barb lead-in 20.6° from vertical; fingers 1.2 thick | OK (strain: F6) |
| Base | Rest ribs | stand on the floor, Z 6 to 13.6, 5.9 wide at R 85 | OK |
| Base | Stop lugs | on the channel floor, merged with its walls | OK |
| Base | Keyhole tops (Z 42) | 27.3 mm² each, span about 15 | NOTE (as before) |
| Base | Insert-hole roofs from below, glide hole, shaft and rod slot arches, duct floor | 10.3 mm² each (span 4.2); 15.3 (5); 2.2 and 4.2; duct floor 203.8 mm², span 12.4 (sealed void, re-check #3, unchanged) | as before |
| Base | Thin | only the four 0.9 mm recess slivers (N11) | as before |
| FilterCandle | Hollow cone, top ring down | **ten arc bridges where the cone's rim spans between the ribs: 22.5 mm² each, span 8.8, 225 mm² in all**; post cap over the Ø3 hole 4.7 mm² (span 2.8); cone 45° | OK to print; N6 fixed; SPEC's "no bridge" is not true |
| Roll (TPU, +Y end down) | Bed, stance | bed 97.2 mm²; height 91; COM 44.0 high; tip-over 13.1° | NOTE (N14 partly fixed; brim needed) |
| Roll | Unsupported | the drive slot's floor, a 6.4 bridge (72.5 mm²); slivers 1.2 to 1.3 mm² | OK |
| Roll | Fins | 1.0 thick (section area at Y −14: 88.7 mm² = core 43.7 + 4 × 1.0 × 11.2); vertical, start on the bed | the stated exception |
| Guard | Ramp, cradle, stop wall | nothing unsupported; stop wall horns 2.2 × 2.0 × 6.5 tall (Z 9.5 to 16); the rail's front lip 0.8 thick by design | OK; but the ramp is built with a step (F3) |
| Glides | Disc and stem | nothing unsupported; bed 52.8 mm² each | OK |
| Bumper | Hooks, gussets, band | hook's flat underside 5.2 mm² (span 4.2); gussets 48° from vertical; bed 335.9 mm² for a 36.2 tall part | as before (re-check print #10) |
| RollHub | Collar end down | the tang's ends overhang the Ø8 collar by 2.6 mm at 0.7 above the bed (2 × 12.5 mm²) | NOTE |
| Wheel | Side face down | nothing unsupported; bed 1729 mm² | OK |

Nothing new under 1.2 mm except the roll's 1.0 mm fins (allowed), the 0.8 mm toe of the guard ramp (a
wedge edge, by design), and the 1.15 mm stop lugs, which merge with the 1.6 mm channel walls.

---

## 10. Fits and insert walls (question 9)

| Fit | As built [M] |
|---|---|
| Wheel bore on motor shaft | bore Ø2.90 with flat at 0.95 from the axis; shaft Ø3.00 with flat at 1.00: 0.05 interference on the round and on the flat; 8.2 mm long |
| Hub bore on roll-motor shaft | same section; 5.3 mm long (Y 31.5 to 36.8) |
| Rod in the roll | bore Ø2.90 (Y −55 to 26), rod Ø3.00: 0.05 radial, 81 mm engaged (TPU) |
| Glide stems | Ø5.10 (4.5 mm cylinder + 0.5 chamfer) in Ø5.00 holes 5.5 deep: 0.05 radial |

Thinnest plastic round an insert hole (Ø4.2 unless stated; `inserts.py`):

| Hole | Thinnest wall | Where |
|---|---|---|
| Guard boss (56, 47), from below | 2.12 | towards +X, mid-depth. The keyhole cut takes the boss's top front corner (X 58 to 60.2, Z 14 to 16) and leaves a 0.1 mm sliver open at the hole's top |
| End block (33, −61.5), from below | 2.43 | towards −Y |
| Corner bosses (22.5, ±51), from below | 1.93 | towards the boss's inner edge |
| Motor-cap boss (10.75, 69.5) | 1.93 | towards +X |
| Glide pillar / tank glide hole (Ø5) | 2.02 / 2.02 | |

---

## 11. Anything else (question 10)

- **Cup next to the guard:** flange flat at X 25.6, guard from X 25.9: 0.30. The cup alone, and the cup
  with frame and baffle, drop out free (1 to 25 mm). The tank slides off free.
- **Baffle:** its Ø8.2 hole sits on the Ø8.0 post with 0.1 mm radial clearance. Moved down it is free to
  9.1 and lands on the cup floor at 9.2: nothing holds it under the cone (F5).
- **Drop-sensor windows** Ø5 at (64.2, ±32.7) and (76, 9) open straight down to the floor; nothing of
  the Base or the roll is under them. The roll's tip circle ends at X 56.7, 4.9 behind the nearest
  window. The nearest walls are the side walls (1.8), a fin (2.0) and the chamber's front face (1.25).
  The deck is above them.
- **Wire slots** (X 55 to 61, |Y| 22 to 36): under them is the chamber's sloped roof (Z 24.6 to 26.2 at
  X 55.5, 22.0 to 23.7 at X 58). Only 0.6 mm of each slot (X 60.4 to 61) is ahead of the chamber face, so
  wires must be led over the roof to the nose floor. The bumper's hook tips (|Y| ≥ 38.3) stay 2.3 clear
  of the slots.
- **Seal faces under the deck** (walls stopping at Z 51.5 for a 1 mm foam strip): 308.5 mm² [M]. That is
  267.0 for the collector's four walls and the duct's inner wall, and 41.5 for the duct's outer wall
  beside the corridor wall. About 247 mm of wall [E]: 1.2 wide, 1.6 on the collector's end walls, 1.3 on
  the duct's outer wall, 0.9 over 9.7 mm where the flange recess notches the rear wall. No gap in the
  line other than the intended duct opening. Bare butt joints where it meets full-height walls: the
  rear wall into the +Y corridor wall (Y 39.1), the −Y end at the front wheel-box end wall (Y −57.6), the
  duct's outer wall along the corridor wall. Re-check: 272.6 mm², about 223 mm.
- **Duct:** 391.5 mm² between its walls (15 × 26.1), opening in the rear wall 384 mm² + foam gap,
  unchanged.
- **Collector speed** [E]: the section is constant (408 mm² above the tips), so the speed rises from 0
  at the far ends to about 7.9 m/s where the +Y branch (64 % of the roll's length) meets the duct, 2.4
  m/s in the −Y branch.
- **The roll does not sweep a hard floor:** tips 0.15 above it in the rest pose (more with a stretched
  tyre, section 3). It reaches the floor only on carpet or when the nose dips.

---

## 12. New findings

| # | Severity | Finding | Evidence |
|---|---|---|---|
| F1 | **BLOCKER** | **The bumper does not stand proud of the robot, so obstacles cannot push it.** The band's outer face is R 87.5, the same radius as the Top's deck plate (Z 52 to 53.6, all round) and the Base floor's rim (Z 6 to 7.6, outside the mouth). Across the mouth the raised nose floor (Z 12 to 13.6, now run out to R 87.5) and the fins and side walls (Z 6 to 12) are there too, and so are the rest ribs at ±50°. A flat wall at R 87.45 from any direction between −55° and +60° touches Base, Bumper and Top together. The band cannot travel its 2.4 mm against a wall, skirting or chair leg, so the switches will not trip. The earlier reviews tested the bumper's travel only against the robot's own parts | `wall.py`, `rim.py` |
| F2 | SHOULD FIX | **The −Y keyhole cut opens the roll chamber into the nose cavity.** The cut box X 58 to 76 removes the chamber's front wall and roof at Y −52.7 to −45.9, Z 14 to 23.7: a hole of about 55 mm². SPEC item 15 says this box "must cut the front wall only". Air enters the chamber there instead of at the mouth: 5 to 8 % of the flow [E]. It also notches the guard boss's top (a 0.1 mm sliver open at its insert hole's top) and brings the pushed-in −Y neck to 1.05 from the roof's cut edge | `probes2.py`, `stations2.py`, `sec_y-49.3_keyhole.png` |
| F3 | SHOULD FIX | **The guard ramp is built with a step, 0.26 mm from the fin tips.** The rail is cut only above (33.0, 2.0) to (30.9, 4.0). The SPEC's last point (29.4, 6.0) is missing, so a vertical step rises from Z 4.0 to 6.0 at X 30.9 (probes at Y 0, ±30, −54). Its corner is 0.256 mm from the tip circle along the whole roll; `layout.py` reports 1.38 for the intended ramp. Any play (F4) or print error makes the fins strike it every turn. It is also the narrowest point of the rear air route | `probes.py`, `sweep.py`, `sec_y0_roll_guard.png`; `cad/parts/guard.py` cuts only to `GUARD_RAIL[3]` |
| F4 | SHOULD FIX | **The roll's drive end is not centred.** The slot runs right across the hub end, so the tang locates the +Y end only across the slot. Slot vertical: the end drops 2.5 mm before the hub collar stops it, or rests its fins on the floor. Slot horizontal: it moves 2.0 rearward before a fin hits the guard, more than 2.5 forward, and the fins reach the rear wall after 1.5. Turning, the end will bounce twice per turn [E]. This was true of the earlier hub too; no review reported it | `moves2.py` |
| F5 | NOTE | Baffle held by nothing: Ø8.2 hole on the Ø8.0 post, it slides 9.1 mm down to the cup floor. A printed hole may grip [E] | `stations2.py` (moves) |
| F6 | NOTE | Snap fingers bend 0.5 to 0.6 mm across the print layers. Root strain 1.06 to 1.28 % [E], at the square end of a slit: risk of a crack on the first insertion. The guard still backs the motor up | section 7 |
| F7 | NOTE | Clearances are tenths of a millimetre: tips 0.154 above a hard floor tank-on, Glide_F takes over after 0.169 of fin give, debris margin 0 to 0.15 mm. Tyre stretch (+0.29 [E]), tyre squash and print error are of the same size | sections 3, 4 |
| F8 | NOTE | Nose floor bays bridged 17.8 to 19.6 mm with a free edge at the rim (1870 mm²) | `print/log_Base.txt`, `print_base_nose_layers.png` |
| F9 | NOTE | FilterCandle: ten 8.8 mm arc bridges at the cone's rim (225 mm²); the SPEC says there is no bridge | `print_filtercandle_cone_rim.png` |
| F10 | NOTE | Bumper fitting window 1.5 mm (free from +9.5 to +11.0 above its seat) | `moves.py` |
| F11 | NOTE | Fins prop rather than bend under small loads: about 8 N/mm radially (3.5 to 15) [E], folding only above about 4 N (1.8 to 7.3) | section 3 |
| F12 | NOTE | RollHub printed collar-down: the tang's ends overhang 2.6 mm at 0.7 mm above the bed | `print/log_RollHub.txt` |
| F13 | NOTE | Drive stop lugs are 1.15 × 1.2 × 1.4 mm; each gearbox corner bears on 1.0 × 1.4 mm | `probes2.py` |
| F14 | NOTE | Deck wire slots lie over the chamber roof; only 0.6 mm of their width is ahead of the chamber face | `wirepath.py` |

---

## 13. What I could not check

- Compliance in use: TPU fin and tyre moduli are textbook bands, not measured. The tyre's real outer
  radius after stretching, its squash under load, and how far fins bend round soft debris are estimates.
- The roll turning: the air figures are static and time-averaged, without the pockets' pumping, carpet,
  or the drive end moving in its slot (F4). Fan efficiency and cyclone loss are bands; no CFD, no test.
- Fit forces and FDM tolerances: the 0.05 mm interferences, the snap fingers' crack risk across layers,
  insert walls in use, the magnets on the cup.
- Foam: how a 1 mm strip seals on 1.2 mm walls and at the butt joints.
- Bought parts are stand-ins: the N20 gearbox corners the lugs and barbs rely on, encoders, hall switches
  and how they would mount against the bumper, drop sensors in their windows, camera.
- Parts unchanged since the re-check (Top, Lid, Impeller, VortexTube, Cup, Tank) were checked only where
  the new parts meet them. The lid's countersink land (N12), the flange seat (N9) and the fan geometry
  were not re-measured.
- No real slicer was run; bridge sag, warping and printing a 91 mm TPU roll are judged from geometry.
- Mirrored bodies (Wheel_R, Tyre_R, MotorCap_R, Ref_Motor_R) were taken as mirrors of the left ones.
