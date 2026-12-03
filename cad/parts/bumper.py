import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from layout import *
from math import radians, cos, sin
import json

B = "Bumper"
NECK_Y0 = BUMP_TAB_Y - BUMP_NECK_W / 2     # 46.3 neck's inner side
NECK_Y1 = BUMP_TAB_Y + BUMP_NECK_W / 2     # 52.3
HOOK_CUT_X = (62.0, 72.2)                  # X span of the plane cut: covers the hook (X 64.3..72.0), stays off the band (X >= 72.3 here)


def band():
    yo, yi = chord_y(R_OUT, BUMP_X0), chord_y(R_IN, BUMP_X0)
    return [{"command": "sketch.create", "params": {"plane": "XY", "offset": BUMP_Z0, "name": "Bumper_sk_band"}},
            # outer arc from -ao to +ao, line in along the cut plane, inner arc back, line out
            {"command": "sketch.arc.center_point", "params": {"center": [0, 0], "start": [BUMP_X0, -yo], "end": [BUMP_X0, yo]}},
            {"command": "sketch.line", "params": {"points": [[BUMP_X0, yo], [BUMP_X0, yi]]}},
            {"command": "sketch.arc.center_point", "params": {"center": [0, 0], "start": [BUMP_X0, yi], "end": [BUMP_X0, -yi], "clockwise": True}},
            {"command": "sketch.line", "params": {"points": [[BUMP_X0, -yi], [BUMP_X0, -yo]]}},
            {"command": "sketch.finish", "params": {}},
            {"command": "solid.extrude", "params": {"name": "Bumper_band", "operation": "new", "body_name": B,
                                                    "distance": BUMP_Z1 - BUMP_Z0, "direction": "positive"}}]


def tab(s, tag):
    """One hooked tab at Y = s * BUMP_TAB_Y (s = +1 or -1)."""
    st = []
    ya, yb = sorted((s * NECK_Y0, s * NECK_Y1))
    # neck box
    st.append({"command": "solid.box", "params": {"name": f"Bumper_neck{tag}", "operation": "join", "targets": [B],
               "corner": [BUMP_HEAD_X0, ya, BUMP_NECK_Z0], "length": BUMP_NECK_X1 - BUMP_HEAD_X0, "width": yb - ya,
               "height": BUMP_NECK_Z1 - BUMP_NECK_Z0}})
    # hook: annulus R0..R1, Y from the tip (38.3) to the neck's inner side (46.3), Z 23..31
    r0, r1 = BUMP_HOOK_R0, BUMP_HOOK_R1
    ytip = BUMP_HEAD_Y0
    o_t, o_n = sqrt(r1 ** 2 - ytip ** 2), sqrt(r1 ** 2 - NECK_Y0 ** 2)
    i_t, i_n = sqrt(r0 ** 2 - ytip ** 2), sqrt(r0 ** 2 - NECK_Y0 ** 2)
    st.append({"command": "sketch.create", "params": {"plane": "XY", "offset": BUMP_NECK_Z0, "name": f"Bumper_sk_hook{tag}"}})
    if s > 0:   # outer arc tip -> neck (counter-clockwise), across, inner arc back, across
        st.append({"command": "sketch.arc.center_point", "params": {"center": [0, 0], "start": [o_t, ytip], "end": [o_n, NECK_Y0]}})
        st.append({"command": "sketch.line", "params": {"points": [[o_n, NECK_Y0], [i_n, NECK_Y0]]}})
        st.append({"command": "sketch.arc.center_point", "params": {"center": [0, 0], "start": [i_n, NECK_Y0], "end": [i_t, ytip], "clockwise": True}})
        st.append({"command": "sketch.line", "params": {"points": [[i_t, ytip], [o_t, ytip]]}})
    else:
        st.append({"command": "sketch.arc.center_point", "params": {"center": [0, 0], "start": [o_n, -NECK_Y0], "end": [o_t, -ytip]}})
        st.append({"command": "sketch.line", "params": {"points": [[o_t, -ytip], [i_t, -ytip]]}})
        st.append({"command": "sketch.arc.center_point", "params": {"center": [0, 0], "start": [i_t, -ytip], "end": [i_n, -NECK_Y0], "clockwise": True}})
        st.append({"command": "sketch.line", "params": {"points": [[i_n, -NECK_Y0], [o_n, -NECK_Y0]]}})
    st.append({"command": "sketch.finish", "params": {}})
    st.append({"command": "solid.extrude", "params": {"name": f"Bumper_hook{tag}", "operation": "join", "targets": [B],
               "distance": BUMP_NECK_Z1 - BUMP_NECK_Z0, "direction": "positive"}})
    return st


def hook_slope(s, tag):
    """Cut by the inclined plane Z = 23 + (46.3 - |Y|): a Y-Z profile (Y = sketch x, Z = sketch y) extruded along X."""
    z0 = BUMP_NECK_Z0 - BUMP_HOOK_DROP                                # plane height at the neck's inner side
    zt = z0 + (NECK_Y0 - (ytip := BUMP_HEAD_Y0 - 0.5))                # plane height at 0.5 beyond the tip
    pts = [[s * NECK_Y0, z0], [s * ytip, zt], [s * ytip, z0 - 1.0], [s * NECK_Y0, z0 - 1.0],
           [s * NECK_Y0, z0]]
    return [{"command": "sketch.create", "params": {"plane": "YZ", "offset": HOOK_CUT_X[0], "name": f"Bumper_sk_slope{tag}"}},
            {"command": "sketch.line", "params": {"points": pts}},
            {"command": "sketch.finish", "params": {}},
            {"command": "solid.extrude", "params": {"name": f"Bumper_slope{tag}", "operation": "cut", "targets": [B],
                                                    "distance": HOOK_CUT_X[1] - HOOK_CUT_X[0], "direction": "positive"}}]


def leg(s, tag):
    """Print-only leg under the neck's inner end: plan outline bumper_leg(s), Z BUMP_Z0..BUMP_NECK_Z0 (+0.2 into the neck so it fuses)."""
    pts = [list(p) for p in bumper_leg(s)]
    return [{"command": "sketch.create", "params": {"plane": "XY", "offset": BUMP_Z0, "name": f"Bumper_sk_leg{tag}"}},
            {"command": "sketch.line", "params": {"points": pts + [pts[0]]}},
            {"command": "sketch.finish", "params": {}},
            {"command": "solid.extrude", "params": {"name": f"Bumper_leg{tag}", "operation": "join", "targets": [B],
                                                    "distance": BUMP_NECK_Z0 - BUMP_Z0 + 0.2, "direction": "positive"}}]


LIP_RO = R_IN + 0.3          # the lip sector runs 0.3 into the band so it fuses


def lips():
    st = [{"command": "sketch.create", "params": {"plane": "XY", "offset": BUMP_LIP_Z0, "name": "Bumper_sk_lips"}}]
    for a in BUMP_LIP_A:
        a0, a1 = [radians(x) for x in arc_span(BUMP_LIP_W, R_IN, a)]
        P = lambda r, t: [r * cos(t), r * sin(t)]
        st += [{"command": "sketch.arc.center_point", "params": {"center": [0, 0], "start": P(LIP_RO, a0), "end": P(LIP_RO, a1)}},
               {"command": "sketch.line", "params": {"points": [P(LIP_RO, a1), P(BUMP_LIP_R0, a1)]}},
               {"command": "sketch.arc.center_point", "params": {"center": [0, 0], "start": P(BUMP_LIP_R0, a1), "end": P(BUMP_LIP_R0, a0), "clockwise": True}},
               {"command": "sketch.line", "params": {"points": [P(BUMP_LIP_R0, a0), P(LIP_RO, a0)]}}]
    st += [{"command": "sketch.finish", "params": {}},
           {"command": "solid.extrude", "params": {"name": "Bumper_lips", "operation": "join", "targets": [B],
                                                   "distance": BUMP_Z1 - BUMP_LIP_Z0, "direction": "positive"}}]
    # 45 degree underside: revolve-cut the triangle below the line (R_IN, Z0) -> (R0, Z0 + 2), extended 0.5 past the inner edge
    e = 0.5
    zl = BUMP_LIP_Z0
    tri = [[R_IN, -zl], [BUMP_LIP_R0 - e, -(zl + (R_IN - BUMP_LIP_R0) + e)], [BUMP_LIP_R0 - e, -(zl - 0.5)], [R_IN, -zl]]
    st += [{"command": "sketch.create", "params": {"plane": "XZ", "offset": 0, "name": "Bumper_sk_lipcone"}},
           {"command": "sketch.line", "params": {"points": [[0, -(BUMP_Z1 + 1)], [0, -(BUMP_Z0 - 1)]], "construction": True, "ids": ["Bumper_lipaxis"]}},
           {"command": "sketch.line", "params": {"points": tri}},
           {"command": "sketch.finish", "params": {}},
           {"command": "solid.revolve", "params": {"sketch": "Bumper_sk_lipcone", "axis": "Bumper_lipaxis", "angle": 360,
                                                   "operation": "cut", "targets": [B], "name": "Bumper_lipcone"}}]
    return st


def steps():
    st = band()
    st += tab(1, "_p") + tab(-1, "_n")
    # trim the necks to R_OUT (everything outside the band's outer radius, over the bumper's height)
    st += [{"command": "sketch.create", "params": {"plane": "XY", "offset": BUMP_Z0 - 0.5, "name": "Bumper_sk_trim"}},
           {"command": "sketch.circle.center", "params": {"center": [0, 0], "radius": R_OUT}},
           {"command": "sketch.circle.center", "params": {"center": [0, 0], "radius": 150.0}},
           {"command": "sketch.finish", "params": {}},
           {"command": "solid.extrude", "params": {"name": "Bumper_trim", "operation": "cut", "targets": [B],
                                                   "distance": BUMP_Z1 - BUMP_Z0 + 1.0, "direction": "positive"}}]
    st += hook_slope(1, "_p") + hook_slope(-1, "_n")
    st += leg(1, "_p") + leg(-1, "_n")
    st += lips()
    st.append({"command": "body.print_face", "params": {"body": B, "point": [R_OUT - 0.8, 0, BUMP_Z0]}})
    return st


def expected_volume():
    import numpy as np
    nx, ny = 1500, 3400
    xs = np.linspace(30.0, 90.0, nx, endpoint=False) + 30.0 / nx
    ys = np.linspace(-85.0, 85.0, ny, endpoint=False) + 85.0 / ny
    X, Y = np.meshgrid(xs, ys)
    cell = 60.0 / nx * 170.0 / ny
    R = np.hypot(X, Y)
    band = (R >= R_IN) & (R <= R_OUT) & (X >= BUMP_X0)
    absY = np.abs(Y)
    neck = (X >= BUMP_HEAD_X0) & (X <= BUMP_NECK_X1) & (absY >= NECK_Y0) & (absY <= NECK_Y1) & (R <= R_OUT)
    hookxy = (R >= BUMP_HOOK_R0) & (R <= BUMP_HOOK_R1) & (absY >= BUMP_HEAD_Y0) & (absY <= NECK_Y0)
    v = 0.0
    dz = 0.1
    z = BUMP_Z0 + dz / 2
    while z < BUMP_Z1:
        m = band.copy()
        if BUMP_NECK_Z0 <= z <= BUMP_NECK_Z1:
            m |= neck
            m |= hookxy & (z >= BUMP_NECK_Z0 - BUMP_HOOK_DROP + (NECK_Y0 - absY))       # above the 45 degree plane
        v += m.sum() * cell * dz
        z += dz
    # legs (shoelace area x height 9.2), two
    pts = bumper_leg(1)
    area = abs(sum(pts[i][0] * pts[(i + 1) % 4][1] - pts[(i + 1) % 4][0] * pts[i][1] for i in range(4))) / 2
    v += 2 * area * (BUMP_NECK_Z0 - BUMP_Z0)
    # lips: section (2 wide x 4 high less a 2x2 triangle = 6 mm2) x arc at the section's centroid radius
    ang = BUMP_LIP_W / R_IN
    cen_r = R_IN - ((2 * 4 * 1.0 - 2.0 * (4.0 / 3.0)) / 6.0)       # centroid depth below R_IN: rect 1.0, removed triangle 4/3
    v += 3 * 6.0 * ang * cen_r
    return v


if __name__ == "__main__":
    json.dump(steps(), open(os.path.join(os.path.dirname(__file__), "..", "build", "bumper.json"), "w"), indent=1)
    print("expected volume", expected_volume())
