# pcb/board: the main board

The main board of the robot vacuum's three boards (see `SPEC.md`, "Three boards"): pack input and monitor, charger and power path, USB-C charge
input, the two buck regulators, the supervisor, motor drive, sensing, the fan's leads and the camera lead. It is written in atopile 0.15.9
(`*.ato`) and laid out in KiCad 9 by scripts (`layout_main.py` with `layout_route.py`, `layout_finish.py` and `layout_fab.py`).
How the atopile project behaves, the traps and the history are in `NOTES.md`; the circuit's decisions are in `SPEC.md`, `REVIEW-power.md`
and `REVIEW-control.md`; `netlist.md` lists every part, pad and net.

## The board as laid out

**Not ready to order.** The layout is unfinished (5 connections are still open, see below; KiCad's check shows no error), so there are no manufacturing files: the
folder `fab/` was taken out of the repository because the files in it came from a board with open connections. `layout_main.py fab`
refuses to write anything while KiCad's design-rule check shows any unconnected item or any error. The board is not ready to order until
`fab/` exists again.

**What is uncertain.** This is a first prototype spin, and several things in it are judgement or estimate, not
checked against hardware. The charger's power stage follows TI's Figure 8-21 in its order; the first 10 uF on SYS and PMID sit about
3.2 mm from their pins. Since stage 3 the two switch nodes reach the inductor through pours on the inner layer In2 (0.5 oz copper) at
least 5.4 mm wide, which IPC-2221 puts at about 20 C rise at a 3 A input (the 2 mm strips of stage 2 were about 100 C); where each pour
leaves the IC it is narrower for 1.4 to 1.8 mm (2.05 mm wide for SW2), and under the IC each node has two 0.45/0.2 vias (about 19 C at
1.5 A each by the same estimate). The switch-node copper grew to about 154 mm2 (SW1) and 60 mm2 (SW2); the switching noise has not been
seen. Since stage 4 (six layers) the motor rail to the two west drivers runs as a strip inside the In4 ground plane, round the
supervisor and clear of the charger and the regulators (3.1 mm at its narrowest, 0.5 oz: about 20 C at 2 A by IPC-2221), and VBUS down
the right side is a 6.2 mm strip there too (about 16 C at 3 A). Vias of other nets pass through both strips (30 in VMOT's, 7 in VBUS's):
across VMOT's strip they leave 2.4 mm of copper at the worst (about 30 C at 2 A by the same estimate, over about one via's width;
`NOTES.md`, "Layout, stage 4"). The regulator rails are drawn at
their class width (0.8 mm) with necks of 0.2 mm only at pads; `check` lists every neck, two are longer than 1 mm (1.52 mm between U10's
pins 8 and 10 round its no-connect pin 9, 1.40 mm at R3); +3V3_AON has about 41 mm of 0.8 mm track on the inner layers,
which IPC-2221 would put far over 20 C at the class's 2 A but which carries the supervisor's and sensors' few hundred mA (not measured). The mated height of the fan plug (about 11 mm) and the way its two wires run
past J17 and J19 are estimates from JST's catalogue, not a real plug. The XT30's polarity (J3 pad 2 = PACK+) rests on KiCad's footprint
silkscreen; AMASS's drawing of the XT30PW-M shows no "+" or "-" and no pin numbers, so it must be checked on the real part and on the
pack lead (bring-up step 3). Q1 (the ship FET) uses TI's recommended land pattern with its four small pads narrowed from 0.50 to
0.45 mm (stage 4), so gate and source pads are 0.20 mm apart; the leads are 0.28 to 0.40 mm wide. Two test pads (PACK+, BAT) are
underneath. CHG_INT leaves the charger by a tented via under the package. Several decoupling and power-stage capacitors sit 3 to 6.6 mm
from their pins (the check lists 16 over 3 mm, among them C9 6.4 mm and C10 4.6 mm at the charger). The long list of hand-fitted parts
follows `../BOM.md`'s stock check, which may be out of date. Rotations in the placement file are KiCad's and must be checked in JLCPCB's
preview. The thermal paths of the charger and the three motor drivers (underneath, into In1 and In4 through vias) were not
calculated. The 6-layer stackup is the one JLCPCB's impedance page lists as "No requirement" (no stackup chosen); that the order form
gives exactly this build when nothing is chosen was not checked.

**The board is not finished: 5 signal connections are still open, and KiCad's check reports 5 unconnected items and 0 errors. It must
not be ordered as it is.** Every part is placed and all six copper layers are drawn. The open connections (`NOTES.md`, "Open connections
(stage 5)", gives pads and coordinates):

- `ENC_R_B`, the right encoder's B signal: from pin 57 of the supervisor U12 to the resistor R61.
- `MUX7_SCL`, a clock line of the sensor multiplexer: from pin 20 of the multiplexer U9 to the test pad TP16.
- `MUX_RST`, the multiplexer's reset: from pin 33 of U12 to a routed track.
- `SWDIO`, the programming line: from pin 2 of the Tag-Connect J16 to pin 45 of U12.
- `V5_BST`, the bootstrap pin of the 5 V regulator: from pin 6 of U15 to the resistor R109.

Stage 4 (`NOTES.md`, "Layout, stage 4") went to six copper layers, moved the motor rail and the VBUS strip into a second ground plane
(In4) so that In2 and In3 are free for signals, and routed again (stage 3 on four layers ended with 62 open items and 1 error; stage 4
ended with 10 open and 0 errors). Stage 5 closed five of those ten by hand. What is open and what to try next is in `NOTES.md`.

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
- **Parts:** 84 footprints on top (connectors, fuse holders, the supervisor, the regulators, test pads), 184 underneath (the charger, the
  three motor drivers, the monitor, most passives), and the 4 holes. Tallest underneath 3.2 mm (L2); tallest on top the fan plug, about 11 mm mated.
- **Rules** (JLCPCB multilayer capabilities, in `layouts/default/default.kicad_pro` and `.kicad_dru`, written by `layout_main.py place`):
  tracks 0.1 mm minimum (signals 0.2, power classes 0.5 to 2.0 mm outside the power ICs' courtyards), clearance 0.1 mm board minimum,
  0.15 mm signals, 0.2 mm power classes; vias 0.45/0.2, 0.6/0.3 mm; plated holes 0.3 mm from copper on the inner layers (stage 4);
  copper 0.3 mm from every edge; silkscreen text 1.0 mm.
- **Result (stage 5, from `layout_main.py check`):** 3322 track segments (F.Cu 751, In2.Cu 711, In3.Cu 461, B.Cu 1399), 725 vias (512 of
  0.6/0.3 mm, 213 of 0.45/0.2 mm), 50 zones (four are rule areas round the PACK+ and BAT sense taps); no track on In1 or In4. KiCad's DRC
  (`--severity-all`): 5 unconnected items; 0 errors; warnings: 102 silk overlap, 55 silk over copper, 2 silk to edge, 8 dangling vias
  (stubs of connections still open), 2 footprints that differ from their library copy. Narrowest track 0.1 mm (signals).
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

To route by hand in KiCad: open the board, route with the interactive router, save, then `python3 layout_main.py adopt` (writes the
copper into `layout_routed.json`; refused if a footprint or net changed), `route`, `check`. Without `adopt` the next `route` draws the
board again from the stored files and the hand work is lost (`NOTES.md`, "Hand routing in KiCad and `adopt`").

### How to order (JLCPCB)

Only once `fab/` exists (it is written by `layout_main.py fab`, which refuses while the DRC shows an unconnected item or an error); until
then the board must not be ordered. The steps below describe the files that `fab` writes.

1. PCB: upload `fab/main-gerber.zip`. 6 layers, 1.6 mm, FR-4, ENIG, 1 oz outer / 0.5 oz inner, no stackup chosen (JLCPCB's
   "No requirement" build, `NOTES.md` "Layout, stage 4"; check that the order form shows those layer thicknesses), layer order from
   the file names: F_Cu (1), In1_Cu (2, ground), In2_Cu (3), In3_Cu (4), In4_Cu (5, ground with the VMOT and VBUS strips), B_Cu (6).
   The drill files and the coordinates use the robot's origin (X = 0, Y = 0),
   which lies outside the board; the Gerbers and the placement file use the same origin.
2. Assembly: "Standard PCBA", both sides. BOM `fab/main-bom.csv`, placement `fab/main-cpl.csv` (both sides, KiCad's rotations unchanged).
   In the placement preview check the rotation of every part listed in `fab/rotation-check.txt` (polarised parts and parts with more than
   two pads); correct them there.
3. Fit by hand the parts of `fab/hand-fitted.csv` (next section). The three 5 A fuses (Littelfuse 0451005.MRL) go into XF1, XF2, XF3 by hand.

### Fitted by hand

`fab/hand-fitted.csv` lists them with the reason; they are not in the BOM and placement files. Through hole (soldered by hand after the assembly): J2, J5 and J17 (JST PH side entry),
J3 (XT30 pack connector), J18 (JST VH side entry, fan power), J19 (JST XH, fan signal). Pads only: J16 (Tag-Connect TC2030, no part), the
test pads TP1 to TP24. Flagged in `../BOM.md` as out of stock (OUT) or not found (?): BUZZER1 (Murata PKLCS1212, OUT); C13, C14, C15, C25,
C26 (Samsung CL31A106KBHNNNE 10 uF 50 V 1206, OUT); C16, C24, C27, C71, C72, C74 (Samsung CL05B104KB54PNC 100 nF 0402, OUT); D1 (TI TVS2200,
OUT); D4, D9, D10 (TI ESD2CAN24, ?); J8, J11, J12, J13 (JST BM04B-SRSS-TB, OUT); LED1 (Everlight green LED, ?); R3 (Vishay TNPW 31.2 k 0.1 %, ?);
R17, R18 (10 ohm, OUT); R114 (270 k, OUT); U3 (TI INA228, ?); U5, U6, U7 (TI DRV8231A, ?); U10 (ST LSM6DSV, LGA-14, ?); U13 (TI SN74LVC1G17, OUT).
Several of these (the LGA gyro U10, the VSSOP INA228 U3, the PowerPAD drivers, the WSON TVS) need hot air or a stencil to fit by hand.

At the time of the order, check these numbers in JLCPCB's parts list again: several were out of stock or missing in the lookup of `../BOM.md`
(2026-12-03); any that is in stock then can go back into the assembly (remove it from `layout_fab.py`'s list by updating `../BOM.md`).

### Bring-up order

With a meter and a current-limited bench supply, before the pack is connected:

1. Look at the board under a lens: solder bridges on U2 (0.4 mm QFN), U12 (LQFP-64), U10 (LGA), the USB-C receptacle J1.
2. Fuses out. With the meter (resistance), each rail to GND: PACK+, BAT, VSYS, VBUS_RAW, VBUS, VMOT, VFAN, +3V3_AON, +5V_VIS, +3V3_SNS.
   None may read near 0 ohm (the capacitors charge, so the reading climbs). PACK+ to BAT across the shunt R20 reads about 0 ohm (5 mohm).
3. Check the XT30's polarity against the pack lead with the meter before anything else (pad 2 = PACK+, pad 1 = GND; UNVERIFIED against
   AMASS's drawing, see `parts/parts.ato`).
4. Bench supply at 11 V, current limit 50 mA, into the XT30 (PACK+ / GND), fuses still out. The charger and the always-on regulator start:
   +3V3_AON at TP1 3.3 V (3.30 V nominal), the current a few mA. VSYS at TP14 close to the supply (the ship FET is on with no firmware,
   `charger.ato`). Nothing may get warm.
5. Raise the limit to 200 mA. Program the supervisor through the Tag-Connect J16; check its current.
6. Fit XF3 (fan) and XF2 (motors) one at a time with the limit at 300 mA and the leads unplugged: VFAN and VMOT appear, the current does
   not jump.
7. USB-C: a 5 V supply at 0.5 A limit on the receptacle (or a USB-C cable from a supply), XF1 fitted: VBUS at TP13 5 V, the charger's
   STAT light; with the 11 V supply still on BAT side, the input current stays under the hardware limit of about 0.35 A.
8. Only then the pack, through the pack board and its 15 A fuse.
