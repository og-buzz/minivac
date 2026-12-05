#!/usr/bin/env python3
"""Manufacturing files of the main board for JLCPCB, into fab/ (used by `layout_main.py fab`).

Writes
  fab/gerber/              Gerbers of the six copper layers, both masks, pastes and silkscreens and the edge, and the Excellon drill
                           files (plated and non-plated apart, mm, decimal), all from the board's auxiliary origin (the robot origin,
                           set by ../outline.py), so that the placement file below uses the same coordinates
  fab/main-gerber.zip      the same files zipped: the file JLCPCB takes
  fab/main-bom.csv         assembly BOM in JLCPCB's format: Comment, Designator, Footprint, LCSC Part #
  fab/main-cpl.csv         placement in JLCPCB's format: Designator, Mid X, Mid Y, Layer, Rotation (both sides; KiCad's rotation
                           written as 0..360 with no correction: check every part of ROTATION_CHECK in JLCPCB's preview)
  fab/hand-fitted.csv      the parts JLCPCB will not place (no LCSC number, through hole, or flagged in ../BOM.md), with the reason
The parts of the last file are left out of the BOM and the placement file.
  fab/pcbway/              the PCBWay set (../pcbway_fab.py): main-gerber.zip (a copy), main-bom.csv with ALL parts (the hand-fitted ones
                           marked "previously hand-fitted"), main-centroid.csv

Nothing is written while KiCad's design-rule check of the board shows an unconnected item or an error of any kind (`drc_gate`):
a board with open connections or rule errors must not reach an order. Warnings (silkscreen, library mismatch) do not stop it.
"""
import csv
import os
import re
import shutil
import subprocess
import sys
import zipfile

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
FAB = os.path.join(HERE, "fab")
GERBER_DIR = os.path.join(FAB, "gerber")
LAYERS = "F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts"
BOM_MD = os.path.join(HERE, "..", "BOM.md")


def field(fp, name):
    return fp.GetFieldByName(name).GetText() if fp.HasFieldByName(name) else ""


def natural(ref):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", ref)]


def run(args):
    r = subprocess.run(args, capture_output=True, text=True)
    if r.returncode:
        sys.exit("failed: " + " ".join(args) + "\n" + r.stdout + r.stderr)


def flagged_lcsc():
    """LCSC numbers that ../BOM.md (main board table) flags OUT (stock 0) or '?' (not found or not an exact match)."""
    out = {}
    txt = open(BOM_MD).read()
    sec = txt[txt.index("## Main board"):txt.index("## Pack board")]
    for line in sec.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 8 and re.fullmatch(r"C\d+", cells[1]):
            flag = cells[-1]
            if flag in ("OUT", "?"):
                out[cells[1]] = "BOM.md: " + ("out of stock (OUT)" if flag == "OUT" else "not found / not an exact match (?)")
    return out


def classify(board):
    """(assembled footprints, hand-fitted [(ref, part, lcsc, reason)])."""
    flags = flagged_lcsc()
    asm, hand = [], []
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        lcsc = field(fp, "LCSC")
        part = (field(fp, "Manufacturer") + " " + field(fp, "Partnumber")).strip()
        pads = list(fp.Pads())
        if not pads or all(p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH for p in pads):
            continue                                         # mounting holes: no part
        reason = None
        if not re.fullmatch(r"C\d+", lcsc):
            reason = "no LCSC number (hand-made part: test pad, debug pads, connector)"
        elif any(p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH for p in pads) and "TYPE-C-31-M-12" not in part:
            reason = "through hole"          # (the USB-C receptacle's shell pegs go through the board, but JLCPCB places it as SMD)
        elif lcsc in flags:
            reason = flags[lcsc]
        if ref == "J16":
            reason = "Tag-Connect TC2030 footprint: pads only, no part"
        if reason and ref.startswith("TP"):
            continue                                         # test pads: copper only, nothing to fit
        if reason:
            hand.append((ref, part, lcsc, reason))
        else:
            asm.append(fp)
    return asm, hand


def drc_gate(board_file):
    """KiCad's DRC of the board as it is saved (all severities, the project's rules unchanged): returns (unconnected items,
    {error type: count}). The report goes to build/, never to fab/."""
    import json
    out = os.path.join(HERE, "build", "fab_gate_drc.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    if os.path.exists(out):
        os.remove(out)
    subprocess.run(["kicad-cli", "pcb", "drc", "--format", "json", "--severity-all", "--units", "mm", "-o", out, board_file],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if not os.path.exists(out):
        sys.exit("fab: refused, kicad-cli pcb drc wrote no report (nothing written)")
    d = json.load(open(out))
    errors = {}
    for v in d.get("violations", []):
        if v.get("severity") == "error":
            errors[v["type"]] = errors.get(v["type"], 0) + 1
    return len(d.get("unconnected_items", [])), errors


def main(board_file):
    unconnected, errors = drc_gate(board_file)
    if unconnected or errors:
        sys.exit("fab: refused, the board is not finished: KiCad's DRC shows "
                 f"{unconnected} unconnected items and {sum(errors.values())} errors"
                 + (" (" + ", ".join(f"{k} {n}" for k, n in sorted(errors.items())) + ")" if errors else "")
                 + ". Nothing was written; fab/ is left as it is.")
    board = pcbnew.LoadBoard(board_file)
    if os.path.isdir(GERBER_DIR):
        shutil.rmtree(GERBER_DIR)
    os.makedirs(GERBER_DIR)
    run(["kicad-cli", "pcb", "export", "gerbers", "--layers", LAYERS, "--subtract-soldermask", "--no-x2",
         "--no-netlist", "--use-drill-file-origin", "-o", GERBER_DIR + os.sep, board_file])
    run(["kicad-cli", "pcb", "export", "drill", "--format", "excellon", "--drill-origin", "plot",
         "--excellon-units", "mm", "--excellon-zeros-format", "decimal", "--excellon-oval-format", "alternate",
         "--excellon-separate-th", "--generate-map", "--map-format", "gerberx2", "-o", GERBER_DIR + os.sep, board_file])
    zpath = os.path.join(FAB, "main-gerber.zip")
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for name in sorted(os.listdir(GERBER_DIR)):
            info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))   # fixed date: the same zip every run
            with open(os.path.join(GERBER_DIR, name), "rb") as f:
                z.writestr(info, f.read(), zipfile.ZIP_DEFLATED)

    asm, hand = classify(board)
    groups = {}
    for fp in asm:
        key = (field(fp, "LCSC"), str(fp.GetFPID().GetLibItemName()), field(fp, "Partnumber"))
        groups.setdefault(key, []).append(fp.GetReference())
    with open(os.path.join(FAB, "main-bom.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
        for (lcsc, fpname, pn), refs in sorted(groups.items(), key=lambda kv: natural(sorted(kv[1], key=natural)[0])):
            w.writerow([pn or lcsc, ",".join(sorted(refs, key=natural)), fpname, lcsc])

    tmp = os.path.join(FAB, "kicad-pos.csv")
    run(["kicad-cli", "pcb", "export", "pos", "--format", "csv", "--units", "mm", "--side", "both",
         "--use-drill-file-origin", "-o", tmp, board_file])
    keep = {fp.GetReference() for fp in asm}
    rows = []
    with open(tmp) as f:
        for r in csv.DictReader(f):
            if r["Ref"] in keep:
                rows.append([r["Ref"], r["PosX"] + "mm", r["PosY"] + "mm", "Top" if r["Side"] == "top" else "Bottom",
                             f"{float(r['Rot']) % 360:g}"])
    os.remove(tmp)
    missing = keep - {r[0] for r in rows}
    if missing:
        sys.exit("not in KiCad's position file: " + ", ".join(sorted(missing, key=natural)))
    with open(os.path.join(FAB, "main-cpl.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
        for r in sorted(rows, key=lambda r: natural(r[0])):
            w.writerow(r)
    with open(os.path.join(FAB, "hand-fitted.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Designator", "Part", "LCSC", "Why JLCPCB does not place it"])
        for row in sorted(hand, key=lambda r: natural(r[0])):
            w.writerow(row)
    # parts whose rotation must be checked in JLCPCB's preview: everything polarised or with more than two pads
    polarised = ("EEHZA1E101XP",)          # the 100 uF hybrid electrolytic capacitors
    rot = sorted({fp.GetReference() for fp in asm if len({p.GetNumber() for p in fp.Pads() if p.GetNumber()}) > 2
                  or fp.GetReference()[0] in "DQU" or fp.GetReference().startswith(("LED", "BUZ"))
                  or field(fp, "Partnumber") in polarised}, key=natural)
    with open(os.path.join(FAB, "rotation-check.txt"), "w") as f:
        f.write("Check the rotation of these parts in JLCPCB's placement preview (polarised or more than two pads):\n")
        f.write(", ".join(rot) + "\n")
    sys.path.insert(0, os.path.join(HERE, ".."))
    import pcbway_fab
    pcbway_fab.write(board, board_file, FAB, "main", zpath, {ref: reason for ref, _part, _lcsc, reason in hand
                                                      if ref != "J16"})   # J16 is pads only: no part
    print(f"fab/: {len(os.listdir(GERBER_DIR))} Gerber and drill files, main-gerber.zip; main-bom.csv ({len(groups)} lines, "
          f"{len(asm)} parts: {sum(1 for fp in asm if not fp.IsFlipped())} top, {sum(1 for fp in asm if fp.IsFlipped())} bottom); "
          f"main-cpl.csv ({len(rows)}); hand-fitted.csv ({len(hand)}); rotation-check.txt ({len(rot)})")
    return asm, hand, rot


if __name__ == "__main__":
    main(os.environ.get("LAYOUT_BOARD", os.path.join(HERE, "layouts", "default", "default.kicad_pcb")))
