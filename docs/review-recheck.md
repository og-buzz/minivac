# minivac: recheck of the revised design against the three earlier reviews

> **Which design this covers:** the first revision towards Minivac 0.1, two revisions before the release. `REVIEW.md` says what was changed in response; `review-final.md` and `review-final-addendum.md` re-measure the later revisions.

Reviewer: Claude (independent verification, 2026-12-02). Lens: for every BLOCKER and SHOULD FIX
in `docs/review-printability.md`, `docs/review-assembly.md` and `docs/review-airpath.md`, is it
fixed in the rebuilt parts, and did the changes bring new problems.

Everything was measured on the rebuilt assembly `cad/out/minivac_assembly.sc` (30 bodies) and the
built parts in `cad/build/`, never saved. `cad/SPEC.md` and `cad/layout.py` were read for intent
only. Nothing under `cad/parts`, `cad/layout.py`, `cad/SPEC.md`, `cad/build.py`, `cad/build/` or
`README.md` was changed, and no file in `cad/out/` was overwritten. Scripts, raw results and
pictures are in `cad/out/review_recheck/`:

| Evidence | Script → result | Method |
|---|---|---|
| Contacts and overlaps, all pairs | `clr.json` → `clr_out.json` | `inspect.clearance` (2 mm, 5 nearest) and `inspect.interference` |
| Motion tests | `moves.py`, `moves2.py` → `moves_result.json`, `_moves2_out.json` | a copy of a part moved in steps (`solid.move`, copy), then `inspect.interference` against its neighbours |
| Swept envelopes | `sweep.py` | cylinders of the swept radius (roll 12.03, hub 6.71, collar 4, impeller 32, cup 15.7), `inspect.clearance` |
| Wall positions, gaps | `probes.py` → `probes_result.json` | lines of points 0.05 mm apart, `inspect.classify_points` |
| Open areas | `stations.py`, `stations2.py`, `gaps.py` → `*_result.json` | 0.2 mm slab across the passage, every body that could block it cut out (`solid.combine` cut, keep tools); area = volume / 0.2 (method of `cad/out/review_air/sc.py`) |
| Contact patches | `cupseat.py` | top layer of one part intersected with the bottom layer of the other, then radial probes |
| Mass and balance | `mass.py`, `tankcav.py`, `tankcav2.py`, `balance.py` | volumes and centres from `solidcraft-cli eval`; water = tank envelope less the Tank body; rest pose = minimum COM height with every support point at or above the floor |
| Fan | `fan_geom.py`, `fan_system.py`, `chart.py` | blade centre angles from points on circles; Euler head with Wiesner slip and the system sum of `cad/out/review_air/fan_system.py` |
| Debris through the roll | `pocket.py` | largest circle a roll pocket can carry past the floor and the walls (2D, section normal to the roll axis) |
| Insert walls, driver access | `inserts.py`, `access.py` | radial probes round every insert hole; Ø6 (Ø5 for board screws) cylinders along each screw axis, `inspect.interference` |
| Printability | `print/` (`lay.py`, `exd.py`, `s3.py`, logs) | the earlier slicer (`cad/out/review_print/pa.py`, `s3.py`) on fresh fine STLs in each SPEC orientation, with an exact distance-to-support (the earlier estimate read axis-aligned distances about 40 % short) |

The raw point lists of the probe, insert and fan-geometry runs (several MB) were deleted after
their summaries were written (`probes_result.json`, `inserts_result.json`, `fan_geom.json`);
re-running the scripts recreates them.

Frame: X forward, Y left, Z up, floor Z 0, wheel axle X 0 Z 25. Cyclone and fan axis (−13.1, 0).
Roll axis X 40.4, Z 11.

Pictures (made with `solidcraft-cli snapshot` or the slicer, all opened and read):

- `cad/out/review_recheck/sec_y-10_nose.png`: section Y −10, front to the right. Roll (green) with a
  blade below the floor line and the front glide (violet) 0.6 above it; raised nose floor over the
  mouth; front chamfer and roof, no rear chamfer under the collector; collector front wall; bumper
  (orange) with its hook behind the front wall.
- `cad/out/review_recheck/sec_y0_cyclone.png`: section Y 0. Filter frame (blue) with its closed
  base, cone and post; baffle (violet); cup (yellow); vortex tube (green) with its flange in the
  recess and the stop tabs; impeller (red) and the motor's nut inside the frame.
- `cad/out/review_recheck/plan_z27_hook.png`: plan section Z 27 at the +Y bumper hook: neck through
  the keyhole, hook behind the wall.
- `cad/out/review_recheck/fig_fan_vs_system.png`: fan against system.
- `cad/out/review_recheck/print/filtercandle_base_disc.png`, `print/base_collector_layers.png`,
  `print/base_nose_layers.png`, `print/base_thin_ring_a.png`: slices in print orientation (grey
  material, red unsupported).

---

## 1. The earlier findings

Counts: assembly review 12 (5 fixed, 6 partly, 1 not); air-path review 10 (1 fixed, 9 partly);
printability review 7 (2 fixed, 2 partly, 2 not, 1 worse). Overall: 8 fixed, 17 partly fixed,
3 not fixed, 1 worse.

| Id (report) | Finding | Verdict | Measurement behind the verdict |
|---|---|---|---|
| B1 (assembly) | Balance: no third support; full tank drags on its edge | **PARTLY FIXED** | Glide_R (X −79, underside Z 0.6) now carries the tank: full, 139 g on it at 0.41° nose-up and the tank edge 3.4 mm up. But the roll's blade tips (Z −1.0) are 1.6 mm below both glides: with a blade within 24° of straight down the robot stands on the roll and Glide_R with the wheels 0.48 mm off the floor (new finding N1). Glide_F never touches with the tank on (1.1 to 2.0 mm up). Section 2.1 |
| B2 (assembly) | Filter frame not held; can rise 5.8 into the impeller | **FIXED** | Frame + baffle moved down: 0.3 free, 0.35 clashes with the Cup (stands on the cup floor). Up: 0.2 free, 0.25 clashes with the VortexTube stop tabs. Impeller only at 1.3. Section 2.2 |
| B3 (assembly) | Bumper free forward; 0.4 mm stroke | **FIXED** | +X 0.32 free, 0.35 hooks on the front wall's inner face; −X stroke 2.4 (2.42: front wall at Y 0); fits as SPEC describes. New: it drops 3.45 mm (N3). Section 2.3 |
| S1 (assembly) | Roll service impossible; only the cartridge comes out | **PARTLY FIXED** | Guard lowered 0.5 to 12 mm: free. Roll + pin lowered 0.5 to 25 mm (guard off): free. But the roll motor + hub lowered 0.5 to 14 mm with the guard off: free, nothing holds the motor but the guard (N5). Section 2.4 |
| S2 (assembly) | Impeller blades 0.8 above the deck | **PARTLY FIXED** | Swept impeller (r 32, Z 54.6) to the Top: 1.0. Still set by the assumed motor height; the vortex-tube screw heads are gone from that face |
| S3 (assembly) | Hub corners 0.05 over the guard; hub position by hand | **FIXED** | Swept hub (r 6.71) to the Guard 1.10, to the end wall 0.90 axial; collar 0.20 from the end wall, roll 0.10 from the collar (the collar is the roll's thrust face) |
| S4 (assembly) | Drive motor: encoder 0.2 from the corridor wall, no inward stop | **NOT FIXED** | Ref_Motor_L moved −Y: 0.2 free, 0.3 clashes 22.4 mm³ with the corridor wall at Y 40.2. Same 0.2 and still no stop but cap friction |
| S5 (assembly) | Roll floats ±0.5, blade ends rub the guard window | **FIXED** | Roll + pin: +Y 0.10 free, 0.12 touches the hub collar; −Y 0.6 free, 0.7 the pin's end on the pin-slot end. Blades end 2.0 from the chamber ends; no guard window any more |
| S6 (assembly) | Cup snap bead | **FIXED** | No bead; cup lowered 1 to 25 mm: free; held by two magnets on a flat flange seat |
| S7 (assembly) | Wheels and tyres held by friction | **PARTLY FIXED** | Tyre now a 0.3 radial stretch (Wheel/Tyre overlap 352 mm³). Wheel still a D bore 3.1 on a 3.0 shaft; its hub boss stops it 0.1 from the front plate inward, nothing outward |
| S8 (assembly) | Thin walls round inserts; knife-edge countersinks | **PARTLY FIXED** | Thinnest wall round any insert hole now 1.95 (was 0.5 to 1.0); no screws in the tube flange. Lands under the Ø6.0 countersinks: deck pads 1.3, motor caps 1.7, guard 3.5, but lid 0.7; SPEC's M3 × 8 rule still covers the fan-motor screws (6 mm into the motor). Section 2.8 |
| S9 (assembly) | Camera, sensors, boards not mounted | **PARTLY FIXED** | Four board bosses in the Top. Camera still floats 0.304 from the wall (clearance Top–Ref_Cam); drop sensors, distance sensors and hall switches have windows only |
| B1 (air) | Debris cannot reach the riser (2 mm lip, 4 mm under the roll) | **PARTLY FIXED** | Mouth now 12.0 high (probe: raised floor underside Z 12.0 at X 56 and 70), lanes 17.6 to 20.2 wide. But the roll still passes only a 4.1 mm sphere (pocket under the core, `pocket.py`), and the bumper band's edge sits at Z 9.05 once the bumper drops. Roadmap 10 mm still not met (N2). Section 2.5 |
| B2 (air) | Filter frame open at the bottom, not held, media too small | **PARTLY FIXED** | Base disc closed (probe on the axis: solid Z 4.3 to 27.2), frame held (above). Remaining bypass inside the tube: 0.1 radial gap at the top ring, 13.2 mm² (slab). Media face between the ribs 1951 mm² (slab at r 16.9): 2.6 m/s at 5 L/s, was 3.1; still far too small for fine media |
| S1 (air) | Exhaust port 144 mm², 34.7 m/s | **FIXED** | Port 278 mm² (shell slab r 84.2), 18.0 m/s; channel 199 → 212 → 276 → 287 mm² from X −16 to −66 |
| S2 (air) | Roll fills the chamber; outlet only at one end | **PARTLY FIXED** | Collector open along the whole roll (854 mm² opening). The air from the mouth still has to pass over the roll through 1.17 to 2.3 mm tip gaps; 38 % enters at the rear slot under the guard rail instead. Pickup loss 190 / 430 / 810 Pa [E] (was 312 / 385 / 460) |
| S3 (air) | Cyclone too squat; jet 0.6 from the finder | **PARTLY FIXED** | Baffle (r 24) 6.5 below the finder mouth; finder reaches Z 20, 6 below the inlet (was 2). Finder outside r 22.2 and inlet edge Y −22.8 unchanged: the jet still passes 0.6 from it |
| S4 (air) | Deck joint over riser, duct, ring unsealed | **PARTLY FIXED** | Air-path walls stop at Z 51.5 under the deck at 52.0 for a 1 mm foam strip: 272.6 mm² of wall top, about 223 mm of 1.2 to 1.3 mm wall. No screws added near the duct (the deck's four are in the wheel boxes). Section 2.7 |
| S5 (air) | Fan chamber unsealed; 24 mm² notch | **PARTLY FIXED** | Scroll and channel walls stop at Z 73.0 under the lid at 73.5: 424 mm² of wall top, about 355 mm. Four lid screws now stand against the scroll. Wire notch 3 × 3 = 9 mm², open (slab) |
| S6 (air) | Impeller: 0.8 gap, 55° inlet | **PARTLY FIXED** | Blade angle 25.8° at r 17.3 to 19 and 39.9° at r 28 to 31.7 (measured): incidence 4° to 15° at 10 000 to 20 000 rpm, was 35° to 45°. Axial gap 1.0 = 12.8 % of the 7.8 mm blade (was 10 %); still open |
| S7 (air) | Cup gap leaks under the jet | **PARTLY FIXED** | Flat flange on the floor underside: contact 1.72 mm wide all round, 0.92 at the flat (contact 575.7 mm²), held by two magnets. A bare printed seat, no compliant seal |
| S8 (air) | Pickup: no rear seal, agitation, transport, rotation sense | **PARTLY FIXED** | Rotation sense now stated (underside rearward). Collector removes the need to move debris along the roll. Rear "seal" is the guard rail at Z 1.2: a 1.2 mm inlet slot. Blades still straight TPU; no hair guards |
| 1 (print) | Tank roof spans 22 mm | **PARTLY FIXED** | Largest free span 12.8 mm, unsupported 3759 mm² (was 4050) |
| 2 (print) | Ring bridge over the cyclone inlet | **FIXED** | Ring now ends at Z 50 and is cut away over the inlet; nothing unsupported there |
| 3 (print) | Sealed void under the duct floor | **NOT FIXED** | Base is still 2 shells; void −3840 mm³ (was −3917), roof span 12.4 |
| 6 (print) | Impeller cup wall 1.0 | **FIXED** | 1.2 (r 14.5 to 15.7) |
| 8 (print) | Roll 94 tall on a small footprint | **WORSE** | Still 94 tall; bed contact 68 mm² (was 146), because the print ramps take the blade ends off the bed; tip-over about 8° (was 14°) |
| 9 (print) | Roll blade stubs over the rib notches | **PARTLY FIXED** | The 12 notch stubs are gone; 2 new flat stubs (9.6 mm² each) where the drive slot cuts the blades in line with it |
| 10 (print) | Bumper: 1.6 mm bed line | **NOT FIXED** | 336 mm² bed contact for a 37.5 mm tall wall (was 346) |

---

## 2. Answers to the ten questions

### 2.1 Balance and support

Same assumptions as the assembly review: printed parts at full solid volume, PLA 1.24 g/cm³ (TPU
1.21 for the roll and tyres, glides taken as PLA), N20 × 3 at 10 g, 18650 × 3 at 46 g, drone
motor 30 g on the fan axis, electronics 60 g at X 55, Z 62. Water fills the tank cavity, measured
as the tank's outside envelope less the Tank body: 179.3 ml, centroid X −58.5, Z 27.8. To the
fill-port lip (Z 39): 135.0 ml, centroid X −58.4, Z 22.3.

| State | Mass, g | COM X | COM Z | Earlier review |
|---|---|---|---|---|
| Printed parts | 521.4 | −2.25 | 36.1 | 470, about 0 |
| Dry | 779.4 | **−1.02** | 43.3 | 728, +0.5 |
| Filled to the fill-port lip (135 ml) | 914.4 | −9.50 | 40.2 | 869, −9.0 |
| Full cavity (179 ml) | 958.7 | −11.77 | 40.4 | 915, −11.5 |
| Tank off (and Glide_R with it), dry | 698.8 | +5.12 | 45.1 | — |

Electronics at X 40 or X 70 instead of 55: dry COM −2.2 or +0.1.

Support points (body frame, measured bounding boxes): tyres r 25 about (0, 25); roll blade tips
1.6 wide, at Z −1.0 when a blade points straight down and no higher than Z +0.21 at any angle
(blades every 60°); Glide_F flat Ø8 at X 72, Z 0.6; Glide_R flat Ø8 at X −79, Z 0.6; tank rear
edge (−87.5, 4.0); cup bottom Z 2.8; guard Z 1.2. The rest pose is the one with the lowest COM
(`balance.py`). The roll is treated as rigid (as the assembly review did) and, as the other limit,
as if its blades fold away.

| State | Roll | Stands on | Pitch (+ nose up) | Loads, g | Clear of the floor |
|---|---|---|---|---|---|
| Dry | blade straight down, rigid | **roll + Glide_R; wheels off** | +0.75° | Glide_R 262, roll 518 | **wheels 0.48**, Glide_F 1.97 |
| Dry | blades at ±30° (best angle) | wheels + Glide_R | +0.41° | wheels 767, Glide_R 12.5 | roll 0.46, Glide_F 1.09 |
| Dry | blades fold | wheels + Glide_R | +0.41° | wheels 767, Glide_R 12.5 | Glide_F 1.09 |
| Lip, 135 ml | blade down, rigid | roll + Glide_R; wheels off | +0.75° | Glide_R 370, roll 544 | wheels 0.48 |
| Lip, 135 ml | ±30° or folding | wheels + Glide_R | +0.41° | wheels 807, Glide_R 108 | roll 0.46 (at ±30°) |
| Full, 179 ml | blade down, rigid | roll + Glide_R; wheels off | +0.75° | Glide_R 406, roll 553 | wheels 0.48 |
| Full, 179 ml | ±30° or folding | wheels + Glide_R | +0.41° | wheels 819, Glide_R 139 | roll 0.46 (at ±30°) |
| Tank off | blade down, rigid | wheels + roll | +1.44° | wheels 622, roll 77 | Glide_F 2.31, cup 1.49 |
| Tank off | ±30° | wheels + roll | −0.26° | wheels 617, roll 81 | Glide_F 0.26 |
| Tank off | blades fold | wheels + Glide_F | −0.45° | wheels 648, Glide_F 50 | cup 2.6 |

What this means:

- **Do the blade tips still reach the floor?** Yes, and further than the glides. In the pose the
  glides were designed for (wheels + Glide_R, 0.41° nose-up) a blade pointing straight down
  would be 0.71 mm into the floor. A rigid roll therefore holds the nose up and lifts the wheels
  whenever a blade is within about 24° of straight down: 80 % of the roll's resting angles. Then
  the drive wheels carry nothing until the blade or the tyres give 0.5 mm. Between 24° and 30°
  the roll is clear by up to 0.46 mm and the robot sits on its wheels and Glide_R.
- **Glide_F never touches with the tank fitted**, at any water level, unless the blades fold more
  than 1.3 mm.
- **Dry**, the COM is 1.0 mm behind the axle, so Glide_R carries only 12.5 g; braking at more than
  9.81 × 1.0 / 43 ≈ 0.23 m/s² rocks the nose down onto the roll.
- **Full**, the tank no longer drags: Glide_R carries 139 g and the tank's edge is 3.4 mm up. This
  part of the earlier blocker is fixed.
- **Tank off** (Glide_R goes with it): the COM moves to +5.1 and the robot rocks forward onto
  the roll (rigid) or onto Glide_F (blades folding, 50 g on it). The cup bottom (Z 2.8) stays 1.5
  to 2.7 mm up. It is stable either way.

### 2.2 Filter frame

| Direction | Free travel | Stopped by | Evidence |
|---|---|---|---|
| Down | 0.30 | its post (Z 4.3) on the cup floor (Z 4.0) | frame + baffle −0.3 free, −0.35: 2.5 mm³ into the Cup |
| Up | 0.20 | its top ring (Z 49.8) under the three stop tabs (Z 50.0 to 51.5, r 19.4 inward; the ring reaches r 20.9, so 1.5 mm of overlap) | +0.2 free, +0.25: 1.65 mm³ into the VortexTube; Impeller first touched at +1.3 |
| Sideways | 0.10 | top ring in the bore (r 20.9 in r 21.0) | +X 0.1 free, 0.15 clash |
| Impeller | 1.2 axial (1.0 with the frame up) | — | clearance Impeller–FilterCandle 1.2 at Z 51.0 |

So the frame is held up by the cup floor (it comes out with the cup: cup + frame + baffle lowered
1 to 25 mm, free) and stopped from rising by the tabs with 0.5 mm of total play.

Air paths from the cyclone to the fan that do not pass between the ribs:

| Path | Gap | Area | Evidence |
|---|---|---|---|
| Round the frame's top ring in the tube bore | 0.1 radial | **13.2 mm²** | slab Z 49.2, ring r 20 to 21.5, less tube and frame |
| Through the base disc or cone | none: closed disc r ≤ 17, solid cone and post | 0 | probe on the axis: solid Z 4.3 to 27.2 |
| Over the vortex tube's flange to the eye | 0.5 above the flange (foam ring) | **66.9 mm²** at the eye edge (r 21.3) if the foam is missing or uncompressed | shell slab r 21.3, Z 51.5 to 52 |
| … reached from the duct at the inlet sector (280° to 325° about the axis), where the flange has no ring under it | 0.2 radial between the flange edge (r 39.2) and the recess (r 39.4) | about 6 mm² over that sector | probes, `cupseat.py` |
| … reached from the cyclone elsewhere, across the flange's bare seat on the ring | flat contact 1.42 wide (r 37.8 to 39.2) | — | contact patch 297.9 mm² |

Inside the tube the only bypass is the 13.2 mm² ring gap. Outside it, the foam ring on the flange
is the only barrier between the dirty duct and the fan eye.

### 2.3 Bumper

Free travel of the bumper as built, against every other body (`moves.py`, `moves2.py`):

| Direction | Free | Contact at | Hits |
|---|---|---|---|
| +X (forward, pulled off) | 0.32 | 0.35 | the hooks on the inner face of the front wall (X 70 to 72.4, \|Y\| up to 42 at first contact, 46 at 0.38) |
| −X (pushed, the working stroke) | 2.40 | 2.42 | the band on the front wall at Y ±11 (R 83.5 against the band's 85.9) |
| ±Y | 0.40 | 0.42 | the neck against the side of its keyhole slot (Y 45.9) |
| +Z (lifted) | 2.0 | 2.1 | the band's top (Z 50) on the Top's deck (Z 52) |
| −Z (dropped) | **3.45** | 3.5 | the gussets' sloped undersides on the bottoms of the keyhole slots (Z 13, X 69.2 to 69.5) |
| +Z 1.9 then +X | 0 | 0.5 | hooks on the wall (11 mm³) |

Fitting as SPEC describes: raised 10 mm and offered from X +10, the bumper is free at X +10, 8,
6, 4, 3, 2, 1, 0.5 and 0; dropping from Z +9 to +1 it is free at every step; the window is 10 to
11 mm high (free at +11, clash at +12). Once the Top is on, it can lift only 2.0 mm and then
cannot move forward. So it fits, and the deck does stop it lifting out.

But nothing holds it at its modelled height: by its own weight it drops 3.45 mm until the
gussets sit on the slot bottoms (finding N3). Its lower edge is then at Z 9.05 instead of 12.5,
in front of a 12 mm debris mouth.

### 2.4 Roll service

| Test (guard off unless stated) | Steps | Result |
|---|---|---|
| Roll + pin straight down, drive slot vertical as modelled | 0.5, 1, 2, 4, 6, 8, 10, 12, 14, 16, 20, 25 mm | free at every step, against Base, RollHub, Ref_RollMotor (its shaft), Glide_F, Bumper, Cup |
| Guard straight down, everything else in place | 0.5, 1, 2, 4, 6, 8, 12 mm | free (its pin post and motor stop posts leave the slot and pocket) |
| Roll motor + hub straight down | 0.5, 1, 2, 4, 6, 10, 14 mm | **free: nothing but the guard holds the motor up** |
| Roll motor + hub along +Y (guard on) | 0.2 free, 0.22 clash | collar on the end wall (Y 39.0) and the motor's tail on the guard's stop posts (Y 64.8) |
| Roll motor + hub along −Y | 0.1: 8.5 mm³ | gearbox face against the end wall |

The roll can only drop with its slot vertical, and the slot's angle is set by the motor shaft
through the hub, so the roll has to be turned against the gearbox to line it up (or the motor
is already out, see above).

### 2.5 Debris path

| Stage | Limiting opening | Largest sphere | Evidence |
|---|---|---|---|
| Floor ahead of the robot, under the bumper band | band edge Z 12.5 as modelled; **Z 9.05** once the bumper drops | 12.5 / **9.0** | probe X 86.7: Bumper Z 12.5 to 50; drop 3.45 (2.3) |
| Mouth, under the raised floor | Z 0 to 12.0; lanes 17.6 (Y −37.6..−20.0 and −18.8..−1.2 at the back), 18.2 (−57..−38.8), 20.2 (18.8..39); beside the glide 13.2 (Z 0.6 to 6), beside the pillar 14.2 (Z 6 to 12) | 12.0 | probes X 56 and 70 |
| Into the chamber (its front wall's opening) | Z 0 to 12, Y −57 to 39 | 12.0 | slab X 54.2: 1123 mm² |
| **Past the roll** (pocket between two blades, under the core: core Z 4, floor Z 0, blades 1.6 thick at 60°) | **core to floor 4 mm, with the blades either side** | **4.1** (4.6 if the roll is lifted 0.5) | `pocket.py`; probes: core r 7, tips Z −1 |
| Up the rear wall into the collector (pocket past the 1.2 mm tip gap) | pocket depth r 7 to 13.2 | 6.2 | `pocket.py` |
| Out of the pocket into the collector | collector opening X 27.2 to the front wall: 3.3 to 3.7 at the far ends, 13.1 to 13.2 at the duct | 3.3 at the ends; 4.1 mm passes for Y −55 to +33 | probes Z 35 at 11 stations |
| Along the collector to the duct | widens towards the duct; 26.6 tall | not limiting | probes |
| Duct | 15.0 × 26.1 (Y −37.8..−22.8, Z 25.9..52) | 15.0 | probes, slab 391.5 mm² |
| Cyclone inlet | 15 × 24 under the flange | 15.0 | probes, flange underside Z 50 |
| Annulus, tube to chamber wall | r 22.2 to 37.8 | 15.6 | slab 460 mm² |
| Into the cup (below the tube, Z 20) | tube to cup wall r 22.2 to 36.4 | 14.2 | probes |
| Down past the baffle | baffle edge r 24 to cup wall r 36.4; under the baffle 7.9 (Z 4.0 to 11.9) | 12.4 | probes, slab 2353 mm² |

The roll is the limit: about **4 mm** with rigid blades. The front entry is now 9 to 12 mm, but
anything taller than about 4 mm meets a roll whose core runs 4 mm above the floor and whose
pockets close on the floor. TPU blades may bend round softer debris; that was not modelled.

### 2.6 Air path

Stations at 5 L/s. [M] measured (slab, probe), [E] estimated. Speeds are for the whole 5 L/s
unless a share is given.

| Station | Open area, mm² | Speed, m/s | Note |
|---|---|---|---|
| Mouth, X 70 (lanes less fins and glide pillar) | 1036 [M] | 4.8 (3.0 for the 62 % that comes this way) | |
| Mouth at the chamber's front wall, X 54.2 | 1123 [M] | 4.5 | |
| Passage past the roll ("tunnel") | over the top: 1.17 to 2.3 mm tip gap × 92 mm = 108 to 211 per blade tip, two tips in series; blade-free end bands about 49 effective; under the roll 0 to 10 | effective area 188 with the rear slot (K = 1 equivalent), 27 m/s [E] | plane X 40.4 less roll: 322 [M] as modelled, 1072 with the roll turned 30° |
| Rear inlet slot under the guard rail | 1.2 × 96 = 115 (1.5 to 1.9 with the pitch) [M] | 16 (38 % share) | the rail is at Z 1.2 |
| Collector opening over the roll | 854 [M] (probed widths) | 5.9 | |
| Collector, Y 20 (+Y branch) | 164 (6.15 × 26.6) [M] | 6.0 (19/96 of the flow) | |
| Collector, Y −10 | 295 (11.1 × 26.6) [M] | 8.6 (49/96) | |
| Collector at the duct, +Y branch, Y −22.8 | 348 (13.1 × 26.6) [M] | 9.2 (62/96) | |
| Collector, Y −50 (−Y branch) | 180 (6.75 × 26.6) [M] | 2.0 (7/96) | the speed is not constant along it, as SPEC says it is: 2 to 9 m/s |
| Duct, X 22 | 391.5 [M] | 12.8 | |
| Cyclone inlet through the ring | 360 (15 × 24) [M] | 13.9 | |
| Annulus, radial half-plane, Z 20 to 50 | 460 [M] | — | jet still 0.6 from the finder |
| Vortex tube entry, Z 20.5 / 23 / 26.6 past the cone | 970 / 770 / **477.5** [M] | 5.2 / 6.5 / **10.5** | new contraction |
| Through the ribs (media face) r 16.9 / 15.5 / 14.1 | 1951 / 1742 / 1566 [M] | 2.6 / 2.9 / 3.2 | |
| Frame top ring opening, less the nut | 552 + 13.2 gap = 565 [M] | 8.9 | |
| Tube exit past the tabs and nut, Z 50.75 | 1287 [M] | 3.9 | |
| Tube exit with the impeller cup in it, Z 51.25 | 577 [M] | 8.7 | |
| Fan eye, Z 52.8 | 613 [M] | 8.2 | |
| Impeller inlet r 17.2 × 7.8 less blades | 694 [M] | 7.2 radial | |
| Impeller exit r 31.8 × 7.8 less blades | 1466 [M] | 3.4 radial | |
| Scroll at the tongue / 90° / 180° / 270° / 360° | 40 / 113 / 163 / 213 / 263 (r(φ) − 32) × 19.9 [M, probes] | — | |
| Exit channel X −16 / −40 / −62 / −66 | 199 / 212 / 276 / 287 [M] | 25.1 / 23.6 / 18.1 / 17.4 | widens as a diffuser |
| Exhaust port | **278** [M] | **18.0** | was 144 and 34.7 |

Loss at 5 L/s [E], same items and textbook coefficients as `cad/out/review_air/fan_system.py`
where the path is the same (low / central / high, Pa):

| Item | Low | Central | High | Earlier central |
|---|---|---|---|---|
| Pickup: mouth (K 0.5), over the roll (two tips, K 2.0 / 2.4 / 2.8 each, gap 2.3 / 1.5 / 1.17), end bands, rear slot then one tip | 186 | 426 | 806 | 385 |
| Collector and the tee into the duct (K 1.2 / 1.5 / 2.0 on 12.8 m/s) | 128 | 167 | 237 | 118 (riser turn) |
| Duct and the contraction into the inlet | 10 | 20 | 30 | 20 |
| Cyclone (Shepherd–Lapple … Muschelknautz) | 378 | 520 | 660 | 520 |
| Tube entry past the cone (477.5 mm², K 0.3 / 0.5 / 1.0) | 20 | 33 | 66 | — |
| Filter, coarse mesh on 1951 mm² | 14 | 28 | 56 | 40 |
| Frame top opening and path to the eye (K 1 / 1.5 / 2 on 9.1 m/s) | 49 | 74 | 98 | 59 |
| Exhaust jet lost (port 278 mm², Cc 1 / 0.85 / 0.8) | 194 | 269 | 303 | 1001 |
| **Total** | **979** | **1537** | **2256** | 2143 (1581 to 2586) |

Fan [E]: measured blades 25.8° at the inlet and 39.9° at the tip, 9 blades 1.2 thick, exit
height 7.8: slip factor 0.828, exit area 1437 mm². Hydraulic efficiency band 0.45 / 0.55 / 0.65
as before (the better inlet angle argues for the upper half, the 1.0 mm open gap for the lower).

| rpm | Flow where fan meets system (pessimistic / central / optimistic), L/s | Earlier |
|---|---|---|
| 10 000 | 2.3 / 3.0 / 4.0 | 2.1 / 2.6 / 3.2 |
| 15 000 | 3.4 / **4.5** / 6.1 | 3.2 / 3.8 / 4.8 |
| 20 000 | 4.6 / 6.0 / 8.1 | 4.3 / 5.1 / 6.4 |

5 L/s needs about **16 600 rpm** and 15.5 W into the air on the central figures (12 400 to 22 000
rpm, 8 to 28 W across the band); the earlier design needed 19 600 rpm and 21 W. The exhaust fix
bought most of it; the pickup now costs about as much as the cyclone. See
`cad/out/review_recheck/fig_fan_vs_system.png`.

How sure: the areas are measured to a few percent. The pickup term is a lumped guess for a
rotating, flexing roll that fills its chamber and could be off by a factor of two either way; the
cyclone models disagree by ±30 %; the fan efficiency is a band, not a number. The comparison with
the earlier review is fair because the method and coefficients are the same; the absolute flow is
good to perhaps ±30 %.

### 2.7 Seals

Joints that rely on a foam strip (wall top 0.5 mm short of the part above):

| Joint | Where | Length / area | Gap without foam |
|---|---|---|---|
| Collector walls (rear, slanted front, two ends) and the duct's inner wall under the deck | Base faces at Z 51.5 | one face 231.1 mm², about 190 mm of 1.2 wall | 0.5 |
| Duct outer wall under the deck | X −4.7 to 27.2, Y −39.1 to −37.8 | 41.5 mm², 32 mm of 1.3 wall | 0.5 (beside the corridor wall, which is full height and bears on the deck bare) |
| Vortex tube flange top under the deck | annulus r 21 to 39.2 | face 3477 mm²; seal line 132 mm at the eye edge | 0.5: 66.9 mm² open to the eye |
| Scroll wall and exit-channel walls under the lid | Top faces at Z 73.0 | 145.5 + 278.7 mm², about 355 mm of 1.2 wall | 0.5 |

Bare printed joints and open gaps in the air path:

| Joint | Size | Note |
|---|---|---|
| Cup flange top on the Base floor's underside | contact 1.72 wide all round, **0.92 at the flat** (X 25.6), 2.72 at the ears; 575.7 mm² | two magnets clamp it; no compliant seal |
| Vortex tube flange underside on the ring top (Z 50) | 1.42 wide (r 37.8 to 39.2), 297.9 mm²; none over the inlet sector 280° to 325°, 0.82 on the duct's outer wall at 280° | sits loose: radially 0.2 (locating ribs in the ring bore), held down only through the foam |
| Flange edge in its recess | 0.2 radial (r 39.2 in 39.4) where the recess cuts a wall; open where no wall stands | leads to the flange's top foam |
| Where the 51.5 walls meet full-height walls; the four lid bosses that interrupt the scroll's strip (they reach Z 73.5) | short lengths, bare | the foam must be cut and butted there |
| Wire notch in the scroll wall | **3 × 3 = 9 mm²** (Z 70 to 73), plus 1.5 mm² of foam gap | open to the electronics bay (was 24 mm²) |
| Lid holes over the fan motor | 4 × Ø3.4 with countersinks, Ø7 centre | closed only by the motor's base face |
| Filter frame top ring | 0.1 radial, 13.2 mm² | unfiltered |
| Shaft slot to the roll-motor pocket, pocket roof wire notch 6 × 5 | slot shielded by the hub collar 0.2 from the wall; motor fit 0.1 | small, as before |
| Guard on the floor underside | bare | on the inlet side only now (beside the rear slot) |
| Impeller blades over the deck | 1.0 axial | internal recirculation |

### 2.8 Fasteners

Every joint is an M3 countersunk screw into an M3 heat-set insert in a Ø4.2 hole (SPEC). Lands
under the countersinks (cone faces from `model.faces`: 90°, Ø6.0 at the face, Ø3.4 hole):

| Countersunk hole | Plate | Land under the cone |
|---|---|---|
| Top deck pads × 4 (deck 1.6 + pad 1.0) | 2.6 | 1.3 |
| Motor caps × 4 | 3.0 | 1.7 |
| Guard × 4 (from below) | 4.8 | 3.5 |
| Lid × 8 and fan-motor holes × 4 | 2.0 | **0.7** |

Thinnest plastic round each insert hole (radial probes every 10° at three depths, 0.1 mm steps,
`inserts.py`; a 4.6 to 5.0 mm insert takes another 0.2 to 0.4 of it):

| Insert hole (Ø4.2 unless stated) | Count | Thinnest wall | Where |
|---|---|---|---|
| Corner bosses, Top screws from above (±22.5, ±51), Z 44 to 52 | 4 | 1.95 | towards the boss's inner edge (X 18.5) |
| Front corner bosses, guard screws from below (22.5, ±51), Z 6 to 14 | 2 | 1.95 | same edge |
| Chamber end block, guard screw (33, −61.5) | 1 | 2.45 | towards +Y |
| Guard boss (53.5, 48), Ø8.4 | 1 | 2.15 | all round |
| Motor-cap bosses (±10.75, ±69.5) | 4 | 1.95 | towards the cradle and the boss edges |
| Lid bosses in the Top, Ø8.4 | 8 | 2.15 | all round (the four against the scroll keep 2.9 to the scroll's air) |
| Board bosses in the Top, Ø8.4 | 4 | 2.15 | all round |
| Glide pillar Ø5 hole (Base) / glide hole in the Tank | 1 / 1 | 2.05 / 2.05 | — |

Every insert now has at least 1.95 mm round its hole (the earlier bosses left 0.5 to 1.0).

Screwdriver reach (Ø6 cylinder along each screw axis, `access.py`):

| Screws | When | Reach |
|---|---|---|
| Guard → Base × 4, from below | any time | clear |
| Motor caps → Base × 4, from above | before the Top | clear; with the Top on, the deck is in the way (as before) |
| Top → Base × 4, from above | lid off, cells in | clear |
| Board bosses × 4 (Ø5) | lid off | clear |
| Lid → Top × 8, fan motor → Lid × 4 | last, from above | nothing above |

### 2.9 Printability of the new features

From the slicer run in `cad/out/review_recheck/print/` (0.2 mm layers, SPEC orientations, no
supports). Spans are twice the largest distance to supported material.

| Part | Feature | Measured | Verdict |
|---|---|---|---|
| Base | Raised nose floor and chamber front-wall bottom over the mouth (Z 12 to 13.6) | 2033 mm² bridged between fins: bays 17.6, 18.2 and 20.2 wide, 20 to 30 long; worst span 21 | NOTE: the 20.2 bay is over the layout's own 19 mm limit |
| Base | Tunnel roof (Z 24.2 to 25.4) where the collector opening removes the rear chamfer | one-sided ledge off the front chamfer, 5.2 to 10.6 wide, about 55 long (Y −48 to +10); 820 mm² unsupported | **SHOULD FIX** (new, `print/base_collector_layers.png`) |
| Base | Collector walls | nothing unsupported from print z 19.3 up; every wall starts on roof or block | OK |
| Base | Glide pillar Ø9 with a Ø5 hole from below | hole roof 5 mm bridge; pillar wall 2.0 | NOTE |
| Base | Keyhole tops | 27 mm² each, 14.3 to 14.8 wide flat over a 1.6 wall | NOTE |
| Base | Recess slivers where r 39.4 notches the bulkhead, chamber wall and corridor walls | 0.9 wide × 6 to 7 long × 1.5 to 2 tall (probe at Z 50.75: Base X −53.4 to −52.5 and 26.3 to 27.2) | NOTE |
| Bumper | Hooks and gussets | hook's flat underside 5.5 mm², span 4.4; slope and gusset print; tip 2.0 thick | OK |
| Roll | Ramps / slot | ramps 45°, nothing unsupported; slot roof a 6.4 bridge; 2 blade stubs 9.6 mm² | OK / NOTE |
| Tank | Roof with the new ribs | span 12.8, 3759 mm² | NOTE |
| Tank | Glide boss and hole | 2.0 radial wall, 2.5 above the hole, does not reach the cavity | OK |
| FilterCandle | Base disc over the ribs, printed top ring down | **a 28 mm round bridge: 838 mm² unsupported, span 27.9, 1.2 thick** | **SHOULD FIX** (new, `print/filtercandle_base_disc.png`) |
| FilterCandle | Cone and post | 45°, print on the disc | OK |
| VortexTube | Locating ribs and stop tabs, flange down | nothing unsupported; ribs 1.2 wide, tabs 1.5 tall on the bed | OK |
| Glides | Disc with a 1 mm chamfer, stem | nothing unsupported; bed 53 mm² | OK |
| Guard | Plate, lowered rail, pin post, stop posts | nothing unsupported; stop posts 2 × 2 × 6 | OK (posts fragile) |

Nothing under 1.2 mm except the recess slivers (0.9) and the lid's 0.7 countersink land.

### 2.10 Anything else

- Parts not retained: the bumper vertically (drops 3.45, N3); the roll motor when the guard is
  off (N5); the glides: stems Ø4.9 in Ø5.0 holes are a 0.05 mm radial clearance, not the press fit
  SPEC says (N8); the tank rearward (magnets only, unchanged); the camera and sensors (S9).
- Motion clashes: none. Swept roll (r 12.03) to the Base 1.17, to the Guard 1.35; hub 1.1 to
  the Guard; impeller 1.0 to the deck and 3.1 to the tube flange; tyres unchanged. The only
  overlaps in the assembly are the intended ones (wheel/tyre, roll/pin).
- Collector speed varies 2 to 9 m/s along its length rather than staying "about the same".
- The wheel's hub boss runs 0.1 mm from the front plate (was 0.5).
- The cyclone still spins clockwise seen from above and the fan anticlockwise (earlier N1).

---

## 3. New findings

| # | Severity | Finding | Evidence |
|---|---|---|---|
| N1 | **BLOCKER** | **The roll lifts the drive wheels.** The glides' undersides are at Z 0.6 and the roll's blade tips at Z −1.0. With a blade within about 24° of straight down (80 % of resting angles) a rigid roll and Glide_R carry the robot: wheels 0.48 mm off the floor, 518 to 553 g on the roll. Only between 24° and 30° does it sit on its wheels and Glide_R. Glide_F never touches with the tank on. Unless the TPU blades or tyres give 0.5 mm under 5 N, the robot cannot drive when the roll is stopped with a blade down, and its traction pulses with the roll when it turns. The tips must sit at or above the plane through the tyre contact and the glides (about −0.3 at the roll's X for Glide_R) | section 2.1, `balance.py`, `sec_y-10_nose.png` |
| N2 | **BLOCKER** (the earlier air-path B1, still open) | **Debris over about 4 mm cannot pass the roll.** The mouth is 12 high, but the roll's core runs 4 mm above the floor and its pockets close on the floor: 4.1 mm sphere (6.2 up the rear wall). Roadmap item 7 (10 mm) is not met | section 2.5, `pocket.py` |
| N3 | SHOULD FIX | **Bumper hangs 3.45 mm low.** Nothing carries it at its modelled height; it drops until its gussets land on the keyhole bottoms (Z 13). Its edge is then at Z 9.05 across a 12 mm mouth, it can lift 5.45 before the deck, and nothing springs it forward or carries the hall switches | `moves2.py`: −Z 3.4 free, 3.5 contact at (69.4, ±46.7, 13) |
| N4 | SHOULD FIX | **Most of the air goes round, not through, the mouth.** The roll fills its chamber (1.17 to 2.3 mm tip gaps), so about 38 % of the flow comes in at the 1.2 mm slot under the guard rail behind the roll; mouth speed about 3 m/s. Pickup loss 190 / 430 / 810 Pa [E] | section 2.6 |
| N5 | SHOULD FIX | **The roll motor falls out when the guard comes off** (free over 14 mm), hanging on its wires; the roll can only drop with its drive slot vertical, which is set by the motor shaft | section 2.4 |
| N6 | SHOULD FIX | **Filter frame base disc** printed as a 28 mm round bridge (838 mm² unsupported) | `print/filtercandle_base_disc.png` |
| N7 | SHOULD FIX | **Tunnel roof ledge**: with the rear chamfer removed under the collector, the roof prints as a 5 to 11 mm ledge off the front chamfer for 55 mm | `print/base_collector_layers.png` |
| N8 | NOTE | Glide stems Ø4.9 in Ø5.0 holes: 0.05 radial clearance, so the glides are held by friction or glue (Glide_R carries up to 406 g) | `model.faces`: Base hole r 2.5; SPEC stem Ø4.9 |
| N9 | NOTE | Vortex tube flange sits on a bare 1.42 mm seat and is held down only through the foam ring; at the inlet sector it has no seat at all. The foam ring is the only barrier between the duct and the fan eye (66.9 mm² if it fails) | section 2.2 |
| N10 | NOTE | Tube entry past the frame's cone narrows to 477.5 mm² (10.5 m/s) | slab Z 26.6 |
| N11 | NOTE | 0.9 mm slivers where the flange recess notches the bulkhead, chamber wall and corridor walls (Z 50 to 52) | probe Z 50.75; `print/base_thin_ring_a.png` |
| N12 | NOTE | Lid countersinks leave a 0.7 mm land; an M3 × 8 through the 2.0 lid would reach 6 mm into the fan motor's mount | `model.faces` cone apex Z 72.5 |
| N13 | NOTE | Dry COM 1.0 mm behind the axle: 12.5 g on Glide_R, so braking above 0.23 m/s² pitches it forward | section 2.1 |
| N14 | NOTE | Roll now prints on 68 mm² (tip-over about 8°) | slicer |

---

## 4. What I could not check

- Compliance: how much the TPU blades and tyres give under load, which decides whether N1 lifts
  the wheels in practice or only unloads them; and how far TPU blades bend round debris (N2).
- The roll turning: the pickup loss is a lumped estimate for a static roll; pumping by the
  pockets, carpet and the real nose height were not modelled.
- Foam: compression force, how well a 1 mm strip seals on a 1.2 mm wall, and whether four deck
  screws in the wheel boxes compress it evenly over the duct and the flange.
- Fit forces and FDM tolerances: inserts near thin walls, the glide stems, the pin, the hub, the
  magnets' pull on the cup.
- Bought parts as stand-ins only: N20 bushings and encoders, the drone motor's height and frame,
  camera, sensors, hall switches and their positions against the bumper's 2.4 mm stroke.
- Fan efficiency and cyclone separation: no CFD or test; figures marked [E] are estimates.
- No real slicer was run; bridge sag, warping and TPU printing are judged from geometry.
- Mirrored bodies (Wheel_R, Tyre_R, MotorCap_R, Ref_Motor_R) were taken as mirrors.
