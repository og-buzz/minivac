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
- DRC of the parked board shows only silkscreen warnings and the unconnected items (there are no tracks): that is the expected state of a netlist with a holding area.
- Offline: `HTTPS_PROXY=http://127.0.0.1:9 HTTP_PROXY=http://127.0.0.1:9 ato build` builds (all parts are ready-made components).
