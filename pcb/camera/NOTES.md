# pcb/camera: notes

How atopile 0.15.9 behaves in this project, the traps and the build/offline procedure are in `../board/NOTES.md`: read it first. This board was seeded from
that project's files, so everything there applies, except the parts that name blocks that are not here. What is specific to this board:

- Entry point `main.ato:App` (one `Camera` instance `cam`, two mounting holes `h1`, `h2`); the circuit is in `camera.ato`. Every net that crosses the lead has
  the main board's name; the module's open pads carry the `XIAO_..._NC` names (so that no pad gets a generated name).
- `parts/JST_BM05B_SRSS_TB_LF__SN/` (the 5-pin lead connector, LCSC C160391) is hand-completed, not written by `ato create part`: the part service lists C160391 twice
  (two stock lines, one with 0 in stock), and `-a` aborts with no folder. Same pattern as the 4-pin part in the main board's `parts/`: the `.ato` is a copy of that one
  with the numbers changed, the footprint is the stock KiCad `Connector_JST:JST_SH_BM05B-SRSS-TB_1x05-1MP_P1.00mm_Vertical` (pads 1..5 and two shell tabs called `MP`),
  the symbol file is borrowed (never drawn), no 3D model.
- `outline_rect.py` draws the provisional rectangle on Edge.Cuts and places and locks the module and the two holes; it tags its drawings in title-block comment 9
  (like `../outline.py`) so that a second run replaces them. Its numbers are at the top of the file.
- `place_new.py` is the main board's script with three changes: the edge margin (0.5 mm), the hole keep-out (6.4 mm) and a rule that nothing is parked inside a keep-out circle
  that a footprint draws on `Dwgs.User` (the module's 5 mm antenna-cable bend). The module is locked, so it is never moved; its courtyard is an obstacle.
- (Before the layout) DRC of the parked board showed only silkscreen warnings and the unconnected items of a netlist without tracks.
- Offline: `HTTPS_PROXY=http://127.0.0.1:9 HTTP_PROXY=http://127.0.0.1:9 ato build` builds (all parts are ready-made components).

## Layout by script (2026-12-04): what was done, what was learnt

One script, `layout_camera.py`, in the pack board's style (`../pack/NOTES.md` "Layout by script"), with sub-commands `place`, `route`, `check`, `pictures`, `fab`, `all`.
Order: `ato build` -> `outline_rect.py` -> `layout_camera.py all` -> `readback.py` -> `layout_camera.py pictures` -> `layout_camera.py fab`. No router: 63 track segments and 19 vias from tables.

- **Why the board stayed 30 x 26 mm:** only the strip above the module (6 mm) and the strip at its antenna end (7 mm) are free on top. J2 is side entry and 7.85 mm deep, so it does
  not fit the top strip with its plug side at the top edge, except in the top-right corner where it can run down beside the module; that corner held hole H2, which moved to
  (26.6, 12.0) in `outline_rect.py`. With H2 gone the top strip takes H1, J1, the four test pads and J2 with about 2 mm to spare in the width, and the ten small parts go underneath.
  The module's 5 mm antenna-cable circle takes the rest of the right strip, so nothing else fits on top without growing the board.
- **Test-pad labels:** four pads in a 2 x 2 block leave no room for 1.0 mm text beside them except turned upright at the block's two sides, and three letters do not fit the 2.7 mm
  pitch: the ground pad is labelled `0V`. Each label touches its pad's own silk square (4 `silk_overlap` warnings).
- **Parts underneath:** `fp.Flip(pos, pcbnew.FLIP_DIRECTION_LEFT_RIGHT)` then `SetOrientationDegrees`; which way a mirrored part's pad 1 points is not obvious (C1 to C3 and R1 came
  out half a turn off at the first try), so the script has an `EXPECT` table of pad positions and `place` stops when one is off. Track points may be pad names (`"Q1.3"`), read from
  the board, so a moved part takes its track ends with it. `ato build` keeps the side of a flipped footprint (tested: the same ten references flipped before and after a build).
- **J1's five pins** each drop to a via in one row (y = 5.6) in the 1.17 mm between J1's pads and the module's pads 9 to 14: 0.6 mm vias at the 1.0 mm pitch (0.8 mm for `+5V_VIS`),
  0.3 mm apart, 0.3 mm or more from the module's pads. On the bottom layer `VIS_MOD_TX` and `VIS_MOD_RX` leave that row nested (TX outside), so they do not cross.
- **Ground:** pours on both layers. The bottom pour is in 3 pieces (the tracks along the top strip cut it); DRC shows them joined (through the ground vias and the top pour), and the module's ground pads
  13, 18, 24, 25 and J1's tabs have a track to a via as well, so those joints do not depend on the pour's shape.
- **Antenna end:** Seeed gives no copper keep-out (README "The layout"); the script makes a rule area "no pour" of 5.0 mm radius round the U.FL centre on both layers (tracks allowed)
  and `check` measures 0.00 mm2 of pour in it. The U.FL centre is computed from the module's place and `gen_xiao_fp.py`'s numbers. Marked as an assumption.
- **Vias:** the board file has `(tenting front back)`, so the vias under the module are covered by mask; KiCad's 3D picture still shows their holes.
- **What `ato build` does to the finished board** (tested, offline): keeps tracks, vias, zones with fills, places, sides and rotations; empties the test pads' labels, resets the auxiliary
  origin to 0 and drops the locks of U1, H1 and H2 (the item-by-item signature of the board differs after the build and is the same again after `outline_rect.py` and `layout_camera.py place` + `route`).
  From the parked board (as committed before the layout, `build/` removed, two offline builds) the same order gives the same signature and the same DRC counts
  (0 unconnected, 0 errors, 42 warnings: 38 `silk_overlap`, 2 `silk_over_copper`, 2 `text_height`). `netlist.md` after the layout equals the committed one (19 components, 27 nets).
- **`fab` refuses** when the DRC shows an unconnected item or an error (tested by deleting one `VIS_MOD_TX` segment: "refused: DRC shows 1 unconnected items and 0 errors").
  It exits with a message, and nothing in `fab/` is touched.
- The order files put J1 and the ten bottom-side parts in the BOM and placement file; U1 (no LCSC number) and J2 (through hole) are left to hand soldering. KiCad's position
  export with `--side both` gives the bottom parts their real x (not mirrored) and KiCad's rotation.
- `outline.svg` / `outline.png` (the parked board) were removed; `layout_top.png`, `layout_bottom.png` and `layout_3d.png` replace them. `place_new.py` stays but is not used.
- DRC through `kicad-cli pcb drc --format json` is written to `build/drc.json` (ignored by git).
