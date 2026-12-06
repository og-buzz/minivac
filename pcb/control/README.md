# CONTROL board (cable version), and the split's shared scripts

Trial split of the main board, placement stage: see `../SPLIT.md` (partition, cable joins, feasibility). Not routed.

- `main.ato` (module `App`): supervisor (`sup`), sensing (`sns`), fan signal, second button and camera lead (`vf`), the encoder
  lines' series resistors and clamps (`mot`, `encoder_clamps.ato`), the I2C pull-ups, the bottom of the VSYS divider, the SDA
  and SCL test pads, the cable connectors J25 (seam B, flat cable to DRIVES' J23) and J26 (seam C, flat cable to POWER's J21),
  holes and fiducials.
- `supervisor.ato`: the copy of `../board/` with the side-brush lines on former spare pins PB13, PB15, PA2. `sensing.ato`: unchanged. `fan_io.ato`: the copy without the fan fuse, fan power
  connector and its 10 uF (on POWER). `encoder_clamps.ato`: the eight parts taken from `../board/motor_drive.ato`, same
  addresses and comments.
- `parts/`: copies of the part folders used (sources in `../board/parts/README.md`), `parts.ato`, `supervisor_parts.ato`,
  `cable_parts.ato` (the 2.00 mm header of seam C has a footprint drawn from the maker's drawing).
- `layout_control.py`: places every part, outline, holes, fiducials, plane outlines, PCBWay rules, checks, DRC, picture
  `layout_control.png`. Outline 87 x 50 mm, to be ordered "Panel by PCBWay" (`../SPLIT.md`, section 4); `--trial --size WxH`
  tries another outline and leaves the board file alone.

Shared by the three boards:

- `splitlib.py`: the placement engine and the checks (per-board outline, holes, fiducials, edge connectors, greedy placement
  on a 0.05 mm occupancy grid, ratsnest, crossings, RUDY routing demand, fan-out room, part heights, DRC, pictures).
- `split_equiv.py`: proves that the three netlists joined through the cable pinouts equal the old board's netlist,
  apart from the listed additions (cable connectors, side brush).
- `escape_trial.py`: worst-case pin escape of U2 (0.4 mm QFN), U12 (LQFP-64) and U10 (LGA-14) at the PCBWay rules, on scratch
  boards under `build/escape/`; pictures `escape_U12.png`, `escape_U10.png`, `../power/escape_U2.png`.

Order: `ato build` in each board folder (offline), `python3 layout_control.py`, then the DRIVES and POWER layouts, then
`python3 split_equiv.py`.
