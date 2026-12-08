# DRIVES board (the board over the drive motors; cable version)

Trial split of the main board: see `../SPLIT.md` (partition, cable joins, feasibility). Placed and routed on 4 layers; not
ordered.

- `main.ato` (module `App`): the motor drive block (instance `mot`) and the cable connectors J22 (seam A, power cable from
  POWER: VMOT, GND) and J23 (seam B, flat cable to CONTROL), holes and fiducials.
- `motor_drive.ato`: the module of `../board/motor_drive.ato` without the motor fuse (now on POWER) and without the encoder
  lines' series resistors and clamps (now on CONTROL, `../control/encoder_clamps.ato`), and with a fourth channel for a side
  brush (`SideBrushChannel`, `ch_s`, `j_side`; may be left unfitted); everything else unchanged.
- `parts/`: copies of the part folders used (sources in `../board/parts/README.md`), `parts.ato`, `cable_parts.ato`
  (Micro-Fit and IDC box headers, hand-made), `UNI_ROYAL_0603WAF2941T5E/` (hand-made, the side brush's 2.94 kohm).
- `layout_drives.py`: places every part (engine `../control/splitlib.py`), outline, holes, fiducials, the two inner planes,
  PCBWay rules and the net classes, then draws all copper (engine `../control/splitroute.py`), checks, DRC, a report on the
  planes and the power vias, pictures.
- `layout_routed.json`: the stored routing (the autorouter's tracks and vias, board-local mm, one record per line); the script
  draws it again on every run, so no autorouter is needed to rebuild the board.
- Pictures, each seen from the top: `layout_drives.png` (F.Cu tracks, vias, pads; the pour left out),
  `layout_drives_bottom.png` (B.Cu tracks and vias; the pour left out), `layout_drives_in1.png` (In1 ground as filled) and
  `layout_drives_in2.png` (In2 VMOT as filled).

## Running

Build offline as in `../board/NOTES.md`, then:

    python3 layout_drives.py                    # place, draw the copper, checks, DRC, plane and power-via report,
                                                # pictures; exit 1 on a DRC error or an unconnected item
    python3 layout_drives.py autoroute DIR      # Freerouting (offline wrapper only) on a copy in DIR, outside the repository,
                                                # -> layout_routed.json; then run the line above
    python3 layout_drives.py autoroute DIR --reuse   # read DIR's session file again, no router run
    python3 layout_drives.py adopt              # after routing by hand in KiCad: store the board file's copper in
                                                # layout_routed.json (refused if a part is not where the script puts it)
    python3 layout_drives.py planes             # only the plane and power-via report of the board file as it stands

`python3 layout_drives.py --trial --size 75x46` still tries another outline (placement only) and leaves the board file alone.
Outline 71 x 44 mm, to be ordered "Panel by PCBWay" (`../SPLIT.md`, section 4). Then `python3 ../control/split_equiv.py`.

Two runs give the same copper, fills and part places (checked item by item); the board file's item order and the order of the
net classes in `default.kicad_pro` change from run to run (KiCad writes them so), not their content.

## Copper (state of 2026-12-06)

Four layers, 1.6 mm, 1 oz outer copper, stackup 0.11 / 1.13 / 0.11 mm as written into the board file (which of PCBWay's 4-layer builds is made is not confirmed, see `../PCBWAY.md`) (`../PCBWAY.md` lists inner copper from 1 oz for 4 to
10 layers; the planes are the only inner copper, so the weight changes nothing here). 4 layers since 2026-12-06, so that the
motor drivers have an unbroken ground plane; it was 2 layers with 35 jumps through the bottom ground plane before.

- F.Cu: the parts, signals and all eight motor outputs (642 mm of track other than ground and VMOT), a ground pour over its
  free room;
- In1.Cu: solid ground plane, no track at all;
- In2.Cu: the VMOT plane (the motor supply from J22 to the four drivers and the four bulk capacitors), no track;
- B.Cu: signals (418 mm of track), a ground pour over its free room.

F.Cu signals have the In1 ground next to them, B.Cu signals the In2 VMOT plane (decoupled to ground at every driver and bulk
capacitor). Drawn in this order:

1. by script (`route_table()` in `layout_drives.py`), locked:
   - each DRV8231A's ground (`driver_ground()`): pin 7 joined to the thermal pad, a 1.0 mm neck from the pad out through both
     package ends (between the pin rows) to three 0.6 / 0.3 mm vias at each end, 1.5 mm apart: six ground vias per driver.
     No via in the thermal pad: PCBWay's standard keeps via copper 0.152 mm from every pad, and a via in a pad needs resin
     fill and a cap (`../PCBWAY.md`);
   - VMOT at each driver (`vmot_tables()`): 1.0 mm stubs from the VM pin (5) to its 0.1 uF and 10 uF, and three 0.8 / 0.4 mm
     vias into the In2 plane, 1.7 mm or more apart so that their anti-pads in the In1 ground do not merge;
   - each 100 uF bulk capacitor: two 1.0 / 0.5 mm VMOT vias (2.0 mm apart) in front of its VMOT pad and two 0.8 / 0.4 mm
     ground vias (1.8 mm apart) in front of its ground pad, each with a stub into the pad;
   - the decoupling capacitors' ground: the 0.1 uF of U5, U18 and U7 by a 0.6 mm track to the nearest via at the driver's
     package end; U6's 0.1 uF and the four 10 uF to a 0.6 / 0.3 mm via of their own beside the pad;
   - J22's VMOT and ground pins are through-hole pins: they go straight into the In2 and In1 planes (thermal spokes,
     0.5 mm, four per pin, two pins each), with no via.
2. the stored routes (Freerouting 2.6.0 through the offline wrapper: the inner layers cost 1000 times the outer ones per mm, B.Cu
   1.5 times F.Cu; via cost 40, optimizer on; the motor outputs and VMOT held to F.Cu). Its first strategy left 5 motor-output
   connections unrouted (the crossing pairs at J6, J7 and J27); its fallback strategy routed everything, the optimizer ran
   5 passes; 3.4 minutes in all. The `source` line of `layout_routed.json` has the whole command;
3. ground pours on F.Cu and B.Cu, and ground stitching vias on a 5 mm grid wherever a via fits inside the ground copper of both
   outer layers (CONTROL uses 2.5 mm; here each ground via is also a 1.2 mm hole in the In2 VMOT plane, and F.Cu's pour has the In1 ground
   0.11 mm under it; B.Cu's nearest plane is In2 VMOT).

The planes' thermal relief gap is 0.3 mm (KiCad's default 0.5 mm, which `splitlib.py` leaves, merged J23's ground-pin reliefs
with the anti-pads of the neighbouring pins into 7 x 5 mm holes in the In1 ground). It is set in `layout_drives.py`, which wraps
the engine's `build()`; the shared engine now also gives through-hole ground pins thermal reliefs in the outer pours (2026-12-08).

Net classes (clearance 0.2 mm on the power classes, PCBWay's 0.152 mm elsewhere); temperature rise by IPC-2221, outer layer,
1 oz, for the narrowest track:

| Class | Nets | Track | Via | Current | Rise |
|---|---|---|---|---|---|
| VMOT | VMOT | 1.0 mm (the stubs at the drivers) | 0.8 / 0.4 at the drivers, 1.0 / 0.5 at the bulk capacitors | the In2 plane carries the 2.3 A worst total (three bridges at 0.65 A, side brush 0.33 A); a stub carries one bridge, 0.65 A; 5 A fuse on POWER | 0.5 C; 53 C at 5 A (a failed driver, until the fuse opens) |
| Motor | MOT_L/B/S/R_A/B | 0.6 mm | none: all on F.Cu | 0.65 A, each bridge's current limit (0.33 A side brush) | 1.2 C |
| Ground | GND | 0.4 mm (the drivers' necks 1.0 mm) | 0.6 / 0.3 (bulk capacitors 0.8 / 0.4) | the router's ties from ground pads to the plane | - |
| Rail | +3V3_AON, +3V3_ENC_L/R, ENC_L_SW, ENC_R_SW | 0.3 mm | 0.6 / 0.3 | 0.2 A, both encoder switches at their 100 mA limit (22 mA in use) | 0.3 C |
| Default | the rest (signals, readings) | 0.2 mm | 0.6 / 0.3 | milliamps | - |

Vias where the motor supply changes layer, with the current shared equally (IPC-2221 for the barrel with the inner-layer
constant, the conservative one; the barrel plating taken as 20 um, inside PCBWay's stated 18 to 25 um range (no average given; 18 um gives 0.74 A per via, 20 um 0.8 A, 25 um 0.95 A at 10 C; `../PCBWAY.md`). One via carries for a 10 C rise about 0.80 A (0.3 mm hole), 0.97 A (0.4 mm), 1.14 A (0.5 mm):

| Place | Vias | Current | Per via | Rise |
|---|---|---|---|---|
| each driver's VM pin with its 0.1 uF and 10 uF (U6, U5, U7; U18) | 3 x 0.8 / 0.4 | 0.65 A (U18 0.33 A); 5 A if the driver fails | 0.22 A (0.11 A); 1.67 A | under 1 C; 34 C until the fuse opens |
| each bulk capacitor's VMOT pad (C49, C44, C92, C67) | 2 x 1.0 / 0.5 | ripple current not computed; one bridge's 0.65 A taken as the bound | 0.33 A | 1 C |
| J22 pins 1, 2 (VMOT in) | through-hole pins, 1.02 mm holes | 2.3 A | 1.15 A per pin, 0.29 A per spoke | not computed (spokes 0.5 mm wide across a 0.3 mm gap) |
| motor outputs | none: no motor output changes layer | | | |

Ground at the drivers: six 0.6 / 0.3 vias each (0.11 A per via at 0.65 A), plus the F.Cu pour, which is solid on the thermal
pads and pins.

Results of `python3 layout_drives.py`:

- 158 pad-to-pad connections in 40 nets, all routed: DRC 0 unconnected items, 0 errors, 8 warnings, all from the placement
  and there before any copper was drawn: `silk_overlap` 4 (C41's and J23's silkscreen) and `silk_over_copper` 4 (J5's
  silkscreen under its pads' mask openings; the board house clips it);
- 629 track segments (F.Cu 506, B.Cu 123, none on In1 or In2), 172 vias: 112 ground (24 at the drivers, 13 at the
  capacitors, 54 stitching, 21 the router's ties), 20 VMOT (12 at the drivers, 8 at the bulk capacitors), 40 signal vias of
  0.6 / 0.3 mm (the router's);
- In1 ground: one piece, 2628 mm2, 84 % of the board. Openings over 2 mm across: the single anti-pads of J23's 21 signal pins
  (2.3 mm, a web of 0.24 mm of copper between neighbours) and of J22's two VMOT pins (2.1 mm) and its plastic peg (3.5 mm);
  merged openings: J5's and J27's two motor pins each (2.0 x 4.1 mm; 2.0 mm pitch), two MOT_L_IN1 vias (1.2 x 2.4 mm at
  (20.7, 19.8)), two MOT_VREF vias (2.4 x 1.4 mm at (24.7, 20.1)), an ENC_R_A_CN via beside a VMOT via (2.1 x 2.0 mm at
  (60.0, 26.0));
- In2 VMOT: one piece, 2526 mm2, 81 % of the board; the same pin openings, the same two pairs of signal vias, a stitching via
  beside U18's left-end ground vias (2.0 x 2.7 mm at (37.9, 22.2)) and a router's ground via beside an ENC_R_A_CN via
  (1.2 x 2.5 mm at (54.4, 31.2));
- tracks over a gap of 1 mm or more in the plane beside them (F.Cu over In1, B.Cu over In2; the track's own pin and via
  anti-pads left out): none;
- decoupling: for each capacitor pad, the nearest via joined to it by track is 1.2 to 2.1 mm from the pad centre, on both
  nets;
- placement checks 0 problems (unchanged: no part was moved for the 4-layer version); `python3 ../control/split_equiv.py`
  prints RESULT: equal (the netlist is unchanged).

Ground and the motor return: the In1 plane is one piece under the whole board. Each driver's ground goes down at the driver
(six vias), the capacitors' through their own vias, and J22's ground pins are through-hole pins in the plane, so the motor
current returns to J22 through In1 (and the outer pours) with nothing cut across its path. J23's five ground pins (the logic
return to CONTROL) are in the same plane further right.

Checked by the script on every run: placement checks (outline, holes, overlaps, edge, as before), every track at least its
class's width, the IPC-2221 rise of each design current, no track on In1 (the engine's "jumps" on the plane layer) or In2, the
pieces, copper share and openings of both planes, the gap crossings, the vias at every VMOT place and at each driver's
ground with their current per via, the motor outputs' layers and vias, the capacitors' nearest vias, KiCad's DRC with PCBWay's
rules (`layouts/default/default.kicad_dru`).

## Open

- Stackup: the layout script writes a 4-layer table (0.11 / 1.13 / 0.11 mm, 35 um copper) into the board file, from one of
  PCBWay's two published 1.6 mm 4-layer builds; which build PCBWay makes is unconfirmed (`../PCBWAY.md`). Nothing here
  depends on impedance.
- Via plating: 20 um assumed for the current figures above; PCBWay states 18 to 25 um (`../PCBWAY.md`), no average.
- The bulk capacitors' ripple current was not computed (one bridge's 0.65 A taken as the bound per capacitor).
- The bulk capacitors' vias lie 1.25 mm inward from their pads, under the capacitor's body; whether PCBWay tents vias by
  default was not read.
- Placement: the moves suggested for the 2-layer version (the VREF divider R62, R63 nearer J23 pin 11, R59 beside J7, the VREF
  capacitors on the drivers' input sides) were not made: with two signal layers they were not needed to route, and R59 stays
  in the front right corner with an 18 mm +3V3_ENC_R and ENC_R_B_CN run.
- IPROPI parts of two channels (measured 2026-12-08, not moved): the search left them away from pin 1. Side brush U18: its
  RIPROPI R121 is 8.6 mm from pin 1 (14.3 mm of track and two vias, the B.Cu part under the MOT_S_B output with In1 and In2
  between), the 10 k R120 6.4 mm; both sit 0.5 to 0.6 mm from MOT_S_B's 0.6 mm track on top; MOT_S_IPROPI is 21.8 mm in
  all. Left wheel U6: RIPROPI R47 is at the pin (3.3 mm, 5.2 mm of track), but the net runs on to the filter's 10 k R46
  beside J23 (13.9 mm from the pin), 21.3 mm in all, so the long run is the IPROPI node that the driver's current
  regulation reads instead of the ISNS line behind the 10 k. Wanted, as U5 and U7 have it: RIPROPI and the 10 k at pin 1,
  the 10 nF (C93, C45) at J23 where the reading leaves. Not done: right of U18 there are 1.8 mm between its box and R50,
  R51 (channel R) for a 2.0 mm part box, beside U6's pin 1 sits a MOT_L_IN2 via, and either move means routing several
  stored nets again (Freerouting or by hand and `adopt`). Minor: the node is held at 1.5 and 2.94 kohm, the runs are
  over the solid In1 plane, no motor copper would change.
- Unverified as before: the DRV8231A's overcurrent trip, the side-brush motor's stall current (motor not chosen), the PH
  connectors' contact rating, the current mirror's error at 0.3 A.
- Hand-soldering: since 2026-12-08 the through-hole ground pins of J22 and J23 have thermal reliefs in both outer pours
  (0.3 mm gap, four 0.5 mm spokes, the engine's default); where a relief would be starved the pour is kept off the pin
  and In1 carries it (J23 pin 3 on B.Cu). Not yet soldered on a real board.
