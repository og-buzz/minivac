#!/usr/bin/env python3
"""Build every part generator in cad/parts/, assemble, check interference, take pictures.

  python3 cad/build.py [--only name[,name]] [--no-pictures]

Per part: build/<name>.json, build/<name>.sc, out/<name>.step, and prints/<name>.3mf at the top of the repository (not refs).
Assembly: out/minivac_assembly.sc/.step, out/interference.json, out/*.png.
With --only, just those parts are rebuilt on their own; the assembly still uses
every part whose build/<name>.json exists and built (.sc present).
"""
import argparse, importlib.util, json, os, subprocess, sys, traceback
from concurrent.futures import ThreadPoolExecutor

CAD = os.path.dirname(os.path.abspath(__file__))
PARTS = os.path.join(CAD, "parts")
BUILD = os.path.join(CAD, "build")
OUT = os.path.join(CAD, "out")
PRINTS = os.path.join(os.path.dirname(CAD), "prints")
CLI = "solidcraft-cli"
ORDER = ["base", "top", "lid", "impeller", "cup", "vortextube", "filtercandle", "baffle", "wheel", "motorcap",
         "roll", "rollhub", "guard", "glide", "tank", "bumper", "refs"]
SHELLS = ["Base", "Top", "Lid", "Bumper", "Tank", "Guard"]
MIRRORS = ["Wheel_L:Wheel_R", "Tyre_L:Tyre_R", "Ref_Motor_L:Ref_Motor_R", "MotorCap_L:MotorCap_R"]
# deliberate overlaps (fits) and the most each may overlap, mm3. An expected pair above its cap is an
# unexpected clash: a real collision between two of these bodies must not hide behind the whitelist.
EXPECTED_CAPS = {
    frozenset({"Roll", "Ref_Pin"}): 60.0,            # the steel pin is a press fit in the roll's dia 2.9 bore
    frozenset({"Wheel_L", "Tyre_L"}): 400.0,         # TPU tyres are a stretch fit on the wheels
    frozenset({"Wheel_R", "Tyre_R"}): 400.0,
    frozenset({"Wheel_L", "Ref_Motor_L"}): 12.0,     # motor shaft in the wheel's D bore
    frozenset({"Wheel_R", "Ref_Motor_R"}): 12.0,
    frozenset({"RollHub", "Ref_RollMotor"}): 12.0,   # roll motor shaft in the hub's D bore
    frozenset({"Glide_F", "Base"}): 12.0,            # glide stem press fit in its hole
    frozenset({"Glide_R", "Tank"}): 12.0,
}
EXPECTED_PAIRS = [set(k) for k in EXPECTED_CAPS]
REF_COLOUR = "#ff1493"


def cli(args, timeout=900):
    p = subprocess.run([CLI] + args, cwd=CAD, capture_output=True, text=True, timeout=timeout)
    return p.returncode, (p.stdout + p.stderr)


def err_tail(text, n=300):
    text = text.strip()
    return text[-n:].replace("\n", " ")


def part_names():
    found = sorted(f[:-3] for f in os.listdir(PARTS) if f.endswith(".py") and not f.startswith("_"))
    return [n for n in ORDER if n in found] + [n for n in found if n not in ORDER]


def load_steps(name):
    path = os.path.join(PARTS, name + ".py")
    spec = importlib.util.spec_from_file_location("part_" + name, path)
    mod = importlib.util.module_from_spec(spec)
    old = sys.path[:]
    try:
        # parts may import each other's helpers
        sys.path.insert(0, PARTS)
        spec.loader.exec_module(mod)
        return mod.steps()
    finally:
        sys.path[:] = old


def build_part(name, skipped):
    try:
        steps = load_steps(name)
    except Exception as e:
        skipped[name] = f"generator failed: {type(e).__name__}: {e}"
        return False
    jpath = os.path.join(BUILD, name + ".json")
    with open(jpath, "w") as f:
        json.dump(steps, f, indent=1)
    sc = os.path.join(BUILD, name + ".sc")
    if os.path.exists(sc):
        os.remove(sc)
    args = ["run", f"build/{name}.json", "--save", f"build/{name}.sc", "--out", f"out/{name}.step"]
    if name != "refs":
        args += ["--out", os.path.join(PRINTS, name + ".3mf")]
    rc, text = cli(args)
    if rc != 0 or not os.path.exists(sc):
        skipped[name] = "build failed: " + err_tail(text)
        if os.path.exists(sc):
            os.remove(sc)
        return False
    return True


def body_names_of(sc):
    rc, text = cli(["eval", sc, "--json-out", os.path.join(BUILD, "_names.json"), "--quiet"])
    try:
        with open(os.path.join(BUILD, "_names.json")) as f:
            return json.load(f)
    except Exception:
        return None


def run_steps_on(steps, base=None, save=None, outs=(), results_json=None):
    tmp = os.path.join(BUILD, "_tmp_steps.json")
    with open(tmp, "w") as f:
        json.dump(steps, f)
    args = ["run", tmp]
    if base:
        args += ["--in", base]
    if save:
        args += ["--save", save]
    for o in outs:
        args += ["--out", o]
    if results_json:
        args += ["--results", "--json-out", results_json]
    args.append("--quiet")
    return cli(args)


def assemble(built, skipped):
    asm = os.path.join(OUT, "minivac_assembly.sc")
    allsteps, per = [], {}
    for n in built:
        per[n] = json.load(open(os.path.join(BUILD, n + ".json")))
        allsteps += per[n]
    mir_ok = lambda names: [m for m in MIRRORS if m.split(":")[0] in names]

    def bodies_made(steps_):
        out = set()
        for s in steps_:
            p = s.get("params", {})
            if p.get("body_name"):
                out.add(p["body_name"])
        return out

    made = bodies_made(allsteps)

    def mirror_steps():
        return [{"command": "solid.mirror", "params": {
            "bodies": [m.split(":")[0]], "plane": "XZ", "body_names": [m.split(":")[1]],
            "name": "mirror_" + m.split(":")[1]}} for m in MIRRORS if m.split(":")[0] in made]

    if os.path.exists(asm):
        os.remove(asm)
    rc, text = run_steps_on(allsteps + mirror_steps(), save=asm, outs=[os.path.join(OUT, "minivac_assembly.step")])
    if rc == 0 and os.path.exists(asm):
        return True
    print("  all-at-once assembly failed (" + err_tail(text) + "); adding parts one by one")
    first = True
    included = []
    for n in built:
        tmpsc = os.path.join(BUILD, "_asm_try.sc")
        rc, t2 = run_steps_on(per[n], base=None if first else asm, save=tmpsc)
        if rc == 0 and os.path.exists(tmpsc):
            os.replace(tmpsc, asm)
            first = False
            included.append(n)
        else:
            skipped[n] = "joins the assembly badly: " + err_tail(t2)
            print(f"  {n}: dropped from assembly: {err_tail(t2)}")
    if first:
        return False
    made = bodies_made([s for n in included for s in per[n]])
    rc, t3 = run_steps_on(mirror_steps(), base=asm, save=asm, outs=[os.path.join(OUT, "minivac_assembly.step")])
    if rc != 0:
        print("  mirror step failed:", err_tail(t3))
        rc, t3 = run_steps_on([], base=asm, outs=[os.path.join(OUT, "minivac_assembly.step")])
    return os.path.exists(asm)


def find_pairs(result):
    rows = []
    for it in result.get("interferences", []):
        a = it.get("a") or it.get("body_a")
        b = it.get("b") or it.get("body_b")
        if isinstance(a, dict): a = a.get("body") or a.get("name")
        if isinstance(b, dict): b = b.get("body") or b.get("name")
        vol = it.get("volume_mm3", it.get("volume"))
        rows.append((str(a), str(b), float(vol or 0)))
    return rows


def interference(asm):
    path = os.path.join(OUT, "interference.json")
    rc, text = run_steps_on([{"command": "inspect.interference", "params": {}}], base=asm, results_json=path)
    if rc != 0:
        print("interference failed:", err_tail(text))
        return None
    data = json.load(open(path))
    res = data[0] if isinstance(data, list) else data
    rows = sorted(find_pairs(res), key=lambda r: -r[2])
    big = [r for r in rows if r[2] >= 1.0]
    small = [r for r in rows if r[2] < 1.0]
    print(f"\nInterference: {len(rows)} intersecting pairs ({len(big)} >= 1 mm3, {len(small)} touching < 1 mm3); "
          f"checked {res.get('checked')} bodies, unchecked {len(res.get('unchecked', []))}")
    w = max([len(r[0]) for r in rows] + [4])
    w2 = max([len(r[1]) for r in rows] + [4])
    print(f"  {'A':<{w}}  {'B':<{w2}}  {'overlap mm3':>12}")
    for a, b, v in big:
        note = ""
        cap = EXPECTED_CAPS.get(frozenset({a, b}))
        if cap is not None:
            note = "  expected: press fit" if v <= cap else f"  UNEXPECTED CLASH: expected pair but over its cap of {cap:g} mm3"
        else:
            note = "  UNEXPECTED CLASH"
        print(f"  {a:<{w}}  {b:<{w2}}  {v:>12.2f}{note}")
    if small:
        print("Touching (overlap < 1 mm3):")
        for a, b, v in small:
            print(f"  {a:<{w}}  {b:<{w2}}  {v:>12.4f}")
    for u in res.get("unchecked", []):
        print("  unchecked:", u)
    return rows


def mass(asm):
    path = os.path.join(BUILD, "_asm_eval.json")
    rc, text = cli(["eval", asm, "--json-out", path, "--quiet"])
    if rc != 0:
        print("eval failed:", err_tail(text))
        return
    d = json.load(open(path))
    bodies = d.get("bodies", [])
    print("\nBody volumes (mm3):")
    tot = 0.0
    for b in bodies:
        v = b.get("volume_mm3", 0.0)
        ref = b["name"].startswith("Ref_")
        if not ref:
            tot += v
        print(f"  {b['name']:<16}{v:>12.1f}{'   (reference)' if ref else ''}")
    print(f"Printed parts total: {tot:.1f} mm3 ({tot/1000:.1f} cm3)")


def pictures(asm):
    size = ["--width", "1200", "--height", "900"]
    present = set()
    try:
        d = json.load(open(os.path.join(BUILD, "_asm_eval.json")))
        present = {b["name"] for b in d.get("bodies", [])}
    except Exception:
        pass
    shots = {
        "assembly_iso": ["--view", "iso"],
        "assembly_top": ["--view", "top"],
        "assembly_front": ["--view", "right"],  # camera on +X looking along -X
        "section_y0": ["--view", "front", "--section", "XZ,flip"],
        "section_x0": ["--view", "right", "--section", "YZ"],
        "section_z15": ["--view", "top", "--section", "z=15"],
        "section_z40": ["--view", "top", "--section", "z=40"],
        "section_z60": ["--view", "top", "--section", "z=60"],
        "section_z14": ["--view", "top", "--section", "z=14"],
        # Y = -30 keeps the half with Y < -30; the camera is on +Y looking along -Y ("back" view)
        "section_ym30": ["--view", "back", "--section", "y=-30"],
        "assembly_bottom": ["--view", "bottom"],
    }
    xray = ["--view", "iso"]
    for n in SHELLS:
        if n in present:
            xray += ["--body", f"{n}:opacity=0.15"]
    for n in sorted(present):
        if n.startswith("Ref_"):
            xray += ["--body", f"{n}:color={REF_COLOUR}"]
    shots["assembly_xray"] = xray

    def one(item):
        name, opts = item
        rc, text = cli(["snapshot", "--in", asm, "--out", f"out/{name}.png"] + size + opts)
        return name, rc, text

    with ThreadPoolExecutor(4) as ex:
        for name, rc, text in ex.map(one, shots.items()):
            print(f"  {name}.png: " + ("ok" if rc == 0 else "FAILED " + err_tail(text)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only")
    ap.add_argument("--no-pictures", action="store_true")
    a = ap.parse_args()
    os.makedirs(BUILD, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(PRINTS, exist_ok=True)
    names = part_names()
    want = names
    if a.only:
        want = [n.strip() for n in a.only.split(",") if n.strip()]
    skipped, built = {}, []
    for n in want:
        if n not in names:
            skipped[n] = "no generator cad/parts/%s.py" % n
    want = [n for n in want if n in names]
    # parts for the assembly that are not rebuilt in this run
    print("Building parts:", ", ".join(want))
    for n in want:
        ok = build_part(n, skipped)
        print(f"  {n}: " + ("built" if ok else "SKIPPED - " + skipped[n]))
        if ok:
            built.append(n)
    for n in names:  # earlier builds supply the rest of the assembly
        if n not in want and os.path.exists(os.path.join(BUILD, n + ".sc")) \
                and os.path.exists(os.path.join(BUILD, n + ".json")):
            built.append(n)
    built = [n for n in ORDER + sorted(set(built) - set(ORDER)) if n in built]
    for n in names:
        if n not in want and n not in built:
            skipped.setdefault(n, "not built yet (not in --only, no earlier build)")
    asm = os.path.join(OUT, "minivac_assembly.sc")
    nint = None
    if built:
        print("\nAssembling:", ", ".join(built))
        if assemble(built, skipped):
            rows = interference(asm)
            nint = None if rows is None else len(rows)
            mass(asm)
            if not a.no_pictures:
                print("\nPictures:")
                pictures(asm)
        else:
            print("Assembly failed.")
    print("\nSummary")
    print("  built:   ", ", ".join(built) or "none")
    print("  skipped: ", "; ".join(f"{k} ({v})" for k, v in skipped.items()) or "none")
    print("  intersecting pairs:", nint)


if __name__ == "__main__":
    main()
