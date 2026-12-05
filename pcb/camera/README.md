# pcb/camera: the camera board

One of the three boards of the robot vacuum: a small carrier for the vision processor, at the robot's front window. It is written in atopile 0.15.9 and built into a KiCad 9 board.
The decision that created it, and the spec of the other blocks, are in `../board/SPEC.md` ("Three boards"); the way atopile behaves in this project is in `../board/NOTES.md`.
The circuit is carved from the main board's `vision_fan.ato`, unchanged except as listed below; the fan connection and the second-button connector stay on the main board.

**Status (2026-12-05):** laid out and routed by script (`layout_camera.py`): 30.0 x 26.0 mm, two copper layers, 1.6 mm, parts on both sides. KiCad's design-rule check shows
0 unconnected items and 0 errors; the order files are in `fab/`. Not ordered, not built: the outline and the holes are still provisional and the list under "Before ordering" is open.
Pictures: `layout_top.png` (top copper, silkscreen, part outlines), `layout_bottom.png` (bottom copper and parts, seen from the top, not mirrored), `layout_3d.png` (KiCad's 3D view of
the bare board: the part models are not in the repository).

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

## The layout

Sizes and places in mm from the outline's top-left corner, y down, seen from the top (`layout_camera.py` holds every number).

- **Size: 30.0 x 26.0 mm**, the provisional rectangle unchanged. The module's courtyard with its USB-C shell is 23.35 x 19.5 mm; the strip of 6 mm above it and the strip of 7 mm
  to its right hold everything that must be on top, and the ten small parts went underneath, so the board did not have to grow. It cannot shrink either: the light connector J2
  (6.25 mm wide) needs the right strip and the lead connector J1 the top strip.
- **Top (7 parts, 2 holes):** the module U1 with its USB-C shell flush with the left edge; in the top strip, from the left: hole H1 (3.5, 2.5), the lead connector J1 (top entry,
  pins 1 to 5 from the left, 0.41 mm from the top edge), the four test pads in a 2 x 2 block (`5V` and `0V` left, `RX` and `TX` right, labelled on the silkscreen), and in the
  top-right corner the light connector J2, whose plug goes in from the top edge (its outline is 0.30 mm inside the edge). Hole H2 moved from the top-right corner to (26.6, 12.0),
  at the right edge below J2, to make room for J2 (changed in `outline_rect.py`).
- **Bottom (10 parts):** D1, C1, C2, C3 under the module's supply corner (pad centres 3.6 to 6.4 mm from the centre of the module's 5 V pad 14 in the board plane, joined to it by
  two 0.8 mm vias right below the pad); R3, R4, R5 under J1; R1, R2, Q1 under the test pads. Nothing but the two pins of J2 comes through the board.
- **Antenna end** (right): no part on top inside the footprint's 5 mm cable circle round the U.FL connector, and no copper pour inside it on either layer. This is an **assumption**:
  Seeed states no copper keep-out for the module (it has no antenna of its own; the antenna is on a cable), only the 5 mm cable bend clearance and "away from ... large copper areas"
  for the antenna itself. One net crosses the circle: `VIS_MOD_TX` to the module's pad 7 (a bottom-layer track, a via under the module and 1.6 mm of top-layer track to the pad).
- **Copper:** ground pour on both layers (top 415 mm2, bottom 492 mm2, kept 3.2 mm from the hole centres), 63 track segments, 19 vias, all tented. Widths: `+5V_VIS`, `CAM_LED_A`,
  `CAM_LED_K` 0.5 mm, `XIAO_5V` 0.6 and 0.8 mm, signals 0.25 mm, ground stubs 0.3 mm. Each pin of J1 drops to a via in a row between the connector and the module; the light's
  anode runs along the top edge on the bottom layer to J2. The bottom pour joins its pads without thermal spokes, the top pour with spokes (the module's and J1's ground pads may be
  soldered by hand). Eight vias lie under the module (two 5 V, one `VIS_MOD_RX`, one `VIS_MOD_TX`, four ground): they are covered by solder mask.
- **Fiducials** (since 2026-12-05; PCBWay's assembly machines read them): three 1.0 mm copper dots with a 2.0 mm solder-mask opening on each side, drawn by `layout_camera.py` (table `FIDUCIALS`), measured by its `check`. Top: `FID1` (26.5, 17.0), `FID2` (28.0, 21.0), `FID3` (26.5, 24.5) mm from the outline's top-left corner, in the free strip at the lower right (2.0 mm wide: the module covers the rest of the top), so the three stand in a narrow triangle (1.5 mm wide, 7.5 mm high), not an L. Bottom: `FID4` (2.5, 18.0), `FID5` (2.5, 24.0), `FID6` (6.0, 24.0), an L at the lower left. They are footprints without a net, excluded from the BOM and the placement files, in the ground pour with a rule area that keeps the pour 1.05 mm from each centre. Measured on the finished board: copper (pads, tracks, vias) 2.88 mm or more from every centre, pour 1.05 mm or more, part outlines and silkscreen 1.56 mm or more, edge 1.50 mm or more, the antenna circle 1.44 mm or more clear of the opening, the screw-head circle (3.2 mm radius) 1.80 mm or more clear.
- **Design rules:** PCBWay's 1 oz two-layer figures (`../PCBWAY.md`): track 0.127 mm, space 0.152 mm, annular ring 0.15 mm, drill 0.30 mm, written by `layout_camera.py` into `layouts/default/default.kicad_pro` and `default.kicad_dru`. The net classes keep 0.2 mm clearance and 0.25 mm tracks, so the layout is held to more than PCBWay asks.

DRC (`kicad-cli pcb drc --severity-all`, 2026-12-05, after the fiducials): **0 unconnected items, 0 errors, 42 warnings**:
- 38 `silk_overlap`: 34 are a footprint's own silk closer than 0.15 mm to its own pads (the test pads' squares 16, J2 6, C3 8, D1 4: drawn so in the footprints, the maker clips silk
  from pads); 4 are each test pad's label touching that pad's own silk square. KiCad's report names the wrong copy of a footprint for these (see `../pack/NOTES.md`);
  `layout_camera.py check` measures the silk itself.
- 2 `silk_over_copper`: J2's own silk lines over its own two pins.
- 2 `text_height`: the module footprint's `USB` and `ANT` texts are 0.8 mm high (rule 1.0 mm). Left; change `gen_xiao_fp.py` if the maker objects.
- Not flagged by KiCad, found by `check`: J2's silk outline and the module's pin-1 mark come within 0.3 mm of the board edge.

`layout_camera.py check` also finds: no overlap of part outlines on either side (through-hole pins counted on both), every part inside the board (the module's courtyard margin passes
the left edge by 0.24 mm, as intended: the USB-C shell ends at the edge), the test pads all on the top side, and the track widths above.

## Rebuild

    export PATH="$HOME/.local/bin:$PATH"
    ato build                          # offline works: HTTPS_PROXY=http://127.0.0.1:9 HTTP_PROXY=http://127.0.0.1:9 ato build   (twice after adding nets)
    python3 outline_rect.py            # the provisional rectangle; places and locks the module and the two holes
    python3 layout_camera.py all       # = place (rules, sides, places, labels, aux origin), route (all copper, pours filled), check (DRC and the checks above)
    python3 readback.py                # writes netlist.md
    python3 layout_camera.py pictures  # layout_top.png, layout_bottom.png, layout_3d.png (needs inkscape)
    python3 layout_camera.py fab       # fab/: refuses while the DRC shows an unconnected item or an error

(`ato`, `kicad-cli` and a KiCad 9 Python with `pcbnew` must be on the path.) Every place, track, via and pour is a line in the tables at the top of `layout_camera.py`; `route`
removes all copper and draws it again, so a track drawn by hand is lost. A track point is a coordinate or a pad name (`"D1.2"`); `place` stops if a pad is not where the `EXPECT`
table says (a mirrored part turned the wrong way). Tested 2026-12-04: `ato build` over the finished board, then `outline_rect.py` and `layout_camera.py all`, gives the same board
(a build empties the labels, resets the auxiliary origin and drops the locks, and keeps the copper, the places and the sides); the same order from the parked board as it was committed before the layout gives it too, with the same DRC counts,
and `netlist.md` is unchanged by the layout. `place_new.py` is not needed any more (its `--repark` would undo the layout): if the netlist gains a footprint, `layout_camera.py` stops and
names it; give it a place in `PLACE` and its tracks there.

## How to order (PCBWay)

The board house is PCBWay. `fab/pcbway/` is written by `layout_camera.py fab` (through `../pcbway_fab.py`): `camera-gerber.zip` (the same files as `fab/camera-gerber.zip`), `camera-bom.csv` (13 parts on 9 lines: maker, maker part number, description, package, type, LCSC number for reference, "PCBWay to fit", "Previously hand-fitted") and `camera-centroid.csv` (13 rows: 3 on top, 10 underneath). PCBWay's figures and the places where this board falls short are in `../PCBWAY.md`.

- Board: upload `fab/pcbway/camera-gerber.zip`. 2 layers, FR-4, 1.6 mm, 1 oz outer copper, any finish, tented vias, size 30 x 26 mm. `fab/gerber/` holds the same files for review (they carry KiCad's date, so each `fab` run changes them a little). No place is reserved for an order number.
- Assembly: both sides: **10 parts underneath** (C1 to C3, D1, Q1, R1 to R5) and **3 on top** (J1, J2, U1). Upload `fab/pcbway/camera-bom.csv` and `fab/pcbway/camera-centroid.csv` (KiCad's rotations unchanged, written 0 to 360, origin at the outline's top-left corner like the Gerbers, bottom-side parts not mirrored). PCBWay's pages give no origin or rotation convention: **confirm the rotation of every bottom-side part and of the polarised ones (D1, Q1, J1) in PCBWay's own placement review.**
- **Previously hand-fitted** (JLCPCB did not place them): the module U1 (the Seeed XIAO ESP32S3 Sense, soldered flat on its pads; not an LCSC part, no real maker part number: the product name is used) and the light connector J2 (JST PH, through hole). Both are in the BOM marked so: strike U1 to solder the module yourself, or let PCBWay source it at quote time; J2 needs their through-hole service.
- **Size and panel: PCBWay makes the panel from the single-board files; nothing more is uploaded.** 30 x 26 mm is under PCBWay's 50 x 100 mm minimum for machine assembly, and PCBWay's pages say they panelise a single board for free (sources and what could not be confirmed: `../PCBWAY.md`, "Panels"). Steps on the order form:
  1. Upload `fab/pcbway/camera-gerber.zip` (the single board, not a panel) and enter 30 x 26 mm.
  2. Board type: choose "Panel by PCBWay" (the form also offers "Single pieces" and "Panel by Customer"; the assembly line needs a panel). Leave the break-away rails on: for assembly orders PCBWay adds two.
  3. In the remarks write: "Assembly panel by PCBWay from the single board (under 50 x 100 mm), parts on both sides. Please separate with tab routing and stamp holes, tab gap 2 mm (not under 1.6 mm), not V-cut. Put the tabs on the right edge, and on the bottom edge only between x 22 and 30 mm: the top edge carries the connectors J1 and J2, the left edge the module's USB-C shell and the bottom edge the module's pads (0.76 mm from it, up to x 21 mm). Rails with three fiducials (1.0 mm, 2.0 mm mask opening) and 2 mm tooling holes on both sides. The board has its own three fiducials on each side. Send the panel drawing for approval before production."
  4. Approve PCBWay's panel drawing: rail width (5 mm is their stated minimum for the edge), tab places, the board's orientation (the placement file is for the single board; PCBWay applies the panel offsets, and bottom-side rotations are to be confirmed in their review).
  Parts near the edge, against PCBWay's figures (component body to edge at least 0.5 mm, to a V-cut 0.5 to 1.0 mm, pad to a V-cut 0.3 mm; hole to V-cut edge 1.0 mm): J2 (through hole, the plug enters from the top edge) is 0.32 mm from the top edge (fab box), under 0.5 mm; J1's outline is 0.46 mm from the top edge (body 1.10 mm, pads 0.95 mm); the module's outline is flush with the left edge by design (USB-C shell) and its pads are 0.76 mm from the bottom edge; H1 is 0.9 mm from the top edge (hole wall), under the 1.0 mm for a V-cut; test pads TP2 and TP4 are 0.85 mm. Nothing else is within 1.0 mm of the bottom or right edge. This is why the remark asks for tab routing, on the right edge first.
- The JLCPCB set (`fab/camera-gerber.zip`, `fab/camera-bom.csv`, `fab/camera-cpl.csv`) is still written and works as before (U1 and J2 by hand).

## Before ordering (everything here is unverified)

- **PCBWay's figures:** the board meets PCBWay's 1 oz two-layer figures (tracks 0.25 mm and over, spacing 0.2 mm and over by the net classes against their 0.152 mm, vias 0.6 / 0.3 and 0.8 / 0.4 mm, ring 0.15 mm exactly, which is their minimum, drill 0.3 mm, their preferred size); it has three fiducials on each side. What remains is the assembly size (panel, above): PCBWay's route for it was read on their pages and not tried on the order form, and whether they want the fiducials at 1.7 or 2.0 mm opening is not settled (`../PCBWAY.md`).
- **Rotations and sides in the centroid file:** confirm in PCBWay's placement review (see "How to order").
- **The outline and the holes are not from the robot's body:** a plain 30 x 26 mm rectangle, M3 holes at (3.5, 2.5) and (26.6, 12.0), chosen to fit the parts. The robot's front is not
  settled; change the numbers at the top of `outline_rect.py` (and `W`, `H` and the tables in `layout_camera.py`), then run the order above again.
- **Room under the board:** ten parts sit underneath, the tallest are D1 (SMA) and C1, C2 (1206); their heights are not in the repository (no part models), and J2's two pins stick
  through. The mount must leave room there. Above the board the module with its camera needs 15.0 mm (Seeed, with the expansion board), 16.7 mm nominal from the board's underside
  (board 1.6 mm and solder about 0.1 mm assumed); J2 is about 8.5 mm tall.
- **D1's footprint** (pad 1 = cathode, from the supplier's part file) and **J1's** (`JST_SH_BM05B` stock footprint, pads 1 to 5 in order) were not checked against a drawing.
  **J2's** was not either: the layout assumes that the plug enters at the footprint's far side from the pins (the supplier footprint's outline runs 6.2 mm to one side of the pin row
  and 1.4 mm to the other, the same shape as KiCad's stock `JST_PH_S2B-PH-K` footprint turned half round; D1's pad 1 is at the same end as in KiCad's stock `D_SMA`). Those two
  comparisons are with other footprints, not with the makers' drawings.
- **No LED is chosen** for the light (VF 2.8 to 3.4 V assumed); a shorted LED lead overloads the three resistors as long as `CAM_LED` stays high. 22 uF X5R at the DC bias not checked.
- **The antenna end:** the no-pour circle is an assumption (see "The layout"); Seeed gives no figure. The module's underside over the board's copper and vias was not checked against
  Seeed's drawing of the module's bottom (Table 7-8 names a bottom keep-out of 13.21 x 8.24 mm; what it means for a carrier was not read here): the vias there are under solder mask.
- **Stock:** the figures in `../BOM.md` are JLCPCB's and LCSC's of the day they were read (C3, YAGEO CC0603KRX7R9BB104, C14663, showed 4,200); PCBWay's quote shows its own.
- The 4.7 k into an unpowered module: neither the ESP32-S3 datasheet nor Seeed's gives a pin clamp-current limit; the design rule used (at most 1 mA, 0.68 mA worst case) is the main board's.
- The module's footprint licence (below) and the supplier footprints' licences (`parts/README.md`).
- Nothing has been built or measured.

## The module footprint

`parts/XIAO-ESP32-S3-Sense-SMD.kicad_mod` is written by `gen_xiao_fp.py` from Seeed Studio's own footprint `XIAO-ESP32-S3-SMD` (`New_XIAO_Series_Footprints.zip`: pad geometry, datasheet
section 7.4, Table 7-4), with courtyard, silk, fab outline and the antenna-end drawing added. Seeed's schematic states the licence of that footprint as CC BY-SA 4.0 (as reported by the
author of the main board's vision block): treat the file and its derivative as CC BY-SA 4.0 (attribution: Seeed Studio, share-alike) until the licence is confirmed with the maker.
See `parts/README.md` for the other parts' sources.
