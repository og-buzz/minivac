# DRIVES board (the board over the drive motors; cable version)

Trial split of the main board, placement stage: see `../SPLIT.md` (partition, cable joins, feasibility). Not routed.

- `main.ato` (module `App`): the motor drive block (instance `mot`) and the cable connectors J22 (seam A, power cable from
  POWER: VMOT, GND) and J23 (seam B, flat cable to CONTROL), holes and fiducials.
- `motor_drive.ato`: the module of `../board/motor_drive.ato` without the motor fuse (now on POWER) and without the encoder
  lines' series resistors and clamps (now on CONTROL, `../control/encoder_clamps.ato`), and with a fourth channel for a side
  brush (`SideBrushChannel`, `ch_s`, `j_side`; may be left unfitted); everything else unchanged.
- `parts/`: copies of the part folders used (sources in `../board/parts/README.md`), `parts.ato`, `cable_parts.ato`
  (Micro-Fit and IDC box headers, hand-made), `UNI_ROYAL_0603WAF2941T5E/` (hand-made, the side brush's 2.94 kohm).
- `layout_drives.py`: places every part (engine `../control/splitlib.py`), outline, holes, fiducials, the bottom ground plane
  outline, PCBWay rules, checks, DRC, picture `layout_drives.png`. Two copper layers.

Build offline as in `../board/NOTES.md`, then `python3 layout_drives.py`. Outline 71 x 44 mm, to be ordered "Panel by PCBWay"
(`../SPLIT.md`, section 4); `python3 layout_drives.py --trial --size 75x46` tries another outline and leaves the board file alone.
