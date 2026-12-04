# pcb/board: the main board

The main board of the robot vacuum's three boards (see `SPEC.md`, "Three boards"): pack input and monitor, charger and power path, USB-C charge
input, the two buck regulators, the supervisor, motor drive, sensing, the fan's leads and the camera lead. It is written in atopile 0.15.9
(`*.ato`) and laid out in KiCad 9 by scripts (`layout_main.py`, `layout_route.py`, `layout_finish.py`, `layout_fab.py`).
How the atopile project behaves, the traps and the history are in `NOTES.md`; the circuit's decisions are in `SPEC.md`, `REVIEW-power.md`
and `REVIEW-control.md`.

## The board as laid out

**What I am not sure of.** TODO

### Size, stack and rules

TODO

### How to rebuild

TODO

### How to order

TODO

### Fitted by hand

TODO

### Bring-up order

TODO
