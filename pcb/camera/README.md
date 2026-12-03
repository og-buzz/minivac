# pcb/camera: the camera board

One of the three boards of the robot vacuum: a small carrier for the vision processor, at the robot's front window. It is written in atopile 0.15.9 and built into a KiCad 9 board.
The decision that created it, and the spec of the other blocks, are in `../board/SPEC.md` ("Three boards"); the way atopile behaves in this project is in `../board/NOTES.md`.
The circuit is carved from the main board's `vision_fan.ato`, unchanged except as listed below; the fan connection and the second-button connector stay on the main board.

## What is on it (17 parts and two mounting holes)

- U1: Seeed XIAO ESP32S3 Sense, soldered flat on its castellated pads (hand-made footprint, `parts/XIAO-ESP32-S3-Sense-SMD.kicad_mod`). Pads 7 and 8 are the serial pair, 14 is the 5 V
  supply, 13/18/24/25 are ground, every other pad is open (`XIAO_..._NC`); the 3V3 pad is an output and stays open.
- Supply: D1 (SS14 Schottky, anode on `+5V_VIS`, cathode on the module's 5 V pad `XIAO_5V`) and C1, C2 (22 uF, 1206), C3 (100 nF) at that pad.
- Camera light: Q1 (AO3400A, on when `CAM_LED` is high), R2 gate resistor 100 ohm, R1 gate pull-down 100 k, R3..R5 three 100 ohm in parallel from `+5V_VIS` to the LED anode
  (`CAM_LED_A`), J2 (JST S2B-PH-K-S, pin 1 anode, pin 2 cathode = Q1's drain `CAM_LED_K`) for the white LED on its own lead (its place depends on the robot's front, not settled).
- J1: the lead to the main board, JST BM05B-SRSS-TB (SH, 1.00 mm, 5 pins, top entry).
- TP1..TP4: test pads on `+5V_VIS`, `GND`, `VIS_MOD_RX`, `VIS_MOD_TX`. H1, H2: M3 holes.

Not here by design: the 4.7 kohm series resistors in the two serial lines and the 100 k pull-down on the main board's receive line (they protect the supervisor and limit the current into this
board when it is unpowered; they are on the MAIN board). Nothing was added at this end of the lead (no ESD array, no clamp): the lead is a few centimetres inside the robot; the module's I/O
has no 3.3 V rail on this board to reference steering diodes to (its 3V3 pad is an output); a 24 V ESD part like the main board's ESD2CAN24 does not clamp a 3.3 V pin; the serial lines
already have the main board's 4.7 k, and the light's gate already has its 100 ohm and 100 k. Revisit if the lead gets longer or leaves the body.

## The lead (J1 to the main board), 5 wires

| J1 pin | net | direction | main board side |
|---|---|---|---|
| 1 | `+5V_VIS` | supply to the camera board | switched 5 V rail |
| 2 | `GND` | | ground |
| 3 | `VIS_MOD_RX` | into the module (its pad 8, D7 / GPIO44 / U0RXD) | the supervisor's transmit `VIS_TX`, through the main board's 4.7 k |
| 4 | `VIS_MOD_TX` | out of the module (its pad 7, D6 / GPIO43 / U0TXD) | the supervisor's receive `VIS_RX`, through the main board's 4.7 k, with its 100 k pull-down |
| 5 | `CAM_LED` | into the light's gate | the supervisor's `CAM_LED` (on when high, off when floating) |

The two shell tabs (MP) of J1 are tied to GND, as in the sensing block. Pin 1 current: 0.4 A peak module + 65 mA light, under the connector's 1 A per contact.

## Rebuild

    ato build                    # twice after adding nets; netlist and board in layouts/default/
    python3 outline_rect.py      # the provisional rectangle; places and locks the module and the holes
    python3 place_new.py         # parks the other footprints (--repark redoes it); prints the courtyard-area figure
    python3 readback.py          # writes netlist.md

(`ato` and a KiCad 9 Python with `pcbnew` must be on the path.) A build with the network blocked works: `HTTPS_PROXY=http://127.0.0.1:9 HTTP_PROXY=http://127.0.0.1:9 ato build`.
Picture: `kicad-cli pcb export svg --layers Edge.Cuts,F.Cu,F.CrtYd,F.SilkS,F.Fab,Dwgs.User --page-size-mode 2 --exclude-drawing-sheet -o outline.svg layouts/default/default.kicad_pcb`,
then `inkscape outline.svg -o outline.png -w 1400` (`outline.png` in this folder).

## Provisional

- The outline: a plain 30 x 26 mm rectangle with two M3 holes (3.5 and 27.0 mm from the left edge, 2.5 mm from the top edge), at (100, 100) on the sheet. The real outline and the board's
  position will come from the robot's body (the front is not settled): change the numbers at the top of `outline_rect.py`. The module is placed with its USB-C end at the left edge (its shell,
  which protrudes 1.80 mm beyond the module's edge, is flush with the board edge) and locked, so a cable can be plugged in for programming; the antenna-connector end (right) is kept clear
  of parts (the module's 5 mm antenna-cable bend circle is a keep-out for `place_new.py`).
- The parts are a holding area, not a layout: the module takes 451 mm2 of the 780 mm2; the footprints' courtyards add up to 750 mm2 = 96 % of the board's area, so 11 footprints sit on
  the board and 8 (the two connectors, TP4 and five resistors) in rows behind its bottom edge. A real layout will use both sides or a larger board.
- Height needed (top side, measured from the board's underside): Seeed gives 15.0 mm (+/-0.3) for the module with its camera expansion board fitted (datasheet section 7.1, Tables 7-2 and 7-10;
  the bare module is 5.0 +/-0.2 mm). Add the board (1.6 mm, assumed) and the solder (about 0.1 mm, assumed): 16.7 mm nominal, 17.0 mm worst case. The tallest other part is the
  light connector J2 at about 8.5 mm. With the camera moved to a ribbon, the expansion board's own height is not given by Seeed.

## Unverified

- The 4.7 k into an unpowered module: neither the ESP32-S3 datasheet nor Seeed's gives a pin clamp-current limit; the design rule used (at most 1 mA, 0.68 mA worst case) is the main board's.
- Light: no LED chosen (VF 2.8 to 3.4 V assumed); a shorted LED lead overloads the three resistors as long as `CAM_LED` stays high. 22 uF X5R at the DC bias not checked.
- The footprint of D1 (pad 1 = cathode, from the supplier's part file) and the pin map of J1 (`JST_SH_BM05B` stock footprint, pads 1..5 in order) were not checked against a drawing.
- The module's footprint licence (below), the supplier footprints' licences (`parts/README.md`), and the heights above.
- Nothing has been routed or built. DRC shows only silkscreen warnings and the unconnected items of a netlist without tracks.

## The module footprint

`parts/XIAO-ESP32-S3-Sense-SMD.kicad_mod` is written by `gen_xiao_fp.py` from Seeed Studio's own footprint `XIAO-ESP32-S3-SMD` (`New_XIAO_Series_Footprints.zip`: pad geometry, datasheet
section 7.4, Table 7-4), with courtyard, silk, fab outline and the antenna-end drawing added. Seeed's schematic states the licence of that footprint as CC BY-SA 4.0 (as reported by the
author of the main board's vision block): treat the file and its derivative as CC BY-SA 4.0 (attribution: Seeed Studio, share-alike) until the licence is confirmed with the maker.
See `parts/README.md` for the other parts' sources.
