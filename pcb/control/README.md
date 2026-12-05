# CONTROL board (top of the three-board stack), and the split's shared scripts

Trial split of the main board, placement stage: see `../SPLIT.md` (partition, seams, stack, feasibility). Not routed.

- `main.ato` (module `App`): supervisor (`sup`), sensing (`sns`), fan signal, second button and camera lead (`vf`), the encoder
  lines' series resistors and clamps (`mot`, `encoder_clamps.ato`), the I2C pull-ups, the bottom of the VSYS divider, the SDA
  and SCL test pads, the seam connectors J25 (into DRIVES' J23) and J26 (into DRIVES' J24, through to POWER's J21), holes and
  fiducials.
- `supervisor.ato`, `sensing.ato`: copies of `../board/`, unchanged. `fan_io.ato`: the copy without the fan fuse, fan power
  connector and its 10 uF (on POWER). `encoder_clamps.ato`: the eight parts taken from `../board/motor_drive.ato`, same
  addresses and comments.
- `parts/`: copies of the part folders used (sources in `../board/parts/README.md`), `parts.ato`, `supervisor_parts.ato`,
  `seam_parts.ato`.
- `layout_control.py`: places every part, outline, holes, fiducials, plane outlines, PCBWay rules, checks, DRC, picture
  `layout_control.png`.

Shared by the three boards:

- `splitlib.py`: the placement engine and the checks (outline, holes, fiducials, seam columns, greedy placement on a 0.05 mm
  occupancy grid, ratsnest, crossings, RUDY routing demand, fan-out room, heights against the board above, DRC, pictures).
- `split_equiv.py`: proves that the three netlists joined through the seam pinouts equal the old board's netlist.
- `escape_trial.py`: worst-case pin escape of U2 (0.4 mm QFN), U12 (LQFP-64) and U10 (LGA-14) at the PCBWay rules, on scratch
  boards under `build/escape/`; pictures `escape_U12.png`, `escape_U10.png`, `../power/escape_U2.png`.

Order: `ato build` in each board folder (offline), `python3 layout_control.py`, then the DRIVES and POWER layouts, then
`python3 split_equiv.py`.
