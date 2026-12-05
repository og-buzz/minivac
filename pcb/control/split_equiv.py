#!/usr/bin/env python3
"""Prove that the three boards of the split (pcb/power, pcb/drives, pcb/control), joined through their seam connectors, make the
circuit of the old single board (pcb/board), apart from the listed additions.

    python3 split_equiv.py            # from any folder; reads the four board files, prints the comparison, exits 1 on any difference

What it compares (everything is read from the KiCad board files that `ato build` writes; nothing from the .ato sources):
  1. Parts: every footprint of the old board (the four mounting holes aside) must be on exactly one new board, with the same designator,
     the same atopile address, the same maker part number, LCSC number and footprint, and the same pad numbers. Every footprint of a new
     board that is not on the old board must be in ADDITIONS below.
  2. Seams: the connectors of one seam column (SEAMS below) are joined pin k to pin k. Every pin must carry a net of the same name on every
     board of its column (the pinout is the same at both ends), and each column's connectors must have the same pin count.
  3. Connections: the nets of the three boards are joined through the seam pins (union-find on (board, net)). Each joined net, with its
     pads on the seam connectors left out, must hold exactly the pads (designator.pad) of one net of the old board, and carry its name;
     every old net must be matched. A name used on two boards but not joined through a seam is reported as an error.
"""
import collections
import os
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.dirname(HERE)
OLD = os.path.join(PCB, "board", "layouts", "default", "default.kicad_pcb")
NEW = {b: os.path.join(PCB, b, "layouts", "default", "default.kicad_pcb") for b in ("power", "drives", "control")}

# Seam columns: the connectors stacked on one another, joined pin k to pin k (pcb/SPLIT.md, "Seams").
SEAMS = {
    "A (POWER-DRIVES)": [("power", "J20"), ("drives", "J22")],
    "B (DRIVES-CONTROL)": [("drives", "J23"), ("control", "J25")],
    "C (POWER-CONTROL, through DRIVES)": [("power", "J21"), ("drives", "J24"), ("control", "J26")],
}
# Footprints that exist only on the new boards: the seam connectors, three fiducials and four mounting holes per board.
ADDITIONS = {
    "power": {"J20", "J21", "FID1", "FID2", "FID3", "H1", "H2", "H3", "H4"},
    "drives": {"J22", "J23", "J24", "FID1", "FID2", "FID3", "H1", "H2", "H3", "H4"},
    "control": {"J25", "J26", "FID1", "FID2", "FID3", "H1", "H2", "H3", "H4"},
}
OLD_SKIP = {"H1", "H2", "H3", "H4"}      # the old board's mounting holes (no pads; each new board has its own four)


def field(fp, name):
    return fp.GetFieldByName(name).GetText() if fp.HasFieldByName(name) else ""


def read(path):
    b = pcbnew.LoadBoard(path)
    parts = {}
    for fp in b.GetFootprints():
        pads = collections.defaultdict(set)
        for p in fp.Pads():
            if p.GetNumber():
                pads[p.GetNumber()].add(p.GetNetname())
        parts[fp.GetReference()] = {
            "addr": field(fp, "atopile_address"), "mpn": field(fp, "Partnumber"), "lcsc": field(fp, "LCSC"),
            "fpid": str(fp.GetFPID().GetLibItemName()), "pads": dict(pads)}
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
    new_by_name = {sorted(comp_names[k])[0]: comp_pads[k] for k in comp_names}
    for nm, pads in sorted(old_nets.items()):
        got = new_by_name.get(nm)
        if got is None:
            errors.append(f"old net {nm} has no net of that name on the new boards")
        elif got != pads:
            errors.append(f"net {nm}: only on the old board {sorted(pads - got)}, only on the new boards {sorted(got - pads)}")
        else:
            matched += 1
    for nm, pads in new_by_name.items():
        if nm not in old_nets:
            errors.append(f"new net {nm} (pads {sorted(pads)}) is not on the old board")

    # ---- report
    print(f"old board: {len(old) - len(OLD_SKIP)} footprints (holes aside), {len(old_nets)} nets")
    print("new boards: " + ", ".join(f"{b} {counts[b]} of the old footprints + {len(ADDITIONS[b])} added" for b in new))
    print(f"parts: {sum(counts.values())} of {len(old) - len(OLD_SKIP)} old footprints found once each")
    for col, rows in seam_table.items():
        print(f"seam {col}: " + "  ".join(f"{k}:{nm}" for k, nm in rows))
    crossing = {nm: len(keys) for nm, keys in by_name.items()}
    multi = collections.Counter()
    for key, names in comp_names.items():
        boards = {b for (b, nm) in [k for k in parent if find(k) == key]}
        if len(boards) > 1:
            multi[len(boards)] += 1
    print(f"joined nets: {len(comp_names)}, of them on two boards: {multi[2]}, on three: {multi[3]}")
    print(f"connections: {matched} of {len(old_nets)} old nets equal (same name, same designator.pad set) after joining")
    if errors:
        print(f"\n{len(errors)} DIFFERENCES:")
        for e in errors:
            print("  " + e)
        sys.exit(1)
    print("RESULT: equal. The union of the three netlists, joined through the seam pinouts, is the old board's netlist; "
          "the only additions are the seam connectors, fiducials and mounting holes listed in ADDITIONS.")


if __name__ == "__main__":
    main()
