#!/usr/bin/env python3
"""Placement and copper of the DRIVES board (three-board split, cable version, pcb/SPLIT.md). Script-owned, like
pcb/camera/layout_camera.py.

    ato build                      # (offline, see pcb/board/NOTES.md) adds and names the footprints
    python3 layout_drives.py       # outline, holes, fiducials, every part placed, rules, all copper (tables, stored routes,
                                   # pours, stitching), checks, DRC, plane and power-via report, pictures of the four layers
    python3 layout_drives.py --no-pictures
    python3 layout_drives.py autoroute DIR    # Freerouting on a copy in DIR (outside the repository) -> layout_routed.json
    python3 layout_drives.py adopt            # after hand routing in KiCad: the board file's copper -> layout_routed.json
    python3 layout_drives.py planes           # the plane and power-via report of the board file as it stands
    python3 layout_drives.py --trial --size 80x48    # a trial outline: writes build/trial.kicad_pcb, leaves the board file alone

The engines are shared by the three boards: ../control/splitlib.py (placement, checks) and ../control/splitroute.py (copper).
Board-local coordinates in mm, x to the right, y from the FRONT edge (0) to the REAR edge (H); all parts on the top side.
4 copper layers (PCBWay's standard 4-layer build, 1.6 mm, 1 oz outer): F.Cu parts and signals, In1.Cu solid ground (no track),
In2.Cu the VMOT plane (no signal), B.Cu signals; both outer layers carry a ground pour over their free room, joined by stitching
vias. The motor drivers' ground and the motor return have the unbroken In1 plane under them; the motor supply reaches every driver
and bulk capacitor through the In2 plane, with two or more vias at each place where it changes layer.

Placement intent:
  - the two cable headers (right angle) along the FRONT edge, mating faces 1.0 mm inside it: J22 (seam A, Micro-Fit power cable
    from POWER) at the left, J23 (seam B, 2 x 13 flat cable to CONTROL) in the middle;
  - each DRV8231A sits between its inputs and its motor lead: the left and right drivers turned so that their outputs (pins 5..8)
    face the drive-motor connector at their end of the board and their inputs face the middle; the brush-roll driver in the middle
    and the side-brush driver (U18, may be left unfitted) right of it, both with their outputs toward their leads (J5 at the left end, J27 at the right end, behind J6 and J7);
  - each driver's 0.1 and 10 uF at its VM pin, the IPROPI resistor and the 10 k / 10 nF filter at pin 1; the four 100 uF bulk
    capacitors (cans 6.6 mm across, 7.7 mm tall) in a row along the rear edge beside the brush and side-brush leads, each with its
    VMOT pad toward its own driver (on the compact outline there is no room for the cans beside the drivers);
  - the encoder-supply switch, its blocking diode, the pull-ups and the 1 uF beside each drive-motor connector;
  - VMOT from J22 (front left, through-hole pins straight into the In2 plane) to the four drivers and the bulk capacitors.
"""
import collections
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "control"))
import splitlib as S  # noqa: E402
import splitroute as R  # noqa: E402

SIZE = (71.0, 44.0)                      # outline W x H (mm); panelised by PCBWay (pcb/SPLIT.md, section 4)


def make_cfg(W, H):
    """The board table for an outline W x H: the cable headers at the front edge (y = 0), the drive-motor leads at the two ends, the
    brush and side-brush leads at the rear edge, the four drivers in a row between them."""
    yc = 22.0                                 # centre line of the driver row
    return {
        "name": "DRIVES",
        "here": HERE,
        "size": (W, H),
        "layers": 4,
        "signal_layers": 2,                   # F.Cu and B.Cu (In1 GND, In2 VMOT)
        "planes": [("In1.Cu", "GND"), ("In2.Cu", "VMOT")],
        "plane_nets": {"GND", "VMOT"},
        "power_nets": ["VMOT", "MOT_L_A", "MOT_L_B", "MOT_R_A", "MOT_R_B", "MOT_B_A", "MOT_B_B", "MOT_S_A", "MOT_S_B"],
        "global_nets": {"GND", "VMOT", "+3V3_AON", "+3V3_SNS", "MOT_VREF"},
        "fids": {"fid1": (5.5, 12.0), "fid2": (65.5, 15.0), "fid3": (35.0, H - 5.5)},   # dots 5 mm or more from the edges
        # M3 holes: the front-right one 10 mm back from the front edge (not a rectangle: a board turned by 180 degrees does not fit
        # its bosses), so that the rear row keeps its width for the bulk capacitors
        "holes": {"h1": (4.0, 4.0), "h2": (W - 4.0, 10.0), "h3": (4.0, H - 4.0), "h4": (W - 4.0, H - 4.0)},
        "edge_ok": {"j_pd": S.HEADER_EDGE, "j_dc": S.HEADER_EDGE},   # the cable headers: mating face 1.0 mm inside the front edge
        "halo": {"mot.ch_l.u": 0.3, "mot.ch_r.u": 0.3, "mot.ch_b.u": 0.3, "mot.ch_s.u": 0.3},
        "fixed": {
            "j_pd": S.microfit_front(12.2),       # seam A, power cable from POWER
            "j_dc": S.idc_front(25.5),            # seam B, 2 x 13 to CONTROL, the lines ordered left to right as the drivers sit
            "mot.port_l.j": {"rot": 270, "x0": 1.0, "cy": yc},    # left drive motor (SH side entry), left end, mating face toward -x
            "mot.port_r.j": {"rot": 90, "x1": W - 1.0, "cy": yc}, # right drive motor, right end, mating face toward +x
            "mot.ch_l.u": {"rot": 90, "cx": 16.5, "cy": yc},      # outputs toward J6, inputs toward the middle
            "mot.ch_b.u": {"rot": 180, "cx": 28.5, "cy": yc + 1.0},   # inputs toward the front, outputs toward J5 (left end)
            "mot.ch_s.u": {"rot": 180, "cx": 41.5, "cy": yc + 1.0},   # side brush: inputs toward the front, outputs toward J27
            "mot.ch_r.u": {"rot": 270, "cx": W - 16.5, "cy": yc}, # outputs toward J7
            "mot.j_brush": {"rot": 270, "x0": 1.0, "cy": 31.6},   # brush motor (PH side entry), left end behind J6, mating face toward -x
            "mot.j_side": {"rot": 90, "x1": W - 1.0, "cy": 31.6},     # side-brush motor (PH side entry), right end behind J7, mating face toward +x
            # the rear row: the four 100 uF bulk capacitors beside the two leads, each VMOT pad toward its driver's VM pin
            "mot.ch_l.cbulk": {"rot": 180, "x0": 8.0, "y1": H - 1.0},
            "mot.ch_b.cbulk": {"rot": 180, "x1": 27.2, "y1": H - 1.0},
            "mot.ch_s.cbulk": {"rot": 0, "x1": 53.2, "y1": H - 1.0},
            "mot.ch_r.cbulk": {"rot": 0, "x1": 62.9, "y1": H - 1.0},
        },
        "order": [
            "mot.ch_l.cvm1", "mot.ch_r.cvm1", "mot.ch_b.cvm1", "mot.ch_s.cvm1", "mot.ch_l.cbulk", "mot.ch_r.cbulk", "mot.ch_b.cbulk",
            "mot.ch_s.cbulk", "mot.ch_l.cvm2", "mot.ch_r.cvm2", "mot.ch_b.cvm2", "mot.ch_s.cvm2", "mot.ch_l", "mot.ch_r", "mot.ch_b",
            "mot.ch_s", "mot.port_l", "mot.port_r", "mot"],
        "anchors": {
            **{f"mot.ch_{c}.{k}": f"mot.ch_{c}.u" for c in "lrbs" for k in ("cvm1", "cvm2", "cbulk", "cvref")},
            **{f"mot.port_{c}.{k}": f"mot.port_{c}.j" for c in "lr" for k in ("u_sw", "d_blk", "cenc", "rpd_enc", "rpu_a", "rpu_b")},
            "mot.port_l.cin_sw": "mot.port_l.u_sw", "mot.port_r.cin_sw": "mot.port_r.u_sw",
            "mot.rvr_t": "mot.ch_b.u", "mot.rvr_b": "mot.ch_b.u",
        },
        "netclasses": NETCLASSES,
        "route": route_table(),
    }


# ---------------------------------------------------------------------------------------------------------------- routing
# Net classes (name, clearance, track width, via diameter, via drill, nets). 1 oz outer copper (PCBWay standard); temperature
# rises by IPC-2221 (outer layer), for the narrowest track of the class:
#   VMOT   1.0 mm: the In2 plane carries the motor supply (2.3 A worst in all: three bridges at their 0.65 A limit and the side
#          brush at 0.33 A, SPLIT.md seam A; 5 A, the fuse on POWER, only if a driver fails). On F.Cu only the short stubs drawn
#          below, from each driver's VM pin to its two capacitors and its vias: one bridge, 0.65 A -> about 1 C; 5 A, a failed
#          driver until the fuse opens -> about 53 C on those few millimetres. The router is held to F.Cu for VMOT (it has
#          nothing left to route: every VMOT pad is joined to the plane by the tables).
#   Motor  0.6 mm: one bridge at its limit, 0.65 A (0.52..0.65 A over tolerances, motor_drive.ato; side brush 0.33 A) ->
#          about 1 C. Held to F.Cu (class_layers below): no motor output changes layer, so none needs a via.
#   Ground 0.4 mm: the router's ties from ground pads to the In1 plane (the drivers' ground leaves by the necks drawn below).
#   Rail   0.3 mm: +3V3_AON 0.2 A when both encoder switches sit at their 100 mA limit (22 mA in use), the switched encoder
#          supplies 0.1 A each -> under 1 C.
#   Default 0.2 mm: signals and readings, milliamps.
# Clearance 0.2 mm on the power classes (PCBWay's minimum is 0.152 mm, used for the signals).
MOTOR_NETS = [f"MOT_{c}_{ab}" for c in "LBSR" for ab in "AB"]
NETCLASSES = [
    ("Default", 0.152, 0.2, 0.6, 0.3, []),
    ("VMOT", 0.2, 1.0, 1.0, 0.5, ["VMOT"]),
    ("Motor", 0.2, 0.6, 0.8, 0.4, MOTOR_NETS),
    ("Ground", 0.152, 0.4, 0.6, 0.3, ["GND"]),
    ("Rail", 0.152, 0.3, 0.6, 0.3, ["+3V3_AON", "+3V3_ENC_L", "+3V3_ENC_R", "ENC_L_SW", "ENC_R_SW"]),
]
DRIVERS = {"mot.ch_l.u": 90, "mot.ch_b.u": 180, "mot.ch_s.u": 180, "mot.ch_r.u": 270}
END_VIAS = (-1.5, 0.0, 1.5)        # ground vias at each package end, across it (footprint-local y); 1.5 mm apart, so that their
                                   # anti-pads in the In2 plane (1.2 mm) keep a web of copper between them
PWR_VIA = (0.8, 0.4)               # VMOT vias at the drivers (anti-pad 1.4 mm in the In1 ground: 1.7 mm or more apart, no merging)
BULK_VMOT_VIA = (1.0, 0.5)         # VMOT vias at the bulk capacitors, 2.0 mm apart
BULK_GND_VIA = (0.8, 0.4)          # ground vias at the bulk capacitors, 1.8 mm apart
GND_VIA = (0.6, 0.3)


def _at(u, rot, lx, ly):
    """A point given in the footprint's own frame (at rotation 0, offsets from the thermal pad's centre), turned with the part."""
    dx, dy = S.rot_pt(lx, ly, rot)
    return R.P(u, "9", round(dx, 4), round(dy, 4))


def driver_ground(u, rot):
    """The ground of one DRV8231A, drawn by script: pin 7 (GND) to the thermal pad (pin 9) on top, and a 1.0 mm neck from the
    thermal pad out through both package ends (between the pin rows) to three vias at each end, outside the pins, into the In1
    ground. No via in a pad: PCBWay's rule keeps via copper 0.152 mm from every pad (PCBWAY.md; a via in the thermal pad would
    need resin fill and a cap, not their standard). Footprint-local offsets from the thermal pad's centre, turned with the part
    (the pins at local y = -2.7 (5..8) and +2.7 (1..4), the ends at local x = +/-3.0)."""
    tracks = [("GND", "F.Cu", 0.6, [R.P(u, "7"), _at(u, rot, -0.635, 0.0)]),
              ("GND", "F.Cu", 1.0, [_at(u, rot, -3.0, 0.0), _at(u, rot, -0.635, 0.0), _at(u, rot, 0.0, 0.0), _at(u, rot, 3.0, 0.0)])]
    vias = []
    for e in (-3.0, 3.0):
        tracks.append(("GND", "F.Cu", 0.6, [_at(u, rot, e, END_VIAS[0]), _at(u, rot, e, 0.0), _at(u, rot, e, END_VIAS[-1])]))
        vias += [("GND", _at(u, rot, e, l), *GND_VIA) for l in END_VIAS]
    return tracks, vias


def vmot_tables():
    """VMOT at each driver (F.Cu, locked): 1.0 mm stubs from the VM pin (5) to its 0.1 uF and 10 uF, and three 0.8 / 0.4 mm
    vias into the In2 plane, 1.7 mm or more apart. Offsets in board mm from pin 5 (U7 is U6 turned by 180 degrees, U18 is U5
    moved 13 mm). Then each bulk capacitor: two 1.0 / 0.5 mm VMOT vias in front of its VMOT pad and two 0.8 / 0.4 mm ground
    vias in front of its ground pad, each with a stub into the pad. And the decoupling capacitors' ground: the 0.1 uF of U5,
    U18 and U7 to the nearest ground via at the driver's package end, the others to a 0.6 / 0.3 mm via of their own."""
    t, v = [], []
    W1 = 1.0

    def vm(net, pts, w=W1):
        t.append((net, "F.Cu", w, pts))

    # U6 (left, pins 5..8 face J6) and U7 (right, the same turned by 180 degrees)
    for u, c1, c2, sgn in (("mot.ch_l.u", "mot.ch_l.cvm1", "mot.ch_l.cvm2", 1), ("mot.ch_r.u", "mot.ch_r.cvm1", "mot.ch_r.cvm2", -1)):
        p = [R.P(u, "5", sgn * dx, sgn * dy) for dx, dy in ((-0.03, -1.45), (-1.7, 0.08), (-2.4, -1.558))]
        vm("VMOT", [R.P(u, "5"), R.P(c1, "1")])
        vm("VMOT", [R.P(u, "5"), R.P(c2, "1")])
        vm("VMOT", [p[2], R.P(c2, "1")])
        v += [("VMOT", q, *PWR_VIA) for q in p]
        # the 10 uF's ground: a via of its own beside the pad, away from the driver
        g = R.P(c2, "2", 0.0, sgn * 1.45)
        t.append(("GND", "F.Cu", 0.6, [R.P(c2, "2"), g]))
        v.append(("GND", g, *GND_VIA))
    # U6's 0.1 uF: its ground pad faces away from the driver, so a via of its own in front of it
    g = R.P("mot.ch_l.cvm1", "2", 0.0, -1.25)
    t.append(("GND", "F.Cu", 0.6, [R.P("mot.ch_l.cvm1", "2"), g]))
    v.append(("GND", g, *GND_VIA))
    # U7's 0.1 uF: its ground pad to the nearest via at the package's rear end
    t.append(("GND", "F.Cu", 0.6, [R.P("mot.ch_r.cvm1", "2"), _at("mot.ch_r.u", 270, 3.0, END_VIAS[0])]))
    # U5 (brush roll) and U18 (side brush): pin 5 at the left end of the rear pin row, the 0.1 uF left of it, the 10 uF behind
    for u, c1, c2 in (("mot.ch_b.u", "mot.ch_b.cvm1", "mot.ch_b.cvm2"), ("mot.ch_s.u", "mot.ch_s.cvm1", "mot.ch_s.cvm2")):
        a, b, c = R.P(u, "5", -1.258, -0.02), R.P(u, "5", -1.458, 1.7), R.P(u, "5", -3.458, 0.9)
        vm("VMOT", [R.P(u, "5"), R.P(c1, "1")])
        vm("VMOT", [R.P(u, "5"), R.P(c2, "1")])
        vm("VMOT", [b, R.P(u, "5", 0.0, 1.7)])
        vm("VMOT", [c, R.P(c1, "1")])
        v += [("VMOT", q, *PWR_VIA) for q in (a, b, c)]
        t.append(("GND", "F.Cu", 0.6, [R.P(c1, "2"), _at(u, 180, 3.0, END_VIAS[0])]))
        g = R.P(c2, "2", -1.5, 0.0)
        t.append(("GND", "F.Cu", 0.6, [R.P(c2, "2"), g]))
        v.append(("GND", g, *GND_VIA))
    # bulk capacitors (pads 3.5 x 1.2 mm along the rear edge): vias in front of each pad, a stub from each into the pad
    for cap in ("mot.ch_l.cbulk", "mot.ch_b.cbulk", "mot.ch_s.cbulk", "mot.ch_r.cbulk"):
        for pad, net, (d, dr), half, w in (("1", "VMOT", BULK_VMOT_VIA, 1.0, W1), ("2", "GND", BULK_GND_VIA, 0.9, 0.8)):
            y = -(0.6 + 0.152 + d / 2 + 0.1)          # pad half-height, PCBWay's via-to-pad 0.152 mm, the via, 0.1 mm margin
            for dx in (-half, half):
                q = R.P(cap, pad, dx, round(y, 3))
                t.append((net, "F.Cu", w, [q, R.P(cap, pad, dx, 0.0)]))
                v.append((net, q, d, dr))
    return t, v


PLANE_THERMAL_GAP = 0.3           # the planes' thermal relief gap round their own through-hole pins (KiCad's default is 0.5 mm)


def _plane_settings(build):
    """splitroute.build with the planes' thermal gap set first. splitlib draws the plane zones with KiCad's default thermal gap,
    0.5 mm; round J23's five ground pins (2.54 mm pitch, pads 1.7 mm) that gap meets the 0.3 mm anti-pads of the next pins and
    opens 7 x 5 mm holes in the In1 ground. 0.3 mm, the planes' clearance, keeps a web of copper between every two pins. Set here
    so that the shared engine stays as it is; build() is what run, autoroute and adopt call before filling."""
    def wrapped(board, cfg, *args, **kw):
        import pcbnew
        for z in board.Zones():
            if z.GetZoneName().startswith("plane "):
                z.SetThermalReliefGap(pcbnew.FromMM(PLANE_THERMAL_GAP))
        return build(board, cfg, *args, **kw)
    return wrapped


R.build = _plane_settings(R.build)


def route_table():
    """The copper of DRIVES (../control/splitroute.py): the drivers' ground and the VMOT and decoupling vias drawn here, everything
    else from the stored routes (layout_routed.json, Freerouting with the costs below), then ground pours on both outer layers and
    stitching vias."""
    tracks, vias = [], []
    for u, rot in DRIVERS.items():
        t, v = driver_ground(u, rot)
        tracks += t
        vias += v
    t, v = vmot_tables()
    tracks += t
    vias += v
    return {
        "routed_file": os.path.join(HERE, "layout_routed.json"),
        "gnd": "GND",
        "plane_layer": "In1.Cu",
        "tracks": tracks,
        "vias": vias,
        "pours": [],
        "gnd_pour_layers": ["F.Cu", "B.Cu"],
        # stitching on a 5 mm grid (CONTROL uses 2.5 mm): each ground via is a 1.2 mm hole in the In2 VMOT plane, and the outer
        # pours have the In1 ground under them anyway
        "stitch": {"pitch": 5.0, "dia": 0.6, "drill": 0.3, "margin": 0.1},
        "class_via_nets": ["VMOT"],          # stored vias of these nets take their class's via whatever the router drew
        # the inner layers cost 1000 times the outer ones per mm, so that the router keeps off them; F.Cu is a little cheaper
        # than B.Cu (its signals have the ground plane next to them); motor outputs and VMOT held to F.Cu
        "router": {"layer_cost": {"F.Cu": 1.0, "In1.Cu": 1000.0, "In2.Cu": 1000.0, "B.Cu": 1.5}, "via_cost": 40,
                   "plane_via_cost": 5, "ripup_cost": 100, "passes": 40, "optimizer": True,
                   "class_layers": {"Motor": ["F.Cu"], "VMOT": ["F.Cu"]}},
        # design currents for the copper report: (net, A, why)
        "currents": [("VMOT", 0.65, "one bridge, its VM stubs; the In2 plane carries the 2.3 A total"),
                     ("VMOT", 5.0, "fuse rating, a failed driver, fault only")]
        + [(n, 0.65, "bridge limit") for n in MOTOR_NETS if not n.startswith("MOT_S")]
        + [(n, 0.33, "side-brush limit") for n in MOTOR_NETS if n.startswith("MOT_S")]
        + [("+3V3_AON", 0.2, "both encoder switches at their limit")],
    }


# ---------------------------------------------------------------------------------------------------------------- reports
REFERENCE = {"F.Cu": ("In1.Cu", "GND"), "In2.Cu": ("In1.Cu", "GND"), "B.Cu": ("In2.Cu", "VMOT")}
PLANES = (("In1.Cu", "GND"), ("In2.Cu", "VMOT"))
GAP_MIN = 1.0          # a run of a track this long or longer with no plane copper under it counts as a gap crossing (a 0.6 mm
                       # via's anti-pad, 1.2 mm across, is crossed for less than that by a track that keeps its clearance)
OWN_HOLE = 0.35        # the anti-pad around a track's own via or pin (pad radius + the plane's 0.3 mm + 0.05) is not a gap
OPENING_MIN = 2.0      # plane openings reported: larger than this across


def _pieces(b, lname, net):
    f = R._filled(b, net, R.LAYER[lname])
    f.Simplify()
    out = []
    for i in range(f.OutlineCount()):
        a = (abs(f.Outline(i).Area()) - sum(abs(f.Hole(i, h).Area()) for h in range(f.HoleCount(i)))) / 1e12
        out.append((a, i))
    out.sort(reverse=True)
    return f, out


def _openings(b, f, idx, net):
    """The holes of piece idx of the filled plane f wider than OPENING_MIN: (w, h, centre, what lies in it), and the thermal
    reliefs of the plane net's own through-hole pins (the gap round the pin, crossed by its spokes) apart."""
    items = []
    for v in b.GetTracks():
        if v.GetClass() == "PCB_VIA" and v.GetNetname() != net:
            items.append((S.rel(v.GetPosition()), f"via {v.GetNetname()}"))
    for fp in b.GetFootprints():
        for p in fp.Pads():
            if p.HasHole():
                name = f"{fp.GetReference()}.{p.GetNumber()}" if p.GetNetname() else f"{fp.GetReference()} hole"
                items.append((S.rel(p.GetPosition()), ("thermal " if p.GetNetname() == net else "") + name))
    out, thermal = [], []
    for h in range(f.HoleCount(idx)):
        hole = f.Hole(idx, h)
        bb = hole.BBox()
        w, hh = R.mm(bb.GetWidth()), R.mm(bb.GetHeight())
        if max(w, hh) <= OPENING_MIN:
            continue
        inside = [what for (x, y), what in items if hole.PointInside(S.pt(x, y))]
        if len(inside) == 1 and inside[0].startswith("thermal "):
            thermal.append(inside[0].split(" ", 1)[1])
            continue
        out.append((max(w, hh), w, hh, S.rel(bb.Centre()), inside))
    out.sort(reverse=True)
    return out, thermal


def plane_report(board_file):
    """The inner layers: the pieces of the two planes with their copper share, their openings over OPENING_MIN (merged
    anti-pads; the single anti-pad of a through-hole pin is named as such), the tracks on In1 and In2, and the tracks that cross a
    gap in the plane next to them (REFERENCE: F.Cu and In2 over the In1 ground, B.Cu over the In2 VMOT plane). Printed; returns
    stats."""
    import pcbnew
    b = pcbnew.LoadBoard(board_file)
    W, H = SIZE
    out, stats = [], {}
    for lname, net in PLANES:
        f, pieces = _pieces(b, lname, net)
        areas = [a for a, _i in pieces]
        small = [f"{a:.1f} at ({S.rel(f.Outline(i).BBox().Centre())[0]:.1f}, {S.rel(f.Outline(i).BBox().Centre())[1]:.1f})"
                 for a, i in pieces[1:]]
        out.append(f"plane {net} on {lname}: {len(areas)} pieces, {sum(areas):.0f} mm2 ({100 * sum(areas) / (W * H):.0f} % of the "
                   f"board), largest {areas[0] if areas else 0:.0f} mm2" + (f"; the others (mm2): {', '.join(small)}" if small else ""))
        stats[f"pieces_{lname}"] = len(areas)
        stats[f"share_{lname}"] = sum(areas) / (W * H)
        if pieces:
            ops, thermal = _openings(b, f, pieces[0][1], net)
            single = [o for o in ops if len(o[4]) == 1 and not o[4][0].startswith("via")]
            merged = [o for o in ops if o not in single]
            stats[f"openings_{lname}"] = merged
            by_ref = collections.defaultdict(list)
            for m, w, hh, _c, inside in single:
                by_ref[inside[0].split(".")[0].split(" ")[0]].append(m)
            out.append(f"  openings over {OPENING_MIN} mm across: {len(merged)} merged (more than one hole, or a via)"
                       + (f"; single through-hole pins' anti-pads: " + ", ".join(
                           f"{r} {len(v)} ({min(v):.1f} to {max(v):.1f} mm)" for r, v in sorted(by_ref.items())) if single else "")
                       + (f"; thermal reliefs of its own pins: {', '.join(thermal)}" if thermal else ""))
            for m, w, hh, (cx, cy), inside in merged:
                kinds = collections.Counter(s.split(".")[0] if "." in s and not s.startswith("via") else s for s in inside)
                what = ", ".join(f"{n} x {k}" if n > 1 else k for k, n in sorted(kinds.items()))
                out.append(f"    {w:.1f} x {hh:.1f} mm at ({cx:.1f}, {cy:.1f}): {what}")
    tracks = [t for t in b.GetTracks() if t.GetClass() != "PCB_VIA"]
    for lname, net in PLANES:
        on = [t for t in tracks if t.GetLayer() == R.LAYER[lname]]
        nets = sorted({t.GetNetname() for t in on})
        out.append(f"tracks on {lname}: {len(on)} segments, {sum(R.mm(t.GetLength()) for t in on):.0f} mm"
                   + (f", nets {', '.join(nets)}" if nets else ""))
        stats[f"tracks_{lname}"] = len(on)
    planes = {k: R._filled(b, net, R.LAYER[lay]) for k, (lay, net) in REFERENCE.items()}
    own, pins = collections.defaultdict(list), []        # own: holes per net (x, y, anti-pad radius); pins: through-hole pads
    for v in b.GetTracks():
        if v.GetClass() == "PCB_VIA":
            x, y = S.rel(v.GetPosition())
            own[v.GetNetname()].append((x, y, R.mm(v.GetWidth(R.LAYER["F.Cu"])) / 2 + OWN_HOLE))
    for fp in b.GetFootprints():
        for pad in fp.Pads():
            if pad.GetAttribute() == pcbnew.PAD_ATTRIB_PTH:
                x, y = S.rel(pad.GetPosition())
                own[pad.GetNetname()].append((x, y, R.mm(max(pad.GetSize().x, pad.GetSize().y)) / 2 + OWN_HOLE))
                pins.append((fp.GetReference(), x, y))
    gaps = []
    for t in tracks:
        lname, net = R.LAYER_NAME[t.GetLayer()], t.GetNetname()
        if lname not in REFERENCE or net in ("GND", "VMOT"):      # the plane nets' own ties and stubs
            continue
        a, c = S.rel(t.GetStart()), S.rel(t.GetEnd())
        n = max(1, int(math.hypot(c[0] - a[0], c[1] - a[1]) / 0.05))
        run = 0.0
        for k in range(n + 1):
            x, y = a[0] + (c[0] - a[0]) * k / n, a[1] + (c[1] - a[1]) * k / n
            if planes[lname].Contains(S.pt(x, y)) or any(math.hypot(x - hx, y - hy) <= r for hx, hy, r in own[net]):
                run = 0.0
                continue
            run += math.hypot(c[0] - a[0], c[1] - a[1]) / n
            if run >= GAP_MIN:
                near = min(((math.hypot(x - px, y - py), ref) for ref, px, py in pins), default=(99, ""))
                gaps.append((net, lname, round(x, 1), round(y, 1), near[1] if near[0] < 1.6 else "vias"))
                break
    where = collections.Counter(g[4] for g in gaps)
    out.append(f"tracks over a gap of {GAP_MIN} mm or more in the plane beside them (own pin and via anti-pads left out): "
               f"{len(gaps)}" + (" (" + ", ".join(f"{k} {v}" if k == "vias" else f"at {k}'s pins {v}"
                                                  for k, v in where.most_common()) + ")" if gaps else ""))
    for g in gaps:
        out.append(f"  {g[0]} on {g[1]} at ({g[2]}, {g[3]}), " + ("between vias" if g[4] == "vias" else f"between {g[4]} pins"))
    stats["gap_crossings"] = gaps
    print("\n".join(out))
    return stats


# the parts whose power vias are reported: (address, what)
POWER_PARTS = [(u, f"driver {c}") for c, u in (("U6", "mot.ch_l.u"), ("U5", "mot.ch_b.u"), ("U18", "mot.ch_s.u"), ("U7", "mot.ch_r.u"))]
DECOUPLING = [(f"mot.ch_{c}.{k}", f"mot.ch_{c}.u") for c in "lbsr" for k in ("cvm1", "cvm2", "cbulk")]


PLATING_MM = 0.020    # copper in a via barrel: 20 um assumed; PCBWay's capabilities page gives 18-25 um hole copper, normal process, no average (pcb/PCBWAY.md, read 2026-12-08)


def via_rise(amps, drill_mm, plating=PLATING_MM, outer=False):
    """Temperature rise (C) of one via barrel by IPC-2221 (I = k * dT^0.44 * A^0.725, A in mil2), the barrel taken as a track of
    cross-section pi * t * (d + t). k = 0.024 (inner layer) by default: the conservative constant for a barrel inside the board."""
    area = math.pi * plating * (drill_mm + plating) / 0.0254 ** 2
    k = 0.048 if outer else 0.024
    return (amps / (k * area ** 0.725)) ** (1 / 0.44)


def _key(it):
    """An item's identity (pcbnew hands out a new Python object on every call)."""
    if it.GetClass() == "PAD":
        return ("pad", it.GetParentFootprint().GetReference(), it.GetNumber())
    return ("track", it.m_Uuid.AsString())


def _groups(b, net):
    """Copper of one net joined by touching (tracks, vias, pads), the planes and pours left out: a list of groups, each a list
    of items."""
    import pcbnew
    items = [t for t in b.GetTracks() if t.GetNetname() == net]
    items += [p for f in b.GetFootprints() for p in f.Pads() if p.GetNetname() == net]
    parent = list(range(len(items)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    shapes = []
    for it in items:
        per = {}
        for L in (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu):
            if it.IsOnLayer(L):
                per[L] = it.GetEffectiveShape(L)
        shapes.append(per)
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            for L, s in shapes[i].items():
                if L in shapes[j] and s.Collide(shapes[j][L], 0):
                    parent[find(i)] = find(j)
                    break
    g = collections.defaultdict(list)
    for i, it in enumerate(items):
        g[find(i)].append(it)
    return list(g.values())


def power_report(board_file):
    """Vias per place where the motor supply or a motor output changes layer, the drivers' ground vias, and each decoupling and
    bulk capacitor's nearest via of each of its nets (along its tracks)."""
    import pcbnew
    b = pcbnew.LoadBoard(board_file)
    fps = {S.addr_of(f): f for f in b.GetFootprints()}
    out = []

    def via_txt(vs):
        k = collections.Counter(f"{R.mm(v.GetWidth(pcbnew.F_Cu)):.1f}/{R.mm(v.GetDrillValue()):.1f}" for v in vs)
        return " + ".join(f"{n} x {s}" for s, n in sorted(k.items())) or "none"
    by_net = {n: _groups(b, n) for n in ("VMOT", "GND")}
    out.append(f"VMOT, each group of F.Cu copper that leaves through vias into the In2 plane (current shared equally by its vias; "
               f"IPC-2221 rise with the inner-layer constant, barrel plated {1000 * PLATING_MM:.0f} um, assumed):")
    def pads_of(grp):
        return sorted(f"{p.GetParentFootprint().GetReference()}.{p.GetNumber()}" for p in grp if p.GetClass() == "PAD")
    for grp in sorted(by_net["VMOT"], key=lambda g: [S.natural_addr(s) for s in pads_of(g)]):
        pads = pads_of(grp)
        vs = [v for v in grp if v.GetClass() == "PCB_VIA"]
        th = any(p.GetClass() == "PAD" and p.HasHole() for p in grp)
        txt = f"  {', '.join(pads) or 'no pad'}: {len(vs)} vias ({via_txt(vs)})"
        if th:
            txt += " - through-hole pins, straight into the plane"
        drv = [p.GetParentFootprint().GetReference() for p in grp if p.GetClass() == "PAD" and p.GetParentFootprint().GetReference()
               in {fps[u].GetReference() for u, _w in POWER_PARTS}]
        if vs and (drv or any(p.startswith(("C49", "C44", "C92", "C67")) for p in pads)):
            amps = [(0.33 if drv == ["U18"] else 0.65, "bridge limit" if drv else "one bridge's current, assumed")]
            if drv:
                amps.append((5.0, "fuse, a failed driver"))
            drill = min(R.mm(v.GetDrillValue()) for v in vs)
            txt += "; " + ", ".join(f"{a:.2f} A ({why}): {a / len(vs):.2f} A per via, rise {via_rise(a / len(vs), drill):.0f} C"
                                    for a, why in amps)
        out.append(txt)
    out.append("ground at each driver (tracks from the thermal pad and pin 7, the pour left out):")
    for u, what in POWER_PARTS:
        pad = [p for p in fps[u].Pads() if p.GetNumber() == "9"][0]
        grp = next(g for g in by_net["GND"] if any(_key(it) == _key(pad) for it in g))
        vs = [v for v in grp if v.GetClass() == "PCB_VIA"]
        out.append(f"  {fps[u].GetReference()} ({what}): {len(vs)} vias ({via_txt(vs)})")
    for n in MOTOR_NETS:
        vs = [v for v in b.GetTracks() if v.GetNetname() == n and v.GetClass() == "PCB_VIA"]
        lays = sorted({R.LAYER_NAME[t.GetLayer()] for t in b.GetTracks() if t.GetNetname() == n and t.GetClass() != "PCB_VIA"})
        if vs or lays != ["F.Cu"]:
            out.append(f"  motor output {n}: layers {', '.join(lays)}, {len(vs)} vias ({via_txt(vs)})")
    out.append(f"motor outputs: " + ("all on F.Cu, no via" if all(
        not [v for v in b.GetTracks() if v.GetNetname() == n and v.GetClass() == "PCB_VIA"] for n in MOTOR_NETS) else "see above"))
    out.append("decoupling and bulk capacitors (centre of the pad to the nearest via joined to it by track):")
    for cap, u in DECOUPLING:
        c = fps[cap]
        parts = []
        for pad in sorted(c.Pads(), key=lambda p: p.GetNumber()):
            net = pad.GetNetname()
            grp = next((g for g in by_net.get(net, []) if any(_key(it) == _key(pad) for it in g)), [])
            vs = [v for v in grp if v.GetClass() == "PCB_VIA"]
            px, py = S.rel(pad.GetPosition())
            if vs:
                d = min(math.hypot(S.rel(v.GetPosition())[0] - px, S.rel(v.GetPosition())[1] - py) for v in vs)
                parts.append(f"{net} {len(vs)} vias, nearest {d:.1f} mm")
            else:
                parts.append(f"{net} no via on its tracks")
        out.append(f"  {c.GetReference()} ({fps[u].GetReference()}): " + "; ".join(parts))
    print("\n".join(out))


def inner_pictures(board_file):
    """layout_drives_in1.png and layout_drives_in2.png: the inner layers as filled (planes, anti-pads, any track)."""
    build = os.path.join(HERE, "build")
    os.makedirs(build, exist_ok=True)
    for lname, name in (("In1.Cu", "layout_drives_in1"), ("In2.Cu", "layout_drives_in2")):
        svg = os.path.join(build, name + ".svg")
        S.run(["kicad-cli", "pcb", "export", "svg", "--layers", f"Edge.Cuts,{lname}", "--mode-single", "--page-size-mode", "2",
               "--exclude-drawing-sheet", "-o", svg, board_file])
        S.run(["inkscape", svg, "-o", os.path.join(HERE, name + ".png"), "-w", str(int(round(20 * SIZE[0]))), "-b", "white"])
        os.remove(svg)


def main():
    board_file = os.path.join(HERE, "layouts", "default", "default.kicad_pcb")
    args = sys.argv[1:]
    if args and args[0] in ("autoroute", "adopt", "planes"):
        if args[0] == "planes":
            plane_report(board_file)
            power_report(board_file)
            return
        S.run_board(make_cfg, SIZE, "layout_drives")
        return
    try:
        S.run_board(make_cfg, SIZE, "layout_drives")
        status = 0
    except SystemExit as e:
        status = e.code
    if "--trial" not in args:
        plane_report(board_file)
        power_report(board_file)
        if "--no-pictures" not in args:
            inner_pictures(board_file)
    sys.exit(status)


if __name__ == "__main__":
    main()
