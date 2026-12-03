# minivac v0.4: assembly, fit, clearance and service review

> **Which design this covers:** the iteration before Minivac 0.1 (called v0.4 in the text). `REVIEW.md` lists what was changed in response, and `review-recheck.md` re-measures each finding on the 0.1 design. Scripts and data files mentioned here were working files and are not in the repository; the pictures are.

Reviewer: Claude (independent review, 2026-12-02). Lens: can it be put together, do the
bought parts fit, do the moving parts run clear, can it be serviced, where is the weight.

Everything below was measured on the built assembly `cad/out/minivac_assembly.sc`
(27 bodies), not taken from `SPEC.md` or `layout.py`. Nothing under `cad/parts`,
`cad/build`, `cad/layout.py`, `cad/SPEC.md` or `README.md` was changed. Scripts, raw
results and pictures are in `cad/out/review_assembly/`:

| Evidence | File(s) | What it does |
|---|---|---|
| All-pairs clearance | `clr.json` → `clr_out.json` | `inspect.clearance`, 2 mm, every pair of the 27 bodies |
| Swept envelopes of rotating parts | `sweep_clr.json`, `sweep2.json` → `*_out.json` | cylinders of each part's swept radius (roll r 12 with r 7 at the rib notches, hub r 4.95, impeller r 32, tyres r 25) checked with `inspect.clearance` |
| Motion tests | `moves.json`, `cart.json` → `*_out.json` | a copy of a part moved along its assembly or service path, then `inspect.interference` |
| Point probes | `probe.json`, `lines.json`, `lines2.json` → `*_out.json` | `inspect.classify_points` to find wall faces, holes, gaps |
| Screwdriver access | `reach3.json` → `reach3_out.json` | Ø5 (Ø4 for M2) cylinder along each screw axis, `inspect.interference` |
| Insert bosses | `boss.json` → `boss_out.json` | Ø8 × 6 boss envelope at each joint, `inspect.clearance` against every other body |
| Mass and balance | `py/mass.py`, `tankcav.json`, `asm_eval.json` | volumes and centres from `solidcraft-cli eval`; tank cavity by a 0.1 mm grid |
| Sealed void in Base | `py/mesh3mf.py` | connected components of the Base mesh (3MF exported with `solidcraft-cli run` of an empty script `--in ../minivac_assembly.sc --out asm.3mf`; the 4 MB export was deleted afterwards) |

Frame: X forward, Y left, Z up, floor Z = 0, wheel axle at X = 0. Fan/cyclone axis at
(−13.4, 0). Roll axis X 40.4, Z 11.

---

## 1. Assembly sequence

The order below is the one the geometry allows. It differs from the stated design in one
place: the guard, roll, pin, hub and roll motor can only go in (and come out) as one
pre-assembled cartridge (step 6–7, see finding S1).

| # | Item | Path into place | In the way? (evidence) | Held afterwards |
|---|---|---|---|---|
| 0 | Base | on the bench | — | — |
| 1 | 2 magnets Ø6 × 2 | along +X into pockets Ø6.3 × 2.3 in the rear wheel-box walls (Y ±51, Z 20) | free | radially by the pocket; −X by glue only (0.15 mm radial clearance) |
| 2 | 2 dowels Ø4 | along +X into holes Ø4.2 × 6 (Y ±51, Z 30) | free | 0.1 mm radial clearance: glue only |
| 3 | 2 N20 drive motors + encoders | down (−Z) into the cradle channel, shaft into the top of the 5.0 mm U slot | free: copy lifted 12 and 25 mm, no clash | −Z pedestal Z 19; ±X channel walls 0.15; outward: gearbox face on the front plate; **inward: nothing** until the encoder allowance meets the corridor wall at 0.2 mm (copy moved 0.5 mm inward: 67 mm³ clash); +Z the cap |
| 4 | 2 MotorCaps | down onto the gearboxes, 2 screws each | free from above | screws; the 0.25 mm bend gives the only grip against inward sliding of the motor |
| 5 | 2 tyres, 2 wheels | tyre stretched onto rim; wheel pushed along the shaft from outside | free: wheel moved 9 mm outward, no clash | rotation by the D flat; **axially by friction only**: bore Ø3.1/flat 1.05 on a Ø3.0/flat 1.0 shaft is a 0.05 mm clearance fit, and nothing sets how far it is pushed on (0.5 mm from the front plate nominal). **Tyre** Ø47.0 bore on a Ø47.0 rim, no groove or lip: friction only |
| 6 | Roll cartridge, on the bench | pin pressed into the roll's −Y end (Ø2.9 hole, 0.1 interference); hub onto the roll motor's shaft (D bore, 0.05 clearance); roll put into the guard with the pin through the end plate's Ø3.3 hole first, then the roll lowered into the window; motor + hub slid 4 mm along −Y into the roll's socket, motor lying on the guard; motor wires threaded up through the 6 × 5 pocket-roof notch | — | — |
| 7 | Cartridge (guard + roll + pin + hub + roll motor) | up (+Z) as one unit: motor into its pocket, shaft into the open-bottomed slot, roll and hub into the tunnel, end plate into the tunnel | free: copies lowered 2, 6, 10 … 26 mm, no clash with Base, Cup or Bumper | guard: 4 screws from below. Roll motor: −Z by the guard only; +Z pocket roof 0.1; ±X 0.1; −Y chamber end wall (contact); +Y pocket end 0.4 mm behind the tail (probe: Y 66.8 open, 67.2 solid). Roll: radially by hub and pin; **axially ±0.5 mm** until its blade ends meet the guard window edges. Hub: between the socket bottom (1.0) and the end wall (0.5) |
| 8 | 3 drop sensors, 2 bumper hall switches | onto the floor over the Ø5 windows / inside the front wall | open space above the floor | **no mounting features: held by nothing** |
| 9 | Bumper band | slides on from the front (−X) or drops in before the Top | free | −Z floor (1.4 gap), +Z Top deck (2.0 gap), −X ends against the wheel-box end walls (0.4 gap), inward front wall (2.4 gap). **+X: nothing** (copy moved 5 mm forward: no contact) |
| 10 | Vortex tube | screwed to the Top with 3 M2 from the deck's top face; either before the Top goes on, or afterwards through the cup hole (copy lowered 6 mm: free) | must be done before the lid: a Ø4 driver along each screw axis hits the impeller back plate at Z 62.4 and the lid | 3 screws into a 1.6 mm flange; nothing else supports it |
| 11 | Top (with tube) | down (−Z), base wires threaded through 2 deck slots and 2 Ø5 holes | free: copy lifted 25 mm, no clash with Base, Bumper, Tank, Cup | 4 countersunk screws from above; Ø5 driver clear even with the cells in |
| 12 | Filter frame with media | up (+Z) into the tube from below, cup out | free: copy lowered 25 mm, no clash | radially 0.1 mm; **−Z: nothing** (drops into the cup); +Z: the spinning impeller hub after 5.8 mm (copy raised 6 mm: 27.8 mm³ clash with the impeller) |
| 13 | Dust cup | up (+Z) through the floor hole into the ring | the 0.5 mm bead is 0.3 mm larger than the Ø75.6 bore for the last 17 mm of travel (copy 3 mm short of home: a 57 mm³ ring of overlap) | +Z ears against the floor underside (contact at Z 6); −Z the 0.3 mm bead; radially 0.2; turns freely |
| 14 | 3 cells | down (−Z) into the trays | free: copies lifted 20 mm | sides 0.1, ends 0.3, down the deck (0.3 gap), up the lid (1.1 gap) |
| 15 | Electronics, camera, distance sensors, charge jack | into the bay; jack through Ø8.2 at 335° | open | **camera and boards: no features, held by nothing** (camera 0.30 mm from the wall); jack by its panel nut |
| 16 | Impeller, fan motor | impeller clamped on the motor's stub by its nut (only possible with the lid out); motor screwed to the lid, 4 × M3 from above | — | nut; 4 screws |
| 17 | Lid + motor + impeller | down (−Z); impeller into the scroll, its cup through the eye; fan wires drop into the open-topped scroll notch | free: stack lifted 22 mm, no clash | 4 countersunk screws |
| 18 | Tank | slides +X under the deck onto the dowels until the magnets close | free: copy moved 7 and 40 mm rearward | +X faces 0.4 from the base; **−X: magnets only**; ±Y and −Z dowels; +Z deck 0.5 above |

Not retained in at least one direction: bumper (+X), filter frame (−Z; +Z only by the
impeller), camera, drop sensors and electronics (all directions), wheels and tyres
(axially, friction only), drive motors (inward, friction only), roll motor (−Z, only by
the guard), roll (±0.5 mm axially, then rubbing), tank (−X, magnets only), cells (1.1 mm
up), dowels and magnets (glue only).

Pictures (made with `solidcraft-cli snapshot`, opened and checked):

- `cad/out/review_assembly/rv_roll_minusY_end.png`: section on the roll axis (X = 40.4)
  at the −Y end. Red pin through the blue guard end plate; 2.2 mm from the pin's end to
  the end of the tunnel.
- `cad/out/review_assembly/rv_roll_plusY_end.png`: the +Y end. Orange hub on the pink
  roll-motor shaft inside the green roll's socket; the hub's +Y face sits right over the
  edge of the blue guard plate; the motor tail is 0.4 mm from the end of the pocket.
- `cad/out/review_assembly/rv_drive_motor_x0.png`: section X = 0 through the left
  drive motor. The encoder allowance touches the corridor wall (0.2 mm); the deck slot is
  above the motor's rear.

---

## 2. Screw joints

All 23 screws, as built, and whether a boss for an M3 heat-set insert (Ø5 × 4, boss Ø8 ×
6 deep) fits there. "Ø8 × 6 envelope" is the result of placing that boss and checking it
against every other body (`boss.json`).

| Joint | Where | Screw direction, through → into | Driver reaches it when fitted? | Insert boss Ø8 × 6 fits? |
|---|---|---|---|---|
| MotorCap → Base, 2 per side (4) | (±9.75, ±69), top of cap boss Z 30.75 | down; cap 2.4 mm (Ø3.4 plain hole) → cap boss, pilot Ø2.5 × 10 | Yes, before the Top. Afterwards no: a Ø5 driver axis hits the deck (Z 52) and the cell (Z 54–72) | Existing boss is 6 × 6 mm: a Ø5 insert leaves 0.5 mm walls on three sides. A Ø8 boss fits if grown to X 5.75–13.75, Y 65–73 (merges with the cradle and the front plate); envelope comes 0.75 mm from the motor body, 2.2 mm from the wheel. A countersunk head in a 2.4 mm strap leaves 0.7 mm under the cone: use a pan head here |
| Guard → Base, rear (2) | (22.75, ±51), from Z 2 | up; guard tab 4 mm (countersunk Ø6.4) → front corner boss, pilot Ø2.5 × 10 from Z 6 through the floor | Yes, from below, any time (driver axis clear) | Boss is 6.5 mm wide in X: 0.75 mm wall on the inner side. Ø8 fits if the boss is grown 1 mm towards the wheel-box centre; nearest other body 2.9 mm (the roll, beyond the chamber wall). Insert goes in from below through the floor |
| Guard → Base, front (2) | (62, ±26), from Z 2 | up; guard 4 mm (countersunk) → boss Ø7 × Z 7.6–18, pilot from Z 6 | Yes, from below | Ø7 boss leaves 1.0 mm. Ø8 fits (no body within 3 mm) but its edge comes 1.46 mm from the side drop-sensor window at (63.6, ±33.8), crowding that sensor. Countersink edge to the guard's edge at Y ±30.5: 1.3 mm |
| Top → Base (4) | (±22.75, ±51), deck top Z 53.6 | down; deck 1.6 mm (countersunk Ø6.4) → corner boss, pilot Ø2.5 × 12 | Yes, from above with the lid off, cells in or out (Ø5 driver axis clear) | Same 6.5 mm boss: grow 1 mm inward, then fits (rear ones: envelope merges into the end wall, 0.85 mm short of the tank; dowel and magnet holes are 14 mm lower). The 1.6 mm deck cannot sink an ISO 10642 M3 head (k up to 1.86): the Ø6.4/90° countersink takes 1.5 mm and leaves a 0.1 mm land, a knife edge |
| VortexTube → Top (3, M2) | r 26.5 about the fan axis at 30°, 150°, 270° | down; deck 1.6 (countersunk Ø4.4) → tube flange 1.6 mm, Ø1.7 pilot right through | Only with the lid stack off: the driver axis hits the impeller back plate (Z 62.4) and the lid | **No** at the joint as it is: the flange is 1.6 mm thick, so a boss would have to hang Ø8 × 6 below it into the top of the cyclone annulus (Z 44–50, inside the inlet's height, 1.8 mm from the filter frame through the tube wall). An M3 countersunk head cannot sit flush in the 1.6 mm deck, and the impeller blades pass 0.8 mm above that face. Keep M2 here or thicken the deck locally |
| Lid → Top (4) | (50, ±50), (−50, ±55), lid top Z 75.1 | down; lid 1.6 (countersunk Ø6.4) → lid boss Ø6.5, pilot Ø2.5 × 12 | Yes, last | Ø6.5 boss leaves 0.75 mm. Ø8 fits: no body within 3 mm of the envelope (outer wall, trays, exit channel all clear). Same 1.6 mm knife-edge countersink as the deck |
| Fan motor → Lid (4) | (±8, 0), (0, ±9.5) about the fan axis | down; lid 1.6 (Ø3.2 plain) → motor's own tapped holes | Yes, any time | No insert needed. **Do not use M3 × 8 here**: 6.4 mm into a 22xx stator mount reaches the windings or bell. M3 × 4–5 pan head |
| Impeller nut | on the motor's M5 stub below the impeller end plate (Z 46.5–51) | — | Only with the lid and motor out | — |

Fastener access summary: the drive-motor caps sit under the deck and cells, so drive-motor
service means lid off, cells out, four Top screws out, and every base-level wire pulled back
through the two deck slots and two Ø5 holes.

---

## 3. Wiring

The only openings between the base level and the upper level are: the eye, two motor
slots and two Ø5 wire holes in the deck (and screw holes). The base's front wall has no
opening. Openings measured by point probes (`probe.json`, `lines*.json`):

| Opening | Measured |
|---|---|
| Deck motor slots | 14.0 × 5.4 mm, X ±7, \|Y\| 48.3–53.7 |
| Deck wire holes | Ø5.0 at (59.9, ±46.8), opening into the base's front compartment and into the bay |
| Roll-motor pocket roof notch | 6.0 × 5.0 mm (X 37.4–43.4, Y 62–67), through the 1.2 mm roof |
| Scroll-wall notch at 0° | 6.0 wide, Z 69.5–73.5, open upward |
| Tray notches | 6.0 wide, Z 58–63, open upward |
| Scroll ↔ tray A at X = 0 | 10.7 mm (Y 44.0–54.7) |
| Scroll ↔ tray B at X = 0 | 14.9 mm |
| Tray C ↔ scroll at Y = 0, Z 60 | **0.9 mm** (X −53.2 to −52.3) |
| Same, above the tray wall | 2.6 mm at Z 66, 5.2 mm at Z 70 (between the scroll and cell C's upper flank) |
| Tray A/B ↔ outer wall | 7.6 mm (Y ±75.8 to ±83.4) |
| Encoder allowance ↔ corridor wall | 0.2 mm |
| Exit-channel wall A | solid from X −77.5 to −13.5 at Z 60 and Z 72: no hole |

| Item | Route | Blocked where |
|---|---|---|
| Left drive motor + encoder (6) | up from the encoder through open space (probes at Y 44–51, Z 34–51 all air) to the deck slot, then forward between scroll and tray A (10.7 mm) to the bay | The encoder's back face is 0.2 mm from the corridor wall: an axial (back-entry) connector or cable cannot fit. Needs a side- or top-entry encoder board, cable going up |
| Right drive motor + encoder (6) | mirror; forward between scroll and tray B (14.9 mm) | same 0.2 mm |
| Roll motor (2) | terminals at the motor's rear, up through the 6 × 5 roof notch, across the open front compartment (Z 17–52) 25 mm to the left Ø5 hole, into the bay | Pocket ends 0.4 mm behind the tail, so terminals must be bent up into the notch. The motor comes out with the guard (S1): needs a service loop or an in-base connector |
| Fan motor (3) | from the stator along the lid's underside to the scroll notch at 0° (open upward, lifts out with the lid), straight into the bay | Open. Lid to impeller back plate is 9.6 mm: tie the wires to the lid |
| Cell A, cell B | +X notch of each tray opens straight into the bay | Open |
| Cell C | −Y notch (Y −35…−29) → round the right side of the scroll (≥ 14.9 mm) → bay, about 200 mm. The +Y notch (Y 26…32) opens into a pocket closed by the full-height exit-channel wall and the 0.9 mm gap to the scroll | The +Y end's lead can only leave over the tray wall between the scroll and the cell's upper flank (2.6–5.2 mm, under the lid). Tight |
| 3 drop sensors (VL6180X per `ELECTRONICS.md`, 5–6 wires each) | across the front compartment floor (open from Z 7.6 to 52) to the Ø5 holes | Open, but see below |
| Bumper (2 hall switches, 3 wires each) | inside the front wall, to the Ø5 holes | No hole in the front wall, so the switches must sense through it (hall + magnet works). Band travel is the problem, not the wiring (B3) |
| Camera | in the bay behind the Ø9 window | Open; no mount |
| Front distance sensor | in the bay behind the 10 × 6 window at Y −20 | Open; the charge jack's body behind the wall at 335° (Y ≈ −33 to −38) is about 2.5 mm from this window's edge |
| Side distance sensor (window at −Y, X ±5) | along the 7.6 mm gap outside tray B, then into the bay | Open; the sensor must fit in 7.6 mm |
| Charge jack | in the bay | Open |

The two Ø5 holes carry everything from the base's front compartment: the left one about 16
wires (roll motor 2, left and centre drop sensors 5–6 each, left hall 3) if the I2C lines
are not bussed. That is about 40 % fill with 28 AWG; no connector passes Ø5, so connectors
go on after threading.

Picture: `cad/out/review_assembly/rv_top_level_z60.png` (section Z 60 seen from above,
front to the right): trays, scroll, exit channel, the 0.9 mm gap between tray C and the
scroll, the deck slots and Ø5 holes.

---

## 4. Moving parts: smallest clearances

From the all-pairs check and the swept-envelope checks (`sweep_clr_out.json`,
`sweep2_out.json`). Under 1.0 mm in bold.

| Rotating part | Neighbour | Clearance | Where |
|---|---|---|---|
| Wheel/tyre | front plate face and floor-slot inner edge | **0.5** | axial, Y 74.7 vs 75.2 |
| Wheel/tyre | wheel-box end walls and floor-slot ends | 1.0 | radial, X ±26 vs r 25 |
| Wheel/tyre | Top deck | 2.0 | Z 50 vs 52 |
| Wheel/tyre | MotorCap | 1.9 | |
| Wheel/tyre | tank horn, bumper end | 2.6 | |
| Brush roll | chamber walls and chamfered roof | 1.2 | radial |
| Brush roll | guard window sides | 1.46 | at Z 6 |
| Brush roll | **guard window ends** | **0.5** | axial, both ends (Y −56.5 vs −56, 38.5 vs 38) |
| Brush roll core | **guard ribs** | **0.6** | rib top Z 3.4, core bottom Z 4.0 |
| Brush roll end faces | +Y chamber end wall, −Y guard end plate | 1.0 each | axial |
| Roll hub (square, swept r 4.95) | **guard plate top** | **0.05** | the hub's +Y face is at Y 38.5, exactly over the window edge; its corners sweep down to Z 6.05 |
| Roll hub | **chamber end wall** | **0.5** | axial; hub position on the shaft is not located |
| Impeller blades | **Top deck** | **0.8** | blade bottom Z 54.4, deck top 53.6. The vortex-tube screw heads are in this face, under the blade path |
| Impeller | channel wall at the tongue | 2.0 | rotor r 32 vs wall at r 34; the rest of the scroll is wider |
| Impeller | lid | 9.6 | |
| Impeller cup | eye edge and vortex tube bore | 5.5 | radial |
| Impeller hub | filter frame | 5.8 | axial; the frame is free to rise this far (B2) |
| Impeller | cells | 9.1 | |
| Fan bell | eye edge of the deck | 7.06 | nearest static part |
| Socket on hub, pin in guard | — | 0.25, 0.15 | drive fit and plain bearing, intended |

Pictures: `cad/out/review_assembly/rv_fan_axis_y0.png` (section Y = 0 through the fan:
red impeller just above the deck, blue filter frame in the green tube with the gap up to the
impeller hub) and the two roll-end pictures in section 1.

---

## 5. Service procedures

| Procedure | Possible? | Evidence |
|---|---|---|
| Roll: four screws, guard off, slide the roll 5 mm to −Y, drop it out | **No, not as written.** (a) The guard cannot drop: the roll's pin passes through its end plate (guard copy lowered 3 mm: 11.2 mm³ clash with the pin). (b) The guard cannot slide off the pin: the roll's blades through its window and the ribs in the roll's notches lock it to ±0.5 mm in Y (copy moved 3 mm −Y: 64.5 mm³ clash with the roll). (c) Even with the guard gone, the roll and pin have 2.2 mm of axial room before the pin hits the end of the tunnel at Y −62.2; leaving the hub needs 4.0 (copy moved 4.5 mm: 16.3 mm³ clash; 2.3 mm: already touching). `layout.py`'s "travel 6.2" leaves out the 4 mm of pin. What does work: guard, roll, pin, hub and roll motor drop out together (free over 26 mm); the motor's wires go with it | `moves_out.json`, `cart_out.json`, `rv_roll_minusY_end.png` |
| Dust cup out downwards, snaps back | Out: yes (free once below the floor). Back: the continuous bead is 0.3 mm over the bore for 17 mm, which needs about 0.8 % hoop compression of a closed PLA ring: very stiff or it shaves; the hold is only 0.3 mm deep | `cup_dn3`: 57 mm³ ring overlap; `cup_dn20`: free |
| Tank off rearward on dowels and magnets | Yes | `tank_mX7`, `tank_mX40`: free |
| Cells lift out with the lid off | Yes; the fan motor and impeller come off with the lid | `lidstack_up22`, `cells_up20`: free |
| Filter frame out through the cup opening | Yes, it falls out by itself once the cup is off; it also falls into the cup whenever the fan stops | `filter_dn25`: free |

---

## 6. Mass and balance

Printed parts at full solid volume, PLA 1.24 g/cm³, TPU 1.21 g/cm³ (Roll, tyres); bought
parts as given; electronics put at X 55, Z 62 (assumed). Water fills the tank's cavity
(grid: 4206 mm² × 44.3 mm = 186 ml, centroid X −58.4); the uncapped fill port's lower edge
at Z 39 limits a level fill to 140 ml.

| Part | g | COM X |
|---|---|---|
| Base | 142.8 | +13.2 |
| Top | 85.4 | −4.1 |
| Tank (empty) | 68.6 | −54.0 |
| Lid | 44.7 | 0.1 |
| Roll (TPU) | 21.9 | +40.4 |
| Bumper | 17.6 | +65.9 |
| Wheels 2 × 17.1, tyres 2 × 2.2 | 38.6 | 0 |
| Cup | 14.5 | −13.4 |
| Guard | 13.3 | +45.4 |
| Impeller, vortex tube, filter frame | 21.4 | −13.4 |
| Caps, hub | 1.6 | — |
| **Printed total** | **470** | about 0 |
| N20 × 3 | 30 | 0, 0, +40.4 |
| 18650 × 3 | 138 | 0, 0, −63.75 |
| Drone motor | 30 | −13.4 |
| Electronics | 60 | +55 (assumed) |
| **Dry robot** | **728** | **+0.5** (Z 43) |
| Water, full cavity | 186 | −58.4 |
| **Full** | **915** | **−11.5** (Z 40) |
| Full to the fill-port lip (140 ml) | 869 | −9.0 |

Moving the electronics from X 40 to X 70 changes the dry COM from −0.7 to +1.8 and the full
one from −12.5 to −10.5. Printing at partial infill lowers the printed mass but hardly moves
the COM, because the printed parts balance about X = 0 on their own.

What it rests on besides the wheels: the roll's blade tips reach Z −1, 40.4 mm ahead of the
axle, so on a hard floor the nose is held up about 1 mm (1.4° nose-up) and the tank's
rear edge hangs about 1.8 mm off the floor. There is no caster or glide.

- Dry: the COM is 0.5 mm ahead of the axle, so the roll carries about 9 g. A forward
  acceleration of 9.81 × 0.5 / 43 ≈ 0.1 m/s² is enough to rock it back onto the tank.
- With more than about 7 ml of water the COM goes behind the axle. Full, it tips onto its
  tail: the tank's rear bottom edge (X −87.5, Z 4) touches at 2.6° nose-up, carrying about
  120 g, and the roll's tips lift to about 0.85 mm above the floor.

Picture: `cad/out/review_assembly/rv_balance_y0.png` (section Y = 0 from the left, so
the front is on the LEFT): black lines are the floor and the axle, green the dry COM, blue
the full COM; the roll tips below the floor line at the left, the tank's flat bottom 4 mm up
at the right.

---

## 7. Findings

| # | Severity | Finding | Evidence |
|---|---|---|---|
| B1 | BLOCKER | Balance. Dry, the COM is 0.5 mm ahead of the axle; with more than about 7 ml of water it is behind, and full (−11.5 mm) the robot sits on its tank's rear edge with the roll lifted about 0.85 mm off the floor. The tank then drags. Dry, any start rocks it back. Needs a caster or glide so that it stands on three points whatever the water level | section 6, `py/mass.py`, `rv_balance_y0.png` |
| B2 | BLOCKER | Filter frame not held. Its top ring is 0.1 mm smaller than the tube bore and nothing is under it: it drops into the cup when the fan stops, and suction can lift it 5.8 mm until it rubs the spinning impeller hub (r 14–15.5). Needs a stop below and a stop or seat above that is not the rotor | `filter_up6`: 27.8 mm³ clash with the impeller; `filter_dn25` free; `rv_fan_axis_y0.png` |
| B3 | BLOCKER (README calls it a known gap) | Bumper band not retained forward: moves 5 mm along +X with no contact, so it will fall off when braking or lifted. Its rearward travel is only 0.4 mm before its ends hit the wheel-box end walls, too little to trip a switch. 2.4 mm to the front wall, no hole through it | `bumper_pX5` free, `bumper_mX1` clash, `rv_bumper_end_z30.png` |
| S1 | SHOULD FIX | Roll service and roll assembly as described are impossible; only the whole guard + roll + pin + hub + roll-motor cartridge can go in and out (it drops free), and the roll motor is held up only by the guard. The roll needs at least 4.5 mm of axial room with the guard off (now 2.2), and the guard must be able to leave the pin downward (for example an end plate slotted from below) | section 5 |
| S2 | SHOULD FIX | Impeller blades 0.8 mm above the deck. That gap depends on an assumed motor height of 19.5 mm; real 22xx motors differ by ±1–2 mm, and the vortex-tube screw heads sit in this face | `sweep_clr_out.json`: Top–rotor 0.80 |
| S3 | SHOULD FIX | Roll hub corners pass 0.05 mm above the guard plate at the window's +Y edge, and the hub's position on the shaft is set only by hand (0.5 mm from the end wall). Round the hub's corners or move the window edge to Y 40 | `sweep_clr_out.json`: Guard–hub 0.050 at (40.4, 38.5, 6.0); `rv_roll_plusY_end.png` |
| S4 | SHOULD FIX | Drive motors: the encoder's back is 0.2 mm from the corridor wall (no room for a back-entry connector), and nothing but cap friction stops a motor sliding inward when its wheel is pushed on. Add a stop (or use the N20 face screws through the front plate) and pick a side- or top-entry encoder | `motorL_inY`: 67 mm³ clash at 0.5 mm; `rv_drive_motor_x0.png` |
| S5 | SHOULD FIX | Roll floats ±0.5 mm axially with no thrust face: its TPU blade ends will rub the guard window edges | `sweep_clr_out.json`: 0.50 at both ends |
| S6 | SHOULD FIX | Cup snap: continuous 0.3 mm bead over 17 mm of rigid bore; stiff, wears, and holds only 0.3 mm. Split bead, separate bumps, or magnets | `cup_dn3` |
| S7 | SHOULD FIX | Wheels and tyres held by friction only: D bores are 0.05 mm clearance by design, nothing sets the wheel's position (0.5 mm from the front plate), tyre bore equals rim diameter with no lip | `wheelL_out9` free; section 1 step 5 |
| S8 | SHOULD FIX | Insert change: cap (6 × 6), corner (6.5 wide), guard (Ø7) and lid (Ø6.5) bosses leave 0.5–1.0 mm round a Ø5 insert; all can grow to Ø8 without touching anything else. Vortex-tube flange (1.6 mm) cannot take an insert in place. 1.6 mm deck and lid give knife-edge countersinks for M3. Do not use M3 × 8 for the fan motor; use pan heads on the motor caps | section 2, `boss_out.json` |
| S9 | SHOULD FIX | Camera, drop sensors, distance sensors and electronics have no mounting features: held by nothing (camera floats 0.30 mm from the wall) | `clr_out.json`: Top–Ref_Cam 0.304 |
| N1 | NOTE | Cell C's +Y-end lead has no clear way out: exit-channel wall (no hole) on one side, 0.9 mm to the scroll at Y 0. Passable only above the tray wall, 2.6–5.2 mm, under the lid | section 3 |
| N2 | NOTE | Two Ø5 holes carry all base-front wiring (about 16 wires on the left); no connector passes | section 3 |
| N3 | NOTE | Fan wires need tying to the lid (9.6 mm above the impeller) | section 3 |
| N4 | NOTE | Cells free to move 1.1 mm up and 0.3 mm endwise: needs packing | section 1 step 14 |
| N5 | NOTE | Tank hangs on two Ø4 dowels in Ø4.2 holes (glue one side); dowel slop lets its tail sag about 2 mm; 0.5 mm under the deck | section 1 step 18 |
| N6 | NOTE | Drive-motor service needs lid, cells and Top off and every base wire pulled back through the deck | section 2 |
| N7 | NOTE | Roll motor's shaft slot is 4.0 mm wide (drive motors get 5.0): check the real N20's output bushing passes | probe: slot half-width 2.0 |
| N8 | NOTE | Ø8 guard bosses come within 1.46 mm of the side drop-sensor windows | section 2 |
| N9 | NOTE | Roll core passes 0.6 mm over the guard ribs: a hair and grit trap | section 4 |
| N10 | NOTE | Wheel inner face 0.5 mm from the front plate and floor-slot edge (rotating against static) | section 4 |
| N11 | NOTE | Base is two shells: a sealed 3.9 cm³ void under the duct floor (X −2.3…26, Y −37.8…−22.8, Z 7.6…24.7). Harmless for assembly; the duct floor bridges over it | `py/mesh3mf.py` |
| N12 | NOTE | README says the roll motor has nothing behind it; the pocket now ends 0.4 mm behind its tail (probe), so it is held in +Y. README out of date | `probe_out.json` |
| N13 | NOTE | Charge jack body behind the wall at 335° sits about 2.5 mm from the distance-sensor window; the side sensor has 7.6 mm of depth | section 3 |

---

## 8. What I could not check

- Real bought parts: N20 bushing size, encoder board and connector, the drone motor's real
  height and axial play, camera module, sensor boards, charge jack depth. The stand-ins'
  sizes were taken as given.
- Fit forces: the cup bead, the pin and hub presses, wheel and tyre fits, heat-set insert
  installation near thin walls; and FDM tolerances on any of them.
- TPU stiffness: how much the roll's blades give under the nose load, so how far the nose
  really sits up.
- Dynamics: pitching under acceleration and braking was estimated statically from the COM
  height only; impeller thrust on the lid and motor was not modelled.
- Wire bundle and connector sizes (estimated), and anything not modelled: wires, screws,
  inserts, dowels, magnets, filter media, boards.
- Actual printed masses (infill, perimeters); the electronics position was assumed (X 55).
- The air path and print orientation (other reviews).
