# pcb/pack: the pack board

One of three boards of the robot vacuum (see `../board/SPEC.md`, "Three boards"). It sits at the three 18650 cells round the fan and holds the
battery protector, so the pack is protected by itself, lead included. It is written in atopile 0.15.9 and built into KiCad 9.
48 footprints, 29 nets: the protector block (`protector.ato`, TI BQ7791501, two CSD17581Q5A, 4 mohm sense resistor, cell filters, balancing),
a holder (XF1) for a 15 A mini blade fuse in the positive output, eight solder pads and six test pads, and two M3 holes. No microcontroller, no thermistor connector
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

Current path. Positive line: `B+` pad, `PACK+`, holder XF1 with the blade fuse (F1 in the text below), `OUT+` pad (nothing else). Negative line: `OUT-` pad, CHG MOSFET Q1, DSG MOSFET Q2,
4 mohm sense resistor R14, `PACK-`, `B-` pad. The protector's own supply (RVDD, RHIB) hangs on `PACK+` before the fuse.

## The pack fuse: a mini blade fuse in a Keystone 3549-2 holder (changed 2026-12-03)

Until 2026-12-03 this was a soldered Littelfuse 0451015.MRL (NANO2 451 series, 15 A, very fast acting, 65 V, LCSC C44480). It is now a holder that a person can
pull the fuse out of and push a new one into without a soldering iron.

**What to buy as the replacement fuse: a 15 A "mini" (ATM / MINI / APM) automotive blade fuse, 32 V, blue, 10.9 x 3.8 mm body, 16.3 mm over the blades**
(the standard size sold in every car-parts shop; Littelfuse MINI 0297015.WXNV, LCSC C151095, is the one the figures below are from; Bussmann ATM-15 is the same size and rating).
Not the "low-profile mini" (APS) and not the "standard" (ATO/ATC) size: the holder takes only the mini blade.

**Holder:** Keystone Electronics 3549-2 (LCSC C3206081), a through-hole holder for one mini blade fuse with HORIZONTAL entry (the fuse lies flat, parallel to the board):
body 17.8 x 10.0 mm, **5.8 mm high** (so the board plus fuse stand about 5.8 mm tall; UNVERIFIED that the 3.8 mm thick fuse stays below the body's top edge), UL current rating
20 A at 500 V AC, contacts brass with tin plate, insulator nylon 6/6, -50 to +145 C. Source: Keystone Electronics catalog M65, page 42, "Mini automotive fuse clips and holders",
Cat. No. 3549-2 (the page the LCSC datasheet link serves). It is the lowest holder found (the vertical-entry mini holders, Keystone 3568 and 3588, put the 16.3 mm fuse
upright: about 7.4 mm of holder plus the fuse's body, over 16 mm in all). Keystone's drawing gives the holder rating, the outline and the mounting detail, no contact resistance (UNVERIFIED how much the two contacts add;
a few milliohm would be 15 to 30 mV at 5 A). Stock at LCSC on 2026-12-03: 12 (the part service listed it as 0): a thin supply; alternatives are in `NOTES.md`.
Pin to net: the two contacts are clips, each one stamping with two legs: clip A = pins 1 and 4 (x = -3.75 mm) = `PACK+` (before the fuse), clip B = pins 2 and 3 (x = +3.75 mm) = `OUT+`.
Polarity does not matter. Designator `XF1` (bare holder). Both clips are bare metal: the clip on the cell side is live at pack voltage (up to 12.6 V) whenever the pack is connected, so take the fuse out only with
the cells disconnected or very carefully, with insulated tweezers, never bridging the clips.

**Footprint:** drawn from Keystone's mounting detail, not the supplier's. The supplier's footprint had four holes in the same 7.5 x 10.3 mm pattern but its body outline and 3D model were turned 90 degrees against
the pads (10 mm wide outline, legs 10.3 mm apart across it), and holes of 2.0 and 1.3 mm. The drawing: clips 7.5 mm apart across the 10.0 mm width, the two legs of each clip 10.2 mm apart along the 17.8 mm length,
holes 1.93 mm (wide leg, pads 1 and 2, pad 2.7 mm) and 1.17 mm (narrow leg, pads 3 and 4, pad 2.0 mm). The body outline (silk, 10.0 x 17.8 mm) is centred on the legs (UNVERIFIED: the drawing does not
dimension the offset; it looks symmetric) and which end the fuse enters from is not known. The supplier's 3D model was dropped (orientation unchecked).
A mini blade fuse is 10.9 mm wide, so it overhangs the 10.0 mm body by about 0.45 mm each side: keep 1 mm clear beside the holder.

**Fuse: Littelfuse MINI 297 series, 0297015.WXNV** (15 A, blue, 32 VDC). Figures from the one-page Littelfuse datasheet "MINI Blade Fuses Rated 32V" (the copy hosted by LCSC; it carries no revision date; its dimension drawing
gives 10.9 mm wide, 3.8 mm thick, 8.8 + 7.5 = 16.3 mm high, blades 2.8 mm wide):
interrupting rating 1000 A at 32 VDC; opening time (min / max) at 110 % of rating 360000 s / -, at 135 % 0.75 s / 60 s, at 200 % 0.15 s / 5 s, at 350 % 0.08 s / 0.5 s, at 600 % 0.03 s / 0.1 s;
15 A part: cold resistance 4.58 mohm, typical voltage drop 98 mV (UNVERIFIED at what current: presumably the rating), I2t 270 A2s (at what time is not stated);
temperature rerating curve falling from about 110 % at -40 C to about 80 % at +125 C (read off the graph, approximate).
- **5 A continuous with margin:** 33 % of 15 A; the fuse does not open below 110 % (16.5 A, at least 100 h). Cold drop 5 A x 4.58 mohm = 23 mV, 0.11 W; if the 98 mV is the drop at 15 A (6.5 mohm warm),
  about 33 mV and 0.16 W at 5 A. Even at the rerated 80 % of 15 A (12 A at 125 C) 5 A is far under.
- **Must not open in the protector's trips:** 18 A is 120 % of the rating, between the 110 % row (100 h) and the 135 % row (0.75 s minimum), so the opening time at 18 A is more than 0.75 s; the trip lasts 0.2 s.
  The energy, 18 A squared x 0.2 s = 65 A2s, is 24 % of 270 A2s. The 30 A / 1 ms trip is 0.9 A2s, 0.3 % of 270 A2s. Repeated trips in a row heat the fuse and are not analysed.
- **Opens on a hard short if the MOSFETs fail:** opening time at 18 A: not below 0.75 s (more than that, as above; no maximum is given between 110 % and 135 %, the 135 % row ends at 60 s);
  at 30 A (200 %) 0.15 s to 5 s (about 1 s typical from the curve, UNVERIFIED); at 50 A (333 %, between the 200 % and 350 % rows) about 0.1 s to 0.5 s (the 15 A curve read at 50 A: about 0.2 s, approximate);
  at 100 A (667 %, assumed cell short) 0.03 s to 0.1 s. Interrupting rating 1000 A at 32 VDC against a pack of at most 12.6 V (3 cells, a few ten A to some hundred A): enough.
- **Not as fast as the 0451015.MRL it replaces** (that one opened in about 0.1 s at 50 A by its graph): a hard short now lasts up to 0.5 s at 50 A instead of 0.1 s; the cells and the lead take that (the protector clears a
  true short in about 1 ms before the fuse matters).
- The fuse's 32 V rating is above the 12.6 V of the pack; the old 65 V is not needed.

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
- The parking: 45 footprints inside the rectangle, 3 (R3, R10 and the fuse holder XF1, whose courtyard is 10.5 x 18.3 mm) outside in a row behind it; courtyards sum to 778 mm2 = 70.5 % of the board's area (623 mm2 = 56.5 % with the soldered fuse: the holder costs 155 mm2 more, and the rectangle has no room left for it in the loose parking). This is a holding area, not a layout; it is not known that the board routes in 46 x 24 mm.
- Wire pad footprints are stock KiCad (`SolderWire-1sqmm` for 18 AWG, hole 1.75 mm; `SolderWire-0.15sqmm` for the sense wires, hole 0.7 mm), not checked against the real wire.
- The pad labels are the footprints' Value text on F.SilkS, set by `outline_rect.py`; the reference texts of the pads are hidden. The parked board's silk overlaps (77 silk warnings) are not tidied.

Unverified:
- Everything in `protector.ato`'s comments marked UNVERIFIED is still so. The protector's circuit is unchanged from the main board's, except that its two connectors became pads (nets identical).
- The blade fuse's voltage drop when warm, the curve readings (30 A and 50 A) above, the holder's contact resistance and the 3D fit of the fuse in it, and heating from repeated trips.
- The parts other than the IC and the MOSFETs were not checked against manufacturer datasheets (value, tolerance and rating are the supplier's description line).
- No copper has been routed: 77 unconnected items in DRC are the unrouted nets. Current-carrying widths (5 A on `PACK-`, `OUT-`, the FETs, the fuse, the pads) are for the layout stage.
