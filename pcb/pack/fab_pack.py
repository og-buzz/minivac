#!/usr/bin/env python3
"""Manufacturing files for the pack board, for JLCPCB, into fab/.

    python3 fab_pack.py        (after layout_pack.py; needs kicad-cli)

Writes
  fab/gerber/            Gerbers (Protel extensions: .GTL .GBL .GTO .GBO .GTS .GBS .GTP .GBP .GM1) and the
                         Excellon drill files (PTH and NPTH apart, mm, decimal), coordinates from the board's
                         auxiliary origin (the outline's top-left corner, set by outline_rect.py)
  fab/pack-gerber.zip    the same files zipped, the file JLCPCB takes
  fab/pack-bom.csv       BOM in JLCPCB's assembly format: Comment, Designator, Footprint, LCSC Part #
  fab/pack-cpl.csv       placement in JLCPCB's format: Designator, Mid X, Mid Y, Layer, Rotation (KiCad's
                         rotation written as 0..360, no other change: check the polarised parts in JLCPCB's preview, see README)
  fab/pcbway/            the PCBWay set (../pcbway_fab.py): pack-gerber.zip (a copy), pack-bom.csv, pack-centroid.csv
Not in the BOM and placement files: the wire pads W1..W8, the test pads TP1..TP6 and the holes H1, H2 (no parts).
The fuse F1 is a surface-mount part and is in both files.
"""
import csv
import os
import shutil
import subprocess
import sys
import zipfile

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
BOARD_FILE = os.path.join(HERE, "layouts", "default", "default.kicad_pcb")
FAB = os.path.join(HERE, "fab")
GERBER_DIR = os.path.join(FAB, "gerber")
LAYERS = "F.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts"
HAND_SOLDERED = set()          # nothing is soldered by hand on this board but the wires (they are pads, not parts)
# value text for the Comment column, by LCSC number (from the part lines in protector.ato and main.ato)
COMMENT = {
    "C2876947": "BQ7791501PWR",
    "C471056": "CSD17581Q5A",
    "C326588": "4mR 1% 2W 2512 PA2512FKF7W0R004E",
    "C29936": "1uF 25V X7R 0603",
    "C14663": "100nF 50V X7R 0603",
    "C60580": "1N4148WS",
    "C52809": "MMSZ5246BT1G 16V zener",
    "C22775": "100R 1% 0603",
    "C21190": "1k 1% 0603",
    "C25804": "10k 1% 0603",
    "C25803": "100k 1% 0603",
    "C22935": "1M 1% 0603",
    "C44480": "15A 65V fuse 0451015.MRL 2410",
    "C22389963": "NTC 10k 5% B3380 0603 KNTC0603/10KJ3380",
    "C26096": "3.3M 1% 0603",
    "C23162": "4.7k 1% 0603",
    "C23178": "470k 1% 0603",
}


def field(fp, name):
    return fp.GetFieldByName(name).GetText() if fp.HasFieldByName(name) else ""


def assembled(fp):
    return not (fp.IsExcludedFromBOM() or fp.IsExcludedFromPosFiles() or fp.IsDNP()
                or fp.GetReference() in HAND_SOLDERED)


def natural(ref):
    import re
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", ref)]


def run(args):
    r = subprocess.run(args, capture_output=True, text=True)
    if r.returncode:
        sys.exit("failed: " + " ".join(args) + "\n" + r.stdout + r.stderr)


def main():
    board = pcbnew.LoadBoard(BOARD_FILE)
    if os.path.isdir(GERBER_DIR):
        shutil.rmtree(GERBER_DIR)
    os.makedirs(GERBER_DIR)
    run(["kicad-cli", "pcb", "export", "gerbers", "--layers", LAYERS, "--subtract-soldermask", "--no-x2",
         "--no-netlist", "--use-drill-file-origin", "-o", GERBER_DIR + os.sep, BOARD_FILE])
    run(["kicad-cli", "pcb", "export", "drill", "--format", "excellon", "--drill-origin", "plot",
         "--excellon-units", "mm", "--excellon-zeros-format", "decimal", "--excellon-oval-format", "alternate",
         "--excellon-separate-th", "--generate-map", "--map-format", "gerberx2", "-o", GERBER_DIR + os.sep,
         BOARD_FILE])
    zpath = os.path.join(FAB, "pack-gerber.zip")
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for name in sorted(os.listdir(GERBER_DIR)):
            info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))   # fixed date: same zip every run
            with open(os.path.join(GERBER_DIR, name), "rb") as f:
                z.writestr(info, f.read(), zipfile.ZIP_DEFLATED)

    # BOM: one line per part number
    groups = {}
    for fp in board.GetFootprints():
        if not assembled(fp):
            continue
        lcsc = field(fp, "LCSC")
        if not lcsc.startswith("C"):
            sys.exit(f"{fp.GetReference()} has no LCSC number ({lcsc!r})")
        key = (lcsc, fp.GetFPID().GetLibItemName().wx_str())
        groups.setdefault(key, []).append(fp.GetReference())
    with open(os.path.join(FAB, "pack-bom.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
        for (lcsc, fpname), refs in sorted(groups.items(), key=lambda kv: natural(sorted(kv[1], key=natural)[0])):
            w.writerow([COMMENT.get(lcsc, lcsc), ",".join(sorted(refs, key=natural)), fpname, lcsc])

    # placement: KiCad's own position file, from the auxiliary origin, renamed to JLCPCB's columns
    tmp = os.path.join(FAB, "kicad-pos.csv")
    run(["kicad-cli", "pcb", "export", "pos", "--format", "csv", "--units", "mm", "--side", "front",
         "--use-drill-file-origin", "--exclude-dnp", "-o", tmp, BOARD_FILE])
    keep = {fp.GetReference() for fp in board.GetFootprints() if assembled(fp)}
    rows = []
    with open(tmp) as f:
        for r in csv.DictReader(f):
            if r["Ref"] in keep:
                rows.append([r["Ref"], r["PosX"] + "mm", r["PosY"] + "mm",
                             "Top" if r["Side"] == "top" else "Bottom", f"{float(r['Rot']) % 360:g}"])
    os.remove(tmp)
    missing = keep - {r[0] for r in rows}
    if missing:
        sys.exit("not in KiCad's position file: " + ", ".join(sorted(missing)))
    with open(os.path.join(FAB, "pack-cpl.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
        for r in sorted(rows, key=lambda r: natural(r[0])):
            w.writerow(r)
    sys.path.insert(0, os.path.join(HERE, ".."))
    import pcbway_fab
    pcbway_fab.write(board, BOARD_FILE, FAB, "pack", zpath)
    print(f"fab/: {len(os.listdir(GERBER_DIR))} Gerber and drill files, pack-gerber.zip, "
          f"pack-bom.csv ({len(groups)} lines, {len(keep)} parts), pack-cpl.csv ({len(rows)} parts); "
          f"hand soldered, not in the assembly files: {', '.join(sorted(HAND_SOLDERED))}")


if __name__ == "__main__":
    main()
