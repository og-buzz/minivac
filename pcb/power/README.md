# POWER board (bottom of the three-board stack)

Trial split of the main board, placement stage: see `../SPLIT.md` (partition, seams, stack, feasibility). Not routed.

- `main.ato` (module `App`): the pack input, pack monitor, charger and power path, USB-C input, the 3.3 V and 5 V regulators,
  the motor fuse, the fan fuse and power connector, the top of the VSYS divider, the power test pads, the seam connectors J20
  (to DRIVES) and J21 (to CONTROL through DRIVES), holes and fiducials. Instance names as in `../board/main.ato`, so every part
  keeps its address and designator.
- `regulator_3v3.ato`, `regulator_5v.ato`, `pack_input.ato`, `monitor.ato`, `charge_input.ato`, `charger.ato`: copies of the
  modules in `../board/`, unchanged. `power_feeds.ato`: the motor fuse (from `motor_drive.ato`) and the fan fuse, fan power
  connector and its 10 uF (from `fan_io.ato`), moved with their comments.
- `parts/`: copies of the part folders of `../board/parts/` that these modules use (sources and licences in
  `../board/parts/README.md`), `parts.ato` (hole, test pad, XT30, fiducial), `seam_parts.ato` (Samtec ESQ sockets).
- `layout_power.py`: places every part (script-owned; engine `../control/splitlib.py`), writes the outline, holes, fiducials,
  plane outlines and the PCBWay rules, checks, runs DRC, draws `layout_power.png` (placement with the ratsnest, ground and VSYS
  left out). Holds the charger placement constraints C1..C5.
- `escape_U2.png`: worst-case fan-out of the charger's 0.4 mm QFN at the PCBWay rules (`../control/escape_trial.py`).

Build offline, as in `../board/NOTES.md`: `HTTPS_PROXY=http://127.0.0.1:9 HTTP_PROXY=http://127.0.0.1:9 ato build` (twice after a
netlist change), then `python3 layout_power.py` after the CONTROL and DRIVES layouts (height check against the board above).
