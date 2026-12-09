#!/usr/bin/env python3
"""Prove that the three boards of the split (pcb/power, pcb/drives, pcb/control), joined through their cable connectors, make the
circuit of the old single board (pcb/board), apart from the listed additions (cable version, pcb/SPLIT.md).

    python3 split_equiv.py            # from any folder; reads the four board files, prints the comparison, exits 1 on any difference

What it compares (everything is read from the KiCad board files that `ato build` writes; nothing from the .ato sources):
  1. Parts: every footprint of the old board (the four mounting holes aside) must be on exactly one new board, with the same designator,
     the same atopile address, the same maker part number, LCSC number and footprint, and the same pad numbers. Every footprint of a new
     board that is not on the old board must be in ADDITIONS below.
  2. Seams: the two connectors of one cable join (SEAMS below) are joined pin k to pin k (a straight cable: wire k on pin k at both ends).
     Every pin must carry a net of the same name at both ends, and the two connectors of a seam must have the same pin count and the
     same footprint. No two seams may have the same pin pitch (the smallest pad-to-pad distance, measured on the board), so that no
     cable's socket fits another seam's header (pcb/SPLIT.md, "Not reversible, not swappable": seam B 2.54 mm, seam C 2.00 mm).
  3. Connections: the nets of the three boards are joined through the seam pins (union-find on (board, net)). Each joined net, with its
     pads on the seam connectors left out, must hold exactly the pads (designator.pad) of one net of the old board, and carry its name;
     every old net must be matched. A name used on two boards but not joined through a seam is reported as an error.
  4. Known changes, each checked rather than skipped: the three spare supervisor pins that now carry the side brush (RENAMED: the old
     net's pads must be exactly the new net's pads outside the additions), and the nets that exist only between added parts
     (ADDED_NETS: every pad of such a net must be on an added part).
"""
import collections
import math
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.dirname(HERE)
OLD = os.path.join(PCB, "board", "layouts", "default", "default.kicad_pcb")
NEW = {b: os.path.join(PCB, b, "layouts", "default", "default.kicad_pcb") for b in ("power", "drives", "control")}

# Cable joins: the board connectors at the two ends of one cable, joined pin k to pin k (pcb/SPLIT.md, "Cable joins").
SEAMS = {
    "A (POWER-DRIVES, power cable)": [("power", "J20"), ("drives", "J22")],
    "B (DRIVES-CONTROL, flat cable)": [("drives", "J23"), ("control", "J25")],
    "C (POWER-CONTROL, flat cable)": [("power", "J21"), ("control", "J26")],
}
# The side-brush channel added on the DRIVES board (pcb/drives/motor_drive.ato, ch_s and j_side): driver, its five capacitors, four
# resistors and the 2-pin lead.
SIDE_BRUSH = {"U18", "C92", "C93", "C94", "C95", "C96", "R120", "R121", "R122", "R123", "J27"}
# Three 100 nF return-current capacitors added on CONTROL (review of 2026-12-09, pcb/control/main.ato c_ret1..3): each must have
# pad 1 on +3V3_AON and pad 2 on GND (checked below, RETURN_CAP_PADS), the 100 nF part of the old board's other 100 nF.
RETURN_CAPS = {"C97", "C98", "C99"}
RETURN_CAP_PADS = {"1": {"+3V3_AON"}, "2": {"GND"}}
RETURN_CAP_PART = ("CC0603KRX7R9BB104", "C14663")
# Footprints that exist only on the new boards: the cable connectors, three fiducials and four mounting holes per board, the side brush,
# the return-current capacitors.
ADDITIONS = {
    "power": {"J20", "J21", "FID1", "FID2", "FID3", "H1", "H2", "H3", "H4"},
    "drives": {"J22", "J23", "FID1", "FID2", "FID3", "H1", "H2", "H3", "H4"} | SIDE_BRUSH,
    "control": {"J25", "J26", "FID1", "FID2", "FID3", "H1", "H2", "H3", "H4"} | RETURN_CAPS,
}
# Old spare-pin nets of the supervisor that carry the side brush now (old name -> new name); their supervisor pad must be the same.
RENAMED = {"SUP_NC_PB13": "MOT_S_IN1", "SUP_NC_PB15": "MOT_S_IN2", "SUP_NC_PA2": "MOT_S_ISNS"}
# Nets between added parts only (side-brush outputs and current-mirror node).
ADDED_NETS = {"MOT_S_A", "MOT_S_B", "MOT_S_IPROPI"}
OLD_SKIP = {"H1", "H2", "H3", "H4"}      # the old board's mounting holes (no pads; each new board has its own four)


def field(fp, name):
    return fp.GetFieldByName(name).GetText() if fp.HasFieldByName(name) else ""


def read(path):
    b = pcbnew.LoadBoard(path)
    parts = {}
    for fp in b.GetFootprints():
        pads = collections.defaultdict(set)
        at = []
        for p in fp.Pads():
            if p.GetNumber():
                pads[p.GetNumber()].add(p.GetNetname())
                at.append((p.GetPosition().x / 1e6, p.GetPosition().y / 1e6))
        pitch = min((math.hypot(a[0] - c[0], a[1] - c[1]) for i, a in enumerate(at) for c in at[i + 1:]), default=0.0)
        parts[fp.GetReference()] = {
            "addr": field(fp, "atopile_address"), "mpn": field(fp, "Partnumber"), "lcsc": field(fp, "LCSC"),
            "fpid": str(fp.GetFPID().GetLibItemName()), "pads": dict(pads), "pitch": round(pitch, 2)}
    return parts


def main():
    errors = []
    old = read(OLD)
    new = {b: read(p) for b, p in NEW.items()}

    # ---- 1. parts
    where = collections.defaultdict(list)
    for b, parts in new.items():
        for ref in parts:
            if ref not in ADDITIONS[b]:
                where[ref].append(b)
    for ref, o in sorted(old.items()):
        if ref in OLD_SKIP:
            continue
        bs = where.get(ref, [])
        if len(bs) != 1:
            errors.append(f"part {ref} ({o['addr']}) is on {len(bs)} new boards: {bs}")
            continue
        n = new[bs[0]][ref]
        for k in ("addr", "mpn", "lcsc", "fpid"):
            if n[k] != o[k]:
                errors.append(f"part {ref}: {k} {o[k]!r} on the old board, {n[k]!r} on {bs[0]}")
        if set(n["pads"]) != set(o["pads"]):
            errors.append(f"part {ref}: pads differ ({sorted(o['pads'])} / {sorted(n['pads'])})")
    for ref, bs in where.items():
        if ref not in old:
            errors.append(f"part {ref} on {bs} is neither on the old board nor in ADDITIONS")
    for b, refs in ADDITIONS.items():
        for ref in refs:
            if ref not in new[b]:
                errors.append(f"addition {ref} missing on {b}")
    for ref in sorted(RETURN_CAPS):
        n = new["control"].get(ref)
        if n is None:
            continue                                # reported above as a missing addition
        if n["pads"] != RETURN_CAP_PADS:
            errors.append(f"return-current capacitor {ref}: pads {n['pads']}, not {RETURN_CAP_PADS}")
        if (n["mpn"], n["lcsc"]) != RETURN_CAP_PART:
            errors.append(f"return-current capacitor {ref}: part {n['mpn']} / {n['lcsc']}, not {RETURN_CAP_PART}")
    counts = {b: len([r for r in parts if r not in ADDITIONS[b]]) for b, parts in new.items()}

    # ---- 2. seams
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, c):
        parent[find(a)] = find(c)

    seam_refs = {(b, r) for col in SEAMS.values() for b, r in col}
    seam_fp = {}
    for col, members in SEAMS.items():
        fps = {(new[b][r]["fpid"], new[b][r]["pitch"]) for b, r in members}
        if len(fps) != 1:
            errors.append(f"seam {col}: the two ends have different footprints {sorted(fps)}")
        seam_fp[col] = sorted(fps)[0]
    for pitch in {p for _, p in seam_fp.values()}:
        cols = [c for c, (_, p) in seam_fp.items() if p == pitch]
        if len(cols) > 1:
            errors.append(f"seams {cols} have the same pin pitch {pitch} mm: one cable's socket could fit the other's header")
    seam_table = {}
    for col, members in SEAMS.items():
        pins = [set(new[b][r]["pads"]) for b, r in members]
        if any(p != pins[0] for p in pins):
            errors.append(f"seam {col}: pin sets differ: {[sorted(p, key=int) for p in pins]}")
        rows = []
        for k in sorted(pins[0], key=int):
            names = []
            for b, r in members:
                ns = new[b][r]["pads"][k]
                if len(ns) != 1:
                    errors.append(f"seam {col}: {b} {r}.{k} has nets {ns}")
                names.append(sorted(ns)[0])
            if len(set(names)) != 1 or not names[0]:
                errors.append(f"seam {col}: pin {k} carries {names} (must be one name at every end)")
            for (b, r), nm in zip(members, names):
                union((members[0][0], names[0]), (b, nm))
            rows.append((int(k), names[0]))
        seam_table[col] = rows

    # ---- 3. connections
    comp_pads = collections.defaultdict(set)
    comp_names = collections.defaultdict(set)
    for b, parts in new.items():
        for ref, p in parts.items():
            for num, nets in p["pads"].items():
                for nm in nets:
                    if not nm:
                        continue
                    key = find((b, nm))
                    comp_names[key].add(nm)
                    if (b, ref) not in seam_refs and ref not in ADDITIONS[b]:
                        comp_pads[key].add(f"{ref}.{num}")
    for key in comp_names:
        comp_pads.setdefault(key, set())
    old_nets = collections.defaultdict(set)
    for ref, p in old.items():
        if ref in OLD_SKIP:
            continue
        for num, nets in p["pads"].items():
            for nm in nets:
                if nm:
                    old_nets[nm].add(f"{ref}.{num}")
    # same name on two boards but not joined
    by_name = collections.defaultdict(set)
    for key, names in comp_names.items():
        for nm in names:
            by_name[nm].add(key)
    for nm, keys in by_name.items():
        if len(keys) > 1:
            errors.append(f"net {nm} is on more than one board but not joined through a seam")
    for key, names in comp_names.items():
        if len(names) != 1:
            errors.append(f"joined net has several names {sorted(names)}")
    matched = 0
    renamed_ok = []
    new_by_name = {sorted(comp_names[k])[0]: comp_pads[k] for k in comp_names}
    for nm, pads in sorted(old_nets.items()):
        want = RENAMED.get(nm, nm)
        got = new_by_name.get(want)
        if got is None:
            errors.append(f"old net {nm} has no net named {want} on the new boards")
        elif got != pads:
            errors.append(f"net {nm}: only on the old board {sorted(pads - got)}, only on the new boards {sorted(got - pads)}")
        elif want != nm:
            renamed_ok.append(f"{nm} -> {want} ({', '.join(sorted(pads))})")
        else:
            matched += 1
    added_ok = []
    for nm, pads in new_by_name.items():
        if nm in old_nets or nm in RENAMED.values():
            continue
        if nm in ADDED_NETS and not pads:
            added_ok.append(nm)
        else:
            errors.append(f"new net {nm} (pads outside the additions {sorted(pads)}) is not on the old board")
    for nm in ADDED_NETS - set(added_ok):
        errors.append(f"added net {nm} not found, or it reaches a part that is not an addition")

    # ---- report
    print(f"old board: {len(old) - len(OLD_SKIP)} footprints (holes aside), {len(old_nets)} nets")
    print("new boards: " + ", ".join(f"{b} {counts[b]} of the old footprints + {len(ADDITIONS[b])} added" for b in new))
    print(f"parts: {sum(counts.values())} of {len(old) - len(OLD_SKIP)} old footprints found once each")
    for col, rows in seam_table.items():
        print(f"seam {col}: " + "  ".join(f"{k}:{nm}" for k, nm in rows))
    print("seam connectors (pitch measured on the boards, all different): "
          + "; ".join(f"{c.split()[0]} {f} {p} mm" for c, (f, p) in seam_fp.items()))
    crossing = {nm: len(keys) for nm, keys in by_name.items()}
    multi = collections.Counter()
    for key, names in comp_names.items():
        boards = {b for (b, nm) in [k for k in parent if find(k) == key]}
        if len(boards) > 1:
            multi[len(boards)] += 1
    print(f"joined nets: {len(comp_names)}, of them on two boards: {multi[2]}, on three: {multi[3]}")
    print(f"connections: {matched} of {len(old_nets)} old nets equal (same name, same designator.pad set) after joining")
    print(f"known changes: {len(renamed_ok)} old spare-pin nets renamed, same pads: " + "; ".join(renamed_ok))
    print(f"added nets (only between added parts): {', '.join(sorted(added_ok))}")
    print("added parts: " + "; ".join(f"{b} {', '.join(sorted(r, key=lambda x: (x.rstrip('0123456789'), int(x[len(x.rstrip('0123456789')):]))))}"
                                      for b, r in ADDITIONS.items()))
    if errors:
        print(f"\n{len(errors)} DIFFERENCES:")
        for e in errors:
            print("  " + e)
        sys.exit(1)
    print(f"RESULT: equal. The union of the three netlists, joined through the cable pinouts, is the old board's netlist: "
          f"{matched} old nets unchanged, {len(renamed_ok)} spare-pin nets renamed to the side-brush lines (same pads); the only additions "
          "are the cable connectors, fiducials, mounting holes, the side-brush channel and CONTROL's three +3V3_AON-GND return-current "
          "capacitors listed in ADDITIONS, with the nets in ADDED_NETS.")


if __name__ == "__main__":
    main()
