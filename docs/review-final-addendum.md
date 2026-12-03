# Minivac 0.1: addendum to the final check

> **Which design this covers:** Minivac 0.1 as released. `REVIEW.md` says what was done about its findings A1 to A11.

Reviewer: Claude (independent check), 2026-12-02.

What was checked: whether F1 (BLOCKER), F2, F3 and F4 (SHOULD FIX) of `docs/review-final.md` and the
notes acted on are really fixed in the rebuilt assembly `cad/out/minivac_assembly.sc` (30 bodies, built
19:39) and the per-part files in `cad/build/`, and whether the fixes broke anything. `cad/SPEC.md` and
`python3 cad/layout.py` were read for intent only. Every number marked [M] was measured on the model;
every number marked [E] is an estimate. Nothing under `cad/parts`, `cad/layout.py`, `cad/SPEC.md`,
`cad/build.py` or `cad/build/` was changed, no existing file in `cad/out/` or `docs/` was overwritten,
and the assembly was never saved: every test ran on copies inside `solidcraft-cli run --in`.

Frame: X forward, Y left, Z up, floor Z 0, wheel axle X 0 Z 25, roll axis X 42.7 Z 14, hub centre about
(42.7, 33.35, 14). Angles about the origin are from +X towards +Y.

Body changes against the previous check [M] (`asm_eval.json`): Base 115 350 → 113 234 mm³, X max
87.5 → 83.5; Top 75 008 → 74 146 mm³, X max 87.5 → 85.0; Baffle 2811 → 3213 mm³ (sleeve, Z from 4.3);
Roll 8320 → 9074 mm³; RollHub 335 → 505 mm³; Guard 9763 → 9548 mm³, X max 60.5 → 59.7; Bumper
13 489 → 13 431 mm³. The Base is one B-rep shell (`kernel.shells` = 1) [M].

## Evidence

All scripts and results are in `cad/out/review_final2/`. Each script is run with `python3 <script>`
from that folder. The step scripts and raw replies (`_*.json`) were deleted after the summaries were
written; running a script recreates them.

| Evidence | Script → result | Method |
|---|---|---|
| Body volumes, boxes, centres | `solidcraft-cli eval` → `asm_eval.json` | exact B-rep |
| Overlaps and near contacts, all 30 bodies | `clash.py` → `clash_result.json`, `clash_out.txt` | `inspect.interference` (all pairs) and `inspect.clearance` (exact faces, pairs closer than 0.5 mm) |
| Obstacles brought up to the robot (Q1) | `wall.py`, `wall2.py`, `wallsteps.py` → `wall_gaps.json`, `wall2_result.json`, `wallsteps_result.json` (+ `_out.txt`) | flat wall (box 20 deep, 300 wide) at Z 0..80, 0..10 or 52..76, and a Ø20 post, placed clear of the robot in 9 to 20 directions. Gap to every body by `inspect.clearance`; for a flat wall this gap is exact along the wall normal. Low walls and posts advanced in rounds by the smallest measured gap, which can never overshoot. Then a check in steps: wall moved in, bumper copy moved back by the matching amount, `inspect.interference` |
| Bumper motion and fitting (Q2) | `bmoves.py` → `bmoves_result.json`, `bmoves_out.txt` | copy moved in steps, `inspect.interference` against every other body (Top, Lid, cells and camera off while fitting) |
| Bumper features pushed in (Q2) | `bfeat.py` → `bfeat_result.json` | each leg, neck, hook and lip cut out of a moved copy by intersecting with a box; the Base split into chamber, roll-motor block, guard boss, nose, front wall and notch regions; `inspect.clearance` |
| Bumper support and tipping (Q2) | `btilt.py` → `btilt_result.json` | copy dropped 0.25 against the split Base (overlap / 0.05 = patch area); copy turned about the front and rear edges of the support patches |
| Chamber whole? keyhole cut, guard boss (Q3) | `f2.py` → `f2_result.json` | 0.2 mm slabs on the mid-surface of the chamber's front wall, roof, collector front wall and both end walls, every body cut out, area = volume / 0.2; probe lines (`inspect.classify_points`, 0.05 mm); radial probes round the boss's insert hole |
| Guard ramp and swept roll (Q4) | `f3sweep.py` → `f3sweep_result.json` | probe lines across the guard at 10 heights and 6 Y stations; tip circle r 14 (Y −55..36) in 10 mm slices against the Guard, `inspect.clearance` |
| Roll drive end (Q5) | `f4.py`, `f4b.py`, `f4c.py` → `f4_result.json`, `f4b_result.json`, `f4c_result.json` (+ `_out.txt`) | Roll + Ref_Pin copies turned and moved; RollHub split into hexagon and collar, Base into +Y end wall, −Y end wall and end block, and the rest; `inspect.interference`. The spun case in `f4b.py` is not valid (hub left unturned) and was redone in `f4c.py` |
| Smaller changes (Q6) | `small.py`, `lugs.py` → `small_result.json`, `lugs_result.json` | probe lines; vent-hole cylinder against the Cup and Guard; motion tests |
| Printability (Q8) | `print/` (`export.py`, `cfg.py` with the Roll now `T_y2z(-55)` and the Baffle `T_flipz(14.7)`, `s3.py`, `bed.py`, `shells.py`, `thin12.py`, `log_*.txt`, `bed_result.json`) | the earlier geometric slicer on fresh fine STLs from the assembly, SPEC orientations, 0.2 mm layers, unsupported = more than 0.3 mm outside the layer below, span = twice the largest distance to support |
| Mass, balance (Q9) | `mass.py`, `balance.py` → `mass_result.json`, `balance_result.json` | copies of the previous scripts; only the guard's end (X 59.7) changed; water from the previous `tankcav_result.json` (Tank unchanged) |
| Air path, fan (Q9) | `airgaps.py`, `fan_system.py`, `chart.py` → `airgaps_result.json`, `fan_system.json`, `fig_fan_vs_system.png` | copies of the previous scripts: ramp as rebuilt, keyhole leak 0, end bands now 1 mm each side [E] |

Pictures (all opened and read):

- `sec_y-49.3_keyhole.png`: section Y −49.3 seen from +Y, front to the left. Band and neck (orange) pass
  through the keyhole in the front wall. The leg under the neck stands just above the nose floor. The
  chamber's front wall and 45° roof are whole. Roll in blue, guard in green.
- `sec_y0_roll_guard.png`: section Y 0. The guard rail's section rises in two slopes from the 0.8 mm front
  edge to the top face. There is no vertical step.
- `sec_x42.7_hub_socket.png`: section X 42.7. The hexagonal hub (yellow) sits in the roll's socket with its
  chamfers. The collar lies between the roll's end face and the +Y end wall. The shaft runs into the
  roll's shaft hole.
- `print/print_bumper_necks.png`: Bumper layers at print z 9.1 / 9.3 / 9.5. At 9.3 the whole neck
  underside between the leg and the band is unsupported. At 9.5 it is supported.
- `fig_fan_vs_system.png`: fan against system.

---

## Verdicts

| Id | Finding (final check) | Verdict | Measurement behind it |
|---|---|---|---|
| F1 | Nothing could press the bumper: Base, Top, nose floor, fins and ribs at the bumper face's radius | **FIXED** (front ±60°, band height) | A flat wall from 0 to ±60° touches only the Bumper first. It carries the bumper through its full 2.40 mm stroke before it meets anything else. Next contacts: the Top and Lid at R 85.0 after 2.50 mm (0 to ±55°), and the Base/Top corner at the wheel box after 1.88 mm (±60°). A Ø20 post: full stroke up to ±65° [M]. Limits remain at the band's ends and above and below it (A1, A2) |
| F2 | −Y keyhole cut opened the roll chamber | **FIXED** | Open area through the chamber's front wall, roof and collector front wall over Y −56..37: 0.00 mm² [M]. End walls: only the rod slot (5.0 mm² beside rod and post) and the shaft slot (43.5 mm² beside the shaft) [M]. Probes at Y ±46, ±49.3, ±52.5 find the front wall X 59.2..60.4 and the roof whole. The cut does not reach the guard boss |
| F3 | Guard ramp built with a step 0.26 from the fin tips | **FIXED** | Section at 6 Y stations exactly as the SPEC: X 33.0 at Z 2.0, 30.9 at Z 4.0, 29.45 at Z 5.9, no step [M]. Tip circle to the ramp 1.379 mm at (32.09, 2.86), the same in every slice from Y −45 to 25 [M]. Smallest anywhere 1.20, axial, at the pads' edges |
| F4 | Roll's drive end not centred | **FIXED** (centring); removal see A3 | Guard on: +Y end free 0.20 in ±X and ±Z, contact at 0.25 (socket walls on the hexagon) [M]. Axial float 0.70 (+Y 0.10 to the collar, −Y 0.60 to the rod slot's end) [M]. The roll cannot leave the hub with the guard on. A rigid roll cannot be removed by any path tried; the TPU must give (A3) |
| F5 | Baffle held by nothing | **FIXED** | Drops 0.30, then its sleeve stands on the cup floor (contact at 0.35) [M]; was 9.1 |
| F6 | Snap fingers' slits ended at Z 17.1, strain 1.1..1.3 % | **FIXED** as specified | Slits 0.8 wide (Y 39.8..40.6, 46.6..47.4), open through wall and floor from Z 6 to 19.1, closed from 19.3 [M]. Strain 0.72..0.86 % [E] (free length 11.2) |
| F10 | Bumper fitting window 1.5 mm | **FIXED** | Free at every step for heights 9.2 to 13.0 (3.8 mm), also with 0.4 sideways [M] |
| F12 | RollHub collar-down overhang | **FIXED** | Nothing unsupported [M] (slicer) |
| F13 | Stop lugs 1.15 × 1.2 × 1.4 | **ACTED ON** | Lugs now Y 60.5..64.4 (3.9 long), X ±4.0..5.15 merged into the channel walls, Z 19..20.4 [M]. Stop unchanged: −Y 0.10 free, 0.12 on the lugs |
| re-check #3 | Sealed void under the duct floor | **FIXED** | Vent Ø6 open from below to the duct floor's underside (Z 24.7) [M]. Base is one shell (B-rep and STL) [M]. Vent 1.44 from the cup flange, 3.90 from the guard [M] |
| — | Guard boss moved to (55.2, 46.5) | done | Insert wall 2.12 min [M], top face whole. Now 1.0 from the +X snap finger at its slit end (A6) |

---

## 1. Obstacles against the bumper (F1, the decisive test)

Every direction: wall normal towards the robot's centre. "Lead" = how far the obstacle can come on,
carrying the bumper, after it first touches the Bumper, before it touches any other body [M, ±0.03].
"Stroke in that direction" = the obstacle travel that takes the bumper to the end of its 2.40 mm X
stroke: 2.40 cos a. "with side play" adds the 0.40 the bumper can first shift sideways: 2.40 cos a +
0.40 |sin a|.

**Full-height flat wall (Z 0..80)**

| Direction | First touched | Next body and lead, mm | Stroke in that direction, mm (with side play) | Bumper X travel when the next body is touched (with side play) | Full stroke? |
|---|---|---|---|---|---|
| 0° | Bumper | Top + Lid (R 85.0), 2.50 | 2.40 | bottoms at 2.40, 0.10 before the Top | yes |
| ±20° | Bumper | Top + Lid, 2.50 | 2.26 (2.39) | 2.40 (2.40) | yes |
| ±40° | Bumper | Top + Lid, 2.50 | 1.84 (2.10) | 2.40 (2.40) | yes |
| ±55° | Bumper | Top + Lid, 2.50 | 1.38 (1.70) | 2.40 (2.40) | yes |
| ±60° | Bumper | Base + Top at the wheel-box corner (27.2, ±83.17), 1.88 | 1.20 (1.55) | 2.40 (2.40) | yes |
| ±62° | Bumper | corner, 1.30 | 1.13 (1.48) | 2.40 (2.02) | yes (no) |
| ±63° | Bumper | corner, 1.05 | 1.09 (1.45) | 2.32 (1.53) | no |
| ±65° | Bumper | corner, 0.63 | 1.01 (1.38) | 1.50 (0.64) | no |
| ±70° | Bumper, at the band's end (30.4, ±82.05) | corner, 0.05 | – | 0.13 (0) | no |
| 75°, 80° | Base and Top (deck R 87.5 behind X 27.2) | – | – | bumper not touched | no |

`wallsteps.py` confirms each row: with the wall 0.03 short of the lead and the bumper moved back to
match, the wall touches nothing else and the bumper copy is free. At 0.03 past the lead it touches the
body named. With the bumper shifted 0.38 sideways the band reaches the front wall at about 2.37 [E] (2.38
overlaps [M]), not 2.40.

**Low wall, Z 0..10 (skirting foot, threshold edge):** the Bumper is never touched; its band starts at
Z 13.8. First contact [M]:

- 0°: Base, at the centre fin and floor edge, R 83.5.
- ±20°: Base, at the mouth side walls (74.9, 37.0) and (74.8, −37.2); the wall face is at 83.0.
- +40°: Base floor rim at R 83.5; the Guard pad corner (59.7, 56.9) is 1.1 further in.
- −40°: Base floor edge at (61.9, −56.0).
- ±55° and ±65°: Base floor corner at the wheel box (27.2, ±83.17).

**Overhang, Z 52..76:** the Bumper is never touched; its top is Z 50. First contact: Top (deck plate and
outer wall) and Lid at R 85.0 from 0 to ±55°; the Top/Base corner at ±65° [M].

**Round post Ø20 (Z 0..80):**

- 0 to ±65°: the post touches the Bumper first, carries it through its full 2.40, and meets the Top and
  Lid at R 85 after 2.50 [M].
- ±70°: it touches the band's end. The bumper goes back about 1.25 to 1.37 mm before the post meets the
  Base/Top corner, 0.46 further in [M].
- 75°, 80°: the Top is touched first [M].

**What the bumper still cannot sense:**

- Anything lower than Z 13.8: thresholds, skirting feet, rug edges and cables. They meet the Base's nose
  4 mm behind the band's face. The nose has nothing to ride up on [E]:
  - from about 1.3 mm (above the front glide's 1 mm chamfer and the guard's underside at 1.2) a step
    meets the glide's side or the guard;
  - above 6 mm it meets the floor edge and fins.
- Anything that is only above Z 50: overhangs between Z 50 and 75.5 meet the Top and Lid at R 85.
- Flat obstacles more than about 62° off the heading (60° if the bumper first shifts sideways). The
  wheel-box corner stops them before the full stroke: 1.50 mm of bumper travel at ±65° (0.64 with the
  side shift), 0.13 at ±70°, nothing beyond ±72°. A post is sensed fully up to ±65°, and by about 1.3 mm
  at ±70°.
- Whether 0.6 to 1.5 mm of travel trips anything depends on where the switches go and their travel;
  they are not modelled.

## 2. Bumper mechanics

Free travel against every other body, Top on (`bmoves.py`) [M]:

| Direction | Free | Contact at | Stopped by |
|---|---|---|---|
| +X | 0.32 | 0.35 | hooks on the front wall's inner face (the +Y leg is 0.48 off it) |
| −X (the stroke) | 2.40 | 2.42 | band on the front wall at \|Y\| ≤ 10.9; with 0.38 sideways free to 2.36, overlapping at 2.38 |
| ±Y | 0.40 | 0.42 | necks on the keyhole sides |
| +Z (lift) | 2.00 | 2.05 | the three lips on the Top's deck underside |
| −Z (drop) | 0.20 | 0.21 | both necks on the keyhole bottoms, and the −Y leg on the nose floor |
| +Z 1.9 then +X | 0.30 | 0.5 hooks, 1.0 legs on the front wall | it cannot leave with the Top on |

**What carries it.** Dropped 0.20 from its modelled place, it rests on three patches (`btilt.py`) [M]:

- the two necks on the keyhole bottoms at Z 22.8: 12.0 mm² each, a diagonal strip X 63.03..69.49,
  |Y| 46.3..52.3;
- the −Y print leg on the nose floor at Z 13.6: 6.4 mm², X 63.2..64.8, Y −51.3..−46.3. The SPEC says
  nothing lies under the bumper but the necks. The +Y leg has nothing under it (floor 6.2 below).

**Stability.** The centre of mass is (66.93, 0.00, 31.61) [M], 16.7 g. It lies inside the support
polygon, 2.56 behind its front edge (X 69.49) and 3.90 ahead of its rear edge (X 63.03).

- **Nose pressed down**, turning about the patches' front edge: free to 2.5° [M]. At 3° the hooks bear on
  the inside of the front wall [M]. The band's front edge then drops about 0.8 mm (18 mm ahead of the
  pivot).
- **Nose lifted**, about the rear edge: free to 4° [M]. At 5° it meets the Base (the legs on the inside
  of the front wall among the contacts), at 6° the Top's deck as well [M]. The front edge rises about
  1.7 mm (24.5 mm ahead of the pivot).

**Fitting, Top off** (offered at height h from X +14, pushed back to X 0, dropped):

- Every step is free for h = 9.2, 9.5, 10, 11, 12, 12.8 and 13.0, and at h 10 with ±0.4 sideways [M].
- At h 9.0 the hook's flat underside catches the step between the keyhole's narrow and wide parts
  (Z 32.2 at |Y| 45.9). At h 8.5 it also catches the keyhole bottom. At h 13.2 and above the neck tops
  hit the keyhole tops at Z 44.
- Legs, necks, hooks and lips pass the keyholes, notches and front wall at every step of the working
  heights.

**Pushed fully back** (−X 2.38, resting), and pushed back −X 2.36 with ±0.38 sideways (`bfeat.py`) [M]:

| Feature | Nearest, pushed back | With ±0.38 sideways |
|---|---|---|
| +Y leg | guard boss 1.42; front wall 2.33 | boss 1.44; front wall 2.07..2.56 |
| −Y leg | slides on the nose floor; chamber front face 0.43 | chamber 0.45 |
| +Y neck | on its keyhole bottom; boss 6.87 | same |
| −Y neck | on its keyhole bottom; chamber roof 0.99 | roof 1.00 |
| hooks | chamber roof 2.12 (−Y); front wall 2.25 | front wall 2.01..2.45 |
| lip 0° | notch bottom 0.86 below; notch sides 3.08; deck 2.19 above | notch sides 2.70..3.46 |
| lips ±48° | notch bottom 1.11 below; deck 2.19 above | notch side 1.15 |

The layout's "neck clear of the chamber roof 1.57" is a vertical distance. The clearance normal to the
45° roof is 0.99.

## 3. F2: the chamber where the keyholes are

- **Open area** from the chamber's air space into the front bay, through the mid-surface of the front
  wall (Z 12..20.9), the 45° roof and the collector's front wall (to Z 51.5), Y −56..37: **0.00 mm²** [M].
- **End walls** [M]:
  - −Y: 5.0 mm², all in the rod slot (X 41.05..44.35, Z 6..15.65) beside the rod and the guard's post.
  - +Y: 43.5 mm², all in the shaft slot (X 40.2..45.2, Z 6..16.5) beside the shaft.
  - The mouth below Z 12 is the intended inlet and is not counted.
- **Probes** at Y −52.5, −49.3, −46 [M]:
  - The front wall is solid X 59.2..60.4 at Z 14, 18 and 20.5.
  - Normals through the roof at X 52 and 58 find it whole.
  - At Y +46..+52.5 the chamber has already ended (its +Y end wall is at 38.6); only the guard boss
    stands there.
- **The keyhole cut** is empty from X 58.7 to 77 at all heights from Z 23 to 43. Nothing of the Base is
  left in it, and the cut starts behind the chamber, whose face is at X 60.4 [M].
- **Guard boss** (Ø8.4 at (55.2, 46.5), Z 7.6..16): its top face is whole (144 of 144 sample points
  solid). Thinnest wall round the insert hole: 2.12 towards +X at Z 11 and 15.5, 2.33 at Z 6.5 [M].
  The keyhole cut (X ≥ 61.5, Z ≥ 22.8) does not reach it.

## 4. F3: guard ramp

Front edge of the Guard's material along X at each height, identical at Y −55, −40, −20, 0, 20, 36 [M]:

| Z | 1.6 | 2.0 | 2.5 | 3.0 | 3.5 | 4.0 | 4.5 | 5.0 | 5.5 | 5.9 |
|---|---|---|---|---|---|---|---|---|---|---|
| X | 33.0 | 33.0 | 32.45 | 31.95 | 31.4 | 30.9 | 30.5 | 30.15 | 29.75 | 29.45 |

This is the SPEC's section (33, 2) → (30.9, 4) → (29.4, 6) with no step. The swept tip circle (r 14, Y
−55..36) is 1.379 mm from the lower slope at (32.09, 2.86), in every 10 mm slice from Y −45 to 25 [M].
At the ends the nearest guard faces are the pads, 1.20 axially [M]. Smallest along the ramp: 1.379.

## 5. F4: the drive end

**Guard on** (`f4.py`) [M]:

| End | ±X free | +Z free | −Z free | Stopped by |
|---|---|---|---|---|
| +Y end | 0.20 | 0.20 | 0.20 | the socket walls on the hexagon (contact 0.25) |
| −Y end | 0.10 | 0.15 | 0.25 | rod in the rod slot's sides (0.15) and top (0.20); rod on the guard's post (0.30) |

- Axial float: +Y 0.10 (contact 0.12, the roll's end face on the collar); −Y 0.60 (contact 0.8, the rod's
  end on the end of its slot; 1.1 the roll's end on the end wall). Total 0.70 [M].
- At the −Y end of the float the hexagon is still 4.8 mm inside the socket [M].
- **With the guard on the roll cannot come off:** the removal tilt is stopped at 0.2° by the rod on the
  guard's post, and the axial float is 0.6 [M].

**Guard off: the intended removal, rigid roll** (`f4.py`). Turned about the X axis through the hub
centre so that the free end goes down, no pull yet. Overlaps in mm³ [M]:

| Tilt | End face on collar | Socket on hexagon | Fins on +Y end wall | Shaft tip in shaft hole |
|---|---|---|---|---|
| 1° | 0.06 | – | – | – |
| 2° | 1.03 | – | – | – |
| 4° | 4.08 | 0.31 | – | – |
| 6° | 8.07 | 1.55 | – | – |
| 8° | 12.1 | 3.38 | 0.09 | – |
| 10° | 15.2 | 5.70 | 1.59 | 0.02 |
| 12° | 17.9 | 8.18 | 4.91 | 0.16 |
| 14° | 20.2 | 10.6 | 9.05 | 0.48 |

Where the TPU has to give:

- **End face on the collar:** from 7° the overlap fills the collar's whole 0.7 thickness (Y 36.1..36.8)
  over the lower half of the end face (Z 7..13.5).
- **Socket on the hexagon:** on both flats at the hub's ends (Z 9.2 and 18.8). At 8° about 0.2 mm deep
  [E].
- **Fins on the +Y end wall:** the fins at the bottom go 0.15 into the end wall at 8° and 1.08 at 14°
  (Z 6..10.3).

Then pulled along the tilted axis (`f4.py`):

| Tilt | What the pull meets | Overlap, mm³ |
|---|---|---|
| 4°, 6° | the −Y end meets the −Y end wall and end block from the first mm (core, fins; at 4° the rod too) | up to 300 |
| 8° | the core (top at Z 5.55 there [E]) and the rod pass under the wall, but fins stand above its underside over Z 6..13.8 | 18..91 over a 2..8 mm pull |
| 9° | fins over Z 6..12.3 | |
| 10° | fins over Z 6..10.7 | 29 at 8 mm |
| 12° | one fin tip, Z 6..7.5 | 4 |
| 14° | hexagon 0.73 and collar 5.0 at 1 mm, 0.05 at 3 mm | free from 4 mm |

Other paths tried (`f4b.py`, `f4c.py`), overlaps in mm³ [M]:

- **A:** push −Y 0.6 first, then tilt about the hub centre. At 14°: collar 12.2, hexagon 2.4, +Y wall 0.6
  at pull 0; free from 3 mm. At 12°: one fin tip under the −Y wall (1.4..4.8) for the whole pull.
- **B:** the whole drive turned 14° so the fin tips sit near ±45°, push −Y 0.6, tilt 12° about the hub
  centre. Collar 8.8, hexagon 1.25 at pull 0; 0.03 at 1 mm; free from 3 mm.
- **C:** push −Y 0.6, tilt about the bottom edge of the roll's end face (Y 35.4, Z 6). At 14°: only the
  socket on the hexagon, 2.2 at pull 0 and 0.10 at 1 mm, free from 2 mm. The free end drops about
  22 mm.

Largest rigid tilt with no pull [M]:

| Pivot | Free to |
|---|---|
| hub centre | 0° (collar at 1°) |
| hexagon's far end | 0.5° |
| socket mouth's bottom edge (Y 36, Z 9) | 2.5° |

**No path tried is free for a rigid roll.** The pull must take the socket about 5.4 mm off the hub.
After the first 1 mm of pull the −Y end passes the −Y end wall, so its whole section must already be
below Z 6. That needs about 12 to 14° of tilt, while a rigid hexagon in a socket 0.2 larger allows a few
degrees. The least-interference path found is C: a sliver of 2.2 mm³ on the socket's top flat over the
hub's far end, about 0.5 mm deep [E], which a TPU socket wall can give. The tilt the layout states
(8.1°, pull 5.7) does not clear the −Y end wall: the fins there must fold 6 to 8 mm under its edge
(A3).

## 6. The smaller changes

- **Baffle:** free down 0.30; at 0.35 its sleeve (bottom Z 4.3) is on the cup floor (Z 4.0) [M]. Its disc
  is 0 from the cone's step as modelled, so its play is 0.3. The SPEC says the sleeve stands on the
  floor; it stands 0.3 above it.
- **Snap fingers** (`small.py`) [M]:
  - Each finger is the wall strip X 35.4..36.6 (or 48.8..50.0), Y 40.6..46.6, Z 6..19.1.
  - Slits 0.8 wide on both ends are open through wall and floor from Z 6 to 19.1, and closed from Z 19.3.
  - Relief slots X 34.6..35.4 and 50.0..50.8 run through the floor.
  - The fingers are free on three sides and joined only at the pocket roof.
  - Barbs reach X 37.2 / 48.2 at Z 7.6..8.2.
  - The guard boss is 1.0 beyond the +X finger's outer face at the slit end (Y 47) and 2.2 at mid-finger.
- **Roll motor with the guard off:** motor and hub dropping [M]:
  - with the roll in place: free to 0.20; at 0.30 the hexagon meets the roll's socket; at 0.35 both barbs
    (Z 8.65..8.7);
  - held at 3 to 10 mm (barb overlap 9.1 mm³); free at 14 mm.
  - Finger stiffness about 5.5 N/mm, about 3 N to pass each barb, strain 0.72..0.86 % [E] (PLA E 3 GPa,
    free length 11.2).
- **Drive stop lugs** [M]:
  - Probed at X ±4.0..5.15 (merged with the channel walls out to 6.75), Y 60.5..64.4, Z 17..20.4.
  - Ref_Motor_L along −Y: free 0.10; at 0.12 the gearbox's lower corners are on the lugs (Y 64.4,
    Z 19..20.4); at 0.25 the encoder allowance is on the corridor wall (Y 40.25).
  - Lifting it out from above is free.
- **Base, one shell:** `kernel.shells` = 1 (B-rep) and one STL shell of 113 245 mm³ [M]. The vent axis
  (19, −30) is open from below the floor to the duct floor's underside at Z 24.7, so the former void is
  vented.
- **Vent clearances:** 1.44 from the cup's flange edge and 3.90 from the guard's rear rail [M]. It is
  outside both.

## 7. Clash table

Overlaps: exactly eight, the deliberate fits [M]:

- Wheel/Tyre 352.1 mm³ each side;
- Wheel/Ref_Motor 3.68 each side;
- Roll/Ref_Pin 37.53;
- RollHub/Ref_RollMotor 2.78 (was 2.38: the hub's bore is now 6.2 long, Y 30.6..36.8);
- Base/Glide_F 3.59;
- Glide_R/Tank 3.59.

Contacts at 0 mm are the seats, as before: Base–Top, Base–Cup flange, Base–VortexTube, Base–Guard, the
gearbox faces, the motor caps, Top–Lid, Lid and Impeller on the fan motor, Baffle under the cone.

Nearest non-contacts [M]:

| Gap, mm | Pairs |
|---|---|
| 0.10 | guard cradle under the roll motor; roll end face to collar; vortex tube to filter frame; Top to cells |
| 0.15 | rod to rod-slot top |
| 0.20 | Bumper to Base: necks over the keyhole bottoms, and the −Y leg over the nose floor; motor caps; collar to end wall |
| 0.30 | wheels; Cup–Guard; Guard post–rod; Cup–FilterCandle; Cup–Baffle (sleeve) |
| 0.30 to 0.5 | Top–camera; Base–Tank; Top–VortexTube; Top–Tank; shaft tip to the roll's shaft hole (0.5) |

Nothing touches that should not. The −Y leg's 0.2 over the nose floor is not in the SPEC's intent (A4).

## 8. Printability

Geometric slicer of the previous check, SPEC orientations, 0.2 mm layers (`print/log_*.txt`,
`bed_result.json`) [M]:

| Part | Feature | Measured | Verdict |
|---|---|---|---|
| Bumper (bottom edge down) | Necks bridge from leg to band at Z 23 | one layer, 39 mm² per side (neck plus the hook's 2 mm flat); band-to-leg span 3.3 (at \|Y\| 52.3) to 7.6 (at \|Y\| 46.3); slicer span 8.4 | NOTE (A8) |
| Bumper | Legs | 6.4 mm² footprint each, 9.2 tall (about 5.8 : 1), standing alone; acute corner about 1.1 wide | NOTE (A8) |
| Bumper | Lips, hook slopes | 45° undersides; nothing unsupported | OK |
| Bumper | Bed, tip-over | 348.8 mm², 36.2 tall, tip-over 49° | OK |
| Roll (TPU, −Y end down) | Bed, stance | 88.7 mm² (core 43.7 + four 1.0 fin ends), 91 tall, centre of mass 49.7 high, tip-over 11.6° (was 13.1° on the +Y end) | NOTE (A7): brim needed |
| Roll | Unsupported | only the Ø2.9 rod bore's end at Y 26.1 (4.3 mm², about 2.2 across); flare, shaft hole and socket open upward and print | OK |
| RollHub (collar down) | | nothing unsupported; bed 148 mm² | OK (F12 fixed) |
| Baffle (disc down) | | nothing unsupported; sleeve wall 1.5; bed 1757 mm² | OK |
| Base | Nose floor bays (Z 12) | five bays 159.5 / 307.7 / 307.3 / 356.7 / 374.3 mm² (was 241.5..442.9), free edge now at R 83.5; spans unchanged, 17.8 to 19.8 | NOTE (F8 as before) |
| Base | Keyhole tops, now at Z 44 | 27.3 mm² each, about 14.3 wide across Y | NOTE (as before, 2 mm higher) |
| Base | Lip notches, floor outline, vent, slits, lugs | nothing unsupported | OK |
| Base | Thin | only the four 0.9 mm slivers at the flange recess (N11, unchanged) | as before |
| Top (deck down) | Stepped deck outline at X 27.2 | nothing unsupported at the step | OK |
| Top | Elsewhere | 5 unsupported spots at Z 67..72 (exhaust port top 24.4 mm², span about 15; two near the outer wall 15 mm² each, span about 10; two of 3 mm²) on walls this revision did not change; the earlier checks have no Top log to compare | not new to this revision |
| Guard | Rebuilt ramp | nothing unsupported; 0.8 front edge by design | OK |

Under 1.2 mm apart from the roll's 1.0 fins and the guard's wedge edge:

- the Bumper legs' acute corners (about 1.1);
- the Base's four 0.9 slivers (N11);
- two one-layer slivers in the Top at Z 63 (y ±75.7) and one at Z 73, which look like slicing artefacts
  on coplanar faces (not checked further).

## 9. Mass, balance, air path, fan

Same assumptions as the previous check (printed parts solid, PLA 1.24 g/cm³, TPU 1.21; N20 × 3, 18650 ×
3, fan motor, electronics 60 g at X 55 Z 62, steel rod; water as measured before, the Tank unchanged) [E]:

| State | Mass, g | COM X | COM Z | Previous check |
|---|---|---|---|---|
| Printed parts | 501.8 | −3.57 | 36.8 | 504.2, −3.13 |
| Dry | 764.6 | −1.55 | 43.8 | 767.0, −1.27 |
| Filled to the port lip (135 ml) | 899.6 | −10.09 | 40.6 | 902.0, −9.82 |
| Full (179 ml) | 943.9 | −12.37 | 40.8 | 946.3, −12.11 |
| Tank and Glide_R off, dry | 683.9 | +4.67 | 45.7 | 686.3, +4.97 |

Electronics at X 40 or 70 instead of 55: dry COM −2.73 or −0.37.

Rest poses (`balance.py`, method unchanged) [E on the masses, M on the geometry]:

| State | Stands on | Pitch | Loads, g | Clear of the floor, mm |
|---|---|---|---|---|
| Dry | wheels + Glide_R | +0.207° | wheels 749.6, Glide_R 15.0 | tip circle 0.154, Glide_F 0.546, guard 1.27, cup 2.61, tank edge 3.68 |
| Lip | wheels + Glide_R | +0.207° | 789.5 / 110.1 | same |
| Full | wheels + Glide_R | +0.207° | 802.4 / 141.5 | same |
| Tank off, rigid tip down | wheels + roll | 0° | 609.2 / 74.8 | Glide_F 0.30 |
| Tank off, fins at ±45° or folding | wheels + Glide_F | −0.226° | 641.0 / 42.9 | roll 3.56 |

Dry it rocks forward at braking above 0.35 m/s² (lip 2.44, full 2.98) onto a fin tip or Glide_F, both
within 0.55 of the floor.

**Air path.** Re-run with the previous network and coefficients [E]:

- Keyhole leak: 0, measured.
- Rear throat: averaged over a quarter turn, 2.01 mm (was 1.89); its minimum is 1.38, at the ramp (was
  0.26 at the step).
- End bands round the roll's ends: 1 mm each side now that the fins run the whole length, 20 / 26 /
  32 mm² [E] (was 25 / 35 / 45).

| | Low loss | Central | High loss | Previous |
|---|---|---|---|---|
| Pickup at 5 L/s, Pa | 115 | 163 | 285 | 99 / 140 / 240 (with the 55 mm² leak in parallel) |
| Shares: mouth (under the roll), rear slot, leak | 0.84 (0.16), 0.16, 0 | 0.83 (0.16), 0.17, 0 | 0.81 (0.14), 0.19, 0 | 0.79 (0.14), 0.15, 0.06 |
| Whole path at 5 L/s, Pa | 908 | 1274 | 1735 | 892 / 1251 / 1690 |

Fan against system (same fan model: 9 blades, slip 0.828, hydraulic efficiency 0.45 / 0.55 / 0.65):

| rpm | Flow, pessimistic / central / optimistic, L/s | Previous |
|---|---|---|
| 10 000 | 2.6 / 3.3 / 4.2 | 2.6 / 3.3 / 4.2 |
| 15 000 | **3.9 / 4.9 / 6.3** | 3.9 / 5.0 / 6.3 |
| 20 000 | 5.2 / 6.6 / 8.4 | 5.2 / 6.6 / 8.4 |

**5 L/s needs about 15 180 rpm and 12.8 W into the air** on the central figures (11 960 to 19 360 rpm,
7.7 to 21.4 W across the band); the previous check had 15 050 rpm, 12.6 W. Closing the leak removed a
parallel inlet, so the pickup loss rose by about 23 Pa (central) even though more of the air now enters
at the mouth (83 % against 79 %).

How sure: the open areas are measured to a few percent. The pickup is a lumped static estimate for a
turning, flexing roll, good to perhaps a factor of two. Cyclone models differ by ±30 %, and the fan
efficiency is a band. The absolute flow is good to perhaps ±30 %. The change against the previous check
(+1.8 % in loss) is smaller than that uncertainty.

## 10. Anything else

- The band now has a 2.4 mm gap behind it to the front wall. The gap is open along the band's bottom edge
  and, at the top, 0.9 mm wide between the deck edge (R 85) and the band's inner face (R 85.9).
  Previously the nose floor and rest ribs closed it below. Grit or hair in this gap shortens the stroke
  [E] (A5).
- With two necks only, the bumper can also turn about Z until one hook reaches the inside of the front
  wall: about ±0.35° from its 0.30 forward play [E]. Under an oblique push it may turn before it slides.
  Which switch trips depends on where the switches go.
- The Top's deck edge (R 85) is only 0.10 beyond the end of the stroke at 0° (2.50 against 2.40). The Top
  prints deck down, and a first layer often spreads 0.1 to 0.3 mm [E]. A wall may then meet the deck
  edge after 2.2 to 2.4 mm of bumper travel rather than after the bottoming (A9).
- Nothing measured is worse than at the previous check except the roll's print stance (tip-over 13.1° →
  11.6°) and the pickup loss (+23 Pa central, from closing the leak).

---

## New findings

| # | Severity | Finding | Evidence |
|---|---|---|---|
| A1 | SHOULD FIX | **The bumper senses nothing below Z 13.8.** A threshold, skirting foot, rug edge or cable meets the Base's nose (fins, floor edge, mouth side walls at R 83.0 to 83.5, or the floor corner at the wheel boxes) 4 mm behind the band's face. Nothing at the nose rides up a step higher than about 1.3 mm (glide chamfer, guard underside) [E], so anything from about 1.3 to 13.8 mm high stops the robot with no bumper signal; only wheel-stall sensing would see it | `wall2.py` (low wall), section 1 |
| A2 | NOTE | **Coverage at the band's ends and above it.** Flat walls beyond about ±62° (±60° with side play) reach the Base/Top corner at the wheel box (27.2, ±83.17) before the full stroke: 1.50 mm of travel at ±65° (0.64), 0.13 at ±70°, none beyond ±72°. A Ø20 post is sensed fully to ±65°, about 1.3 mm at ±70°. Overhangs between Z 50 and 75.5 meet the Top and Lid at R 85, never the bumper | `wall.py`, `wall2.py`, `wallsteps.py` |
| A3 | SHOULD FIX | **The roll's removal does not work as stated.** No tried path is free for a rigid roll. Tilting about the hub centre drives the roll's end face into the collar from 1° (0.7 mm through it from 7°). At the stated 8.1° / 5.7 mm pull, the fins at the −Y end stand 6 to 8 mm above the underside of the −Y end wall and must fold under it. Least interference found: push the roll 0.6 towards −Y, swing its free end down about 14° about the bottom edge of its +Y end face (free end about 22 mm down), then pull 2 mm. Only the socket wall then gives, a 2.2 mm³ sliver about 0.5 mm deep [E]. The SPEC and layout should state that path, or the end wall or socket should be changed | `f4.py`, `f4b.py`, `f4c.py`, section 5 |
| A4 | NOTE | The −Y print leg rests on the nose floor at the same 0.20 drop as the necks. It is a third support of 6.4 mm² that slides on the nose floor through the stroke, on one side only. The SPEC says the necks carry the bumper | `btilt.py`, `bfeat.py`, clash table |
| A5 | NOTE | 2.4 mm gap behind the band, open below and (0.9 wide) above: debris can enter and shorten the stroke [E] | section 10 |
| A6 | NOTE | Guard boss now 1.0 from the +X snap finger's outer face at its slit end. The finger bends out 0.5 to 0.6 to pass the gearbox | `small.py` |
| A7 | NOTE | Roll printed on its −Y end: 88.7 mm² on the bed, centre of mass 49.7 high, tip-over 11.6° (13.1° before). It needs the brim | `print/bed_result.json` |
| A8 | NOTE | Bumper print: each neck's flat underside bridges 3.3 to 7.6 mm from the leg to the band (39 mm² per side, one layer). The legs are 6.4 mm² by 9.2 tall with an acute corner about 1.1 wide | `print/log_Bumper.txt`, `print_bumper_necks.png` |
| A9 | NOTE | The Top's deck edge leads the bumper's stroke end by 0.10 at 0°. Deck-down first-layer spread [E] can take that margin | section 1 |
| A10 | NOTE | Baffle sleeve stands 0.3 above the cup floor, not on it (0.3 play) | `small.py` |
| A11 | NOTE | `layout.py` reports the pushed-in neck 1.57 from the chamber roof (vertical). The true clearance is 0.99 | `bfeat.py` |

Earlier notes not acted on and unchanged: F7 (tenths of a millimetre at the floor: tips 0.154), F8 (nose
floor bay spans to 19.8), F9 (filter frame arc bridges), F11 (fins prop under small loads), F14 (deck wire
slots over the chamber roof), N9 to N12.

## What I could not check

- **Sensing.** Switch type, position and trip travel are not modelled. Whether 0.6 to 1.5 mm of travel at
  ±65° to ±70° trips anything is unknown, and so is which switch an oblique push trips when the bumper
  turns before it slides.
- **Friction.** Sliding friction and jamming of the necks in the keyholes and of the −Y leg on the nose
  floor were not modelled. A drawer guided by two short necks may bind under an oblique push.
- **The roll's removal force.** How much force the TPU socket, end face and fins need was not modelled;
  only overlaps and rough depths were measured. Tilts above 14° and other pivots were not searched.
- **Printing.** No real slicer was run. Bridge sag of the necks and keyhole tops, leg stability, and the
  91 mm TPU roll on 88.7 mm² are judged from geometry.
- **Air path.** The figures are a static estimate: no CFD, no test. Pocket pumping, carpet and the roll's
  real fin motion are left out. The end-band areas are estimates.
- **Unchanged parts.** The Top's walls, Lid, Impeller, VortexTube, Cup, Tank and FilterCandle were checked
  only where the changed parts meet them, and in the clash table.
- **Mirrored bodies.** Wheel_R, Tyre_R, MotorCap_R and Ref_Motor_R were taken as mirrors of the left ones,
  except the right lug, which was probed.
