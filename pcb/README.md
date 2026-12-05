# pcb: main board of the Minivac

This repository holds three KiCad 9 boards of the electronics (decided 2026-12-03, `board/SPEC.md` "Three boards"), because on ONE board the parts covered about 66 % of both sides before routing:

| Board | Folder | Holds | Joined to the main board by |
|---|---|---|---|
| Main board (this folder's `board/`) | `pcb/board/` | the XT30 pack input, pack monitor, charger and power path, USB-C charge input, the always-on 3.3 V regulator and the switched 5 V regulator, supervisor, motor drivers, sensing, fan connections, second-button connector, and the one 5-pin connector of the camera lead | |
| Pack board | `pcb/pack/` | pack protector, pack fuse, cell tabs and taps (written by another agent: see that folder) | a 2-wire lead ending in an XT30: `PACK+` and the protector's switched negative, which is this board's `GND` |
| Camera board | `pcb/camera/` | the XIAO ESP32S3 Sense vision processor, its supply diode and decoupling, the camera-light switch (written by another agent: see that folder) | a 5-wire lead (JST SH, 5 pins): `+5V_VIS`, `GND`, `VIS_MOD_RX`, `VIS_MOD_TX`, `CAM_LED_OUT` |

The rest of this file and everything in `board/` is about the MAIN board: `board/layouts/default/default.kicad_pcb`. The parts and nets come from an atopile project (`board/`), the mechanical
outline, the four mounting holes, the two holes round the lid bosses and the keep-out markings come from the mechanical CAD (`../cad/layout.py`) through `outline.py`.
The main board holds 272 footprints (the four holes included): 82 on top, 186 underneath, with 21 test pads. Every part is placed inside the outline, and the board has six copper layers, all drawn and routed (`board/layout_main.py`, `board/NOTES.md` "Layout, stage 6" and "Review fixes"): KiCad's design-rule check shows 0 unconnected items and 0 errors, and `board/fab/` holds the manufacturing files (a JLCPCB set, and a PCBWay set in `board/fab/pcbway/`). To get there, layout stage 6 moved one supervisor pin (`MUX_RST`, pin 33 to pin 55) and took out the two test pads of the I2C switch's spare channel 7, and the review fixes (2026-12-05) switched the motor current reference from a supervisor pin, wired the three current-limited switches' fault outputs to the supervisor, protected the thermistor lead and added ground vias at the charger and the 3.3 V regulator; 130 vias sit on pads, so the board must be ordered with filled and capped vias (`board/README.md`, "How to order (PCBWay)", lists what is still to check before an order).
The thermistor goes from the middle cell straight to the main board (it belongs to the charger).
There is no schematic: atopile writes parts and nets straight into the board. `board/netlist.md` lists every part's pads and every net, generated from the board.

Read in this order: `board/SPEC.md` (what the power side and the control side must do, the nets, the decisions taken, the pack's harness, what the firmware must do),
`board/REVIEW-power.md` (the independent check against the manufacturers' datasheets and what was changed after it), `board/NOTES.md` (how the toolchain behaves).
The pack board is laid out and has manufacturing files (`pack/fab/`, PCBWay set in `pack/fab/pcbway/`); so is the camera board (`camera/fab/`, PCBWay set in `camera/fab/pcbway/`; 30 x 26 mm, two layers, parts on both sides, KiCad's check at 0 unconnected items and 0 errors; its outline and holes are provisional, see `camera/README.md` "Before ordering"). Nothing here has been built or bench-tested.

## Files

- `outline.py`: loads the board, redraws the outline (Edge.Cuts, with the two holes round the lid bosses) and the markings (`Dwgs.User`, `Cmts.User`), puts the four mounting holes at their places (locked), sets the auxiliary origin.
  Touches nothing else (footprints, tracks and zones stay).
- `board/`: the atopile project. `board/NOTES.md` is the working reference (how atopile behaves here, traps, picked parts). `board/parts/README.md` says where the part files come from and their licences.
- `board/layouts/default/default.kicad_pcb`: the board. `default.kicad_pro` (minimal project file) and `fp-lib-table` sit next to it, so KiCad opens it as a project.
- `board/layout_main.py` with `layout_route.py`, `layout_finish.py` and `layout_fab.py`: the layout (stackup, design rules, placement of every footprint on both sides, all copper, checks, pictures, manufacturing files); see `board/NOTES.md` "Layout" and `board/README.md`. The pictures in `board/` (`layout_top.png`, `layout_bottom.png`, `copper_1_top.png` to `copper_6_bottom.png`, `render_top.png`, `render_bottom.png`) show the board as it is now.
- `board/place_new.py`: moves freshly added footprints from atopile's drop position (y = 0, off the board) into rows inside the outline at the rear edge, and what does not fit into rows behind the rear edge, outside the outline.
  Prints how many are inside and outside and the sum of the courtyard areas as a percentage of the board's area (connectors and parts over 4 mm tall listed apart). Not a layout; never moves a footprint that was placed by hand.
- `pcbway_fab.py`: writes the PCBWay set (Gerber zip copy, BOM with maker and maker part number, centroid file) for any of the three boards; called by `board/layout_fab.py`, `pack/fab_pack.py` and `camera/layout_camera.py fab`, so a re-run of those reproduces the files.
- `PCBWAY.md`: PCBWay's published figures with their sources, the three boards measured against them (every mismatch with coordinates), and what could not be established.
- `board/outline.svg`, `outline.png`: picture of the board (outline, markings, footprints).

## Panels (pack and camera boards)

Both small boards are under PCBWay's 50 x 100 mm minimum for machine assembly. The route chosen (2026-12-05): upload the single board and choose "Panel by PCBWay" on the order form, with a remark asking for tab routing and a panel drawing for approval; PCBWay's own pages say they panelise a single board for free and add two break-away rails to assembly orders. No panel Gerber set is written. Each board carries its own fiducials (pack: three on the top side; camera: three on each side), written by `pack/layout_pack.py` and `camera/layout_camera.py` and left out of the parts lists and placement files. The steps are in each board's README ("How to order"); the pages, the figures and what could not be confirmed are in `PCBWAY.md` ("Panels").

## Regenerate

    export PATH="$HOME/.local/bin:$PATH"
    cd pcb/board
    ato build                    # parts and nets into the board; works offline (every part is stored in board/parts/)
    python3 ../outline.py        # outline, markings, holes, aux origin  (after EVERY build: a build resets the aux origin)
    python3 layout_main.py place # 6-layer stackup (stage 4), rules, every footprint's side and place (see board/NOTES.md "Layout")
    python3 layout_main.py check # placement checks and DRC; `pictures` redraws layout_top.png and layout_bottom.png
    python3 readback.py          # rewrites board/netlist.md from the board
    # place_new.py only parks footprints; since the layout it is not used (its --repark would undo the layout)

`outline.py` prints each assertion (rear edge against the fan scroll, wing against the cell trays, outline against `R_UP_IN`, every lid and board boss against the copper, the mounting holes against every edge) and the board area. It stops with a message when the board file or one of the holes h1...h4 is missing (run `ato build` first).
It finds its own drawings again through their UUIDs, listed in the board's title-block comment 9 (survives `ato build`), removes them and draws them anew,
so it can be run any number of times, before or after a build. Drawings you add by hand are left alone, as long as they are not put into a named group (`ato build` deletes group members).
Tested (before the outline grew): build, outline, build, outline, build, outline gave the same footprint positions, drawing count and Edge.Cuts bounding box each time.

To redo the picture (from `pcb/board`):

    kicad-cli pcb export svg --layers Edge.Cuts,Dwgs.User,Cmts.User,F.Cu,F.CrtYd,F.SilkS --mode-single --page-size-mode 2 \
        --exclude-drawing-sheet -o outline.svg layouts/default/default.kicad_pcb
    inkscape outline.svg -o outline.png -w 1600 -b white

## Coordinate mapping

Robot frame: X forward, Y left, Z up, origin on the centre line (as in `cad/layout.py`), millimetres.
The board is viewed from above with the robot's front at the top of the screen:

    kicad_x = 150.0 - Y_robot
    kicad_y = 150.0 - X_robot        (KiCad's y axis points down)

`to_kicad(x, y)` in `outline.py` does this and is used for everything.
The board's auxiliary origin is set (by `outline.py`) at the robot origin (X = 0, Y = 0), which is outside the board, 33 mm behind the rear edge of the centre section.
A labelled cross on `Cmts.User` also marks it.

## Numbers used

From `cad/layout.py` (by name): `PCB_BOSS` (hole centres (40, +-32) and (72, +-22)), `PCB_BOSS_Z1` (59.6, underside of the board),
`Z_INLET` (53.6, deck top), `Z_FANTOP` (73.5, lid underside), `R_UP_IN` (83.4), `LID_BOSS_D` and `LID_BOSS_EDGE` (lid bosses at (50, +-50)),
`INSERT_BOSS_D` (8.4, boss round each mounting hole), `THIN` and `tray_rects()` (cell trays), `lid_bosses()`, `FAN_C` and `scroll_out()` (fan scroll wall), `WIRE_X0/X1/Y0/Y1` (deck wire slots),
`JACK_A` (325 degrees).

Board-only constants at the top of `outline.py`:

- Board thickness: 1.6 is atopile's stackup; `outline.py` does not set it. The text on `Cmts.User` says 1.6.
- Rear edge of the centre section at X = 33.0 for |Y| <= 44.8 (`HALF_W`). The fan scroll's front-most point is at X = 30.8, so the gap is 2.2 on the centre line and at least 2.17 everywhere along the edge (asserted: at least 2.0).
- Wings (new, `WING_X` = 39.0): at |Y| = 44.8 the edge steps forward to X = 39.0 and runs outward along X = 39.0 to the front arc (at |Y| = 72.6). The wing's rear edge is 3.5 mm ahead of the front walls of the cell trays A and B
  (`tray_rects()`: inner front X = 34.3, wall `THIN` = 1.2, so the wall's front face is at X = 35.5; asserted: at least 3.0).
- Front edge: arc of radius `R_UP_IN` - 1.0 = 82.4 about the origin, from one wing round the front to the other, with the camera notch. The outline stays 1.0 inside `R_UP_IN` (asserted).
- Camera notch: X >= 75.5 and |Y| <= 6.0 removed. The camera module (X 76.5...83, |Y| <= 4, Z 60...68) sits in it.
  The arc is therefore two pieces, each running from a wing's rear edge (X = 39.0, |Y| = 72.6) to the notch wall (at X = 82.18, |Y| = 6). The board's largest X is 82.18, not 82.4.
- Boss holes: every point of `LID_BOSS_EDGE` that falls inside the outline gets a round hole through the board on Edge.Cuts, radius `LID_BOSS_D` / 2 + 1.0 = 5.2: the lid bosses at (50, +-50). The other six lid bosses (`lid_bosses()`) lie behind the rear edge, at least 7.3 mm from it.
  Asserted: every lid boss has such a hole or stays at least 1.0 from the copper area (outline minus holes); every board boss (`PCB_BOSS`) carries a mounting hole.
- Holes: footprint `MountingHole_3.2mm_M3` (stock KiCad, copied to `board/parts/`), non-plated, declared as h1...h4 in `board/main.ato` (so that `ato build` keeps them), H1 (40, 32), H2 (40, -32), H3 (72, 22), H4 (72, -22). Locked, references hidden.
  Each is at least 7.0 from the nearest edge, the edges of the boss holes included (asserted: at least 3.5).
- Vertical: 6.0 mm under the board (board underside Z 59.6 down to the deck top Z 53.6) and 12.3 mm above it (board top Z 61.2 up to the lid underside Z 73.5).
  Both are written as text on `Cmts.User`.

Board area: 4772.7 mm2 (47.7 cm2): the outer outline is 4942.6 mm2 (49.4 cm2) and the two boss holes (radius 5.2) take 169.8 mm2 (SPEC.md expected about 49 cm2 without counting the holes). `outline.py` prints it (computed from the outline: polygon plus the circular segments of the arcs, minus the two boss holes).

The window sizes in the front wall and the jack hole (camera window dia 9, distance-sensor window 10 wide centred Y = -20, jack hole dia 8.2, centre Z 63) are taken from `cad/SPEC.md`, because `layout.py` has no names for them. `outline.py` holds them as constants.

## Markings (information only, not copper rules)

On `Dwgs.User`: the two deck wire slots (X 55...61, |Y| 22...36); a cross at the fan motor's wire notch (X = 30.8, Y = 0, behind the rear edge); the charge-jack axis (radial line and hole circle); the camera window and distance-sensor window on the front edge; the four boss circles (dia 8.4) labelled "no parts on underside"; a cross and the text "needs a boss here" on each wing (on `Cmts.User`, see below).
On `Cmts.User`: the two clearances, the board thickness and the robot origin cross.

The charge jack axis at 325 degrees (-35 degrees) now meets the curved front edge, at X = 67.5, Y = -47.3 (the arc spans 4.2 to 61.8 degrees either side of the centre line since the wings were added): a cross and a label mark the point on `Dwgs.User`, with the jack hole circle (dia 8.2, centre at `R_UP_IN`).

The wings have no support beyond the four existing mounting holes. Each wing carries a cross and the text "needs a boss here" on `Cmts.User`, at (46, +-62): a boss must be added to the Top or the Base there (cad), or the wing is a cantilever.
The lid bosses at (50, +-50) pass through the board in the holes drawn round them; they do not support it.

## Not decided

- Whether and when to order: the board house is PCBWay (decided 2026-12-05; `PCBWAY.md` says what its pages give and where the boards fall short). The board is routed and `board/fab/` exists (JLCPCB set and `board/fab/pcbway/`), but the checks in `board/README.md` ("Before ordering") are open. There is no schematic. The board has 6 copper layers since stage 4 (laid out on JLCPCB's 6-layer 1.6 mm build with no stackup named, "No requirement"; PCBWay's default build differs, see `board/README.md` "How to order (PCBWay)"; stages 1 to 3 had 4 layers, JLC04161H-7628; `board/NOTES.md` "Layout, stage 4"); copper keep-out areas: the markings are still drawings only.
- The exact fan-wire, jack and sensor positions on the board; only their axes and points are marked.
- Board corner radii and edge treatment.
