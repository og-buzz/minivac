# pcb/board: atopile project for the main board

The MAIN board of three (SPEC.md "Three boards"; the pack protector went to `pcb/pack/`, the vision processor and camera light to `pcb/camera/`), built with atopile 0.15.9 into a KiCad 9 board: the power side (XT30 pack input, pack monitor, charger and power path, USB-C charge input, the always-on 3.3 V regulator)
and the control side (supervisor, motor drive, sensing, fan connections and the 5-pin camera lead, the switched 5 V regulator), 272 footprints with the four holes and 23 test pads, plus the board outline (drawn into the same board by `../outline.py`).
The board is a netlist with a holding area of footprints, not a layout (see "place_new.py and the holding rows" for how much of it fits the outline).
The text below was written for the power side first, then grew block by block; where it says "regulator", "two regulators", "130 footprints" or "287 footprints" it describes that stage, and the protector, XIAO module and camera light it mentions are no longer on this board.
Read the "Traps" and "Unknown" sections before you start.

## Layout of the folder

    ato.yaml                  project file: ato version, paths, build targets (one target, "default")
    main.ato                  entry point, module App: instances pk, mon, chg, chg_in, aon, vis5, mot, sns, vf, sup, the shared I2C pull-ups r_sda_pu / r_scl_pu (3.3 k)
                              and the four mounting holes h1..h4; defines EVERY net once (system nets and the readable names of each instance's internal nets)
    motor_drive.ato           module MotorDrive (fuse, three DRV8231A, two drive-motor connectors, brush-motor connector)
    sensing.ato               module Sensing (+3V3_SNS switch, I2C switch, gyro, barometer, sensor connectors)
    fan_io.ato                module FanIo (fan fuse and connectors, telemetry buffer and throttle parts, second-button connector, the 5-pin camera lead with its ESD array; was vision_fan.ato / VisionFan)
    pack_input.ato            module PackInput (the XT30 pack input: PACK+ and GND)
    regulator_5v.ato          module Regulator5VSwitched (TPS62933, 5 V, EN pull-down): the ONE switched vision regulator, instance vis5
    supervisor.ato            module Supervisor (STM32G0B1RET6, reset/boot/debug, CHG_QON circuit, piezo sounder on BUZZ, status light, debug pads on USART1); parts/supervisor_parts.ato (Tag-Connect footprint)
    monitor.ato               module PackMonitor (INA228 + 5 mohm shunt in the positive line)
    charge_input.ato          module ChargeInput (USB-C receptacle, fuse, TVS2200 clamp, CC1/CC2 5.1 k with a two-channel ESD diode (TI ESD2CAN24-Q1) and 47 k to CC1_SNS/CC2_SNS)
    charger.ato               module Charger (BQ25798, inductor, ship FET, thermistor connector, QON button, status LED)
    regulator_3v3.ato         modules Regulator3V3 (TPS62933 buck, 8..14 V in, 3.3 V out, 0.5 A; instance aon) and Regulator3V3Switched (same, plus EN pull-down; UNUSED since the vision rail is 5 V, kept in the file)
    parts/parts.ato           the hand-made components: MountHoleM3, TestPointPad and Xt30PwM (the pack connector, used by pack_input.ato), all stock KiCad footprints copied next to it
    parts/<Mfr>_<MPN>/        one folder per real part: .ato, footprint, symbol, 3D model. Written by atopile, committed (see parts/README.md)
    parts/README.md           where each file comes from and what is known about its licence
    layouts/default/default.kicad_pcb   THE board (the only one). atopile creates and edits it on every build, outline.py and place_new.py edit it too. Commit it.
    layouts/default/default.kicad_pro   minimal KiCad project file (see below)
    layouts/default/fp-lib-table        written by atopile, points at ../../parts (relative)
    place_new.py              moves footprints still at atopile's drop position into the board, inside the real outline (not a layout)
    readback.py, netlist.md   reads the board with pcbnew and writes netlist.md: per component (reference, address, part, pad -> net) and per net (reference.pad); stable between runs
    outline.svg, outline.png  picture of the board: outline, markings, footprints (see "Order of use")
    build/                    generated (BOM, variable report, pinout, manifest, backups, part download cache). Ignored by git.
                              build/manifest.json contains absolute paths, which is one reason not to commit it.
    .ato/, .gitignore         .ato/modules is empty (no dependencies)

## Order of use

    export PATH="$HOME/.local/bin:$PATH"     # ato and faebryk live in pipx's bin folder
    cd pcb/board
    ato build                                # offline: every part is a ready-made component (see "Ready-made components")
    python3 ../outline.py                    # outline, markings, holes at PCB_BOSS (locked), aux origin
    python3 place_new.py                     # only after new parts were added: moves new footprints into the board
    python3 place_new.py --repark            # (a few minutes now: the outline is bigger) re-parks EVERY unlocked footprint (throws away hand placement; the locked holes stay); prints inside/outside counts and the courtyard-area figure
    python3 readback.py                      # optional: rewrites netlist.md from the board (no build needed)
    # after a change of part prefixes or renumbering wanted:  ato build --no-keep-designators
    # after renaming a net in a .ato:                           ato build --no-keep-net-names, then a plain ato build
    # (the integration of the four control blocks: one --no-keep-net-names build and one plain build were enough; the offline build then passed)

Run `ato build` then `outline.py` whenever the .ato files or `cad/layout.py` change. Both can be repeated in any order:
tested build, outline, build, outline, build, outline: footprint positions, lock flags, drawing count (47, 8 on Edge.Cuts; now 57 with the wings, boss holes and notes), Edge.Cuts bounding box and aux origin were identical after each outline run.
(The aux origin is reset to 0,0 by every build; only outline.py sets it. A board that has been built but not outlined still has its drawings and holes, only the aux origin is wrong.)
The board opens with `pcbnew layouts/default/default.kicad_pcb`; `kicad-cli pcb drc layouts/default/default.kicad_pcb` works on it.
Picture: `kicad-cli pcb export svg --layers Edge.Cuts,Dwgs.User,Cmts.User,F.Cu,F.CrtYd,F.SilkS --mode-single --page-size-mode 2 --exclude-drawing-sheet -o outline.svg layouts/default/default.kicad_pcb`
then `inkscape outline.svg -o outline.png -w 1600 -b white`.
(F.Fab shows almost nothing for the picked footprints and only the long value texts, so the picture uses F.Cu pads, courtyards and silk.)

Every `ato` start prints a notice that 0.15.x is the last CLI release, in maintenance mode, replaced by the app at app.atopile.io (0.16+). See "Unknown".

## Ready-made components (the pattern in use since the regulator was converted)

Every part of the regulator is a component from `parts/`, so `ato build` needs no network and no sign-in.
Tested: `HTTPS_PROXY=http://127.0.0.1:9 HTTP_PROXY=http://127.0.0.1:9 ato build` succeeds ("Picking parts" 0.15 s, no server call; the same proxy makes
`ato create part` fail with "ConnectError: Connection refused", so the block is effective). Sign-out was not tried.

    from "parts/YAGEO_CC0603KRX7R9BB104/YAGEO_CC0603KRX7R9BB104.ato" import YAGEO_CC0603KRX7R9BB104_package
    cbst = new YAGEO_CC0603KRX7R9BB104_package     # 100 nF +/-10 %, 50 V, X7R, 0603 (value and rating go in a comment: the part has no value field)
    bst_cap_node ~ cbst.1; cbst.2 ~ sw             # place it between two nets: pins are `.1` and `.2`

- `a ~> part ~> b` does NOT work with these parts: "`can_bridge` trait not found". Use two `~` lines as above (one line with `;` is fine).
- Pins of the passives are `1` and `2` (polarity does not matter for these); the IC has its datasheet names (u1.VIN, u1.EN ...).
- No solver check: nothing compares a value to a constraint any more. The value lives in the comment on the part's line; check it against the datasheet by hand.
- Footprint Value field and BOM "Value" column are empty (only the description line of the part search is kept, as the component's docstring, for some). Reference, manufacturer, part number and LCSC number are in the board and BOM.
- How to find a part number: put a generic part with constraints in a scratch copy of the project, build, read the pick in `build/builds/default/default.bom.csv`
  (or in the board's hidden properties); then `ato --non-interactive create part -s "<Manufacturer>:<exact MPN>" -a` (manufacturer spelled as in the pick, e.g. `UNI-ROYAL`) or `-s C12345`.
  The command prints the description line (value, tolerance, rating, package) and writes `parts/<Mfr>_<MPN>/`. If you guess an MPN, the search must find it exactly; `-s C25803` is the safe form.
- Inheritance works: `module Regulator3V3Switched from Regulator3V3:` adds parts to the base module and keeps everything else (no optional parts in 0.15.9, so a variant module is the way).

### A module used twice: naming its nets

An `override_net_name` written inside the module is the same name in every instance, and KiCad joins nets by name, so two instances would be shorted together.
So the module sets NO net names. The instance's nodes are named from outside, in `main.ato`, by path (tested, works):

    aon = new Regulator3V3
    aon.sw.override_net_name = "AON_SW"              # internal node of the instance
    aon.enable.line.override_net_name = "AON_EN"     # a node inside an interface
    vsys = new Electrical;  vsys.override_net_name = "VSYS";  vsys ~ aon.power_in.hv    # interface nets: name a fresh Electrical and join it
    # a pin with nothing on it gets a generated name ("vis.u1-RT") unless it is joined to a named node: rt = new Electrical in the module, u1.RT ~ rt, named from main.ato

The module therefore lists its internal nets in its docstring (sw, bst, bst_cap_node, fb, ss, rt). After renaming nets, build once with `--no-keep-net-names` (trap 5).
Atopile addresses of the footprints become `aon.cin1`, `vis.rpd` ...; designators are numbered by atopile (aon: C1..C7, L1, R1..R3, U1; vis: C8..C14, L2, R4..R7, U2).

## Part picking with generic parts (how it worked before; no longer used by the board)

- A generic `Resistor`, `Capacitor`, `Inductor` with constraints is looked up on atopile's part server (needs sign-in AND network). Footprint, symbol and 3D model of the picked part
  come from EasyEDA's library through the LCSC number; atopile copies them into `parts/<Mfr>_<MPN>/` (relative paths in `fp-lib-table` and in the board's 3D model fields), so the board opens without network.
  The download cache is `build/cache/parts/easyeda/` (git-ignored). Licence of those files: not known (parts/README.md).
- Constraints that work: `x.capacitance = 100nF +/- 10%`, `assert x.max_voltage >= 25V`, `assert l1.saturation_current >= 5.8A`, `assert l1.max_current >= 3A`, `assert l1.dc_resistance <= 30mohm`.
  Values must be intervals: `x.max_voltage = 16V` and `rbst.resistance = 0ohm` are refused ("assigned to an exact value instead of being constrained to an interval"). A 0 ohm resistor is written `0ohm to 1ohm`.
  A bound on DC resistance is a "<=": the picker returns the cheapest/first fit, not the lowest DCR (10 mohm gave a 10.5 x 10 mm inductor, 4 mohm an 18 x 18 mm one). 30 mohm gives the 7.7 x 6.6 mm part below.
- `x.package = "1206"` (also "R0603", "I1206") is accepted by the language and sent to the server (checked by logging the request), but the server IGNORES it in 0.15.9:
  a 1206 request returned 0603 and 0402 parts, 10 candidates, same list for "I2220". Package therefore cannot be constrained. The `.package` lines are kept as documentation only.
- Way out used here: pin every part with `x.lcsc_id = "C..."`. A pin is NOT checked against the value constraints (a 100 nF request pinned to the 10 uF part builds without a word). The values were checked by hand against the BOM.
  Find numbers with `ato --non-interactive create part -s "<manufacturer>:<exact mpn>" -a` (exact MPN only; the manufacturer name must match, e.g. `Vishay Intertech`, `Samsung Electro-Mechanics`; or `-s C25804` for an LCSC number).
  It writes `parts/<Mfr>_<MPN>/` into the project, which you may delete again if you only wanted to look at the description line it prints.
- The IC: `ato --non-interactive create part -s "Texas Instruments:TPS62933DRLR" -a` found it (LCSC C3200405, 26086 in stock at the time) and made `parts/Texas_Instruments_TPS62933DRLR/` with footprint
  SOT-583-8_L2.1-W1.2-P0.50-LS1.6-BR, symbol and STEP model. Pin names (RT EN VIN GND SW BST SS FB, pins 1..8) came out identical to the hand-made definition, which was removed.
  Without `-a` the command asks questions (interactive); with `--non-interactive` and no `-a` it aborts.
- Where the picks are recorded: in the board, as hidden properties of each footprint (`LCSC`, `Manufacturer`, `Partnumber`, `lcsc_id`, `PARAM_*`), and in nothing else (no lock file, no cache file that records picks).
  `ato build` reads them back (`--keep-picked-parts`, default on). `--no-keep-picked-parts` forgets them and picks again.
- Does a build need sign-in and network every time? Yes with generic or pinned parts, as long as the design holds any generic or pinned part: every build sends the 8 distinct pinned LCSC numbers to the server again (the response carries the part data; "Picking parts" takes 1.4 to 1.7 s),
  a kept pick does not avoid that, and an unpinned inductor was even searched again by its constraints on every build. Offline (HTTPS proxy pointing at a closed port, `unshare -rn` is not permitted here):
  "Infra Error: Fetching component data failed: connection error", also with the pins. Sign-out was not tried (not allowed); the code raises "Sign-in required" when the first call finds no token.
  A design made only of ready-made components (the output of `ato create part`, which carry `has_part_picked`, like U1 and the holes) built fine with the network blocked (tested in a scratch project): no network, no sign-in.
  This was done for the regulator (see "Ready-made components"). The price: no value constraints/solver checks on them.
- Timing: first build with picking 18.5 s wall (picking 11.9 s); later builds about 8 s wall (build 4.7 s, picking 1.4 s); `--no-keep-picked-parts` 9 to 12 s.
- Stable: a second build gave the same BOM and a byte-identical board. But every build rewrites every used `parts/<part>/*.ato` and `*.kicad_mod` (new `date=`/`checksum` in the `is_auto_generated` trait, new random UUIDs in the footprint),
  and prints "Updating library part ..." warnings. Expect git noise in `parts/` after each build. Commit or `git checkout` them; nothing functional changes.
- Stale part folders and their `fp-lib-table` lines are not removed by atopile. Remove both by hand after changing a part (done once here).

## What a build does and produces (tested)

- It does not need KiCad installed or KiCad's libraries: atopile reads and writes `.kicad_pcb`, `.kicad_mod` and `.kicad_sym` itself.
  (From the source: `kicad-cli` is used only by the manufacturing exports: gerber, STEP, GLB, pick-and-place. The default target does not run them. Not tested.)
- There is NO separate netlist file. atopile writes footprints and nets straight into `layouts/default/default.kicad_pcb`.
- `build/builds/default/`: `default.bom.csv` (9 data lines, now filled with LCSC numbers; the four holes are not in it), `default.bom.json` (with parameters, stock, unit cost),
  `default.variables.ato.json`, `power_tree.md`, `pinout/`, `backups/` (a copy of the board before each build, grows by one file per build).
- atopile sends anonymous telemetry unless `telemetry: false` is in its user config (`~/.config/atopile/telemetry.yaml`, now set; leave it).
- The first `ato` run on this machine also wrote a KiCad plugin loader into `~/.local/share/kicad/9.0/scripting/plugins/` and set "plugin api enabled" in `~/.config/kicad/9.0/kicad_common.json`. Outside the repository, harmless, but a surprise.
- Dependencies added with `ato add`: none.

## The board (what the build made)

25 regulator footprints (two regulators) plus 4 holes. After `ato build` the new footprints sit in a row at y = 0 mm, 10 mm apart (atopile's naive drop position, off the board); `place_new.py` then moves
the regulator parts into rows inside the outline at the rear edge. THIS IS A HOLDING ROW, NOT A LAYOUT. Rule: `place_new.py` moves only unlocked footprints at exactly y = 0, x a multiple of 10 mm,
so a footprint moved by hand (even by 1 um) is never touched, and the script does nothing when run twice. It keeps 2 mm from the edges, 1 mm between parts and clear of the mounting bosses (8.4 mm squares).

    (listing is of the always-on instance `aon`, nets as named before the second rail; now VBAT = VSYS, V3V3 = +3V3_AON, SW = AON_SW ... and `vis` repeats it with VIS_ nets, +3V3_VIS and R7 100 k EN to GND)
    U1  TPS62933DRLR  Texas Instruments, C3200405, SOT-583-8      RT, EN left open; 3=VBAT 4=GND 5=SW 6=BST 7=SS 8=FB
    L1  COILANK APS0650M4R7A, C47327217, 7.7 x 6.6 mm   4.7 uH +/-20 %, Isat 10.1 A, Irms 7.07 A, DCR 24.7 mohm   SW - V3V3
    C2,C3 Samsung CL31A106KAHNNNE, C9807, 1206, 10 uF 25 V X5R +/-10 %      (VBAT-GND)
    C4    YAGEO CC0603KRX7R9BB104, C14663, 0603, 100 nF 50 V X7R +/-10 %    (VBAT-GND)
    C5,C6 Samsung CL31A226KAHNNNE, C12891, 1206, 22 uF 25 V X5R +/-10 %     (V3V3-GND)   (25 V part chosen over a 10 V one for less DC-bias loss)
    C1    YAGEO CC0603KRX7R9BB104, C14663, 0603, 100 nF 50 V X7R            (BST_CAP - SW)
    R1    UNI-ROYAL 0603WAF0000T5E, C21189, 0603, 0 ohm                     (BST - BST_CAP)
    C7    YAGEO CC0603JRX7R9BB333, C327162, 0603, 33 nF 50 V X7R +/-5 %     (SS - GND)
    R3    Vishay Intertech TNPW060331K2BEEA, C4212132, 0603, 31.2 kohm 0.1 % (V3V3 - FB)
    R2    UNI-ROYAL 0603WAF1002T5E, C25804, 0603, 10 kohm 1 %                (FB - GND)
    H1..H4 M3 holes, locked, at cad/layout.py PCB_BOSS: (40, 32) (40, -32) (72, 22) (72, -22)
    Nets: VBAT GND V3V3 SW BST BST_CAP SS FB EN RT

`kicad-cli pcb drc` (two regulators): 46 violations, 44 unconnected items, all expected at this stage:
27 `silk_overlap` and 19 `silk_over_copper` (reference text of parts a millimetre apart in the holding row), 44 `unconnected_items` (nothing is routed).
No `invalid_outline`, no courtyard overlap, no `lib_footprint_issues`.

## outline.py and the board file

- `../outline.py` LOADS `layouts/default/default.kicad_pcb`, erases the drawings it made on its last run and draws them again; footprints, tracks and zones are not touched except the four holes.
- How it finds its own drawings: it writes their UUIDs into the board's title-block comment 9 (`outline.py: uuid,uuid,...`). Tested: the comment and the drawings survive `ato build`.
  A PCB group was tried first and does NOT work: `ato build` deletes the members of any named group it does not know (`_clean_group` in `layout_sync.py`), so the outline vanished on every build.
  Do not put hand drawings into a named group for the same reason. Drawings you add by hand and leave ungrouped survive builds (tested) and outline.py never removes them.
- Holes: `main.ato` declares h1..h4 (`MountHoleM3`); the footprints carry `atopile_address` = h1..h4. outline.py moves them to `PCB_BOSS` through `to_kicad()`, rotation 0, locks them and hides their references.
  If one is missing it stops: "mounting hole footprint(s) missing from the board ... run `ato build` first". If the board does not exist it says the same.
  (Earlier note, no longer true: hand-added holes were deleted by a build. They are now ato parts, so builds keep them, and a build does not move them.)
- Aux origin: set to the robot origin after each run.
- `layouts/default/default.kicad_pro` holds only `{"meta": {"filename": "default.kicad_pro", "version": 3}}`. That is all KiCad 9 (and kicad-cli) needs to treat `layouts/default/fp-lib-table` as the project's library table;
  the DRC warning "footprint library 'parts' not in the configuration" is gone with it. KiCad adds `default.kicad_prl` when it opens the board (git-ignored). `ato build` leaves the .kicad_pro alone (tested over several builds).
- pcbnew traps: `board.Remove(item)` on a loaded item leaves the SWIG proxies of the board broken (the next `GetFootprints()` gives untyped objects; one script segfaulted). Use `board.RemoveNative(item)`.
  `item.m_Uuid` cannot be set from Python, so a deterministic marker UUID is not possible.

## Syntax that worked (0.15.9)

Syntax with generic parts (the module used them before; ready-made components: see above) and a module:

    #pragma experiment("BRIDGE_CONNECT")      # needed for ~>
    import ElectricPower
    import Capacitor
    from "parts/Texas_Instruments_TPS62933DRLR/Texas_Instruments_TPS62933DRLR.ato" import Texas_Instruments_TPS62933DRLR_package

    module Regulator3V3:
        power_in = new ElectricPower           # interface: .hv, .lv, .voltage, .max_current
        power_in.lv ~ power_out.lv             # `~` joins two interfaces of the same type
        assert power_in.voltage within 8V to 14V
        u1 = new Texas_Instruments_TPS62933DRLR_package
        cbst = new Capacitor
        cbst.capacitance = 100nF +/- 10%       # value shows up on the board as "100nF +/-10%"
        assert cbst.max_voltage >= 16V
        cbst.lcsc_id = "C14663"                # pin (see Part picking)
        bst_cap_node ~> cbst ~> sw             # `a ~> part ~> b` puts a two-pin part between two nets
        vbat = new Electrical                  # plain net used only to name it
        vbat.override_net_name = "VBAT"
        vbat ~ power_in.hv

`module B from A:` inherits A's parts and nets. Statement order does not matter. Units: V, A, ohm/kohm/mohm, F/uF/nF, H/uH. Tolerance `+/- 5%`. Intervals `0ohm to 1ohm`.
Overrides that exist (from `atopile/compiler/overrides.py`): `suggest_net_name`, `package` (no effect on picking), `mpn`, `manufacturer`, `lcsc_id`, `designator_prefix`, `datasheet_url`.
Pins of an auto-generated passive are `part.1` / `part.2`; generics use `unnamed[0]`/`unnamed[1]`.

A hand-made part (parts/parts.ato, only the mounting hole now). Needs the TRAITS pragma. Footprint and symbol are file names relative to the .ato file:

    #pragma experiment("TRAITS")
    component MountHoleM3:
        trait is_atomic_part<manufacturer="generic", partnumber="MountingHole_3.2mm_M3",
              footprint="MountingHole_3.2mm_M3.kicad_mod", symbol="R.kicad_sym">
        trait has_designator_prefix<prefix="H">
        trait has_part_picked::by_supplier<supplier_id="lcsc", supplier_partno="MountingHole_3.2mm_M3",
              manufacturer="generic", partno="MountingHole_3.2mm_M3">   # see trap 2

Stdlib types (`import X`): Resistor, Capacitor, Inductor, Diode, LED, MOSFET, BJT, Fuse, Crystal, ElectricPower, ElectricLogic, ElectricSignal, I2C, SPI, UART, USB2_0, MountingHole, TestPoint, Net, Regulator, Buck, ...
A condensed language reference ships inside the package: `atopile/agent/skills/ato-language/SKILL.md` and `atopile/agent/skills/agent/SKILL.md` under the pipx venv (`~/.local/share/pipx/venvs/atopile/lib/python*/site-packages/`).
The stdlib is Python source in `faebryk/library/*.py` in the same folder (one file per type; read it to learn the fields). The picker is `faebryk/libs/picker/api/picker_lib.py`.

## Regulator values and where they come from

Datasheet: TI TPS62933 / TPS62932 / TPS62933F / TPS62933P / TPS62933O, SLUSEA4D (June 2021, revised Aug 2022),
fetched from https://www.ti.com/lit/ds/symlink/tps62933.pdf (reachable without login). Section, figure and equation numbers are in the comments of `regulator_3v3.ato`.
- fsw 500 kHz: RT pin floating (Table 9-1). Inductor 4.7 uH and output capacitance: Table 10-2 for 3.3 V at 500 kHz. Cross-check with Eq. 16 for 3 A, K = 0.4, VIN 14 V: 4.2 uH.
- Feedback divider: Eq. 14 with RFBB = 10 kohm (Section 9.3.4): 31.25 kohm. Table 10-2 gives 31.3 k / 10.0 k. Used 31.2 k / 10 k: 3.296 V (ideal, Vref 0.8 V +/-2 %). The picked 31.2 k is 0.1 %, the 10 k is 1 %.
- Output: 2 x 22 uF, 1206 (Figure 10-1, Section 10.2.2.8; need >= 15 uF effective, 40 uF typical, after DC-bias derating).
- Input: 2 x 10 uF + 100 nF (Section 10.2.2.9, Figure 10-1), rated 25 V because VIN max is 14 V (the 100 nF is 50 V).
- Bootstrap: 100 nF >= 16 V X5R or better plus 0 ohm in series (Section 10.2.2.5, Figure 10-1 R4/C5). The picked 100 nF is X7R 50 V.
- Soft start: 33 nF, about 5 ms (Section 10.2.2.4, Eq. 6; minimum 6.8 nF, SS must not float).
- EN: left open, internal pull-up enables the device (Section 9.3.6). No UVLO divider fitted: the 3.8 V internal UVLO is used. Battery undervoltage protection is the job of the protection block. If a divider is wanted, Eq. 3 to 5 and Figure 10-1 (511 k / 88.7 k for 8 V / 7 V).
  VEN must stay below 5.5 V, so never tie EN straight to the battery.
- Not fitted: feedforward cap (10.2.2.10), the DNP parts of Figure 10-1.
- Inductor: datasheet wants a saturation current >= the high-side limit, 5.8 A max, and the design rated current 3 A. Constraints written and met by the pinned part: Isat 10.1 A, Irms 7.07 A, DCR 24.7 mohm (from the picker's parameters in `default.bom.json`).
- NOT checked: real DC-bias derating of the ceramics, thermal behaviour, layout rules (Section 11), the actual footprints against the manufacturers' drawings.
  The "0.5 A" in the module is a label, not a verified limit.

## Traps hit (and the way out)

1. (Only if generic parts come back.) Generic Resistor/Capacitor/Inductor builds need sign-in and network (see Part picking). Without the account: "Sign-in required".
2. Designators (R1, C2...) are only handed out to parts that carry the `has_part_picked` trait. Picked and `create part` parts have it. The hand-made hole carries it with a fake `supplier_partno` (its name); the BOM skips it with the warning
   "Non-LCSC parts not supported in JLCPCB BOM" (4 of them per build).
3. "Could not match lead unnamed[0] to pad": printed for hand-made passives that inherit from Capacitor/Resistor/Inductor. Gone now (picked parts attach cleanly).
4. Net names: an `ElectricPower` already names its nets "hv" and "lv", so `power_in.hv.override_net_name = ...` has no effect. Put the name on a fresh `Electrical` and join it with `~`. Unnamed nets get odd names ("power_out-hv", "lv").
5. Net names, designators and picked parts are KEPT from the existing board on a rebuild. After renaming a net in the .ato, build once with `--no-keep-net-names`.
6. `ato create project` is interactive and puts a name and e-mail into README.md, LICENSE.txt and ato.yaml. For a public repository the three files were written by hand
   (template: `atopile/templates/project-template/` in the package).
7. The 3D model path in picked footprints is `${KIPRJMOD}/../../parts/<part>/...step`: relative, fine. The stock KiCad hole footprint has `${KICAD9_3DMODEL_DIR}`. No home-directory path appears in any committed file (checked with grep; `build/manifest.json` does contain one).
8. The `has_net_name_suggestion` trait written with `trait x has_net_name_suggestion<...>` did not rename ElectricPower nets either. Use `override_net_name`.
9. `ato build` in a folder without `layouts/default/default.kicad_pcb` creates an empty board. The aux origin and `.kicad_pro` are not created.
10. `ato auth status` prints the account's e-mail address. Do not paste its output into notes or commits.
11. `ato create part` writes a folder even when you only wanted to look; and `--search` needs the exact MPN (no fuzzy search).
12. New footprints always drop at (0, 0) + 10 mm steps, so a new hole or part can sit exactly on an old one until moved. `outline.py` moves the holes, `place_new.py` the rest.

## Stock KiCad footprints for a part (the pattern in use since the review fixes)

For BQ25798, BQ7791501, INA228, TPS62933, CSD17581Q5A (two) and the USB-C receptacle the supplier's footprint was replaced by the stock KiCad 9 file
(`/usr/share/kicad/footprints/`, listed in `parts/README.md`). Steps, per part:

    cp /usr/share/kicad/footprints/Package_SO.pretty/TSSOP-24_4.4x7.8mm_P0.65mm.kicad_mod parts/<part>/      # self-contained project
    # in parts/<part>/<part>.ato:  footprint="TSSOP-24_4.4x7.8mm_P0.65mm.kicad_mod"; delete the model="..." argument
    #   (the stock file points at ${KICAD9_3DMODEL_DIR}, like the stock mounting hole); delete the old .kicad_mod and .step
    # compare pad NAMES of the stock file with the pins in the .ato and rewrite `signal X ~ pin <pad>` lines where they differ

- Pad names: BQ25798, BQ7791501, INA228, TPS62933 use the manufacturer's pin numbers as pad names, so their pin maps did not change.
  CSD17581Q5A: stock pads are S = 1, G = 2, D = 3 (supplier: 1-3, 4, 5-9). USB-C: stock has separate pads A4 and B9 (and A1/B12, B4/A9, B1/A12) lying on top of each other where the
  16-pin part has one contact `A4B9`..., and the four shell pins are all called `S1` (supplier: `A4B9`, `B4A9`, `A1B12`, `B1A12` and `1`..`4`). Several pads with one name are fine in atopile.
- Check that a stock footprint is the same physical pad pattern: fit old pad centres to new ones with a rotation (the stock files are turned by 90 or 180 degrees against the supplier's): all six parts fit as a pure
  rotation, largest centre mismatch 0.4 mm (BQ25798 corner pads), 0.16 mm or less for the others.
- Edits to a generated part file SURVIVE rebuilds: after the edit, builds (plain, `--no-keep-net-names`, offline) left every file under `parts/` byte-identical (md5 before/after), although the
  `is_auto_generated` trait with the old checksum is still in the file. Only `ato create part` for the same part would overwrite the folder.
  (The older remark that builds rewrite `date=`/checksum no longer holds for ready-made parts.)
- What happens to a footprint already on the board when its part's footprint changes (tested in a scratch copy, one part at a time):
  * same pad names (INA228, TPS62933): atopile swaps the footprint in place and keeps position, rotation and reference. Fine.
  * pad names changed (CSD17581Q5A, USB-C): the build stops in "Loading PCB": `ValueError: Failed to format structure for printing`.
  * BQ25798 and BQ7791501, pad names equal: the build dies with `Build failed with code -11` (segmentation fault in `compare_dataclasses`, `faebryk/libs/kicad/fileformats.py`, called from `update_pcb`).
  Way out used: remove those footprints from the board with pcbnew (`board.RemoveNative`), `ato build --no-keep-net-names`, then restore each footprint's place. The new footprints appear at atopile's drop position, so position, rotation and lock
  must be put back by hand; the stock footprints are turned 90 degrees (BQ7791501, INA228, CSD17581Q5A) or 180 degrees (TPS62933) against the supplier's, so the footprint rotation was set to 90/180 and the origin shifted so the pads sit where the old pads were.
  Designators of the removed footprints survived (J1, U2, U4, Q2, Q3 unchanged).
- Adding nets: build twice (`ato build --no-keep-net-names`, then a plain `ato build`): after the first build some pads (the new sense nets, one pad of the TVS, one USB-C pad) still read `(none)` in `readback.py`; the second build binds them.
- atopile 0.15.9 CRASHES when a footprint's silkscreen is only circles (`ValueError: min() iterable argument is empty` in `set_designator_positions` / `get_bounding_box`: circles and arcs are not counted in the box).
  The stock `TestPoint_Pad_D1.5mm` (one silk circle) therefore stops the build; `TestPoint_Pad_1.5x1.5mm` (silk lines) works. A footprint with no silk at all (the mounting hole) is only a warning.
- `place_new.py` used to stop at the first footprint it cannot place ("no room left in the board for R34"). It now parks what does not fit OUTSIDE the outline, see "place_new.py and the holding rows".

## Re-build behaviour of the board file (tested)

- Footprint positions and rotation: KEPT. atopile matches footprints by a property `atopile_address` (e.g. "rail_3v3.cbst"), not by reference. Locked flags and hidden references are kept too.
- Drawings (Edge.Cuts, user layers, texts): KEPT unless they are members of a PCB group (deleted, see above). Tracks: KEPT. Title-block comment: KEPT.
- A footprint that is NOT in the design and has no `atopile_address`: DELETED on the next build. (This is why the holes are declared in main.ato.)
- The auxiliary (grid) origin: RESET to 0,0 on every build.
- A new part in the .ato gets a new footprint at the default position. Existing ones do not move.
- Every build also leaves a backup copy in `build/builds/default/backups/`.

## Unknown / not done

- Changing a part's footprint on a placed board: now tried, see "Stock KiCad footprints". Never tried: removing a part from the .ato (expected: footprint removed), zones, `--frozen`, manufacturing targets (gerber, STEP, pick-and-place), `ato dependencies`/registry packages.
- Building signed out: not tried (not allowed on this machine). A project with only ready-made components built with the network blocked (proxy to a closed port) while signed in; whether the sign-in itself is checked offline is untested.
- Whether and how long atopile 0.15.x stays usable: the tool says it is in maintenance mode and the replacement (0.16+, app.atopile.io) was not looked at. The input files here are plain text and the KiCad files are standard, so leaving costs little, but the `.ato` language may differ in 0.16.
  The part server is a hosted service of the same company; if it is switched off, the generics stop building (see the offline remarks above for the escape).
- The regulator has not been simulated or built; values are the datasheet's reference design, not a verified design for 0.5 A at 14 V.
- The licence of the picked parts' footprints and symbols (EasyEDA data) is not known.

## Integration of the blocks (what was learnt, and what was checked)

The four blocks were written in separate working copies and joined in `main.ato`. Each system net is defined once there (a fresh `Electrical` with `override_net_name`, joined with `~`),
the blocks' internal nodes get readable names by path (`prot.vdd` -> `PROT_VDD` while the protector was here, `chg.pmid` -> `CHG_PMID`, `mon.sense_p` -> `SENSE_P`, `chg_in.vbus_raw` -> `VBUS_RAW`, `aon.sw` -> `AON_SW` ...).
Nets that must stay open are still given a name from `main.ato` (`CC1`, `CC2`, `CHG_DP`, `CHG_DM`, `PROT_LPWR_NC`, `PROT_CBO_NC`, `AON_RT`, `AON_EN`, `VIS_RT`); an unnamed lone pin gets a generated name.
The one exception that remains: the USB-C receptacle's unused pads A6, A7, A8, B6, B7, B8 (D+, D-, SBU) are named by atopile after the pad. The I2C pull-ups are one pair in `main.ato` (r_sda_pu, r_scl_pu, 10 k to +3V3_AON).
`netlist.md` (from `readback.py`) was compared with each block's own copy by atopile address and pad: every net of every block has the same pads and the same name; only the system nets are joined.

Checked in this session:
- `int` is a reserved word of the language (the lexer lists `int`, `float`, `string`, `str` as keywords): an interface or net called `int` does not parse; the charger uses `int_n`.
- Designators come from the part's `has_designator_prefix` trait in `parts/<part>/<part>.ato`, not from what the part is: the generated shunt (INA228 sense resistor) and the JST connectors came out as `U`, the USB-C receptacle as `USBC`, one JST as `CN`.
  (The `monitor.ato` comment saying the prefix override has no effect meant a `designator_prefix` line in the module; corrected there.)
- Editing that prefix in the part's `.ato` SURVIVES a rebuild (tested: `U` -> `R` for the shunt, `U`/`CN`/`USBC` -> `J` for the connectors; builds did not print "Updating library part" for them and the files kept the edit),
  but atopile keeps old designators, so build once with `ato build --no-keep-designators`; this renumbers every designator (positions are kept: footprints are matched by `atopile_address`).
  The file still carries the `is_auto_generated` trait with the old checksum; the edit was not overwritten in three builds, but removing that trait is what the file header advises if you want it safe. A part made again with `ato create part` would be overwritten.
  Done here: shunt `R20` (`mon.rs`), connectors `J1` (USB-C), `J2` (thermistor), `J3` (pack power; the pack sense connector J4 went with the protector, the number J4 is now the camera-lead connector). The earlier remark in `monitor.ato` that the prefix override has no effect refers to `designator_prefix` in the .ato of the module, not to the trait in the part file.
- Offline build with the network blocked (`HTTPS_PROXY=http://127.0.0.1:9 HTTP_PROXY=http://127.0.0.1:9 ato build`) succeeds with the whole system.
- Never edit `layouts/default/fp-lib-table` with line-based tools (sed, patch): atopile writes it and a damaged file breaks the footprint libraries of the parts; if a stale line must go, use an editor that keeps the whole file intact, or leave it. (Reported by a block author, not re-tested; the consequence is not described in the report.)

Reported by the block authors, not re-tested here:
- The part service refuses a burst of `ato create part` calls (rate limit) and recovers after some minutes. Space the calls out; the system needs no part creation after the parts are in `parts/`.
- `ato create part -s` needs the manufacturer string exactly as the server spells it (for example `UNI-ROYAL`, `Vishay Intertech`, `Texas Instruments`) or a supplier number `C<number>`; a guess finds nothing.
- A generic stdlib `Fuse` or `MOSFET` is not picked by the part picker (no candidates); fuses and FETs are made as ready-made components by number.
- Signals with several pads: parts whose datasheet puts one signal on several pads need care; in the board the netlist shows the same pad number twice on one footprint (Q1 pad 8) and a combined pad name (`A4B9`, `B4A9`, `A1B12` in the USB-C part). Both are fine, but a script that assumes one pad per number is wrong.

Footprint problems that DRC showed on the supplier footprints (BQ25798 corner pads, pads 16/17 0.19 mm apart, USB-C pegs with negative annular width, wrong library name `BQ25792RQMR`) are gone since those parts use stock KiCad footprints (see above).
Still the supplier's footprints, not compared with the manufacturers' drawings: CSD17575Q3 (no stock match), TVS2200 (WSON-6), ESD2CAN24DBZRQ1 (SOT-23; pad positions checked against the datasheet's pin layout only), the passives, connectors, fuse, shunts, inductors, LED, diodes.

## place_new.py and the holding rows

`place_new.py` packs by courtyard: each footprint's box is the bounding box of its F.CrtYd / B.CrtYd polygon (only 26 of the 130 footprints have one; the others use their own box without text, grown by 0.25 mm),
parts are 0.5 mm apart, and the free area is the real outline (arc and camera notch, from `Edge.Cuts`) shrunk by 1.5 mm, minus the four mounting-boss circles (8.4 mm plus the gap), the two wire slots (from `cad/layout.py`, grown by the margin)
and the courtyards of footprints that are not moved. Biggest parts first, from the rear edge forwards, the whole board area is used. Default rule: only unlocked footprints still at atopile's drop position (y = 0, x a multiple of 10 mm) move,
so a footprint placed by hand is never touched and a second run changes nothing. `--repark` re-parks every unlocked footprint (the holes are locked by `outline.py`), to redo the loose arrangement; it discards hand placement.
Parts are never rotated or shrunk. Still not a layout. Traps found while writing it: pcbnew's Python wrappers are new objects on every call, so "is this footprint one I move" must compare `m_Uuid`, not `id()`;
only 26 footprints have a courtyard, so `kicad-cli pcb drc` (`courtyards_overlap`) checks little: compare the boxes yourself (130 footprints: no overlap, none outside the outline, after `--repark`).
`ESD2CAN24DBZRQ1` (CC ESD diode) came from `ato create part` with pins 1 and 2 tied into one signal `IO`; the part file was edited by hand (`IO1`, `IO2`, prefix `D`, generated-file trait removed).

## Control-side integration (what was learnt)

- The four block authors left no notes of their own in their copies of this file (their `NOTES.md` are identical to this one), so nothing was taken over from them.
- Merging by hand: every system net is one fresh `Electrical` with its SPEC.md name in `main.ato`, joined (`~`) to the block's pin at each end (`n_mot_l_in1 ~ sup.mot_l_in1; n_mot_l_in1 ~ mot.mot_l_in1`). Do NOT also give the block's own node a name:
  two names for one net would be a conflict. The first build after the merge (`--no-keep-net-names`) worked and so did the offline one.
- Instances now (after the split in three, see the last section): `pk mon chg chg_in aon vis5 mot sns vf sup`; at this stage they were `prot mon chg ...`. `+3V3_SNS` is made by `sns` (TPS2553 current-limited switch, 0.40..0.50 A) and only enables the two encoder-supply switches in `mot` (they are fed from `+3V3_AON`, nets `+3V3_ENC_L` / `+3V3_ENC_R`). `+5V_VIS` is made by `vis5`; `+3V3_VIS` and the old `vis` instance are gone, and with it the test pad TP on that net (a new one is on `+5V_VIS`).
  `VIS_EN` has exactly one pull-down: `vis5.rpd`, 100 k.
- Hand-made parts have unnamed pads (the XT30's two mounting pegs, the USB-C and Tag-Connect retention holes): atopile builds them, the pads show net `""` in `readback.py`, not an error.
- `ato create part -s C<number>` with a number written from memory can return a different part (C4211 gave a 3 k resistor, not 3.3 k). Read the description line it prints; the manufacturer form `-s "UNI-ROYAL:0603WAF3301T5E"` found the right one (C22978). A wrong folder must be deleted AND its line in `layouts/default/fp-lib-table` removed;
  that line was removed with a script that cuts the whole `(lib ...)` block and nothing else, not with a line tool.
- The pack power connector is an AMASS XT30PW-M (`Xt30PwM` in `parts/parts.ato`, stock KiCad footprint), pad 2 = PACK+ and pad 1 = PACK- (now GND: the pack board's switched negative). The polarity is NOT established from AMASS's own drawing (could not be read); see `parts/parts.ato`, check before first use.
  The fan keeps the JST VH header (`JST_B2P_VH_LF__SN`), so a pack plug cannot go into it.
- I2C pull-ups are 3.3 k now (four devices on the main bus); the rise-time arithmetic is in the comment in `main.ato`. The CC sense resistors are 47 k (`charge_input.ato`).
- `place_new.py` no longer stops when the board is full: see below.
- The first `ato build` after merging printed 32 warnings, all of the kind "Non-LCSC parts not supported in JLCPCB BOM" (parts that are hand-made: holes, test pads, XIAO module, Tag-Connect, XT30).

### Overflow parking and the area figure

With 312 footprints (287 before the review fixes) the board is full after about 50 (the biggest ones). `place_new.py` then puts the rest into a holding area outside the outline, behind the rear edge (the edge toward the robot's origin, largest board y):
rows as wide as the board, the first row 10 mm behind the edge (`HOLD_OFFSET`), biggest parts first, 0.5 mm apart. It prints "inside the outline N, outside (holding area) M". The outside parts are ordinary unlocked footprints at no particular place;
a later run without `--repark` does not touch them (they are not at atopile's drop position). The picture `outline.png` is drawn with `--page-size-mode 2`, so it shows the holding rows below the board.

The figure that matters (printed at the end of every run): the sum of all footprints' courtyard areas as a percentage of the board's area (the real outline, 3962 mm2). Footprints without a courtyard (239 of 287) use the box of their pads and body grown by 0.25 mm.
Result for this board: 5124 mm2 = 129 % of the board with 287 footprints; with the 312 footprints after the control-side review fixes, 5462 mm2 = 137.9 % (3962 mm2 board). After the three-board split (272 footprints, board 4773 mm2 with the wings and the two boss holes): 4456 mm2 = 93.4 %,
so the parts still do not fit on ONE side; both sides together would be about 47 %, before routing. 73 footprints park inside the outline (besides the four holes), 195 outside. Connectors (19) are 1169 mm2 (24.5 %) and the 5 other parts over 4 mm tall
(the three 100 uF bulk capacitors, the two buck inductors; the XIAO module is gone) 338 mm2 (7.1 %): together about 32 % of the board's area, all of which must go on the TOP side. The height is read from the 3D model's STEP file (z extent of its vertices; a rough measure);
the stock-footprint connectors have no model here and show 0.0 mm (they are listed because they are connectors). The four hole footprints are in the sum (a few mm2); the keep-out around the bosses and the wire slots is not. Every footprint counted once.
`place_new.py --repark` takes several minutes on the bigger outline (about 7 here); it also keeps clear of the two round holes round the lid bosses (Edge.Cuts circles, plus the 1.5 mm edge margin).

## Control-side review fixes (2026-12-03): what was learnt

Changes are listed in `REVIEW-control.md`, last section. Notes on the toolchain:

- New parts made with `ato create part` in a scratch project (only `ato.yaml` copied in), then the folders copied into `parts/`: this keeps failed searches from leaving folders here.
  Found: `-s "Texas Instruments:TPS2553DBVR"`, `-s "Diodes Incorporated:DFLS130L-7"`, `-s "Diodes Incorporated:BAT54S-7-F"`, `-s "UNI-ROYAL:0603WAF5902T5E"` (and 1502, 2703, 4700), `-s C264047` (Panasonic EEH-ZA1E101XP,
  the manufacturer-name search "Panasonic Electronic Components:EEH-ZA1E101XP" found nothing) and `-s C113159` (Murata PKLCS1212E4001-R1; the "muRata:" and "Murata Electronics:" manufacturer forms found nothing).
  Not in the service: TPS25530DRVR-1 (the QOD version of the TPS255x), by that MPN. Calls were spaced 45 s; no rate-limit error.
- Replacing the part at an existing atopile address (cbulk x3, `sns.u1`, `sup.bz1`) stops the build in "Loading PCB" ("Failed to format structure for printing"), as for changed pad names:
  remove those footprints from the board with pcbnew (`board.RemoveNative`; read the address from the footprint field `atopile_address` with `GetFieldByName`, there is no `GetProperties`),
  `ato build --no-keep-net-names`, then a plain `ato build`. The new footprints take atopile's drop position and `place_new.py --repark` parks them.
- Removing parts from the .ato deletes their footprints by itself, but designators of the freed numbers are handed out again: C39, C44, C49, R91 ... now belong to other parts. Compare netlists by atopile address, not by reference.
- Net names: every node of a new block that is not joined to a named system net needs a name from `main.ato` (here `SNS_ILIM`, `SNS_DIS_G`, `SNS_DIS_D`, `SNS_FAULT_NC`, `ENC_x_SW`, `ENC_x_FAULT_NC`, `ESD9_NC`), or it gets a generated name such as `dis_g` or `ILIM`.
- Pins named by number (`1`, `2`, `3`, the BAT54S) are written `d.1`, `d.2`, `d.3`; the PowerDI-123 diode's pad 1 is the cathode (symbol and footprint of the supplier part).
- Stale part folders (`NCC_EMVE250ARA101MF80G`, `Jiangsu_Huaneng_Elec_MLT_8530`, `Texas_Instruments_TPS22917DBVR`) were deleted together with their blocks in `layouts/default/fp-lib-table`
  (cut by parenthesis matching in Python, 83 libs left, brackets balanced).
- Offline build (`HTTPS_PROXY=http://127.0.0.1:9 HTTP_PROXY=http://127.0.0.1:9 ato build`) still succeeds; DRC: silk and unconnected items only, plus two `lib_footprint_mismatch` warnings (USB-C receptacle J1, Tag-Connect J16, stock footprints).

## Splitting the board in three (2026-12-03): what was learnt

- Removed from the .ato: the protector (`protector.ato`, instance `prot`: BQ7791501, two CSD17581Q5A, sense resistor, filters, 4-pin sense connector, 33 footprints (the XT30 included) and the nets `PACK-`, `CELL1`, `CELL2`, `PACK+_SNS`, `PACK-_SNS`, `PROT_*`) and, from the vision block, the XIAO module with its diode and decoupling and the camera-light switch with its connector.
  The XT30 moved to `pack_input.ato` (module `PackInput`, instance `pk`). Removing instances from the .ato deleted their footprints on the next build by itself; a plain `ato build --no-keep-net-names` worked, no footprint had to be taken out by hand (no part changed at an address that stayed).
  Designators of freed numbers are handed out again, so compare netlists by atopile address, never by reference. The XT30 has a new address (`pk.cn_pwr`), so its footprint is a new one at atopile's drop position.
- The vision block keeps the instance name `vf` although the module is now `FanIo` (file `fan_io.ato`): the fan parts keep their atopile addresses (`vf.f1`, `vf.rtlm` ...).
- Part folders nothing uses any more were deleted together with their `fp-lib-table` blocks (cut by parenthesis matching, brackets balanced): `JST_B4B_XH_A_LF__SN`, `MDD_SS14`, `onsemi_MMSZ5246BT1G`, `Texas_Instruments_BQ7791501PWR`, `Texas_Instruments_CSD17581Q5A`, `UNI_ROYAL_0603WAF3304T5E`, `YAGEO_PA2512FKF7W0R004E`;
  also `gen_xiao_fp.py`, `parts/vision_parts.ato` and the XIAO footprint. How to find unused folders: for each `parts/<n>/` grep `parts/<n>/` in `*.ato` and `parts/*.ato`.
- New part `JST_BM05B_SRSS_TB_LF__SN/` (C160391): `ato --non-interactive create part -s C160391 -a` worked at the first call (one match, no double listing), run in a scratch project with only `ato.yaml` copied in. The generated folder was then edited like the BM04B: stock KiCad footprint
  `JST_SH_BM05B-SRSS-TB_1x05-1MP_P1.00mm_Vertical` (pads 1..5 and two `MP`), no 3D model, prefix `J` (the generated one was `U`), generated-file trait removed. The EasyEDA footprint (pins 1..7) and its STEP were not copied.
- TPD4E001 with its VCC pin on no rail (a 100 nF only): allowed by its data sheet (7.2.2 item 5b), built fine. atopile names that node from `main.ato` (`VIS_ESD_VCC`), like every other lone node.
- Outline with inner holes: `GetBoardPolygonOutlines` returns the outline with the two circles as holes; `kicad-cli pcb drc` takes it (no `invalid_outline`). `place_new.py` takes the Edge.Cuts circles as obstacles besides the polygon.
  The placement search is slower on the bigger board (minutes, not seconds).

## Fuse holders (2026-12-03): what was learnt

The three soldered 5 A fuses (Littelfuse 0451005.MRL: charge input `chg_in.f1`, motor `mot.f1`, fan `vf.f1`) became bare holders, so a blown fuse is changed by hand. Nets are unchanged; the atopile addresses stayed `f1`; the designators are now `XF1` (chg_in), `XF2` (mot), `XF3` (vf).

- Holder: Littelfuse 01550900M (OMNI-BLOK 155900, LCSC C108518), 125 V, 10 A, 9.73 x 5.03 mm, 3.81 mm high. Source: Littelfuse datasheet "154/154T/154L/154TL Series OMNI-BLOK Fuse and Holder Assembly", revised 09/16/20
  (page 1: the holder is sold alone as 01550900M, "155900 ... is rated 125V, 10A", "For 453 Series fuse replacement, either 451, 453 or 448 Series may be used"; page 2: dimensions and "Recommended Pad Layout": two pads 4.24 x 3.81 mm, gap 2.13 mm, 10.62 mm overall).
  The datasheet states no contact resistance. The datasheet was found as a copy on a Chinese distributor's file server (littelfuse.com refused the download here, as before). The 157 series (fuse and clip assembly, pads 2.4 x 3 mm, 7.26 mm overall) is smaller but is sold only with its fuse fitted and Littelfuse states no rating for the clip alone,
  so it was not used.
- The part: `ato create part -s C108518 -a` (found at the first try). Its footprint (pads 3.8 x 3 mm at +/-3.4 mm) does NOT match the datasheet's land pattern, so the stock KiCad footprint `Fuse:Fuseholder_Littelfuse_Nano2_154x` (pads 4.24 x 3.81 mm at +/-3.185 mm: it does match, checked pad by pad) was copied into `parts/Littelfuse_01550900M/` and the part file hand-edited (prefix `XF`, no `is_auto_generated`).
- The fuse (0451005.MRL, C48467) is not in the design any more: it is a part to buy and push in by hand, listed in `../BOM.md`. Its folder `parts/Littelfuse_0451005_MRL` and its `fp-lib-table` block were removed.
- Changing the part at an existing address stopped nothing this time because the three footprints were removed with pcbnew first (`RemoveNative`, selected by the `atopile_address` field), as described in the section on replacing parts, then `ato build --no-keep-net-names`, a plain `ato build`, `../outline.py`, `place_new.py --repark` (4.7 minutes), `readback.py`.
  Offline build (closed proxy) succeeded; DRC: silk items, 499 unconnected, and the two known `lib_footprint_mismatch` warnings.
- Area: courtyard sum 4530 mm2 = 94.9 % of the 4773 mm2 board area (was 4456 mm2 = 93.4 %): the three holders (courtyard 11.1 x 5.5 mm each) cost 74 mm2 net of the removed fuses. 78 footprints inside the outline, 194 in the holding area.
