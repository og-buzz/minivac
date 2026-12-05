# pcb/board: the main board

The main board of the robot vacuum's three boards (see `SPEC.md`, "Three boards"): pack input and monitor, charger and power path, USB-C charge
input, the two buck regulators, the supervisor, motor drive, sensing, the fan's leads and the camera lead. It is written in atopile 0.15.9
(`*.ato`) and laid out in KiCad 9 by scripts (`layout_main.py` with `layout_route.py`, `layout_finish.py` and `layout_fab.py`).
How the atopile project behaves, the traps and the history are in `NOTES.md`; the circuit's decisions are in `SPEC.md`, `REVIEW-power.md`
and `REVIEW-control.md`; `netlist.md` lists every part, pad and net.

## The board as laid out

**Laid out and routed; never built.** Since layout stage 6 (2026-12-04) every connection is routed, and so are the four circuit changes
of the review fixes (2026-12-05: `NOTES.md`, "Review fixes"): KiCad's design-rule check shows 0 unconnected items and 0 errors, and `fab/` holds the manufacturing files (`layout_main.py fab` writes them, and refuses while the
check shows any unconnected item or any error). No board has been made or tested. Before an order, read "What is uncertain" below and
the list "Before ordering" in "How to order": several things rest on estimates or on pages read once, not on a check.

**What is uncertain.** This is a first prototype spin, and several things in it are judgement or estimate, not
checked against hardware. The charger's power stage follows TI's Figure 8-21 in its order; the first 10 uF on SYS and PMID sit about
3.2 mm from their pins. Since stage 3 the two switch nodes reach the inductor through pours on the inner layer In2 (0.5 oz copper) at
least 5.4 mm wide, which IPC-2221 puts at about 20 C rise at a 3 A input (the 2 mm strips of stage 2 were about 100 C); where each pour
leaves the IC it is narrower for 1.4 to 1.8 mm (2.05 mm wide for SW2), and under the IC each node has two 0.45/0.2 vias (about 19 C at
1.5 A each by the same estimate). The switch-node copper grew to about 154 mm2 (SW1) and 60 mm2 (SW2); the switching noise has not been
seen. Since stage 4 (six layers) the motor rail to the two west drivers runs as a strip inside the In4 ground plane, round the
supervisor and clear of the charger and the regulators (3.1 mm at its narrowest, 0.5 oz: about 20 C at 2 A by IPC-2221), and VBUS down
the right side is a 6.2 mm strip there too (about 16 C at 3 A). Vias of other nets pass through both strips (29 in VMOT's, 6 in VBUS's):
across VMOT's strip they leave 2.47 mm of copper at the worst (about 30 C at 2 A by the same estimate, over about one via's width;
`NOTES.md`, "Layout, stage 4" and "stage 6"). The regulator rails are drawn at
their class width (0.8 mm) with necks of 0.2 mm only at pads; `check` lists every neck, two are longer than 1 mm (1.52 mm between U10's
pins 8 and 10 round its no-connect pin 9, 1.40 mm at R3); +3V3_AON has about 41 mm of 0.8 mm track on the inner layers,
which IPC-2221 would put far over 20 C at the class's 2 A but which carries the supervisor's and sensors' few hundred mA (not measured). The mated height of the fan plug (about 11 mm) and the way its two wires run
past J17 and J19 are estimates from JST's catalogue, not a real plug. The XT30's polarity (J3 pad 2 = PACK+) rests on KiCad's footprint
silkscreen; AMASS's drawing of the XT30PW-M shows no "+" or "-" and no pin numbers, so it must be checked on the real part and on the
pack lead (bring-up step 3). Q1 (the ship FET) uses TI's recommended land pattern with its four small pads narrowed from 0.50 to
0.45 mm (stage 4), so gate and source pads are 0.20 mm apart; the leads are 0.28 to 0.40 mm wide. Two test pads (PACK+, BAT) are
underneath. CHG_INT leaves the charger by a tented via under the package. Several decoupling and power-stage capacitors sit 3 to 6.6 mm
from their pins (the check lists 16 over 3 mm, among them C9 6.4 mm and C10 4.6 mm at the charger). The long list of hand-fitted parts
follows `../BOM.md`'s stock check, which may be out of date. Rotations in the placement files are KiCad's and must be checked in PCBWay's
placement review. The thermal paths of the charger and the three motor drivers (underneath, into In1 and In4 through vias) were not
calculated. The 6-layer stackup is the one JLCPCB's impedance page lists as "No requirement" (no stackup chosen); that the order form
gives exactly this build when nothing is chosen was not checked. **130 vias sit on pads of their own net** (107 from the autorouter and
the finishing router, 15 thermal vias in the motor drivers' pads, 4 from the tables and pre-routes, among them the via of the 5 V
regulator's bootstrap pin in pad 1 of R109, and 4 ground vias of the review fixes in capacitor pads at the charger): the board has to be made with filled and capped vias, which stage 4 read to be JLCPCB's default for six layers
and which was not checked again. The 5 V regulator's bootstrap resistor and capacitor (R109, C80) are underneath, reached through that
via and through the switch node's via, not beside the pins as TI draws them; the regulator has not run. The multiplexer's reset
`MUX_RST` is on pin 55 (PD5) of the supervisor since stage 6 (it was on pin 33, PB13): in the ROM bootloader nothing drives PD5, so
only the 470 k pull-down holds the multiplexer in reset there (taken from `REVIEW-control.md`'s pin table, not checked against ST's
documents again). Spare I2C channel 7 of the multiplexer (U9 pins 19, 20) has no test pads any more: no way to them could be routed
(`NOTES.md`, "Layout, stage 6"). Signal tracks are 0.2 mm, but the autorouter's 0.10 mm tracks from stage 2 on are still there, some of
them long (VIS_EN's whole route, for one); 0.10 mm is the board's minimum and above JLCPCB's 0.09 mm. The review fixes left some
signal tracks on In3 under the charger's switch-node pours (CHG_STAT, VIS_MOD_TX and CHG_REGN about 14 mm each, MOT_R_IN2 10 mm,
the +3V3_AON rail 6 mm), a MOT_R_IN2 via 3.1 mm from hole H2's centre and the +3V3_AON rail 2.0 mm from H3's: no local way out was
found (`NOTES.md`, "Review fixes").

**How the last five connections were closed (stage 6; `NOTES.md`, "Layout, stage 6", gives pads, coordinates and what was tried):**

- `MUX_RST`, the multiplexer's reset: moved from pin 33 to pin 55 of the supervisor U12 (the side facing the multiplexer U9), then routed.
- `V5_BST`, the bootstrap pin of the 5 V regulator: R109 and C80 changed places underneath, and pin 6 of U15 reaches R109 through a
  via in R109's pad.
- `ENC_R_B`, the right encoder's B signal: routed from the resistor R61 to pin 57 of U12.
- `SWDIO`, the programming line: routed from pin 2 of the Tag-Connect J16 to pin 45 of U12.
- `MUX7_SCL`, a clock line of the multiplexer's spare channel 7: **not routed; its test pad TP16 and its partner TP17 were taken out**,
  so the two pins of U9 have nothing on them. This is a loss of two test pads, not of a function the robot uses.

Stage 4 (`NOTES.md`, "Layout, stage 4") went to six copper layers, moved the motor rail and the VBUS strip into a second ground plane
(In4) so that In2 and In3 are free for signals, and routed again (stage 3 on four layers ended with 62 open items and 1 error; stage 4
ended with 10 open and 0 errors). Stage 5 closed five of those ten by hand, stage 6 the rest.

Pictures (2000 px, white): `layout_top.png` and `layout_bottom.png` (assembly views: pads, silkscreen, fabrication outlines; the bottom seen
from below), the copper layers seen from above, `render_top.png` and `render_bottom.png` (KiCad's 3D view; only the parts whose models are
in this checkout show). The pictures are of the board as it stands now, with six copper layers: `copper_1_top`, `copper_2_in1`,
`copper_3_in2`, `copper_4_in3`, `copper_5_in4` and `copper_6_bottom` (`python3 layout_main.py pictures` redraws them).

### Size, stack and rules

- **Outline:** 145.3 x 49.3 mm, the shape of `../outline.py` (rear edge X 33, front arc R 82.4, camera notch, two wings), 4582 mm2 after the
  two boss holes and the two cut-outs over the deck's wire slots (6.6 x 14.6 mm each, new in stage 2). Four M3 holes on the bosses.
- **Stack (since stage 4):** 6 layers, JLCPCB's 1.6 mm 6-layer build for an order with no stackup chosen ("No requirement" on their
  impedance page: 3313 prepreg 0.0994 mm, core 0.55, 2116 prepreg 0.1164, core 0.55, 3313 prepreg 0.0994): 1 oz outer copper, 0.5 oz
  inner; ENIG; green mask; vias tented (JLCPCB fills and caps vias on 6-layer boards by default). F.Cu: top parts, signals, the VSYS and
  VBUS pours. In1.Cu: solid ground plane, no track. In2.Cu: signals, the charger's switch-node pours, the VSYS strip along the front.
  In3.Cu: signals. In4.Cu: second ground plane, with the VMOT strip to the west drivers and the VBUS strip down the right side inside
  it, solid under the supervisor, the charger's power stage and both regulators. B.Cu: bottom parts, the charger's and the drivers'
  power pours, signals. Ground pours fill the free area of F.Cu and B.Cu and are stitched to the planes by vias on a 2.5 mm grid.
- **Parts:** 82 footprints on top (connectors, the three fuses, the supervisor, the regulators, 19 of the 21 test pads), 186 underneath (the
  charger, the three motor drivers, the monitor, most passives), and the 4 holes: 272. Tallest underneath 3.2 mm (L2); tallest on top the fan plug, about 11 mm mated.
- **Rules** (JLCPCB multilayer capabilities, in `layouts/default/default.kicad_pro` and `.kicad_dru`, written by `layout_main.py place`):
  tracks 0.1 mm minimum (signals 0.2, power classes 0.5 to 2.0 mm outside the power ICs' courtyards), clearance 0.1 mm board minimum,
  0.15 mm signals, 0.2 mm power classes; vias 0.45/0.2, 0.6/0.3 mm; plated holes 0.3 mm from copper on the inner layers (stage 4);
  copper 0.3 mm from every edge; silkscreen text 1.0 mm.
- **Result (review fixes and soldered fuses, 2026-12-05, from `layout_main.py check`):** 3622 track segments (F.Cu 835, In2.Cu 769,
  In3.Cu 566, B.Cu 1452), 761 vias (497 of 0.6/0.3 mm, 264 of 0.45/0.2 mm; 130 of them on pads), 51 zones (four are rule areas round
  the PACK+ and BAT sense taps); no track on In1 or In4. KiCad's DRC (`--severity-all`): 0 unconnected items; 0 errors; warnings: 96
  silk overlap, 50 silk over copper, 2 silk to edge, 2 footprints that differ from their library copy; no dangling track or via.
  Narrowest track 0.1 mm (signals). The board is built from the stored files (`NOTES.md`, "The state committed (review fixes)" and
  "Fuses soldered again"; for stage 6, "The state committed (stage 6)").
  The copper checks of `layout_main.py check` (IPC-2221 rise of every power path, rail necks, Kelvin pair, switch-node areas) are in
  `NOTES.md`.

### How to rebuild

From `pcb/board`, with atopile on the path (`export PATH="$HOME/.local/bin:$PATH"`):

    HTTPS_PROXY=http://127.0.0.1:9 HTTP_PROXY=http://127.0.0.1:9 ato build   # only after the .ato files changed (offline)
    python3 ../outline.py                 # outline, cut-outs, holes, origin
    python3 layout_main.py place          # every footprint, stackup, rules
    python3 layout_main.py route          # all copper from the tables and the stored routes, then the fills
    python3 layout_main.py adopt          # only after routing by hand in KiCad: stores that copper in layout_routed.json (then route again)
    python3 layout_main.py check          # placement and copper checks and KiCad's DRC
    python3 layout_main.py pictures       # the pictures above
    python3 layout_main.py fab            # fab/ (refused while the DRC shows an unconnected item or an error)

The routes are stored (`layout_escape.json`: the pins' escapes; `layout_preroute.json`: motor outputs and regulator rails;
`layout_routed.json`: everything the autorouter and the finishing router drew), so a rebuild needs no autorouter. After a change of
placement or of the drawn copper: `escape`, `preroute`, `autoroute <scratch dir>` (Freerouting, 10 passes by default; stage 4 used 20,
about an hour), `finish` (half an hour to an hour; `FINISH_RIP_PASSES=0` for a quick pass; stage 4's settings
`FINISH_RIP_PASSES=6 FINISH_RIP_NETS=3 FINISH_R_LOCAL=4`), `route` (see `NOTES.md`, "Layout, stage 4").

A new `route` draws the same tracks, vias and pour outlines and the same fills: every pour has its own priority (old priority x 100
plus its place in `POUR_ORDER` in `layout_route.py`), so no fill depends on the random identifiers (`NOTES.md`, "Layout, stage 6",
"Power copper"). A new pour must be entered in `POUR_ORDER`.

To route by hand in KiCad: open the board, route with the interactive router, save, then `python3 layout_main.py adopt` (writes the
copper into `layout_routed.json`; refused if a footprint or net changed), `route`, `check`. Without `adopt` the next `route` draws the
board again from the stored files and the hand work is lost (`NOTES.md`, "Hand routing in KiCad and `adopt`").

### How to order (PCBWay)

The board house is PCBWay. `fab/pcbway/` is written by `layout_main.py fab` (through `../pcbway_fab.py`), which refuses while the DRC shows an unconnected item or an error; write it again after any change of the board. PCBWay's figures and where this board falls short of them are in `../PCBWAY.md`.

`fab/pcbway/` holds `main-gerber.zip` (the same 18 files as `fab/main-gerber.zip`: six copper layers, two masks, two pastes, two silkscreens, the edge, the plated and the non-plated drill file with their maps, the job file), `main-bom.csv` (246 parts on 77 lines: every part of the board, with maker, maker part number, description, package, SMD / through-hole type, the LCSC number for reference, a "PCBWay to fit" column and a "Previously hand-fitted" column) and `main-centroid.csv` (246 rows: designator, X, Y, rotation, side; 62 top, 184 bottom).

What to upload and choose (names as PCBWay's quote form may show them; the form was not opened):

1. PCB: `fab/pcbway/main-gerber.zip`. 6 layers, 1.6 mm, FR-4, ENIG, outer copper 1 oz, inner copper: **see the stackup note**, 4.9 x 14.5 cm size (outline 145.3 x 49.3 mm, not rectangular), 1 board per design. Layer order from the file names: F_Cu (1), In1_Cu (2, ground), In2_Cu (3), In3_Cu (4), In4_Cu (5, ground with the VMOT and VBUS strips), B_Cu (6).
2. **Vias in pads: resin filled and capped** (PCBWay's name for it: via-in-pad, "all vias filled with resin and capped"): 131 vias sit on pads of their own net (the list below says 130; a recount with pcbnew gives 131), 14 with a 0.20 mm hole and 117 with a 0.30 mm hole. Ask the question in "Before ordering" first. It may cost extra and take longer; PCBWay's pages give no amount.
3. **Stackup note:** the board file carries JLCPCB's build (prepreg 0.0994 / core 0.55 / prepreg 0.1164 / core 0.55 / prepreg 0.0994 mm, 0.5 oz inner copper). PCBWay's default 6-layer 1.6 mm build is dielectrics of 0.11 / 0.53 / 0.11 / 0.53 / 0.11 mm with 35 um inner copper, and their page lists no 0.5 oz inner copper. No impedance is controlled on this board, so the default build serves. Either take PCBWay's default (1 oz inner copper) and say so, or choose "Custom Stackup" and ask for the build above; their engineers then confirm it after the order.
4. Assembly: both sides. Upload `fab/pcbway/main-bom.csv` and `fab/pcbway/main-centroid.csv` (KiCad's rotations, unchanged: counter-clockwise, 0 to 360; origin at the robot origin like the Gerbers; bottom-side parts are not mirrored in the X column). PCBWay's pages give no origin or rotation convention, so check every part in their placement review, above all those in `fab/rotation-check.txt` (polarised parts and parts with more than two pads, the file is the JLCPCB one).
5. The 37 parts marked "Yes" in "Previously hand-fitted" (list in `fab/hand-fitted.csv`) were left to hand soldering under JLCPCB for lack of stock there, because they are through hole, or (D4, D9, D10, LED1, R3, U3, U5 to U7, U10) because the lookup did not find them. Strike a line to solder that part by hand, or leave it for PCBWay to source at quote time; PCBWay shows any substitution for approval. The through-hole ones (J2, J3, J5, J17, J18, J19) need their through-hole service. J16 (Tag-Connect pads), the test pads and the mounting holes are not parts and are not in the files.
6. Panel and fiducials: the board is under PCBWay's 50 x 100 mm assembly minimum on its short side and not rectangular, so ask for break-away rails on the two longer edges, or a panel, with PCBWay's own fiducials on the rails. The board has no fiducials of its own (`../PCBWAY.md` for where they would fit).
7. The drill files and the coordinates use the robot's origin (X = 0, Y = 0), which lies outside the board; the Gerbers and the centroid file use the same origin.

JLCPCB as the alternative: the JLCPCB set is still written (`fab/main-gerber.zip`, `fab/main-bom.csv`, `fab/main-cpl.csv`, `fab/hand-fitted.csv`, `fab/rotation-check.txt`) and is as before: 6 layers, 1.6 mm, ENIG, 1 oz outer / 0.5 oz inner, no stackup chosen, filled and capped vias, "Standard PCBA" on both sides, the parts of `fab/hand-fitted.csv` soldered by hand.

#### Before ordering: what is still to check

None of these is settled by the files; each is a check a person makes at the order form or on the bench.

- [ ] **Via-in-pad, ask PCBWay:** can the 131 vias on pads (14 with a 0.20 mm hole, 117 with 0.30 mm) be resin filled and capped, what does it cost, and what does it do to the lead time? Their HDI page gives 0.254 mm as the smallest resin-filled hole and their plug table gives 70 % fullness below 0.4 mm. Without filling, solder can run into the vias.
- [ ] **Outer tracks of 0.10 mm** (306 segments) against PCBWay's 0.127 mm at 1 oz: ask whether they build it (the tolerance page names 0.10 mm as the limit) or accept a quote that charges for it. Seven outer spacings are 0.150 to 0.151 mm against 0.152 mm. The 264 small vias have a 0.125 mm ring against 0.15 mm (0.127 mm in the advanced table). Places and coordinates: `../PCBWAY.md`.
- [ ] The stackup and the inner copper weight (item 3 above): which build PCBWay shows on the order, and that the inner 0.10 mm tracks are accepted with it.
- [ ] The order form's names for the options above and the fiducials and rails (the form was not opened).
- [ ] The Gerbers look right in a viewer or in PCBWay's preview (they were not opened in one): six copper layers in the order above, the two wire-slot cut-outs and the two boss holes in the outline, the drill origin.
- [ ] The rotation and side of every part in PCBWay's placement review, those in `fab/rotation-check.txt` first (KiCad's rotations, uncorrected).
- [ ] Stock and price of the parts at PCBWay's quote (`../BOM.md` is JLCPCB's and LCSC's stock check of 2026-12-03); which of the 37 previously hand-fitted lines to strike. The maker part numbers of C72043 (LED1), C5267399 (U10), C5218849 (U5 to U7), C5736151 (D4, D9, D10), C2887910 (U3) and C4212132 (R3) come from the part files, not from the lookup (it did not find them); C431092 (J3) is XT30PW-M30.G.Y at LCSC.
- [ ] The XT30's polarity on the real receptacle and on the pack lead (bring-up step 3); the Tag-Connect cable's pin order against
      J16 before first use (`supervisor.ato`); the mated height of the fan plug (an estimate).
- [ ] The firmware's pin list has `MUX_RST` on PD5 (pin 55), not PB13, and never selects channel 7 of the I2C switch; `MOT_VREF_EN` on
      PA8 (pin 36, driven high before a motor runs), `SW_FAULT` on PC15 (pin 5) and `ENC_R_FAULT` on PD6 (pin 56), both with pull-ups
      (`SPEC.md`).

#### The vias on pads

All are on pads of their own net; `python3 layout_main.py check` counts them and writes the list with coordinates to
`build/vias_on_pads.txt`, and `NOTES.md` ("Vias on pads", stage 6) holds that list as it was then (the review fixes added the four
ground vias named below). By pad (a number in brackets: that many vias on the pad; six of the vias touch two pads and are named under both):

- from the tables, 0.45/0.2 mm: R109.1 (V5_BST, at 168.40, 85.90: the via stage 6 added, wholly inside the pad), J1.A5 (CC1, on the
  pad's edge); from the motor outputs' pre-routes, 0.6/0.3 mm: J6.6 (MOT_L_A), U5.6 (MOT_B_A);
- ground vias of the review fixes at the charger, 0.6/0.3 mm (`layout_route.py`): C13.2 and C20.2 (centre in the pad), C19.2 and C22.2
  (on the pad's edge);
- thermal vias, 0.6/0.3 mm, five in each driver's pad: U5.9, U6.9, U7.9;
- routed (autorouter and finishing router), 107 vias: BUZZER1.2, C7.1, C7.2, C10.1, C17.2, C29.2, C39.2, C40.2, C41.2, C43.2, C47.2
  (3), C50.1, C58.2, C59.2, C61.2, C63.2, C65.1, C66.1, C71.2, C88.1, C89.2, C90.2, C91.2, D2.6, D5.2, D10.3, D11.1, D14.1, D14.2,
  D15.3, D17.1, D17.3, D18.3, D19.1, J8.MP (2), J9.3, J10.5, J11.3, J11.4, J11.MP (2), J12.2, J12.3 (2), J13.2, J13.4, J14.2, J14.5,
  J14.7, Q4.1, Q4.2, Q5.1, Q7.2, R4.2, R15.1, R21.1, R39.2, R40.2, R42.1, R48.1, R48.2, R49.1, R49.2, R54.2, R55.1, R57.2, R59.2,
  R64.2, R66.2, R69.1, R75.1, R77.1, R81.2, R82.1, R82.2, R83.1, R83.2, R87.2, R88.2, R89.2, R92.2, R102.1, R103.1, R104.2, R106.2,
  R108.1, R108.2, R110.2, R112.1, R113.2, R118.1, R119.1, SW1.1, TP4.1, TP5.1, TP7.1, TP11.1, TP15.1, TP22.1, TP23.1, U3.1, U5.9, U6.9,
  U8.3, U9.16, U11.10, U11.4, U11.5, U12.64, U16.3.

### Fitted by hand (JLCPCB set only; PCBWay is asked to fit all of them)

`fab/hand-fitted.csv` lists them with the reason; they are not in the JLCPCB BOM and placement files, but they are in `fab/pcbway/main-bom.csv`, marked "previously hand-fitted". Through hole (soldered by hand after the assembly): J2, J5 and J17 (JST PH side entry),
J3 (XT30 pack connector), J18 (JST VH side entry, fan power), J19 (JST XH, fan signal). Pads only: J16 (Tag-Connect TC2030, no part), the
21 test pads (TP1 to TP8, TP10 to TP15, TP18 to TP24; TP16 and TP17 were taken out in stage 6). Flagged in `../BOM.md` as out of stock (OUT) or not found (?): BUZZER1 (Murata PKLCS1212, OUT); C13, C14, C15, C25,
C26 (Samsung CL31A106KBHNNNE 10 uF 50 V 1206, OUT); C16, C24, C27, C71, C72, C74 (Samsung CL05B104KB54PNC 100 nF 0402, OUT); D1 (TI TVS2200,
OUT); D4, D9, D10 (TI ESD2CAN24, ?); J8, J11, J12, J13 (JST BM04B-SRSS-TB, OUT); LED1 (Everlight green LED, ?); R3 (Vishay TNPW 31.2 k 0.1 %, ?);
R17, R18 (10 ohm, OUT); R114 (270 k, OUT); U3 (TI INA228, ?); U5, U6, U7 (TI DRV8231A, ?); U10 (ST LSM6DSV, LGA-14, ?); U13 (TI SN74LVC1G17, OUT).
Several of these (the LGA gyro U10, the VSSOP INA228 U3, the PowerPAD drivers, the WSON TVS) need hot air or a stencil to fit by hand.

For a JLCPCB order, check these numbers in JLCPCB's parts list again: several were out of stock or missing in the lookup of `../BOM.md`
(2026-12-03); any that is in stock then can go back into the assembly (remove it from `layout_fab.py`'s list by updating `../BOM.md`). For a PCBWay order the same parts are in the BOM and PCBWay quotes them.

### Bring-up order

With a meter and a current-limited bench supply, before the pack is connected:

1. Look at the board under a lens: solder bridges on U2 (0.4 mm QFN), U12 (LQFP-64), U10 (LGA), the USB-C receptacle J1.
2. With the meter (resistance), each rail to GND: PACK+, BAT, VSYS, VBUS_RAW, VBUS, +3V3_AON, +5V_VIS, +3V3_SNS. The fuses are soldered,
   so VSYS includes VMOT and VFAN (through F2 and F3) and VBUS_RAW includes VBUS (through F1); across each fuse about 0 ohm (12.5 mohm).
   None may read near 0 ohm (the capacitors charge, so the reading climbs). PACK+ to BAT across the shunt R20 reads about 0 ohm (5 mohm).
3. Check the XT30's polarity against the pack lead with the meter before anything else (pad 2 = PACK+, pad 1 = GND; UNVERIFIED against
   AMASS's drawing, see `parts/parts.ato`).
4. Bench supply at 11 V, current limit 50 mA, into the XT30 (PACK+ / GND), motor and fan leads unplugged. The charger and the always-on regulator start:
   +3V3_AON at TP1 3.3 V (3.30 V nominal), the current a few mA. VSYS at TP14 close to the supply (the ship FET is on with no firmware,
   `charger.ato`). Nothing may get warm.
5. Raise the limit to 200 mA. Program the supervisor through the Tag-Connect J16; check its current.
6. Raise the limit to 300 mA, motor and fan leads still unplugged: VFAN and VMOT sit at VSYS (through F3 and F2 since step 4), the current
   does not jump.
7. USB-C: a 5 V supply at 0.5 A limit on the receptacle (or a USB-C cable from a supply): VBUS at TP13 5 V, the charger's
   STAT light; with the 11 V supply still on BAT side, the input current stays under the hardware limit of about 0.35 A.
8. Only then the pack, through the pack board and its 15 A fuse.
