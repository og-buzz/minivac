# DRIVES board (middle of the three-board stack)

Trial split of the main board, placement stage: see `../SPLIT.md` (partition, seams, stack, feasibility). Not routed.

- `main.ato` (module `App`): the motor drive block (instance `mot`) and the seam connectors J22 (VMOT from POWER, stackthrough),
  J23 (socket for CONTROL) and J24 (POWER - CONTROL lines passing through; +3V3_AON and GND taken here), holes and fiducials.
- `motor_drive.ato`: the module of `../board/motor_drive.ato` without the motor fuse (now on POWER) and without the encoder
  lines' series resistors and clamps (now on CONTROL, `../control/encoder_clamps.ato`); everything else unchanged.
- `parts/`: copies of the part folders used (sources in `../board/parts/README.md`), `parts.ato`, `seam_parts.ato`.
- `layout_drives.py`: places every part (engine `../control/splitlib.py`), outline, holes, fiducials, the bottom ground plane
  outline, PCBWay rules, checks, DRC, picture `layout_drives.png`. Two copper layers.

Build offline as in `../board/NOTES.md`, then `python3 layout_drives.py` after the CONTROL layout.
