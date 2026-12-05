#!/usr/bin/env python3
"""PCBWay order files for one board, written next to the JLCPCB files (called by the three fab scripts, never run on its own).

For a board `name` (main, pack or camera) this writes into <board>/fab/pcbway/
  <name>-gerber.zip        the same Gerber and drill zip as for JLCPCB (a byte-for-byte copy: nothing in the files depends on the fab house)
  <name>-bom.csv           assembly BOM: Item, Designator, Qty, Manufacturer, Manufacturer Part Number, Description, Package, Type
                           (SMD, Through-hole or Hybrid), LCSC Part # (reference), PCBWay to fit, Previously hand-fitted, Note
  <name>-centroid.csv      placement: Designator, X (mm), Y (mm), Rotation (deg), Side (Top or Bottom); KiCad's own position file from
                           the board's auxiliary origin (the origin of the Gerbers and the drill files), KiCad's rotation (counter-
                           clockwise, 0..360, no correction), Y up as in the Gerbers
Every footprint that is a part is in the BOM exactly once and in the centroid file once. Left out: mounting holes, test pads, wire pads,
the Tag-Connect footprint (all are excluded from the BOM in the board file). The through-hole parts are in the centroid file too (PCBWay
says through-hole designators may be left out; deleting those rows is harmless).
"Previously hand-fitted": the parts the JLCPCB files leave to hand soldering (no stock at JLCPCB, or through hole, or the module). PCBWay is
asked to fit them all; the owner strikes a line or lets PCBWay source it at quote time.
Maker names are as the board's part files carry them (the names LCSC shows); part numbers are the maker part numbers of those files.
"""
import csv
import os
import re
import shutil
import subprocess
import sys

import pcbnew

# Description by LCSC number: from ../BOM.md's "What it is" column, shortened, with the lines that column leaves as a category or the
# part name written out (wording taken from the part numbers, not looked up again)
DESC = {
    "C20917": 'MOSFETs',
    "C221785": 'Tactile Switches',
    "C47327217": 'Power Inductors, 4.7uH 7.07A',
    "C47327218": 'Power Inductors, 6.8uH 5.5A',
    "C60580": 'Switching Diodes',
    "C83574": 'Schottky Diodes',
    "C110493": 'Schottky Diodes',
    "C72043": 'Everlight Elec 19-217/GHC-YR1S2/3T',
    "C2286": 'LED Indication - Discrete',
    "C160355": 'Wire-to-board connector, 10A, side entry',
    "C144394": 'Wire-to-board connector, 3A',
    "C160389": 'Wire-to-board connector, 1A',
    "C160390": 'Wire-to-board connector, 1A',
    "C160391": 'Wire-to-board connector, 1A',
    "C160392": 'Wire-to-board connector, 1A',
    "C160393": 'Wire-to-board connector, 1A',
    "C173752": 'Wire-to-board connector, 2A',
    "C160405": 'Wire-to-board connector, 1A',
    "C165948": 'USB Connectors',
    "C48467": 'Disposable Fuses, 5A 125V',
    "C2988648": 'Shunt Resistors, 5mΩ ±1%',
    "C113159": 'Buzzers',
    "C264047": 'Hybrid Aluminum Electrolytic Capacitors, 100uF 25V ±20%',
    "C3010792": 'Pressure Sensors',
    "C5267399": 'STMicroelectronics LSM6DSVTR',
    "C2829307": 'Microcontroller Units',
    "C307331": 'MLCC, 100nF 50V ±10%',
    "C19666": 'MLCC, 4.7uF 16V ±10%',
    "C22389963": 'NTC Thermistors, 10kΩ ±5% at 25 C, B25/50 3380 K, 0603',
    "C29936": 'MLCC, 1uF 25V ±10%',
    "C9807": 'MLCC, 10uF 25V ±10%',
    "C13585": 'MLCC, 10uF 50V ±10%',
    "C12891": 'MLCC, 22uF 25V ±10%',
    "C50254": 'MLCC, 2.2uF 50V ±10%',
    "C76855": 'Power Inductors, 2.2uH 8.2A',
    "C2876593": 'Battery Management ICs',
    "C529277": 'MOSFETs',
    "C5218849": 'Texas Instruments DRV8231ADDAR',
    "C5736151": 'Texas Instruments ESD2CAN24DBZRQ1',
    "C2887910": 'Texas Instruments INA228AIDGSR',
    "C7836": 'Buffers, Drivers, Receivers, Transceivers',
    "C130026": 'Signal Switches, Multiplexers, Decoders',
    "C48260": 'Electrostatic and Surge Protection',
    "C465736": 'Electrostatic and Surge Protection',
    "C55266": 'Power Distribution Switches',
    "C3200405": 'DC-DC Converters',
    "C523793": 'Electrostatic and Surge Protection',
    "C21189": 'Chip resistor, 0Ω ±1%',
    "C22775": 'Chip resistor, 100Ω ±1%',
    "C21190": 'Chip resistor, 1kΩ ±1%',
    "C25804": 'Chip resistor, 10kΩ ±1%',
    "C25803": 'Chip resistor, 100kΩ ±1%',
    "C22935": 'Chip resistor, 1MΩ ±1%',
    "C22859": 'Chip resistor, 10Ω ±1%',
    "C22793": 'Chip resistor, 13.7kΩ ±1%',
    "C22843": 'Chip resistor, 1.5kΩ ±1%',
    "C22809": 'Chip resistor, 15kΩ ±1%',
    "C22975": 'Chip resistor, 2kΩ ±1%',
    "C22965": 'Chip resistor, 270kΩ ±1%',
    "C22978": 'Chip resistor, 3.3kΩ ±1%',
    "C23029": 'Chip resistor, 36.5kΩ ±1%',
    "C23179": 'Chip resistor, 470Ω ±1%',
    "C23162": 'Chip resistor, 4.7kΩ ±1%',
    "C25819": 'Chip resistor, 47kΩ ±1%',
    "C23178": 'Chip resistor, 470kΩ ±1%',
    "C23186": 'Chip resistor, 5.1kΩ ±1%',
    "C23198": 'Chip resistor, 52.3kΩ ±1%',
    "C23085": 'Chip resistor, 59kΩ ±1%',
    "C14891": 'Chip resistor, 64.9kΩ ±1%',
    "C23236": 'Chip resistor, 7.87kΩ ±1%',
    "C4212132": 'Vishay Intertech TNPW060331K2BEEA',
    "C272875": 'MLCC, 47nF 50V ±10%',
    "C115056": 'MLCC, 10nF 50V ±5%',
    "C327162": 'MLCC, 33nF 50V ±5%',
    "C100040": 'MLCC, 1nF 50V ±10%',
    "C14663": 'MLCC, 100nF 50V ±10%',
    "C185341": 'Chip resistor, 2Ω ±1%',
    "C431092": 'Plug',
    "C60580": 'Switching Diodes',
    "C44480": 'Disposable Fuses, 15A 65V very fast acting, 2410',
    "C29936": 'MLCC, 1uF 25V ±10%',
    "C2876947": 'Battery Management ICs',
    "C471056": 'MOSFETs',
    "C22775": 'Chip resistor, 100Ω ±1%',
    "C21190": 'Chip resistor, 1kΩ ±1%',
    "C25804": 'Chip resistor, 10kΩ ±1%',
    "C25803": 'Chip resistor, 100kΩ ±1%',
    "C22935": 'Chip resistor, 1MΩ ±1%',
    "C26096": 'Chip resistor, 3.3MΩ ±1%',
    "C23162": 'Chip resistor, 4.7kΩ ±1%',
    "C23178": 'Chip resistor, 470kΩ ±1%',
    "C14663": 'MLCC, 100nF 50V ±10%',
    "C326588": 'Shunt Resistors, 4mΩ ±1%',
    "C52809": 'Zener Diodes',
    "C20917": 'MOSFETs',
    "C160391": 'Wire-to-board connector, 1A',
    "C173752": 'Wire-to-board connector, 2A',
    "C2480": 'Schottky Diodes',
    "C12891": 'MLCC, 22uF 25V ±10%',
    "C22775": 'Chip resistor, 100Ω ±1%',
    "C25803": 'Chip resistor, 100kΩ ±1%',
    "C14663": 'MLCC, 100nF 50V ±10%',
    # overrides: lines where BOM.md's "what it is" is only a category or the part name
    "C20917": "N-channel MOSFET, SOT-23",
    "C221785": "Tactile switch, SMD",
    "C60580": "Switching diode 1N4148WS",
    "C83574": "Dual Schottky diode (series), SOT-23",
    "C110493": "Schottky diode, 1 A 30 V, PowerDI-123",
    "C72043": "LED, green, 0603",
    "C2286": "LED, red, 0603",
    "C160355": "Wire-to-board connector, JST VH 2-pin, side entry, 10 A",
    "C144394": "Wire-to-board connector, JST XH 3-pin, vertical, 3 A",
    "C160389": "Wire-to-board connector, JST SH 3-pin, vertical, SMD",
    "C160390": "Wire-to-board connector, JST SH 4-pin, vertical, SMD",
    "C160391": "Wire-to-board connector, JST SH 5-pin, vertical, SMD",
    "C160392": "Wire-to-board connector, JST SH 6-pin, vertical, SMD",
    "C160393": "Wire-to-board connector, JST SH 7-pin, vertical, SMD",
    "C173752": "Wire-to-board connector, JST PH 2-pin, side entry, 2 A",
    "C160405": "Wire-to-board connector, JST SH 6-pin, side entry, SMD",
    "C165948": "USB Type-C receptacle, 16-pin, SMD with through-hole shell pegs",
    "C48467": "Fuse 5 A 125 V, nano, SMD",
    "C113159": "Buzzer, 12 x 12 mm, SMD",
    "C3010792": "Pressure sensor, LGA-10",
    "C5267399": "6-axis IMU (gyro and accelerometer), LGA-14",
    "C2829307": "Microcontroller, 32-bit Arm Cortex-M0+, LQFP-64",
    "C7836": "Schmitt-trigger buffer, SOT-23-5",
    "C130026": "I2C switch (8-channel multiplexer), TSSOP-24",
    "C48260": "ESD protection diode, 1 channel, X1SON-2",
    "C465736": "ESD protection diode array, 4 channel, SOT-23-6",
    "C55266": "Current-limited power distribution switch, SOT-23-6",
    "C3200405": "Step-down DC-DC converter, SOT-583-8",
    "C523793": "Surge protection (TVS) clamp, WSON-6",
    "C5218849": "Brushed DC motor driver (H-bridge), HSOIC-8 with PowerPAD",
    "C5736151": "ESD protection diode, 2 channel, CAN-rated, SOT-23-3",
    "C2887910": "Power / energy monitor with I2C, VSSOP-10",
    "C4212132": "Thin-film chip resistor 31.2 kOhm 0.1 %, 0603",
    "C2876593": "Battery charger, 1-4 cell buck-boost, VQFN-29 (0.4 mm pitch)",
    "C529277": "N-channel MOSFET, VSON-8 3.3 x 3.3 mm",
    "C2876947": "Battery protector, 3-5 cell, TSSOP-24",
    "C471056": "N-channel MOSFET, VSONP-8 5 x 6 mm",
    "C52809": "Zener diode 16 V, SOD-123",
    "C2480": "Schottky diode 1 A 40 V, SMA",
    "C431092": "Power connector XT30PW male, 2-pin, PCB mount, right angle",
    "C47327217": "Power inductor 4.7 uH 7.07 A",
    "C47327218": "Power inductor 6.8 uH 5.5 A",
    "C76855": "Power inductor 2.2 uH 8.2 A",
    "C2988648": "Shunt resistor 5 mOhm 1 % 1 W, 1206",
    "C326588": "Shunt resistor 4 mOhm 1 % 2 W, 2512",
    "C44480": "Fuse 15 A 65 V very fast acting, 2410",
    "C22389963": "NTC thermistor 10 kOhm 5 %, B25/50 3380 K, 0603",
    "C264047": "Hybrid aluminium electrolytic capacitor 100 uF 25 V",
}
# parts that have no LCSC number
DESC_OTHER = {
    "XIAO ESP32S3 Sense": "Seeed Studio XIAO ESP32S3 Sense module (ESP32-S3, camera and microphone board), castellated, soldered flat",
}
NOTES = {
    "C431092": "LCSC lists this part as XT30PW-M30.G.Y; the board's part name is XT30PW-M (suffix differs): confirm the exact type with AMASS or at quote time",
    "C22389963": "Maker name as shown in LCSC's picture file names, unverified",
    "C2988648": "Maker name as given by LCSC, not checked",
    "C47327217": "Maker name as given by LCSC, not checked",
    "C47327218": "Maker name as given by LCSC, not checked",
    "C165948": "SMD signal pads plus through-hole shell pegs; fitted as SMD at JLCPCB",
    "C72043": "Part number from the part file (not found in the lookup database)",
    "C5267399": "Part number from the part file (not found in the lookup database); LGA, needs a stencil or hot air by hand",
    "C5218849": "Part number from the part file (not found in the lookup database)",
    "C5736151": "Part number from the part file (not found in the lookup database)",
    "C2887910": "Part number from the part file (not found in the lookup database)",
    "C4212132": "Part number from the part file (not found in the lookup database); 0.1 % part sets the 3.3 V level",
    "XIAO ESP32S3 Sense": "Module bought by the owner (Seeed SKU 113991114 noted in the repository, not re-checked); not a PCBWay-sourced part unless they quote it",
}
MAKER = {   # names the board's part files carry as LCSC shows them -> the name to write
    "Alpha & Omega Semicon": "Alpha & Omega Semiconductor",
    "Everlight Elec": "Everlight Electronics",
    "PANASONIC": "Panasonic",
    "UNI-ROYAL": "UNI-ROYAL (Uniroyal Electronics)",
    "YAGEO": "Yageo",
    "Hubei KENTO Elec": "Hubei KENTO Electronic",
    "Korean Hroparts Elec": "Korean Hroparts Elec (HRO)",
    "AMASS": "AMASS (Changzhou Amass Electronics)",
}


def natural(ref):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", ref)]


def field(fp, name):
    return fp.GetFieldByName(name).GetText() if fp.HasFieldByName(name) else ""


def part_type(fp):
    pads = [p for p in fp.Pads()]
    th = any(p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH for p in pads)
    smd = any(p.GetAttribute() in (pcbnew.PAD_ATTRIB_SMD, pcbnew.PAD_ATTRIB_CONN) for p in pads)
    if th and smd:
        return "Hybrid"
    return "Through-hole" if th else "SMD"


def parts_of(board):
    """Footprints that are parts (not excluded from the BOM in the board file)."""
    return [fp for fp in board.GetFootprints() if not fp.IsExcludedFromBOM()]


def write(board, board_file, fab_dir, name, gerber_zip, previously=None):
    """previously: {designator: reason} of the parts the JLCPCB files leave to hand soldering."""
    previously = previously or {}
    out = os.path.join(fab_dir, "pcbway")
    os.makedirs(out, exist_ok=True)
    shutil.copyfile(gerber_zip, os.path.join(out, f"{name}-gerber.zip"))
    fps = parts_of(board)
    unknown = sorted(set(previously) - {fp.GetReference() for fp in fps}, key=natural)
    if unknown:
        sys.exit("pcbway: previously hand-fitted list names footprints that are not parts: " + ", ".join(unknown))
    groups = {}
    for fp in fps:
        lcsc = field(fp, "LCSC")
        key_id = lcsc if re.fullmatch(r"C\d+", lcsc) else field(fp, "Partnumber")
        mfr, mpn = field(fp, "Manufacturer"), field(fp, "Partnumber")
        if not mfr or not mpn:
            sys.exit(f"pcbway: {fp.GetReference()} has no maker or maker part number")
        desc = DESC.get(lcsc) or DESC_OTHER.get(mpn)
        if not desc:
            sys.exit(f"pcbway: no description for {fp.GetReference()} ({mfr} {mpn}, {lcsc})")
        prev = fp.GetReference() in previously
        key = (mfr, mpn, str(fp.GetFPID().GetLibItemName()), part_type(fp), prev, previously.get(fp.GetReference(), ""), key_id)
        groups.setdefault(key, []).append(fp.GetReference())
    with open(os.path.join(out, f"{name}-bom.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Item", "Designator", "Quantity", "Manufacturer", "Manufacturer Part Number", "Description", "Package",
                    "Type", "LCSC Part # (reference)", "PCBWay to fit", "Previously hand-fitted", "Note"])
        lines = sorted(groups.items(), key=lambda kv: natural(sorted(kv[1], key=natural)[0]))
        for i, ((mfr, mpn, pkg, typ, prev, why, key_id), refs) in enumerate(lines, 1):
            lcsc = key_id if re.fullmatch(r"C\d+", key_id) else ""
            desc = DESC.get(lcsc) or DESC_OTHER[mpn]
            note = NOTES.get(key_id, "")
            w.writerow([i, ",".join(sorted(refs, key=natural)), len(refs), MAKER.get(mfr, mfr), mpn, desc, pkg, typ, lcsc, "Yes",
                        ("Yes: " + why) if prev else "", note])
    tmp = os.path.join(out, "kicad-pos.csv")
    r = subprocess.run(["kicad-cli", "pcb", "export", "pos", "--format", "csv", "--units", "mm", "--side", "both",
                        "--use-drill-file-origin", "-o", tmp, board_file], capture_output=True, text=True)
    if r.returncode:
        sys.exit("pcbway: kicad-cli pos failed\n" + r.stdout + r.stderr)
    keep = {fp.GetReference() for fp in fps}
    rows = []
    with open(tmp) as f:
        for r in csv.DictReader(f):
            if r["Ref"] in keep:
                rows.append([r["Ref"], r["PosX"], r["PosY"], f"{float(r['Rot']) % 360:g}", "Top" if r["Side"] == "top" else "Bottom"])
    os.remove(tmp)
    missing = keep - {r[0] for r in rows}
    if missing:
        sys.exit("pcbway: not in KiCad's position file: " + ", ".join(sorted(missing, key=natural)))
    with open(os.path.join(out, f"{name}-centroid.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Designator", "X (mm)", "Y (mm)", "Rotation (deg)", "Side"])
        for r in sorted(rows, key=lambda r: natural(r[0])):
            w.writerow(r)
    bom_refs = [x for refs in groups.values() for x in refs]
    assert len(bom_refs) == len(set(bom_refs)) == len(rows) == len(keep), "pcbway: BOM and centroid do not match the footprints"
    print(f"fab/pcbway/: {name}-gerber.zip, {name}-bom.csv ({len(groups)} lines, {len(bom_refs)} parts, "
          f"{sum(1 for x in bom_refs if x in previously)} previously hand-fitted), {name}-centroid.csv ({len(rows)} rows)")
