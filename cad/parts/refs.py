"""Reference bodies (bought parts, for fit checks only): see SPEC.md."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import json
from math import pi, sin, cos, acos, asin
from layout import *

_n = 0


def _cyl(body, first, base, axis, d, h, label):
    global _n
    _n += 1
    p = {"base": list(base), "axis": axis, "diameter": d, "height": h,
         "name": f"refs_{label}_{_n}"}
    if first:
        p.update(operation="new", body_name=body)
    else:
        p.update(operation="join", targets=[body])
    return {"command": "solid.cylinder", "params": p}


def _box(body, x0, x1, y0, y1, z0, z1, label):
    global _n
    _n += 1
    return {"command": "solid.box", "params": {
        "corner": [x0, y0, z0], "length": x1 - x0, "width": y1 - y0, "height": z1 - z0,
        "operation": "join", "targets": [body], "name": f"refs_{label}_{_n}"}}


def _y_shaft(body, name, x, z, y0, y1, flat):
    """Dia 3 shaft along Y on (x, z) from y0 to y1, with its flat `flat` above the axis (D profile)."""
    r = SHAFT_D / 2
    h = sqrt(r * r - flat * flat)
    cz = -z    # XZ sketch: sketch y = -Z
    A, B = [x - h, cz - flat], [x + h, cz - flat]
    return [{"command": "sketch.create", "params": {"plane": "XZ", "offset": y0, "name": f"refs_{name}_sk"}},
            {"command": "sketch.arc.center_point", "params": {"center": [x, cz], "start": B, "end": A, "clockwise": False}},
            {"command": "sketch.line", "params": {"points": [A, B]}},
            {"command": "sketch.finish", "params": {}},
            {"command": "solid.extrude", "params": {"name": f"refs_{name}", "operation": "join", "targets": [body],
             "distance": y1 - y0, "direction": "positive"}}]


def _can(body, name, cx, z, y0, y1, flat_axis, d, r=6.0):
    """Motor can along Y on (cx, z): cylinder r `r` clipped to a slab |x - cx| <= d (flat_axis "x")
    or |z - z0| <= d (flat_axis "z"): one sketch of two arcs and two lines, extruded and joined."""
    cy = -z    # XZ sketch: sketch y = -Z
    if flat_axis == "x":
        t = acos(d / r)
        arcs = [(t, pi - t), (pi + t, 2 * pi - t)]
    else:
        t = asin(d / r)
        arcs = [(-t, t), (pi - t, pi + t)]
    pt = lambda a: [cx + r * cos(a), cy + r * sin(a)]
    arcs.sort()
    out = [{"command": "sketch.create", "params": {"plane": "XZ", "offset": y0, "name": f"refs_{name}_sk"}}]
    for a0, a1 in arcs:
        out.append({"command": "sketch.arc.center_point", "params": {"center": [cx, cy], "start": pt(a0), "end": pt(a1), "clockwise": False}})
    for i in range(2):
        out.append({"command": "sketch.line", "params": {"points": [pt(arcs[i][1]), pt(arcs[(i + 1) % 2][0])]}})
    out.append({"command": "sketch.finish", "params": {}})
    out.append({"command": "solid.extrude", "params": {"name": f"refs_{name}", "operation": "join", "targets": [body],
                "distance": y1 - y0, "direction": "positive"}})
    return out


def steps():
    global _n
    _n = 0
    s = []
    # Left drive motor (N20 gearmotor) with the encoder allowance behind it, axis along Y:
    # gearbox box, round-with-two-flats can, encoder allowance box, D shaft
    b = "Ref_Motor_L"
    s.append({"command": "solid.box", "params": {
        "corner": [-N20_W / 2, M_YG, AXLE_Z - N20_H / 2], "length": N20_W, "width": M_Y1 - M_YG,
        "height": N20_H, "operation": "new", "body_name": b, "name": "refs_motor_gearbox"}})
    s += _can(b, "motor_can", 0.0, AXLE_Z, M_Y0, M_YG, "x", N20_W / 2)
    s.append(_box(b, -N20_TAIL_X, N20_TAIL_X, M_YT, M_Y0, AXLE_Z - N20_TAIL_Z, AXLE_Z + N20_TAIL_Z, "motor_tail"))
    # shaft: dia 3 with its flat 1.0 above the axis, from inside the gearbox to the tip
    s += _y_shaft(b, "motor_shaft", 0.0, AXLE_Z, M_Y1 - 0.4, SHAFT_Y1, SHAFT_FLAT)
    # Roll motor (N20, no encoder): gearbox, can (flats top and bottom), tail, shaft towards -Y on the roll axis
    b = "Ref_RollMotor"
    gy1 = CH_Y1O + N20_GEAR
    cy1 = CH_Y1O + N20_LEN
    s.append({"command": "solid.box", "params": {
        "corner": [ROLL_X - 6, CH_Y1O, ROLL_Z - 5.0], "length": 12.0, "width": N20_GEAR, "height": 10.0,
        "operation": "new", "body_name": b, "name": "refs_rollmotor_gearbox"}})
    s += _can(b, "rollmotor_can", ROLL_X, ROLL_Z, gy1, cy1, "z", 5.0)
    s.append(_box(b, ROLL_X - 3.5, ROLL_X + 3.5, cy1, cy1 + 2.0, ROLL_Z - 3.5, ROLL_Z + 3.5, "rollmotor_tail"))
    s += _y_shaft(b, "rollmotor_shaft", ROLL_X, ROLL_Z, CH_Y1O - SHAFT_LEN, CH_Y1O + 0.4, 1.0)
    # Steel rod of the roll, on the roll axis
    s.append(_cyl("Ref_Pin", True, (ROLL_X, ROLL_ROD_Y0, ROLL_Z), "Y", ROLL_ROD_D, ROLL_ROD_Y1 - ROLL_ROD_Y0, "rod"))
    # Cells: A and B along X, C along Y
    s.append(_cyl("Ref_Cell_A", True, (-CELL_AB_X, CELL_A_Y, CELL_Z), "X", CELL_D, 2 * CELL_AB_X, "cellA"))
    s.append(_cyl("Ref_Cell_B", True, (-CELL_AB_X, -CELL_A_Y, CELL_Z), "X", CELL_D, 2 * CELL_AB_X, "cellB"))
    s.append(_cyl("Ref_Cell_C", True, (CELL_C_X, CELL_C_Y0, CELL_Z), "Y", CELL_D, CELL_C_Y1 - CELL_C_Y0, "cellC"))
    # Fan motor
    b = "Ref_FanMotor"
    cx, cy = FAN_C
    s.append(_cyl(b, True, (cx, cy, FANMOTOR_BELL_Z0), "Z", 2 * FANMOTOR_BELL_R, FANMOTOR_BELL_Z1 - FANMOTOR_BELL_Z0, "fan_bell"))
    s.append(_cyl(b, False, (cx, cy, FANMOTOR_BELL_Z1), "Z", 28, Z_FANTOP - FANMOTOR_BELL_Z1, "fan_base"))
    s.append(_cyl(b, False, (cx, cy, FANMOTOR_STUB_Z0), "Z", 5, FANMOTOR_BELL_Z0 - FANMOTOR_STUB_Z0, "fan_stub"))
    s.append(_cyl(b, False, (cx, cy, 46.5), "Z", 9, 4.5, "fan_nut"))
    # Camera lens module
    s.append({"command": "solid.box", "params": {
        "corner": [76.5, -4, 60], "length": 6.5, "width": 8, "height": 8,
        "operation": "new", "body_name": "Ref_Cam", "name": "refs_cam_box"}})
    return s


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "build", "refs.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w") as f:
        json.dump(steps(), f, indent=1)
    print("wrote", out)
