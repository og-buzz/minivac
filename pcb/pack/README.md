# pcb/pack: the pack board

One of three boards of the robot vacuum (see `../board/SPEC.md`, "Three boards"). It sits at the three 18650 cells round the fan and holds the
battery protector, so the pack is protected by itself, lead included. It is written in atopile 0.15.9 and built into KiCad 9.
48 footprints, 29 nets: the protector block (`protector.ato`, TI BQ7791501, two CSD17581Q5A, 4 mohm sense resistor, cell filters, balancing),
a 15 A fuse in the positive output, eight solder pads and six test pads, and two M3 holes. No microcontroller, no thermistor connector
(the thermistor goes straight to the main board).
The board is a netlist with a holding area of footprints, not a layout.

## How it joins the cells and the main board

| Pad (silk) | Net | Wire | Goes to |
|---|---|---|---|
| `B+` | `PACK+` | 18 AWG, 5 A | top of the cell stack (the + tab of the top cell) |
| `B-` | `PACK-` | 18 AWG, 5 A | bottom of the cell stack (the - tab of the bottom cell) |
| `S+` | `PACK+_SNS` | thin | its own wire from the + tab of the top cell (no load current) |
| `C2` | `CELL2` | thin | junction of the top and middle cells |
| `C1` | `CELL1` | thin | junction of the middle and bottom cells |
| `S-` | `PACK-_SNS` | thin | its own wire from the - tab of the bottom cell (no load current) |
| `OUT+` | `OUT+` (`PACK+` after the fuse) | 18 AWG, 5 A | lead to the main board, ends in an XT30 (the XT30 is on the lead) |
| `OUT-` | `OUT-` (the protector's switched negative = the main board's `GND`) | 18 AWG, 5 A | same lead |

Sense order is that of a three-cell balance lead, lowest first: `S-`, `C1`, `C2`, `S+`. Check the polarity of the lead's XT30 with a meter before plugging in.
Test pads: `PACK+`, `PACK-`, `OUT+`, `OUT-`, and the two MOSFET gates (`PROT_DSG_G`, `PROT_CHG_G`).

Current path. Positive line: `B+` pad, `PACK+`, fuse F1, `OUT+` pad (nothing else). Negative line: `OUT-` pad, CHG MOSFET Q1, DSG MOSFET Q2,
4 mohm sense resistor R14, `PACK-`, `B-` pad. The protector's own supply (RVDD, RHIB) hangs on `PACK+` before the fuse.

## The pack fuse: Littelfuse 0451015.MRL (LCSC C44480)

NANO2 451 series, 2410 (6.1 x 2.69 mm), 15 A, 65 V. Figures from the 451/453 datasheet (Littelfuse, revised 12/19/13, "Electrical Specifications by Item"):
max voltage 65 V (the pack is 8..14 V; the requirement was 24 V DC), interrupting rating 300 A at 24 VDC (50 A at 65 V AC/DC), nominal cold resistance 0.0037 ohm
(measured at 10 % of rated current, 25 C), nominal melting I2t 97.82 A2s (calculated at 8 ms), opening time at 200 % of rating 20 s maximum (12..15 A parts), at 100 % 4 hours minimum;
the datasheet's continuous derating is 25 % (11 A) on top of the temperature curve. The datasheet gives no voltage drop; from the resistance: 5 A x 3.7 mohm = 18.5 mV, 0.09 W
(cold; it rises as the fuse warms, UNVERIFIED how much).
Against the protector's highest trip (18 A for 0.2 s): 18 A squared x 0.2 s = 64.8 A2s, which is 66 % of the 8 ms I2t figure, so I2t alone is no comfort. But the
I2t figure is valid for pulses of a few ms; at 0.2 s the average time-current curve applies. Reading the plotted 15 A curve (approximate, read off the graph): at 18 A (120 % of the rating) the curve
has not opened within the 100 s the plot covers (its 100 s asymptote is about 25 A). So 0.2 s at 18 A is a tiny fraction of the opening time, and the protector's trips are
survived. A hard short is cleared by the protector in about 1 ms (SCD 0.96 ms, 24..36 A); the fuse, if the protector fails, opens in about 0.1 s at about 50 A (graph) and interrupts up to 300 A at 24 V.
Not slow: this is a very fast-acting part, and no 15 A slow-blow SMD fuse was found that does better. The Littelfuse slow-blow 452/454 series is listed up to 12 A only (the 2008 datasheet
copy read here goes to 5 A); a 1206 time-lag 15 A (Schurter UST 3413.0330.22, 65 A2s, listed as discontinued) has less I2t than needed. What the "slow" requirement is for (riding through the
0.2 s trips) is met by the curve, not by the part's class. Repeated trips in a row heat the fuse and are not covered. The datasheet copy was read from a distributor mirror, not from the manufacturer's site.

## Rebuild

    export PATH="$HOME/.local/bin:$PATH"
    ato build                    # offline works: every part is a ready-made component in parts/ (HTTPS_PROXY=http://127.0.0.1:9 ato build was tested)
    python3 outline_rect.py      # rectangle on Edge.Cuts, holes h1 h2 placed and locked, pad labels, aux origin
    python3 place_new.py         # parks footprints still at atopile's drop position; prints the courtyard area against the board area
    python3 readback.py          # netlist.md from the board

`outline.svg` / `outline.png`: `kicad-cli pcb export svg --layers Edge.Cuts,F.Cu,F.CrtYd,F.SilkS,Dwgs.User --mode-single --page-size-mode 2 --exclude-drawing-sheet -o outline.svg layouts/default/default.kicad_pcb`, then `inkscape outline.svg -o outline.png -w 1600 -b white`.
`ato build` may add a few new footprints at its drop position: run `outline_rect.py` and `place_new.py` again (both can be repeated). How atopile behaves here: `NOTES.md`, which points to `../board/NOTES.md`.

## Status

Provisional:
- The outline: a rectangle 46 x 24 mm, 1 mm corner radius, two M3 holes 3.5 mm in from opposite corners (area 1103 mm2). The real outline comes from the robot's body later; `outline_rect.py` is to be replaced then.
- The parking: 46 footprints inside the rectangle, 2 (R3, R10) outside in a row behind it; courtyards sum to 623 mm2 = 56.5 % of the board's area. This is a holding area, not a layout; it is not known that the board routes in 46 x 24 mm.
- Wire pad footprints are stock KiCad (`SolderWire-1sqmm` for 18 AWG, hole 1.75 mm; `SolderWire-0.15sqmm` for the sense wires, hole 0.7 mm), not checked against the real wire.
- The pad labels are the footprints' Value text on F.SilkS, set by `outline_rect.py`; the reference texts of the pads are hidden. The parked board's silk overlaps (77 silk warnings) are not tidied.

Unverified:
- Everything in `protector.ato`'s comments marked UNVERIFIED is still so. The protector's circuit is unchanged from the main board's, except that its two connectors became pads (nets identical).
- The fuse's voltage drop when warm, the curve reading above, and heating from repeated trips.
- The parts other than the IC and the MOSFETs were not checked against manufacturer datasheets (value, tolerance and rating are the supplier's description line).
- No copper has been routed: 77 unconnected items in DRC are the unrouted nets. Current-carrying widths (5 A on `PACK-`, `OUT-`, the FETs, the fuse, the pads) are for the layout stage.
