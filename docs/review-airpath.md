# Review: the air and dirt path (v0.4)

> **Which design this covers:** the iteration before Minivac 0.1 (called v0.4 in the text). `REVIEW.md` lists what was changed in response, and `review-recheck.md` re-measures each finding on the 0.1 design. Scripts and data files mentioned here were working files and are not in the repository; the pictures are.

An independent design review, 2026-12-02. It covers the path from the floor under the brush roll to
the exhaust port, and asks whether the aerodynamic design is sound. Nothing was changed in the
design.

How the evidence was gathered:

- **[M] measured** on the built assembly `cad/out/minivac_assembly.sc` with `solidcraft-cli`, never
  saved:
  - Open cross-sections: a thin slab (0.2 mm) is laid across the passage and every body that
    could block it is cut out of the slab (`solid.combine`, cut, `keep_tools`). What is left,
    divided by 0.2, is the open area. Scripts: `stations.py`, `leaks.py`.
  - Fan geometry: points along rays and circles are classified against the `Top` and
    `Impeller` bodies (`inspect.classify_points`). Script: `fan_geom.py`.
  - Clearances: `inspect.clearance`.
  - Worst roll pose: the roll was turned 30° (`solid.move`) and the passages were measured again.
- **[E] estimated** from general engineering knowledge, starting from the measured areas:
  - Loss coefficients, a one-dimensional flow network of the roll chamber (`chamber_net.py`).
  - Cyclone models (Shepherd–Lapple, Muschelknautz, Barth, Alexander).
  - A fan model: Euler head with Wiesner slip, and a band of hydraulic efficiencies
    (`fan_system.py`).
  - Every figure marked [E] could be off by tens of percent.
- Pictures, scripts and raw results are in `cad/out/review_air/`. Every picture listed was
  opened and checked.

Frame as in `cad/SPEC.md`: X forward, Y left, Z up, floor at Z 0; the cyclone and fan axis is at (−13.4, 0).

## 1. Stations along the path (5 L/s)

| # | Station | Open area, mm² [M] | Speed at 5 L/s | Remarks |
|---|---|---|---|---|
| 1 | Floor curtain under the guard lips (guard underside Z 2.0 [M]; front lip 5.1 mm long for \|Y\| > 30.5 and 13.6 mm for \|Y\| ≤ 30.5, rear lip 2.4 mm, window ends 7.5 and 30.5 mm) | about 480 (2 mm × perimeter of the window, from the measured outline) | 10.4 m/s | On a hard floor the guard lips, not the window, are the inlet restriction: about 100 Pa [E]. On carpet the guard sits in the pile and the loss rises (not estimated). |
| 2 | Guard window, Z 4 (X 27.9…52.9, Y −56.5…38.5, less the blade pointing down) | 2224 (2141 at rib height Z 2.7) | 2.2 m/s | The network model [E] gives 1.65…2.2 m/s and an even spread along the roll (±7 %). Too slow to clear crevices. |
| 3 | Roll chamber, axial section (Z 2…24.2) at Y −10, 10, −45, −52 | 324: 188 above the roll axis and 136 below. Only 101 lies outside the 12 mm swept circle; the rest is between the blades. | up to about 9 m/s next to the riser [E] | The roll fills its chamber: blade-tip gap 1.2 mm [M] |
| 4 | Passage past the roll under the riser (Y −37.8…−22.8): horizontal section, narrowest height | 186…197 as built (blades at ±30°); **83** with a blade horizontal (roll turned 30°). The 5 mm rib notch at Y −27.5…−22.5 supplies 58 of it. | 25…60 m/s if all the air went straight up here | **Sudden contraction, rotating.** The whole length together gives 392 (worst) to 1226 (as built). Network estimate [E]: 310…460 Pa from the room to the riser at 5 L/s, curtain included. See `fig6_roll_built.png`, `fig7_roll_worst.png`. |
| 5 | Riser opening in the chamber roof (X 27.2…53.6, Y −37.8…−22.8) | 396 | 12.6 m/s | It is the chamber's only outlet, and it covers 15 of the 96 mm of chamber length. |
| 6 | Riser to duct | duct over the roll block 399 (15 × 26.6) | 12.5 m/s | **Sharp 90° turn, both corners square** (inner corner at X 27.2, Z 25.4; outer corner at X 53.6, Z 52): about 120 Pa [E]. Heavy debris drops out behind the inner corner onto the duct floor. |
| 7 | Duct over the floor plate (X 22) | 391.5 (15 × 26.1) | 12.8 m/s | Duct floor Z 24.7…25.9 [M]; a closed pocket below it [M]. |
| 8 | Cyclone inlet through the ring (Z 26…50 [M], Y −37.8…−22.8) | 360 (15 × 24) | 13.9 m/s | Mild contraction from 391.5. The top 2 mm of the duct (Z 50…52) ends blind against the uncut ring stub [M]. |
| 9 | Cyclone annulus, a radial half-plane from the tube (r 22.2) to the wall (r 37.8), Z 24…50.4 | 412 (421.9 measured to Z 52, less the flange) | swirl about 15 m/s at the wall [E] | The jet's inner edge passes **0.6 mm** from the vortex tube (`fig3_plan_z40.png`). |
| 10 | Space below the tube mouth (half-plane, Z 5.2…24) | 688 | — | Cup floor at Z 5.2, 18.8 mm below the tube mouth [M] |
| 11 | Vortex tube mouth, Z 24.5 | 1385 (bore r 21) | 3.6 m/s axial | Plain square-cut tube end |
| 12 | Filter frame bottom ring, Z 26.6 | 1093: the open centre (r < 14) is **611**, and the annulus r 17…21 is 481 | — | The frame is open at the bottom (`fig2_section_y0.png`) |
| 13 | Filter media face: the frame sides, r 17, Z 27.2…44, less the ribs | 1633 (from the measured frame; 2244 if the bottom is covered too) | **3.1 m/s face velocity** (2.2 with the bottom) | That is 30…100 times the face velocity of usual vacuum filter media [E] |
| 14 | Filter frame top ring opening, Z 44.6 | 616 (r < 14), plus a 13.2 mm² gap round the ring | 8.1 m/s | **Sudden contraction.** Then it opens to 1322 at Z 48 (round the nut) and closes again to 632 |
| 15 | Eye: tube bore and deck eye round the impeller cup, Z 51.5…53.9 | 632 (r 15.5…21) | 7.9 m/s | — |
| 16 | Impeller inlet, r 17 × 8 mm, less the blades (each blade is 1.45 mm of arc at r 17.3 [M]) | 750 | 6.7 m/s radial | 90° turn from axial to radial inside 8 mm of blade height |
| 17 | Impeller exit, r 32 × 8 mm, less the blades (2.66 mm of arc at r 31.7 [M]) | 1417 | 3.5 m/s radial; about 37 m/s absolute at 15 000 rpm [E] | — |
| 18 | Scroll, from rotor tip (r 32) to wall × 19.9 mm | from 40 at the tongue (2.0 mm gap) to 263 at 360° | — | **Sudden axial expansion:** an 8 mm blade exit opens into a scroll 19.9 mm tall |
| 19 | Exit channel (X −30 and X −55) | 199.0 (10 × 19.9) | 25.1 m/s | — |
| 20 | Exhaust port through the outer wall | **144** (9 × 16 projected; 164 on the curved wall) [M] | **34.7 m/s** | **Sharp contraction at the outlet.** The jet's dynamic pressure, 723 Pa at 5 L/s and more with the vena contracta, is lost to the room |

Where the speed falls and dirt will collect:

1. **The ends of the roll chamber.** The axial speed falls to zero at Y −57 and at Y +39 (the
   hub end). Fluff and hair gather at the hub and the 1 mm end gaps. Taking the guard off
   (four screws) clears them.
2. **The slide pocket behind the guard end plate** (Y −62.2…−58.6, about 1.5 cm³, closed). Fines
   get in through the plate's 0.2 mm clearance. Taking the guard off clears it.
3. **The duct floor (Z 25.9), downstream of the riser's sharp inner corner.** Grit and rice that
   miss the turn land here, and so does everything in the duct when the fan stops. It can only
   be cleared by taking the Top off, or by blowing it into the cyclone at the next start. What
   is in the riser when the fan stops falls back onto the roll and the floor.
4. **The cyclone roof.** The strip above the inlet (Z 50…52) and the 1.6 mm step at the flange
   edge (r 30) will build a dust ring. Taking the Top off is the only way to clean it.
5. **The cup rim.** A 1.2 mm ledge stands at Z 26, 1.4 mm in from the ring wall, and the 0.2 mm
   gap runs round the cup beside it. Most of this comes out with the cup.
6. **The outside of the filter media** and the 3.5…4 mm annulus between the media and the tube
   bore. The frame has to come out from below to be cleaned.

## 2. Leaks and bypasses

Upstream of the fan the path is below room pressure, so leaks there flow inward. The scroll is
above room pressure, so leaks there flow outward. The pressures are [E] figures at 5 L/s. The
joint flows are [E] figures for a gap h, the smaller of a laminar-slit result and an orifice
result.

| # | Opening | Size [M] | Connects the path to | Δp [E] | Direction | Flow [E] |
|---|---|---|---|---|---|---|
| L1 | Shaft slot in the +Y end wall of the roll chamber (Y 39…40.6) | 26.3 mm² bare, **20.0 mm²** round the shaft and hub | the roll motor pocket, which opens through a **30.0 mm²** wire notch in its roof (Z 16…17.5) into the base interior. The pocket floor is closed by the guard [M]. | about 100 Pa | inward | Throttled by the motor's fit: **3.2 mm²** round the stand-in gearbox. About 0.03…0.1 L/s, negligible. |
| L2 | Guard end plate in the tunnel | 0.2 mm all round plus the pin-hole clearance: about 12 mm² | the closed slide pocket only | — | none through | 0 |
| L3 | Guard plate against the base floor | flat contact, unsealed. Overlaps: 0.7 mm strips along the window sides, 5.7 mm at the −Y end. | the underside of the robot, which is at room pressure | ≈ 0 | — | harmless |
| L4 | **Top deck plate on the Base wall tops** over the riser, duct and ring | Contact only: the walls reach Z 52 everywhere, and the only open area under the deck is the duct itself [M]. About 320 mm of 1.2…1.6 mm land, no gasket. Only four M3 screws hold the deck down, all in the wheel boxes; nothing clamps it over the ring or the inner duct wall. | the wheel box, the front interior beside the riser, and the pocket at the front left of the ring (all at room pressure); the two rear pockets are closed | 300…600 Pa | inward | h 0.05: 0.05 L/s; **h 0.1: 0.4 L/s; h 0.2: 1 L/s** |
| L5 | **Dust cup in the ring** | 0.2 mm radial gap: **47.4 mm²** at Z 6.8 and Z 15; **24.0 mm²** at the snap bead (Z 24); 142.9 mm² in the groove beside the bead. About 20 mm long, from the cup rim (Z 26) to the floor's underside (Z 6). | outside, under the robot | about 550 Pa | inward, and it comes out at the cup rim, right at the bottom edge of the inlet jet | about 0.2 L/s with the cup centred; up to 0.5 L/s with the cup off-centre |
| L6 | Vortex tube flange against the deck | Flat land r 21…30, held by three M2 screws at r 26.5. No designed gap: the only openings are the three 1.7 mm pilot holes, filled by the screws [M]. | the fan eye, **bypassing the vortex finder and the filter** | 450…800 Pa | from the cyclone roof corner into the eye | h 0.05: 0.005 L/s; h 0.2: 0.3 L/s, unfiltered |
| L7 | Filter frame top ring in the tube bore | 0.1 mm radial gap, **13.2 mm²** | unfiltered bypass | the filter loss | upward | 0.07 L/s with a coarse mesh; 0.2 L/s or more with fine media |
| L8 | **Filter frame bottom** | **611 mm² open** (r < 14) | unfiltered bypass, the whole flow | — | upward | everything, unless the media is a sock closed at the bottom |
| L9 | Impeller blades over the deck | **0.8 mm** axial gap [M], about 106 mm² at the eye edge | internal recirculation from the scroll back to the eye | the full rise across the impeller | inward under the blades | costs efficiency (section 5) |
| L10 | **Scroll wall top against the lid** | flat 1.2 mm land, about 370 mm long. The lid screws are at r ≈ 71, and nothing clamps the lid near the scroll. | the level-2 bay: the electronics and cells | +400…700 Pa | outward | h 0.05: 0.1 L/s; **h 0.1: 0.5 L/s; h 0.2: 1.4 L/s** |
| L11 | **Wire notch in the scroll wall** at 0° (Z 69.5…73.5) | **24 mm²** (6 × 4) [M] | the electronics bay | +500…700 Pa | outward | 0.45 L/s if open; less round the wires |
| L12 | Lid holes over the fan motor | 4 × dia 3.2 + dia 9 = **95.8 mm²** [M]. In the CAD they are closed by the solid motor stand-in's base face. | outside, on top of the robot | about +300 Pa at r 14 [E] | outward | unknown: a real open-frame outrunner passes air through its bell and base |
| L13 | M2 screw holes through the deck and flange, under the blades | dia 2.2 in the deck with countersinks, 1.7 pilot holes through the 1.6 mm flange; the screws fill them | the cyclone | — | — | negligible if the screws are tight. A screw head standing proud by more than 0.8 mm will strike the blades. |

What the leaks add up to. With the joints printed flat to 0.1 mm and the notch sealed, the
inward leaks (L4, L5) take about 0.6 L/s at the floor and the outward leaks (L10) about 0.5 L/s
at the exhaust. That is roughly 20 % of a 5 L/s design. Joint gaps of 0.2 mm would make the
inward leaks alone 1…1.5 L/s.

## 3. Bypass, fallback and the large-debris path

**Can dirt or air reach the fan without passing the filter frame?** Yes, by four routes:

- **Through the frame itself (L8).** The frame's bottom ring is an annulus r 14…17, which leaves a
  28 mm hole (611 mm²) straight up the middle to the fan. Unless the media is a sock closed at the
  bottom, nearly all the air takes it, because it is the path of least resistance.
- **Round the frame (L7).** There is a 0.1 mm gap (13 mm²) at the top ring.
- **Round the vortex tube (L6).** The flange-to-deck joint has no seal.
- **The frame is not located.** Nothing holds it axially: the tube is a plain bore
  (r 21 vs 20.9), with no lip or stop.
  - Upwards: it can rise **5.8 mm** [M] until its top ring (r 14…20.9) meets the underside of the
    impeller's end plate (r ≤ 15.5). That plate spins at fan speed.
  - Downwards: it can slide out of the tube mouth into the cyclone. It also drops out whenever
    the cup is removed.

**Can dirt fall back out of the cup?**

- Not by gravity: the cup is the floor of the chamber.
- It can be picked up again, though. The vortex has nowhere to end except the cup floor (section
  4), and there is no plate or cone between the swirl and the stored dust.
- I would expect re-entrainment once the cup is about a third to half full [E]. That puts the
  usable capacity nearer 30…45 ml than 87 ml.
- When the fan stops, what is in the riser falls back onto the roll and the floor. What is in
  the duct stays on the duct floor.

**Is the large-debris path free of anything under about 12 mm?**

- From the riser opening onward, yes [M]. The smallest dimensions there are the duct width
  (15 mm), the inlet (15 × 24), the annulus between the tube and the wall (15.6 mm) and the cup.
- From the floor to the riser, no [M]:
  - The guard lip ahead of the window is **2.0 mm** off the floor, with a square edge.
  - The roll core is **4.0 mm** off the floor (Z 4).
  - The blade pockets are **5 mm** deep, and the core is **6.2 mm** from the chamber wall.
  - The blade tips run **1.2 mm** from the walls.
- So nothing taller than about 2 mm reaches the roll from the front, and nothing larger than
  about 4…6 mm can get past the roll to the riser.

## 4. Cyclone proportions

| | minivac [M] | Stairmand high-efficiency | Lapple |
|---|---|---|---|
| Chamber D | 75.6 mm, plain cylinder | — | — |
| Inlet height a/D | 24/75.6 = **0.32** | 0.5 | 0.5 |
| Inlet width b/D | 15/75.6 = 0.20 | 0.2 | 0.25 |
| Inlet area ab/D² | 0.063 | 0.10 | 0.125 |
| Vortex finder bore De/D | 42/75.6 = 0.56 (outer 44.4) | 0.5 | 0.5 |
| Finder length below the roof, S/D | 26.4/75.6 = 0.35 (from the flange underside, Z 50.4, to Z 24) | 0.5 | 0.625 |
| Finder reaches below the inlet bottom | **2 mm** | 0 (level) | 0.125 D |
| Gap between the jet's inner edge and the finder wall | **0.6 mm** | 0.05 D (3.8 mm here) | — |
| Body height h/D | 45.2/75.6 = **0.60**, no cone | 1.5 + cone to 4.0 | 2.0 + cone to 4.0 |
| Space below the finder mouth | **18.8 mm (0.25 D)** | about 3.5 D, ending on a cone | — |
| Inlet speed at 5 L/s | 13.9 m/s | 15…20 typical | — |
| Natural vortex length [E] (Alexander) | **about 240 mm**, against 18.8 mm available | — | — |

What I would expect it to do [E]:

- **Pressure drop:** 380 Pa (Shepherd–Lapple, as in the README) to about 660 Pa (Muschelknautz)
  at 5 L/s.
- **What it separates:** coarse grit, sand, crumbs, hair and fluff. A textbook cut size (Barth)
  is 3…5 µm for mineral dust, but that assumes the vortex ends on a cone. Here it ends on the
  dust layer.
- **What it loses:**
  - Fine dust, for three reasons: the inlet jet grazes the finder (short-circuit flow round its
    lip), the vortex end scours the cup floor, and the inlet's bottom edge runs straight across
    the cup rim.
  - Most of the dust under 10 µm and part of the 10…30 µm fraction will reach the filter.
  - Collected dust comes back out as the cup fills.

What I would change:

- **A vortex-stop disc** of about 50 mm diameter (0.65 D), about 8…10 mm below the finder mouth.
  It leaves an annulus about 12 mm wide at the wall for dust to fall into the cup. It is the
  cheapest fix for a short cyclone, and it would be carried on the cup or on the filter frame.
- **A smaller vortex finder,** about 36 mm outside diameter, to leave a 3…4 mm gap to the jet,
  and extended 4…6 mm further down. Its own pressure rise is small next to the filter and
  exhaust losses.
- **Bring the inlet top level with the roof** and fill the step at the flange, so that no roof
  strip is left for a dust ring.
- **Make the cup's inner wall flush with the ring,** or chamfer the cup rim.
- **Turn one of them round:** the cyclone spins **clockwise** seen from above (the inlet enters on
  the −Y side heading −X [M]) and the fan turns **counter-clockwise**, so whatever swirl gets
  through the filter meets the impeller head-on. Mirroring one of the two removes it.

## 5. Fan

**Geometry and rotation** [M] (`fan_geom.py`, `fig4_plan_z58.png`):

- **Blade centre angle against radius:** each of the 9 blades sits 40° from the next. Its centre
  angle is 39.4° at r 17.3, 35.7° at r 19, 31.3° at r 21, 23.0° at r 24.5, 13.7° at r 28 and
  1.4° at r 31.7.
- **Blade sweep:** the angle falls as the radius grows, so the tips trail for a rotor turning
  **counter-clockwise seen from above**. That makes the blades backward-curved.
- **Blade angles:** about **55°** from tangential at the inlet and about **30°** at the tip.
- **Scroll:** its inner face grows **counter-clockwise** from the tongue. The tongue is the
  channel wall at r 34.0 at 90°. The scroll face is at r 36.05 at 120°, 37.70 at 180°, 40.20
  at 270° and 44.80 at 75°, growing 0.40…0.45 mm per 15°. That is right for counter-clockwise
  rotation too, and the exit channel leaves along −X at the end of the scroll, also consistent.
- **Rotation and the motor:**
  - The motor must turn CCW seen from above, which is clockwise seen from its shaft end
    (below).
  - Pick the motor and nut variant whose nut tightens in that sense.

**Clearances** [M]:

- **Blades to deck:** 0.8 mm axial, which is 10 % of the 8 mm blade height.
- **Rotor tip to tongue:** 2.0 mm. That is 3.1 % of the diameter: efficient but loud, with a
  blade-pass tone at 1.5…3 kHz.
- **Rotor tip to scroll elsewhere:** 3.2…13.2 mm.
- **Impeller cup to tube bore and eye:** 5.5 mm radial.
- **End plate to filter frame:** 5.8 mm axial.
- **Back plate to lid:** 9.6 mm.
- **End plate on the nut:** in contact, which is intended.

**Method** [E]:

- Euler head with Wiesner slip: σ = 0.848 for 9 blades at β₂ 30°.
- The exit area, 1436 mm², is net of the blades.
- Hydraulic efficiency 0.45…0.65 (0.55 central). That band allows for the open impeller with a
  0.8 mm gap, the inlet mismatch below, and a sudden expansion into a scroll 2.5 times taller
  than the blades.
- **The blade inlet does not match this flow.** At 5 L/s the flow meets the leading edge at
  10.6…20.5° (20 000…10 000 rpm), against a 55° blade. That is 35…45° of incidence. The blade
  inlet suits 22…43 L/s.

| rpm | Tip speed | Total pressure at 5 L/s | Shut-off suction (sealed nozzle) | Power into the air at 5 L/s (with leakage) |
|---|---|---|---|---|
| 10 000 | 33.5 m/s | 405…585 Pa | 570…740 Pa | 4.9 W |
| 15 000 | 50.3 m/s | 990…1435 Pa | 1290…1670 Pa | 12.1 W |
| 20 000 | 67.0 m/s | 1840…2655 Pa | 2290…2970 Pa | 22.6 W |

**What the path needs** at 5 L/s, as the sum of the station losses [E] (low / central / high, Pa):

| Item | Low | Central | High |
|---|---|---|---|
| Floor curtain plus roll chamber to the riser (network model) | 312 | 385 | 460 |
| Riser to duct, sharp 90° turn | 98 | 118 | 147 |
| Duct and the contraction into the inlet | 10 | 20 | 30 |
| Cyclone (Shepherd–Lapple … Muschelknautz) | 378 | 520 | 660 |
| Filter, coarse mesh only (fine media: over 1000) | 20 | 40 | 80 |
| Frame top orifice and the path to the eye | 39 | 59 | 79 |
| **Exhaust port, 9 × 16 mm, jet dynamic pressure lost** | **723** | **1001** | **1130** |
| **Total** | **1581** | **2143** | **2586** |

**Result.** These are the flows where the fan curve meets the system curve (`fig8_fan_vs_system.png`):

| rpm | As built (pessimistic / central / optimistic) | With the exhaust opened to 300 mm² |
|---|---|---|
| 10 000 | 2.1 / 2.6 / 3.2 L/s | 2.6 / 3.2 / 3.9 L/s |
| 15 000 | 3.2 / 3.8 / 4.8 L/s | 4.0 / 4.8 / 5.8 L/s |
| 20 000 | 4.3 / 5.1 / 6.4 L/s | 5.3 / 6.4 / 7.7 L/s |

What the result means:

- **5 L/s as built:** on the central figures it needs about 19 600 rpm and about 21 W into the
  air. That is about 30 W from the battery.
- **The README budget:** it gives the fan 10…15 W, which is about 13…15 k rpm. That buys
  **3.3…4.5 L/s**, borderline against the roadmap's Must of 8 CFM (3.8 L/s).
- **The exhaust port** is the largest single loss, about 45 % of the total. Opening it to the
  full channel and widening the channel towards the port to about 15 mm (300 mm²) brings 5 L/s
  down to about 15 600 rpm and 13 W. There is room behind X ≈ −27: tray A's wall is 8.3 mm
  beyond the channel's outer wall. Ahead of that the base screw head at (−22.75, 51) leaves only
  1.4 mm, and the lid boss at (−50, 55) caps the outer wall at about Y 50, so the channel can grow
  from 10 to about 14.5 mm wide over the last 50 mm.
- **Sealed-nozzle suction** (roadmap item 1) meets its Must at 15 000 rpm.

## 6. The brush roll as a pickup

As built [M]:

- Six straight TPU blades, 1.6 mm thick, r 12, on a core of r 7.
- Axis at Z 11. The tips reach Z −1, so they are 1 mm into a hard floor.
- The guard is 2.0 mm off the floor, with a square front lip 5.1…13.6 mm long.
- 1.2 mm from the blade tips to the chamber.
- The only outlet is the 15 mm-long roof opening at one end.
- The rotation sense is not stated anywhere in the CAD, the spec or the README.

Will pick up [E]:

- Surface dust and fine grit on hard floors. The guard lips draw about 10 m/s across the floor,
  and the blades wipe like a squeegee.
- Coffee grounds, sand and short hair lying on the surface.
- Flat crumbs under about 2 mm.

Will not pick up, or poorly:

- **Anything taller than about 2 mm met from the front** (cereal, kibble, rice on edge, paper,
  leaves). The guard lip bulldozes it (section 3).
- **Anything over about 4…6 mm** even if it gets into the window.
- **Crevices.** The air under the roll moves at 1.7…2.2 m/s, and the lips are 2 mm up, so
  nothing reaches into a groove. Roadmap item 6 cannot be met.
- **Carpet:**
  - The blades are thin and their interference is 1 mm, with no bristles, so they barely agitate
    the pile.
  - The guard plate sinks into the pile, so the air has to come through it.
- **Debris swept anywhere but under the riser.** That is 84 % of the roll's length. The pockets
  carry such debris round the roll and back onto the floor, because the straight blades move
  nothing towards the riser. Only light material is carried along the chamber by the air above
  the roll.
- **Long hair.** It will wrap at the hub end (a 1 mm end gap beside the 4 mm shaft slot) and at
  the pin end.

What is missing:

1. **A suction mouth at floor level behind the roll,** along its full length, into a plenum
   that feeds the riser. It replaces the roof opening at one end: the air and debris would no
   longer have to pass round the roll, and the 310…460 Pa chamber loss would fall to well under
   100 Pa.
2. **A rear sealing flap or squeegee** behind the roll.
3. **A front entry at least 8…10 mm high**: a ramped lip, or a nozzle that lifts.
4. **Chevron or helical blades, or bristle strips,** to agitate and to move debris towards the
   outlet.
5. **A stated rotation sense,** with the bottom of the roll moving rearward.
6. **Hair guards** at both ends.
7. **A side brush,** already listed in the README.

## 7. Findings

| # | Severity | Finding | Evidence | Suggested direction |
|---|---|---|---|---|
| B1 | **BLOCKER** | **Debris cannot get from the floor to the riser.** The guard lip is 2.0 mm off the floor, square-edged and 5.1…13.6 mm long. The roll core is 4 mm off the floor, its pockets are 5 mm deep, and the core is 6.2 mm from the wall. Roadmap item 7 (debris up to 10 mm) cannot be met. | Guard and Roll bboxes, the window slab, `fig6`/`fig7` [M] | Raised, ramped front entry; suction mouth behind the roll; at least 12 mm clear from the floor to the riser |
| B2 | **BLOCKER** | **The filter frame does not filter and is not held.** The bottom is open (611 mm²). The top ring has a 0.1 mm gap. Nothing stops the frame rising 5.8 mm into the spinning impeller end plate or falling out of the tube. Its media area (1633 mm²; 3.1 m/s face velocity) is 30…100 times too small for fine media, which would choke the fan. | `tube_z26.6`, `candle_hole`, `candlegap` slabs; clearance Impeller–FilterCandle 5.8 mm [M]; `fig2` | A pleated filter of 100…200 cm² of media (0.25…0.5 m/s), outside the vortex tube, where there is area: for example a flat pleated panel, about 70 mm across, in a plenum between the cyclone outlet and the fan eye. It needs a lip seal and a positive stop. A closed-bottom sock and a stop on the existing frame are the minimum. |
| S1 | SHOULD FIX | **Exhaust port of 144 mm² at 34.7 m/s:** at least 723 Pa (up to about 1130) lost at 5 L/s, about 45 % of the system loss. As built, 5 L/s needs about 19 600 rpm and 21 W into the air. | `port` and `chan` slabs [M]; `fan_system.py` [E]; `fig8` | Port = the full channel. Widen the channel to about 14.5 mm behind X −27 (about 290…300 mm²): 5 L/s at about 15 600 rpm. |
| S2 | SHOULD FIX | **The roll fills its chamber, and the only outlet is a roof opening at one end.** The air must squeeze past the roll: 83…197 mm² under the riser, a 1.2 mm tip gap. That costs 310…460 Pa including the floor curtain. | Slabs `up_*`, `worst_up_*`, `ch_*` [M]; `chamber_net.py` [E]; `fig1`, `fig5`, `fig6`, `fig7` | Rear suction mouth along the full length into a plenum (section 6, item 1) |
| S3 | SHOULD FIX | **Cyclone too squat for its vortex.** The jet's edge is 0.6 mm from the finder. The finder reaches only 2 mm below the inlet. The cup floor is 18.8 mm below the finder, against a natural vortex length of about 240 mm. Expect poor separation of fines, re-entrainment, and a usable cup nearer 30…45 ml. | `fig3`, `fig2`; table in section 4 [M]/[E] | Vortex-stop disc; finder about 36 mm outside diameter, a few mm longer |
| S4 | SHOULD FIX | **Deck joint over the riser, duct and ring:** about 320 mm of unsealed printed land at 300…600 Pa, with no screws near the duct or ring. About 0.4 L/s per 0.1 mm of gap. | L4 [M]/[E] | Foam gasket or tongue-and-groove; two screws by the duct |
| S5 | SHOULD FIX | **Fan chamber not sealed:** the scroll top against the lid (about 370 mm, +400…700 Pa, about 0.5 L/s per 0.1 mm) and the 24 mm² wire notch (about 0.45 L/s) blow exhaust into the electronics bay. | L10, L11 [M]/[E] | Gasket under the lid on the scroll; grommet or potting at the notch; lid screws near the scroll |
| S6 | SHOULD FIX | **The impeller loses efficiency in two places.** It is open, with 0.8 mm axial clearance (10 % of the blade height). The blade inlet is 55° against a 10…20° flow. | Clearance Top–Impeller 0.8 [M]; `fan_geom.py` [M] | 0.3…0.4 mm clearance, or a shrouded impeller with a running seal at the eye; blade inlet at about 18…22° from tangential |
| S7 | SHOULD FIX | **The cup gap leaks from outside into the cyclone,** at the cup rim, under the inlet jet: 47 mm² (24 at the bead), about 0.2…0.5 L/s. | `cupgap_*` slabs [M]; L5 [E] | O-ring or lip seal on the cup |
| S8 | SHOULD FIX | **The pickup is missing a rear seal, agitation and transport along the roll,** and the roll's rotation sense is not defined. | Section 6 | Section 6, items 2…6 |
| N1 | NOTE | The cyclone spins clockwise (seen from above) and the fan counter-clockwise: any swirl left at the eye raises the motor load. | Inlet geometry, `fan_geom.py` [M] | Mirror one of them at the next layout change |
| N2 | NOTE | Sharp 90° riser-to-duct turn (about 120 Pa). Heavy debris drops onto the duct floor, which can only be reached by taking the Top off. The riser empties onto the floor when the fan stops. | `fig1` [M] | Radius the inner corner, or angle the duct up into the inlet |
| N3 | NOTE | Roof dust ring above the inlet (2 mm strip) and at the flange step; 1.4 mm ledge at the cup rim. | `inlet_top_stub`, `cup_rim_step` slabs [M] | Section 4 |
| N4 | NOTE | Vortex tube flange held flat on the deck with no seal: an unfiltered path from the dustiest corner straight into the eye. | L6 [M] | Gasket |
| N5 | NOTE | Shaft slot (20 mm²) and motor-pocket notch (30 mm²): the inward leak is small, but they are hair and dust traps beside the hub. | L1 [M] | Hair guard or end cap |
| N6 | NOTE | Lid motor holes (95.8 mm²) are sealed only by the motor's base face; a real outrunner is open. | L12 [M] | Check with the real motor; tape or gasket |
| N7 | NOTE | The M2 heads under the blades have 0.8 mm of clearance. | L13 [M] | Check the countersinks |
| N8 | NOTE | The tongue gap of 2.0 mm (3.1 % of the diameter) will give a strong blade-pass tone at 1.5…3 kHz. The volute throat matches 5 L/s at about 12…13 k rpm, which is fine. | `fan_geom.py` [M]; [E] | 5…8 % of the diameter if noise matters |
| N9 | NOTE | The README's "380 Pa" is the cyclone alone; the whole path is 1.6…2.6 kPa at 5 L/s, and the 10…15 W fan budget gives 3.3…4.5 L/s. | Section 5 [E] | Update the estimates after S1 and S2 |

## 8. What I could not check

- **Media and motor:** what filter media is meant (no filter loss is known; I assumed a coarse
  mesh), and the real motor (Kv, efficiency, rpm under load, leakage through an open frame).
- **Joint gaps:** the real gaps at the printed joints (L4, L5, L10). I gave the flows for 0.05…
  0.2 mm.
- **Roll rotation:** its sense is not defined, and I did not model what a spinning roll does to
  the chamber flow beyond its geometry.
- **Nose height:** the real height of the guard off the floor. The nose rests on TPU blades that
  reach 1 mm into the floor.
- **Carpet:** the inlet loss on carpet.
- **Fan efficiency and cyclone separation:** no CFD and no test. The cyclone models disagree for
  a body this short. The roll-chamber network is one-dimensional, with textbook K values (±50 %).
- **Thermal:** motor cooling inside the closed fan chamber.
- **A tool quirk:** cutting a cylindrical-shell slab with `solid.combine` once left an uncut mirrored
  copy of the slab. I caught it, re-measured the port with the copy excluded, and checked that
  no other slab result contained such a copy (their bounding boxes match the slab regions).

## Files (in `cad/out/review_air/`)

- **Pictures:**
  - `fig1_section_y-30.png`: riser, duct and inlet.
  - `fig2_section_y0.png`: cyclone, tube, filter frame and fan.
  - `fig3_plan_z40.png`: the inlet jet against the tube.
  - `fig4_plan_z58.png`: blades and scroll.
  - `fig5_section_x40.png`: along the roll.
  - `fig6_roll_built.png` and `fig7_roll_worst.png`: the roll under the riser.
  - `fig8_fan_vs_system.png`: fan against system.
- **Measuring scripts:** `sc.py`, `stations.py`, `leaks.py` and `fan_geom.py`, with their results
  in `*_result.json` and `fan_geom.json`.
- **Estimate scripts:** `chamber_net.py` and `chamber_net2.py` (the roll-chamber network) and
  `fan_system.py` (fan against system).
