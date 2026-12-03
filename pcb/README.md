# pcb: main board of the Minivac

This folder holds the KiCad 9 board of the electronics bay in front of the suction fan, as ONE board file:
`board/layouts/default/default.kicad_pcb`. The parts and nets come from an atopile project (`board/`), the mechanical
outline, the four mounting holes and the keep-out markings come from the mechanical CAD (`../cad/layout.py`) through `outline.py`.
The board now holds the whole circuit, 287 footprints (not placed or routed; 52 of them, holes included, parked inside the outline and 235 in a holding area behind the rear edge, because they do not fit):
the power side (pack connector, an AMASS XT30, and protector, pack monitor, charger with power path, the USB-C charge input, the always-on 3.3 V rail) and the control side
(supervisor STM32G0B1, three DRV8231A motor drivers, sensing with the switched +3V3_SNS rail and the I2C switch, the XIAO vision processor with its switched 5 V rail and the fan connectors),
with the four holes, 24 test pads and the outline. The courtyards of all parts add up to about 129 % of the board's area (see `board/NOTES.md`): the circuit needs both sides and probably a larger board.
There is no schematic: atopile writes parts and nets straight into the board. `board/netlist.md` lists every part's pads and every net, generated from the board.

Read in this order: `board/SPEC.md` (what the power side and the control side must do, the nets, the decisions taken, the pack's harness, what the firmware must do),
`board/REVIEW-power.md` (the independent check against the manufacturers' datasheets and what was changed after it), `board/NOTES.md` (how the toolchain behaves).
Nothing here has been built or bench-tested.

## Files

- `outline.py`: loads the board, redraws the outline (Edge.Cuts) and the markings (`Dwgs.User`, `Cmts.User`), puts the four holes at their places (locked), sets the auxiliary origin.
  Touches nothing else (footprints, tracks and zones stay).
- `board/`: the atopile project. `board/NOTES.md` is the working reference (how atopile behaves here, traps, picked parts). `board/parts/README.md` says where the part files come from and their licences.
- `board/layouts/default/default.kicad_pcb`: the board. `default.kicad_pro` (minimal project file) and `fp-lib-table` sit next to it, so KiCad opens it as a project.
- `board/place_new.py`: moves freshly added footprints from atopile's drop position (y = 0, off the board) into rows inside the outline at the rear edge, and what does not fit into rows behind the rear edge, outside the outline.
  Prints how many are inside and outside and the sum of the courtyard areas as a percentage of the board's area (connectors and parts over 4 mm tall listed apart). Not a layout; never moves a footprint that was placed by hand.
- `board/outline.svg`, `outline.png`: picture of the board (outline, markings, footprints).

## Regenerate

    export PATH="$HOME/.local/bin:$PATH"
    cd pcb/board
    ato build                    # parts and nets into the board; works offline (every part is stored in board/parts/)
    python3 ../outline.py        # outline, markings, holes, aux origin  (after EVERY build: a build resets the aux origin)
    python3 place_new.py         # only when new parts were added (--repark parks everything again)
    python3 readback.py          # rewrites board/netlist.md from the board

`outline.py` prints each assertion and the board area. It stops with a message when the board file or one of the holes h1...h4 is missing (run `ato build` first).
It finds its own drawings again through their UUIDs, listed in the board's title-block comment 9 (survives `ato build`), removes them and draws them anew,
so it can be run any number of times, before or after a build. Drawings you add by hand are left alone, as long as they are not put into a named group (`ato build` deletes group members).
Tested: build, outline, build, outline, build, outline gave the same footprint positions, drawing count (47) and Edge.Cuts bounding box each time.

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
The board's auxiliary origin is set (by `outline.py`) at the robot origin (X = 0, Y = 0), which is outside the board, 33 mm behind the rear edge.
A labelled cross on `Cmts.User` also marks it.

## Numbers used

From `cad/layout.py` (by name): `PCB_BOSS` (hole centres (40, +-32) and (72, +-22)), `PCB_BOSS_Z1` (59.6, underside of the board),
`Z_INLET` (53.6, deck top), `Z_FANTOP` (73.5, lid underside), `R_UP_IN` (83.4), `LID_BOSS_D` and `LID_BOSS_EDGE` (lid bosses at (50, +-50)),
`INSERT_BOSS_D` (8.4, boss round each mounting hole), `FAN_C` and `scroll_out()` (fan scroll wall), `WIRE_X0/X1/Y0/Y1` (deck wire slots),
`JACK_A` (325 degrees).

Board-only constants at the top of `outline.py`:

- Board thickness: 1.6 is atopile's stackup; `outline.py` does not set it. The text on `Cmts.User` says 1.6.
- Rear edge at X = 33.0. The fan scroll's front-most point is at X = 30.8, so the gap is 2.2 on the centre line and at least 2.17 everywhere along the edge (asserted: at least 2.0).
- Side edges at Y = +-44.8. The lid bosses at (50, +-50) have radius 4.2, so they stay 1.0 outside the board (asserted: at least 1.0; it is exactly 1.0).
- Front edge: arc of radius `R_UP_IN` - 1.0 = 82.4 about the origin. The side edges meet it at X = 69.16.
- Camera notch: X >= 75.5 and |Y| <= 6.0 removed. The camera module (X 76.5...83, |Y| <= 4, Z 60...68) sits in it.
  The arc is therefore two pieces, each running from a side edge to the notch wall (at X = 82.18, |Y| = 6). The board's largest X is 82.18, not 82.4.
- Holes: footprint `MountingHole_3.2mm_M3` (stock KiCad, copied to `board/parts/`), non-plated, declared as h1...h4 in `board/main.ato` (so that `ato build` keeps them), H1 (40, 32), H2 (40, -32), H3 (72, 22), H4 (72, -22). Locked, references hidden.
  Each is at least 7.0 from the nearest edge (asserted: at least 3.5).
- Vertical: 6.0 mm under the board (board underside Z 59.6 down to the deck top Z 53.6) and 12.3 mm above it (board top Z 61.2 up to the lid underside Z 73.5).
  Both are written as text on `Cmts.User`.

Board area: 3962.5 mm2 (39.6 cm2). `outline.py` prints it.

The window sizes in the front wall and the jack hole (camera window dia 9, distance-sensor window 10 wide centred Y = -20, jack hole dia 8.2, centre Z 63) are taken from `cad/SPEC.md`, because `layout.py` has no names for them. `outline.py` holds them as constants.

## Markings (information only, not copper rules)

On `Dwgs.User`: the two deck wire slots (X 55...61, |Y| 22...36); a cross at the fan motor's wire notch (X = 30.8, Y = 0, behind the rear edge); the charge-jack axis (radial line and hole circle); the camera window and distance-sensor window on the front edge; the four boss circles (dia 8.4) labelled "no parts on underside".
On `Cmts.User`: the two clearances, the board thickness and the robot origin cross.

The charge jack axis at 325 degrees (-35 degrees) does not meet the front arc. The arc only spans about +-33 degrees, so the axis hits the straight side edge at X = 64.0, Y = -44.8.

## Not decided

- Schematic, final placement of components, routing, layer count and stack-up (atopile writes a 2-layer, 1.6 mm stackup).
- Design rules (clearances, track widths) and any copper keep-out areas: the markings are drawings only.
- The exact fan-wire, jack and sensor positions on the board; only their axes and points are marked.
- Board corner radii and edge treatment.
