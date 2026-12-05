# pcb/board: atopile project for the main board

The MAIN board of three (SPEC.md "Three boards"; the pack protector went to `pcb/pack/`, the vision processor and camera light to `pcb/camera/`), built with atopile 0.15.9 into a KiCad 9 board: the power side (XT30 pack input, pack monitor, charger and power path, USB-C charge input, the always-on 3.3 V regulator)
and the control side (supervisor, motor drive, sensing, fan connections and the 5-pin camera lead, the switched 5 V regulator), 270 footprints with the four holes and 21 test pads (272 and 23 until layout stage 6, which took the two test pads of spare I2C channel 7 out), plus the board outline (drawn into the same board by `../outline.py`).
Since stage 1 of the layout (2026-12-03) every footprint is placed, on both sides of the board (4 copper layers in stages 1 to 3, 6 since stage 4), by `layout_main.py`; since stage 2 (2026-12-04) the board is routed by script (`layout_route.py`, `layout_finish.py`, Freerouting); stage 3 (2026-12-04) drew the power copper and the pins' escapes before routing and stopped the manufacturing files until the board is finished; stage 4 (2026-12-04) went to six copper layers and routed again; stage 5 closed five of its ten open connections by hand; stage 6 (2026-12-04) closed the last five and wrote the manufacturing files (see "Layout", the last six sections, and `README.md`).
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
    layout_main.py            the layout, stage 1: stackup, rules, placement of every footprint, checks, pictures, routability probe (see "Layout")
    layout_top.png, layout_bottom.png   pictures of the placed board (`layout_main.py pictures`)
    layouts/default/default.kicad_dru   design rules the project file cannot hold (written by layout_main.py place)
    place_new.py              moves footprints still at atopile's drop position into the board, inside the real outline (not a layout; superseded)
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
    python3 layout_main.py place             # since the layout (stage 1): stackup, rules, and every footprint's side, rotation and place (about 10 s; see "Layout")
    python3 layout_main.py route             # since stage 2: all copper from the tables, escapes, pre-routes and stored routes, fills (see "Layout, stage 3")
    python3 layout_main.py check             # the placement and copper checks and kicad-cli DRC
    python3 layout_main.py pictures          # layout_*.png, copper_*.png, render_*.png
    python3 layout_main.py fab               # fab/: Gerbers, drill, BOM, placement, hand-fitted list; refused while the DRC shows an open connection or an error
    python3 readback.py                      # optional: rewrites netlist.md from the board (no build needed)
    # place_new.py (parking, no layout) is superseded by layout_main.py; `place_new.py --repark` would throw the layout away
    # after a change of part prefixes or renumbering wanted:  ato build --no-keep-designators
    # after renaming a net in a .ato:                           ato build --no-keep-net-names, then a plain ato build
    # (the integration of the four control blocks: one --no-keep-net-names build and one plain build were enough; the offline build then passed)

Run `ato build` then `outline.py` whenever the .ato files or `cad/layout.py` change, then `layout_main.py place` and `layout_main.py route` (a build loses the holes' lock and the mask colour; see "Re-build behaviour"). Build and outline can be repeated in any order:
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
- With the placed 4-layer board (tested 2026-12-03 on a scratch copy of this folder: offline `ato build`, then compared footprint by footprint):
  side (181 footprints on the bottom), rotation, position, pads and nets, and the reference text (place, size, visibility) of all 272 footprints: KEPT.
  4 copper layers, the layer types (In1.Cu "power", In2.Cu "mixed") and the stackup's thicknesses and materials: KEPT, but the solder-mask colour in the stackup came back as "Black".
  `default.kicad_pro` (net classes, net-class patterns, rule minimums) and `default.kicad_dru`: not touched. Edge.Cuts and user drawings (57): KEPT.
  The lock flag of the four holes h1..h4: LOST (the older note above that locks are kept no longer holds for them). Aux origin: reset, as before.
  `../outline.py` re-locks the holes and sets the aux origin; `layout_main.py place` then rewrites the stackup (colour included) and changes nothing else:
  after build, outline.py, place, every footprint matched the committed board (side, rotation, position, reference text); only outline.py's drawings carry new UUIDs.
  So the order after any build is: `ato build`, `python3 ../outline.py`, `python3 layout_main.py place`.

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

## Layout (stage 1: stackup, floorplan, placement; 2026-12-03)

**Placements that may be wrong.** The XT30 pack connector (J3) does not fit at the rear edge, so its plug lies on the board and the pack lead leaves over the rear edge where the fan scroll is only about 5 mm behind it; whether a real XT30 plug with 18 AWG wires bends into that gap is untested, and the plug's length beyond the receptacle face (taken as 10 mm) is an estimate. The fan power header J18 (JST VH, top entry) is 16.5 mm tall when mated and the bay has 12.3 mm: it does not fit as drawn (see Findings; stage 2 replaced it by the side-entry S2P-VH). The second-button lead J17 leaves at the rear edge with 4.6 to 6.2 mm to the scroll behind it, tight for a PH plug. The USB-C receptacle J1 has its front on the board edge, 2.6 mm inside the shell's outer surface, behind a hole that is too small for a USB-C plug (see Findings). The sensor connectors are grouped at the two deck slots, but the slots lie under the board and the leads need a way up (stage 2 cut the board over each slot). The charger's power stage is underneath, packed round the XT30's locating peg: the 0.1 uF PMID and SYS capacitors are at the pins (1.9 and 1.8 mm), but the first 10 uF on PMID and on SYS are 6.0 and 6.3 mm from their pins, the BAT capacitors 7.5 and 7.9 mm and the VBUS 10 uF 9.7 mm; with good copper that may be enough, but it is looser than TI's example. The right drive-motor driver (U7) sits under its bulk capacitor, 12 mm from its connector J7. The three motor drivers and the charger are underneath (bottom side, reflowed twice; their heat goes into the planes and the 6 mm air gap above the deck, not measured). Every ESD array is underneath its connector, one via away from the pins it protects, rather than beside it on top. The sounder is underneath and faces the deck. The gyro is under the supervisor at the centre of the four bosses; whether that is the stiffest and quietest place has not been measured. The forward-sensor and camera connectors assume the carriers sit at the windows of `cad/SPEC.md` (the roadmap wants the forward sensor moved to the centre line). Heights of the parts without a 3D model here (USB-C, XT30, SH headers, LQFP, QFN, TSSOP, SOT-583, SOT-23) are catalogue or package figures, not measured.

### Stackup and sides

- (Stage 4 changed this to six layers: see "Layout, stage 4". Stages 1 to 3:) 4 layers, JLCPCB's standard 1.6 mm build JLC04161H-7628 (their "no requirement" default, https://jlcpcb.com/impedance): 1 oz outer copper (35 um), 0.5 oz inner (15.2 um),
  7628 prepreg 0.2104 mm (Er 4.4) between each outer layer and its inner neighbour, core 1.065 mm (Er 4.6). ENIG finish (flat pads for the 0.4 mm-pitch QFN of the charger and the LGA gyro and barometer).
  Layers: F.Cu parts and signals; In1.Cu solid ground plane (type "power"), 0.21 mm under the top; In2.Cu power pours (VSYS, VMOT, BAT) and signals; B.Cu parts and signals.
  Why 4: two sides of parts at about 48 % and 36 % of the board's area (boxes), a 750 kHz buck-boost charger with 0.4 mm pins, two bucks and three H-bridges beside a gyro, two barometers and a 5 mohm current shunt;
  a ground plane next to the top layer gives every switching loop and every sensor a short return and the routing of 499 connections needs more than two layers.
- Copper: 1 oz outer is enough for the currents with the widths below (2 oz outer would raise JLCPCB's minimum track and gap from 0.09 to 0.15 mm, too coarse for the 0.4 mm QFN fan-out). Inner 0.5 oz is JLCPCB's default.
- Both sides carry parts (JLCPCB "Standard PCBA" only; the price page, read 2026-12-03, gives setup 51.12 USD and stencil 16.42 USD double-sided against 25.56 and 8.21 single-sided).
  Everything taller than 3.5 mm, every connector, the fuse holders (changed by hand) and the test and debug pads are on top; underneath only parts up to 3.2 mm (L2 3.2, sounder 3.0).
- Free height, from `cad/layout.py`: 12.3 mm above the board everywhere (board top Z 61.2 to the lid's underside Z_FANTOP 73.5; nothing hangs from the lid over the board, the two lid bosses pass through the board's holes);
  6.0 mm below (board underside PCB_BOSS_Z1 59.6 to the deck top Z_INLET 53.6), except 0 mm on the four boss circles (dia 8.4 under H1..H4) and the open wire slots (X 55..61, |Y| 22..36), where leads come up.
  In front of the board the camera module stands in the notch (X 76.5..83, Z 60..68) and the forward sensor's carrier stands behind its window (Y = -20); a zone there is kept free on top.
  Limits used by the check: 11.8 mm on top including the mated plug, 3.5 mm underneath (leaves 2.5 mm above the deck).

### Design rules and where each number comes from

Written by `layout_main.py place` into `layouts/default/default.kicad_pro` (net classes, board minimums) and `layouts/default/default.kicad_dru` (rules KiCad's project cannot hold).
JLCPCB figures: https://jlcpcb.com/capabilities/pcb-capabilities (multilayer, 1 oz outer), read 2026-12-03.

| Rule | Value | Source |
|---|---|---|
| min track / clearance | 0.10 / 0.10 mm (classes use 0.15 or more) | JLCPCB multilayer 0.09/0.09 mm; pad to track 0.1 mm |
| min via | hole 0.2, pad 0.45 mm | JLCPCB: preferred minimum hole 0.2 mm; pad under 0.45 mm costs extra; pad >= hole + 0.1 |
| via sizes offered | 0.45/0.2, 0.6/0.3 (default), 0.8/0.4 mm | the above; 0.3 mm holes are the cheap standard |
| via hole to track / hole to hole | 0.2 / 0.25 mm | JLCPCB 0.2 / 0.2 mm (vias), 0.45 mm (pad holes, in the .kicad_dru) |
| plated hole to track | 0.28 mm (.kicad_dru) | JLCPCB 0.28 mm minimum, 0.35 recommended |
| PTH annular ring | 0.15 mm (.kicad_dru) | JLCPCB 0.15 absolute minimum, 0.20 recommended |
| copper to board edge | 0.3 mm | JLCPCB 0.2 mm routed edge; 0.3 mm asked for assembly (assembly FAQ) |
| silkscreen | text 1.0 mm high, 0.15 mm line, 0.15 mm from pads | JLCPCB silkscreen minimums |
| parts to board edge | 1.0 mm (boxes), 0.15 mm for the side-entry connectors whose plug enters at the edge, USB-C front on the edge | this script; JLCPCB asks 0.3 mm |
| part to part | 0.2 mm between boxes (boxes include the silk outline, so pads are 0.5 mm or more apart) | this script |

Net classes (IPC-2221 external-layer chart, 1 oz, 10 C rise at the continuous current of SPEC.md; the .kicad_dru enforces the width outside the ICs' courtyards, so a track may neck down at a pin):

| Class | Nets | Track | Clearance | Why |
|---|---|---|---|---|
| PWR_5A | PACK+, BAT, CHG_BAT_IC, VSYS, VFAN | 2.0 mm | 0.2 | 3 A continuous needs 1.4 mm; 5 A for a second (fan start, stalled motor) |
| PWR_3A | VBUS_RAW, VBUS, CHG_PMID, CHG_SW1, CHG_SW2, VMOT | 1.5 mm | 0.2 | USB input up to 3 A; inductor current; three drivers limited to 1 A each |
| RAIL_2A | AON_SW, V5_SW, +3V3_AON, +5V_VIS | 0.8 mm | 0.2 | regulator outputs, loads under 2 A |
| MOTOR_1A | MOT_x_A, MOT_x_B | 0.5 mm | 0.2 | motor outputs, 1 A limit (0.3 mm needed) |
| SENSE | SENSE_P/N, IPROPI, ISNS, VSYS_SNS, NTC, CHG_BATP | 0.2 mm | 0.15 | analogue; route as pairs, away from switch nodes |
| Default | everything else | 0.2 mm | 0.15 | |

### Floorplan

Robot frame (X forward, Y left; `kicad_x = 150 - Y`, `kicad_y = 150 - X`). The board is X 33..82, |Y| up to 72.6; the four boss holes H1..H4 are at (40, +-32) and (72, +-22), the deck's wire slots at X 55..61, |Y| 22..36.

| Block | Where (robot X, Y) | Side | Why there |
|---|---|---|---|
| USB-C charge input: J1, fuse holder XF1, TVS D1, CC ESD D4, CC resistors | J1 on the front arc on the jack axis (325 deg, X 64.5, Y -45); XF1 right of the right slot (X 46..57, Y -38..-43); the small parts round them | J1, XF1 top; others bottom | the receptacle must face the hole in the shell; the fuse is changed by hand; TVS and ESD as close to the receptacle as the parts allow (TI layout guidelines) |
| Pack input and monitor: XT30 J3, shunt R20, INA228 U3 | XT30 X 44..58, Y -9..-20, mating toward the rear, its plug lying on the board to the rear edge; shunt under the PACK+ pin, INA228 beside it | J3 top; R20, U3 bottom | the pack lead comes from the cells past the rear edge; shunt right at the connector, sense lines from its own pads (Kelvin) |
| Charger BQ25798 with L2, ship FET Q1, capacitors, ILIM/PROG/TS parts | X 36..55, Y -10..-28, under the XT30 | bottom | one side for the whole power stage (TI 8.4.1); the top there is taken by the XT30 and its plug; between the pack input and the VSYS loads, 25 mm from the USB input |
| Always-on 3.3 V (TPS62933, aon) | X 64..72, Y -6..+10, in front of the supervisor | top (IC, L1, input and output capacitors); bottom (bootstrap, soft start, divider) | feeds the supervisor and sensors next to it; TI 12.1 (one layer for the loop) |
| Switched 5 V (TPS62933, vis5) | X 62..70, Y -7..-26 | top (IC, L3, capacitors); bottom (small parts) | beside the camera-lead connector J4, its only load |
| Supervisor STM32G0B1 (U12), Tag-Connect J16, debug and test pads | U12 at X 51..64, Y -5..+8; J16 behind it at X 46..50, Y +9..+16; pads where there is room on top | top; decoupling under pins 6..9 underneath | the middle of the board, shortest reach to every block; debug and test from the top with the lid off |
| Gyro LSM6DSV (U10) | X 54.5, Y 0 | bottom, under the supervisor | the centre of the four bosses (stiffest), on the centre line nearest the turning axis, away from edges, plugged connectors, inductors and drivers |
| Bay barometer LPS27HHW (U11) | X 58.5, Y +41.5 | top | bay air; far from the charger, regulators and drivers (heat) |
| I2C switch, sensor-rail switch, pull-ups, ESD arrays | under the left-front area and at each connector | bottom | between the supervisor's I2C pins and the sensor connectors; each ESD array within a few mm of its connector |
| Motor drivers DRV8231A with bulk capacitors | left: U6 under C49 at X 45..54, Y +37..+43; brush: U5 under C44 at X 46..54, Y +20..+30; right: U7 under C67 at X 46..54, Y -30..-37, 12 mm from J7 | drivers bottom; 100 uF bulk capacitors top (7.7 mm tall) | each beside its motor lead; thermal pad into both ground layers |
| Motor fuse XF2 | X 43..54, Y -21..-27 | top | VSYS to VMOT; hand access |
| Fan: power J18, signal J19, fuse XF3, telemetry buffer | rear edge X 34..44, Y -7..+14; XF3 in front of J18 | top (connectors, fuse); bottom (small parts) | toward the fan's wire notch (Y 0) and the speed controller near the fan |
| Drive-motor leads J6, J7 (SH side entry) | at the steps of the outline, X 36..42, Y +-38..+-44, opening outward | top | the leads come forward between the scroll and the cell trays; the opening clears the H1/H2 bosses |
| Leads through the left slot: brush motor J5 (opening over the slot), drop sensors left J12 and centre J11, bumpers J9, J10, duct barometer J8 | round the left slot (X 47..67, Y +13..+43) | top | the leads come up through that slot; one ESD array (D5) serves both bumpers and the duct barometer, so those three sit together |
| Leads through the right slot: drop sensor right J13, flow sensor J14 | in front of the right slot (X 62..73, Y -26..-36) | top | as above; D18 serves J13 and J14 |
| Forward distance sensor J15, camera lead J4 | either side of the notch: J15 at X 73, Y +12; J4 at X 73, Y -11 | top | the forward sensor's lead must stay under 8 cm; the camera board sits at the window in the notch |
| Thermistor J2, second button J17 (PH side entry) | rear edge, Y +24 and +18, opening backwards | top | leads from the cells and the shell come past the rear edge |
| Sounder | X 62..74, |Y| < 6.4, under the front | bottom (3.0 mm tall) | area; no lead |

### How the script works

`layout_main.py` (run from `pcb/board`):

- `place` loads the board, sets the copper layers (4 until stage 3, 6 since stage 4) and the layer types, then places every footprint except the four holes (outline.py owns them):
  1. `FIXED` (about 55 entries): connectors at their leads, fuse holders, ICs, inductors, bulk and key power-stage capacitors, shunt, sounder, gyro, barometer, each with side, rotation and KiCad position. The comment beside each says why, with the data-sheet section where a layout rule decides it.
  2. `AUTO` (about 135 entries), in order: a deterministic greedy search puts each part on the free spot (0.25 mm grid, rotation 0/90/180/270, the sides it may use in order of preference) where a cost is smallest.
     Rule `pins`: the weighted distance from named pads of the part to named pins (the decoupling capacitor's supply pad to the IC's supply pin, the ESD array's channels to the connector's pins, the filter's resistor to the shunt's pad, and so on).
     Rule `net`: the weighted distance from each pad to the nearest placed pad of its net (GND weighted 0.2).
     A spot is free when the part's box clears every placed box on that side by GAP (0.2 mm), lies 1.0 mm inside the outline, clears the boss keep-outs (r 4.7 underneath, r 3.75 on top for the screw head; the same at the two wing boss places of outline.py), the wire slots plus 1.0 mm, and on top the plug zones (`TOP_ZONES`). Through-hole pads block the other side too. Parts over 3.5 mm tall cannot go underneath.
     The search runs on a 0.1 mm occupancy grid with summed-area tables, so the whole board places in about 8 s.
  Fan-out bands (`ESCAPE`, added after the first routability probe): a band round the pins of the supervisor (1.0 mm on top; under its pin rows underneath, 1.5 mm out and 2 mm in), the I2C switch (0.8 mm) and the charger (0.9 mm) is kept for tracks and vias; only the parts that must sit at those pins (their decoupling) may go into it.
  3. Every footprint in neither table (small resistors and capacitors) by rule `net`, bottom first, in address order.
  Then each reference text is set to the middle of its part, 1.0 mm high. The board is saved, the stackup block is written into the file, and the net classes and rules go into `default.kicad_pro` and `default.kicad_dru`.
  The result depends only on the tables and the outline: two runs, and a run from the parked board of `place_new.py`, gave byte-identical files.
- `check` prints the checks below and runs `kicad-cli pcb drc` (JSON in `build/layout_drc.json`).
- `pictures` writes `layout_top.png` and `layout_bottom.png` (kicad-cli SVG of copper, silk, fab, edge and user layers, cropped to the board; inkscape to 2000 px on white). The bottom is drawn as seen from below.
- `LAYOUT_BOARD=<copy>.kicad_pcb python3 layout_main.py place|check` works on a copy (its .kicad_pro next to it), for experiments.
- To move a part: change its line in `FIXED` (or add one), run `place`, `check`, `pictures`. A part added to the .ato is placed by rule `net` until it gets a line.

### Checks (`python3 layout_main.py check`)

Results for the committed placement (`python3 layout_main.py check`, 2026-12-03):

- Boxes: courtyard where the footprint has one, else its own box (pads and drawings, no text) plus 0.1 mm. Gap between boxes on one side at least 0.2 mm: **0 violations**; through-hole pads against parts on the other side: 0.
- Outline: every box at least 1.0 mm inside the outline (boss holes included); the side-entry connectors whose plug enters at an edge may come to 0.15 mm (J2, J6, J7, J17) and the USB-C front sits on the edge (0.8 mm allowed outside): **0 violations**. Keep-outs (boss r 4.7 underneath and r 3.75 on top at H1..H4 and at the two wing boss places, wire slots plus 1.0 mm, top plug zones): **0 violations**.
- Heights: 12.3 mm above (limit 11.8 including the mated plug), 6.0 below (limit 3.5); tallest underneath L2, 3.2 mm. **1 violation: J18 (VH header, 16.5 mm mated)**, see Findings.
- Decoupling and power-stage capacitors, 56 pairs, distance from the capacitor's pad centre to the IC pin centre: median 2.45 mm, largest 9.7 mm. Over 3 mm (19):
  aon: C2 input 10 uF 4.4, C3 second input 7.6, C1 bootstrap 4.2 (underneath), C7 soft start 6.1 (underneath); vis5: C81 input 10 uF 5.1;
  charger: C27 VBUS 0.1 uF 3.5, C11/C12 bootstrap 4.1/3.2, C10 BATP 5.2, C8/C9 BAT 7.5/7.9, C13 first PMID 10 uF 6.0, C19 first SYS 10 uF 6.3, C25 VBUS 10 uF 9.7;
  monitor: C29 supply 3.3, C28 input filter 5.6; supervisor: C39 VSYS_SNS filter 4.3 (underneath); left driver C47 VM 10 uF 5.0; C30 (camera ESD array VCC) 3.0.
  At or under 3 mm: both regulators' 0.1 uF input capacitors (1.9, 2.0), the charger's 0.1 uF PMID and SYS capacitors (1.9, 1.8) and REGN (2.0), the supervisor's (0.2..2.0, under its pins), gyro, barometer, I2C-switch and ESD-array capacitors, every driver's 0.1 uF and VREF capacitor, the right driver's 10 uF. Bulk capacitors to their driver's VM pin: left 1.9 mm, brush 5.3, right (C67 on top, driver underneath) through vias.
- Ratsnest (straight-line minimum spanning tree per net): 4.19 m in all, 3.61 m without GND, 647 connections. Longest: MOT_VREF 53 mm (one divider for three drivers), CC1_SNS 52 and CC2_SNS 45 (USB-C to the supervisor's ADC filter), VMOT 45, DROP_R_SCL 44 (right drop sensor to its pull-up near the I2C switch), MOT_L_IN1/IN2 41..42, MOT_L_IPROPI 39, SPI_SCK 38, ENC_L_A/B 36, MOT_R_IN1/IN2 32..34, BARO_B_SCL 34, NTC 34, MOT_R_IPROPI 32, TOF_INT 31, SPI_MOSI 30, CHG_STAT 30.
- Per side: top 90 footprints, 2306 mm2 of boxes = 48.3 % of the board (4773 mm2); bottom 178 footprints, 1720 mm2 = 36.0 %. (The four holes are outline.py's.)
- `kicad-cli pcb drc`: 499 unconnected items (nothing routed); no errors otherwise. Warnings: 199 silk_over_copper and 199 silk_overlap (reference texts centred on dense parts), 2 silk_edge_clearance (J1's silk at the edge), 2 lib_footprint_mismatch (J1 and J16, stock footprints, known).

### Routability probe (Freerouting, scratch copies only)

How (scratch copies outside the repository; nothing imported back): copy the board, project and rules; add a GND zone over the whole board on In1.Cu and fill it; set the power classes to 0.4 mm for the probe
(Freerouting cannot neck a 2 mm track down to a 0.2 mm pin, so with the real widths the power pins of the QFN and SOT-583 parts would fail for that reason alone); `pcbnew.ExportSpecctraDSN`;
`freerouting-offline -de x.dsn -do x.ses --router.autorouter.max_passes=8 --router.max_threads=2 --router.optimizer.enabled=false` (Freerouting 2.6.0; the optimizer, left on, ran for more than 10 minutes and was stopped);
`pcbnew.ImportSpecctraSES` into the scratch copy (works), refill, `kicad-cli pcb drc` for the unconnected items. 8 passes take about 14 minutes here. `python3 layout_main.py probe <scratch dir>` makes the copy and the DSN, `python3 layout_main.py probe-result <scratch dir>` imports `probe.ses` and counts.

Results (8 passes each; "unrouted" = connections left open; the routed copies also had 6..7 copper-to-edge errors, the router not knowing KiCad's 0.3 mm edge rule):

| Placement | Unrouted after passes 1..8 | Left open: at the charger and XT30 / round the supervisor / elsewhere |
|---|---|---|
| 1. first placement (commit 4679129) | 112, 94, 76, 70, 60, 54, 59, **54** | 18 / 19 / 17 (VBUS 5, CHG_BAT_IC 3, SCL 3, VIS_RX 3, VBUS_RAW 2, and the supervisor's pins 2, 3, 4, 10, 16, 38, 39, 41: no room to escape) |
| 2. fan-out bands round the supervisor (both sides), the I2C switch and the charger; sensor decoupling placed before the supervisor's | 121, 102, 80, 65, 53, 55, 45, **45** | 14 / 13 / 18 |
| 3. = 2, plus: charger 1 mm away from the ship FET, its band closed to all but its pin capacitors, bootstrap capacitors underneath, monitor parts before the charger's, right driver under its bulk capacitor (the committed placement) | 121, 100, 80, 63, 61, 59, 56, **47** | 18 / 17 / 12 (GND 3, SDA 3, VBUS 3, CC2_SNS 2, CHG_BAT_IC 2, NRST 2, 35 nets with one each) |

What the probe showed and what was changed: in placement 1 the router could not get out from between the supervisor's pins (parts and their vias stood right against the pin rows on both sides) nor from the charger's 0.4 mm pins (the ship FET 0.4 mm from its top edge, capacitors and resistors all round). The fan-out bands (ESCAPE) cut the open connections round the supervisor from 19 to 13..17; the charger area stays the hardest part (14..18 open). Placement 3 is kept rather than 2 (two more open connections) because it puts the right driver's capacitors and the charger's bootstrap capacitors at their pins (19 capacitors over 3 mm instead of 23).
Freerouting escaped 741 of 806 SMD pins in its fan-out stage. 47 open of the 226 connections Freerouting started with (GND pads go to the plane by vias) after 8 passes, with a 4-layer board and 0.4 mm power tracks, says the placement is routable with hand work, mostly at the charger and the supervisor; it is a probe, not a routing.

### Findings: body, netlist and parts (reported, not changed)

- **XT30 (J3) cannot sit at the rear edge.** Mating toward the rear it needs 14.4 mm of edge (its courtyard; body 9.9 mm) and about 25 mm behind the edge for the plug and the bend of the lead. Behind the rear edge the fan scroll is 2.2 mm away at Y 0, 5.9 at Y -16, 10.5 at Y -24, 18 at Y -32 and 24..34 mm at |Y| 36..44; but at |Y| > 27 the bosses H1/H2 at (40, +-32) leave only 6.6 mm of edge between their keep-out and the step at |Y| 44.8. Placed instead: receptacle face 12 mm inside the rear edge at Y -9..-19, plug on the board (top kept free), lead over the edge at Y -14 (about 5 mm to the scroll). What would make it fit at the edge: the board boss H2 moved inward to |Y| <= 24, or forward to X >= 50 (cad/layout.py `PCB_BOSS`); the XT30 then goes to the rear edge at Y -31..-44 and the plug into the 24..34 mm gap behind it.
- **Fan power header J18 (JST B2P-VH, top entry) is too tall.** (Stage 2: replaced by the side-entry S2P-VH, see "Layout, stage 2".) JST's VH catalogue gives a mated mounting height of 16.5 mm; the bay has 12.3 mm above the board. Needs a side-entry header (JST S2P-VH) at the rear edge, or a lower connector rated for 5 A (part change, not made). The fan signal header J19 (XH, mated 9.8 mm) fits, with 2.5 mm left for the wires to bend.
- **The deck's wire slots lie under the board** (stage 2: cut-outs drawn by `outline.py`) (X 55..61, |Y| 22..36; the board covers X 33..82). Leads coming up through them meet the board's underside 6 mm higher. The slot areas plus 1 mm are kept free on both sides, so a cut-out in the board over each slot (6 x 14 mm) would cost nothing; without it the leads must run under the board to an edge. Not drawn (outline.py is the place for it).
- **USB-C (J1) and the shell.** The jack hole in the shell is dia 8.2 mm, a barrel-jack hole: a USB-C plug's shell is about 8.3 x 2.5 mm and its overmould about 12 x 6.5 mm. The receptacle's front is on the board edge (R 82.4), 1.0 mm behind the wall's inside and 2.6 mm behind its outside, so the overmould must enter the wall: the hole must become a slot at least the size of the overmould. The receptacle also sits on the part of the board nearest the unsupported right wing, 26 mm from the nearest boss (H4): plug forces bend the board until the wing boss (46, -62) marked by outline.py exists. Both are cad changes.
- **Wing bosses.** The two places outline.py marks "needs a boss here" (46, +-62) are kept free of parts on both sides (r 4.7 underneath, 3.75 on top), so a boss and screw can be added without moving parts.
- **One ESD array for three leads.** `sns.u5` (D5) protects BUMP_L, BUMP_R and the duct barometer's two lines; to keep it at its connectors, J9, J10 and J8 sit together at the left slot, so all three leads must come up through that slot. Not wrong, but it fixes the wiring inside the base.
- **Footprint boxes.** Most parts (the EasyEDA-derived passives) have no courtyard; their box here is their silk outline plus 0.1 mm, which for 1206 parts is 5.5 x 2.5 mm. This makes the layout looser than it needs to be but is the honest box the files give. Several stock footprints have no 3D model in this checkout (USB-C, XT30, SH headers, LQFP-64, the QFN-29, TSSOP-24, SOT-583, SOT-23 of the FETs).
- **LPS27HHW (U11)** centre pad (REVIEW-control.md finding 19) is unchanged; it is tied to GND in the netlist.
- **Sounder underneath.** The PKLCS1212 sounds through its top face, which faces the deck 3 mm away. Untested how loud it is there; it could go on top (12.7 x 12.6 mm of top area).

### Left for the routing stage (stage 1's list; stage 2 did the copper, see the next section)

- Zones: In1.Cu solid GND over the whole board (no splits); In2.Cu pours for VSYS (charger SYS to XF2, XF3 and both regulators), VMOT (XF2 to the three bulk capacitors and drivers), BAT (shunt to Q1), PMID; top and bottom GND pours stitched to In1 round the switching stages.
- Power: route the 5 A paths (PACK+ from J3 to the shunt, BAT, CHG_BAT_IC, VSYS, VFAN) on the outer layers at 2.0 mm or as pours, with several 0.3 mm vias per layer change (about 1 A each); neck down only inside the IC courtyards (the .kicad_dru allows it there).
- Charger: SW1 and SW2 from vias under U2 on In2 to L2, small copper area (TI 8.4.1 item 2); BATP and TS away from SW1/SW2; REGN and VBUS 0.1 uF grounds with two vias each; thermal vias under U2's GND pin and the ship FET.
- Regulators: keep the FB trace (U1, U15 pin 8) away from SW and shielded by ground (TI 12.1); input loop on top only.
- Shunt: SENSE_P and SENSE_N as a pair from R20's own pads through R17/R18 to U3 (Kelvin); VBUS of U3 (pin 8) from the PACK+ pad.
- Drivers: thermal vias in each PowerPAD into In1; bulk capacitor to VM with a short wide path (the bulk capacitors are on top, the drivers underneath).
- Motor current readings (IPROPI) run 30..40 mm to the supervisor's ADC pins, where the RC filters sit: route them over the ground plane, away from the motor outputs.
- Silkscreen: references are centred on their parts at 1.0 mm and overlap in dense areas (DRC silk warnings); move or hide them.
- Fab outputs: not started (gerbers, drill, position files, BOM for JLCPCB double-sided assembly).
- The four body changes above (H2 or the XT30, J18's part, the slot cut-outs, the USB-C hole and the wing bosses) are better settled before routing.

## Layout, stage 2: pre-routing fixes, routing, manufacturing files (2026-12-04)

Stage 1 (above) placed the parts; stage 2 changed three footprints, cut the board over the deck's wire slots, refined the placement where
the routing needed it, drew all copper by script and wrote the files for JLCPCB. What was learnt is here; the result is in `README.md`
("The board as laid out").

### Order of use (since stage 2)

    export PATH="$HOME/.local/bin:$PATH"
    cd pcb/board
    HTTPS_PROXY=http://127.0.0.1:9 HTTP_PROXY=http://127.0.0.1:9 ato build    # only after a change of the .ato files
    python3 ../outline.py                    # outline, wire-slot cut-outs, holes, aux origin (after every build)
    python3 layout_main.py place             # stackup, rules, every footprint (deterministic)
    python3 layout_main.py preroute          # ONLY if the placement changed: motor outputs -> layout_preroute.json
    python3 layout_main.py autoroute <dir>   # ONLY if the placement or the drawn copper changed: Freerouting -> layout_routed.json (about an hour)
    python3 layout_main.py finish            # ONLY after autoroute: the connections it left open, by the grid router -> layout_routed.json
    python3 layout_main.py route             # all copper: tables, stored routes, ground stitching, fill (about a minute)
    python3 layout_main.py check             # placement and copper checks, kicad-cli DRC
    python3 layout_main.py pictures          # layout_*.png, copper_*.png, render_*.png
    python3 layout_main.py fab               # fab/; refused (nothing written) while the DRC shows an unconnected item or an error
    python3 readback.py                      # netlist.md

A plain rebuild (`ato build`, `outline.py`, `place`, `route`) needs no autorouter: `route` draws the stored routes again.
`<dir>` must be a scratch folder outside the repository (the copy, the DSN, the session and the router's log go there).

### Part changes

- J18 (fan power) is now the side-entry JST S2P-VH(LF)(SN), LCSC C160355 (found with `ato --non-interactive create part -s "JST:S2P-VH(LF)(SN)" -a`
  in a scratch project; its description line: "10A 13.9mm 1x2P 250V 3.96mm 7.86mm Brass PA66 Right Angle Tin UL94V-0 VH White"), stock
  footprint `JST_VH_S2P-VH_1x02_P3.96mm_Horizontal`. Contact 1: KiCad's square pad 1 is on the left when looking into the opening, as JST's
  catalogue drawing (eVH, side entry type, "No. 1 circuit") shows. Same nets on the same contacts (1 VFAN, 2 GND).
- J19 (fan signal, B3B-XH-A): stock `JST_XH_B3B-XH-A_1x03_P2.50mm_Vertical` (0.95 mm holes; the supplier's had 0.90 mm). Same pad names.
  The stock footprint's origin is pad 1, the supplier's was the middle pad: the FIXED entry moved 2.5 mm to keep the pads in place.
- Q1 (CSD17575Q3): stock `VSON-8_3.3x3.3mm_P0.65mm_NexFET`: pads 1, 2, 3 source, 4 gate, 5 one custom pad for the four drain leads and the
  drain pad, plus eight unnamed paste-only pads (they show as one `(none)` row in `netlist.md`). Pad-name check before and after: the supplier's
  1..3 S, 4 G, 5..8 D became 1..3 S, 4 G, 5 D; the part file now maps D to pad 5 only; the nets of Q1 in `netlist.md` are unchanged
  (S = CHG_BAT_IC, G = CHG_SDRV, D = BAT). Turned 90 degrees and moved 0.16 mm so that pads 1..4 sit where they were.
- The way that worked for all three: remove the three footprints with pcbnew (`RemoveNative`), `ato build --no-keep-net-names`, a plain
  `ato build`, `outline.py`, `place`. Designators were kept (J18, J19, Q1). The stale `JST_B2P_VH_LF__SN` folder and its `fp-lib-table` block
  were removed (block cut by parenthesis matching).
- `netlist.md` after the change differs from before only in: J18's part and footprint lines, J19's and Q1's footprint lines, Q1's pad table
  (pads 6, 7, 8 gone, one `(none)` row for the paste pads) and the BAT net's pad list (Q1.5 instead of Q1.5..Q1.8).

### The NexFET land pattern and the power class (reported, not waived)

The stock NexFET pattern leaves 0.15 mm (0.14 mm after rounding of the pad corners) between Q1's gate pad and the source pad beside it. The
CHG_BAT_IC net is in the class PWR_5A with 0.2 mm clearance, so KiCad's DRC reports one clearance error between the two pads of Q1. It is the
footprint against the class; JLCPCB's minimum is 0.1 mm. A rule that allows the gap inside Q1 only was NOT added (it would waive a rule);
the owner decides.

### Wire-slot cut-outs

The deck's two wire slots (X 55..61, |Y| 22..36) lie under the board; the motor and floor-sensor leads come up through them and would meet
the board's underside 6 mm higher, with no way to the connectors on top except round an edge 10 to 20 mm away. `outline.py` therefore cuts the
board over each slot: the slot plus 0.3 mm on every side (the board's play on its bosses), 1.0 mm corner radius, 6.6 x 14.6 mm.
Parts keep 1.0 mm from the slot itself (0.7 mm from the cut-out; JLCPCB asks 0.3 mm), copper 0.3 mm from the cut-out (the board's edge rule).
`layout_main.py` keeps its outline checks against the outer edge and the boss holes, and the slots by the old keep-out rectangle.

### Placement changes (Part B)

- J18 along the rear edge, left of the XT30's plug zone, opening toward robot +Y; a new top keep-out "fan power plug and lead" for the mated
  VHR-2N housing and 3 mm of straight wire. The XT30's plug zone, J17, J19 and XF3 are its neighbours.
- Charger (U2, BQ25798) 3 mm further toward the rear, its power stage as Figure 8-21: 0.1 uF SYS and PMID capacitors perpendicular to the
  power-pin edge, the first SYS and PMID 10 uF beside them the same way round, the second ones in a column beyond, the inductor beyond the
  capacitors (L2 turned 180 degrees so that SW2 is the nearer pad), the BAT 10 uF between the IC and the ship FET, REGN, VBUS 0.1 uF and the
  bootstrap capacitors at their pins; the third PMID and SYS capacitors on top over the pours. Areas the copper needs are kept free of
  auto-placed parts (`RESERVED` in `layout_main.py`).
- Right motor driver U7 1.4 mm to the right (room for the inductor); the INA228's filter resistors R17/R18 side by side right of the shunt
  (the Kelvin pair runs to them), its filter capacitor C28 under its input pins; VFAN's 10 uF C79 under the VFAN track; the VSYS divider's
  top resistor R115 inside a VSYS pour; the BATP filter R6 and the BAT test pad TP3 in a BAT tap pour; PACK+ and BAT test pads (TP10, TP3)
  moved UNDERNEATH (no free top spot near their copper; they are for bring-up with the board out of the robot).
- Supervisor fan-out band on top 1.8 mm (was 1.0). Auto-placed parts with through-hole pads (the Tag-Connect's holes) now check the other side.
- Silkscreen: references of the small R, C and D are hidden (they cannot sit beside their parts at 1 mm); ICs, connectors, fuse holders,
  inductors, transistors, switches, lights and test pads keep theirs.

### How the copper is made

- `layout_route.py`: tables of zones (power pours and the ground planes), vias, tracks; a point may be a pad (`P(address, pad, dx, dy)`) so
  copper follows small placement changes. Vias can be requested near a point (`vias_near`): a small resolver puts them on the nearest spot clear
  of every pad, track, via and hole of another net, and the board edge.
- The script owns all copper: `route` removes every track, via and zone and draws them again, then the stored routes, then ground stitching
  vias on a 2.5 mm grid wherever one fits outside the power pours, then fills.
- `preroute`: the six motor outputs by the grid router of `layout_finish.py` (A* on a 0.05 mm grid over F.Cu, In2.Cu and B.Cu, 0.5 mm, 0.6/0.3
  vias) on the board with the drawn copper only; stored in `layout_preroute.json`, drawn locked by `route`.
- `autoroute <dir>`: Freerouting 2.6.0 on a copy (see below), result in `layout_routed.json` (track segments and vias as plain lists).
- `finish`: the connections Freerouting left open, by the same grid router, appended to `layout_routed.json`.

### Freerouting here (what worked)

- Command: `freerouting-offline -de x.dsn+x.kicad_pro+x.kicad_pcb -do x.ses --router.autorouter.max_passes=12 --router.max_threads=3
  --router.optimizer.enabled=false --router.autorouter.ignore_net_classes=PWR_5A,PWR_3A,MOTOR_1A --router.autorouter.priority_net_classes=SENSE
  --router.plane_as_obstacle=true --router.layers.routable=true,false,true,true --router.copper_to_edge_clearance_um=400`.
- The copy's project has every class clearance raised by 0.03 mm (the router's clearance model is not KiCad's; without it a few of its
  tracks came out 0.05 mm under the clearance).
- Locked tracks and vias are exported as `(type fix)`: the router leaves them.
- The router sees a zone by its OUTLINE. Generous outlines (filled down to the real copper by KiCad) made it block whole areas and report
  pads "blocked by the design". The copy therefore gets each power zone's outline replaced by its filled copper (`Fracture`d), and the outer
  ground pours are left out (the router takes ground pads to the In1 plane by vias; the pours are filled afterwards).
- In a "necked retry" the router routes a connection at the board's minimum width (0.1 mm) when the class width does not fit: this is why the
  motor outputs are routed by script before it, and why the RAIL_2A nets show narrow pieces (see the check).
- `ImportSpecctraSES` replaces every track and via; the result is taken as everything that was not in the copy before the import.
- A pass takes about 5 minutes here (the autorouter pass is single-threaded).

### Traps hit in stage 2

- `ZONE.SetOutline(shape)` with a Python-built SHAPE_POLY_SET crashes the zone filler later (Python frees the set): copy the points into
  `z.Outline()` instead.
- A via or track that touches a pad of another net gets its net CHANGED by KiCad's connectivity when the zones are filled (a VMOT via on a
  signal pad came back as that signal's net). Overlaps therefore show up as odd nets, not only as DRC shorts.
- KiCad's DRC report names the wrong copy of a pad (atopile repeats UUIDs, see the pack notes): for locating items, `layout_main.py`
  (`unique_uuids`) and the scratch tools run the DRC on a copy whose repeated UUIDs are replaced.
- `pkill -f freerouting` kills the shell that runs it (its own command line matches); use `pkill -f "[f]reerouting-cli"`.
- `ato build` on the routed board: see "Re-build behaviour" below.

### Ground: stitching, islands, ties

- Ground stitching (`stitch`): a 0.6/0.3 via on a 2.5 mm grid wherever one fits outside every power pour, placed after all routing.
  The finishing router therefore routes the signals on the board WITHOUT the stitching vias (with them, the free spots it needs for its
  own vias were taken); ground is finished last, on the complete board.
- Island vias (`island_vias`): after a fill, an island of an outer ground pour that holds a ground pad but no ground via gets one
  (0.6/0.3, else 0.45/0.2) inside the island, clear of other nets' copper on every layer, power pours included; then the zones are
  filled again. KiCad keeps such islands (they touch a pad), so without the via the pad hangs on the island alone, and the DRC reports
  the island as an open ground connection.
- Ground ties (`pad_ties`): every through-hole ground pad gets, on each outer layer, a straight 0.4 mm track to the nearest ground via
  within 2.5 mm that it reaches clear of other nets' copper. Routed tracks close to a connector's ground pad cut its thermal spokes
  into the outer pours; KiCad then reports a starved thermal ("1 spokes connected to isolated island"). A track from the pad into
  the pour is counted as a spoke (tested on a copy: the report for J2 went away with one tie). It is a real connection, not a waiver.
- Vias drawn by the SES import have the default drill (stored as 0, read back by `GetDrillValue()` as the class's 0.3 mm). The stored
  routes now carry the real drill (0.3), and the checks use `GetDrillValue()`.

### Finishing what the autorouter left open

- Freerouting stalled at 94 open connections after 12 passes (pass by pass: 152, 123, 124, 121, 116, 106, 99, 95, 97, 94, 111, 94); a
  resumed run from the stored routes did not improve (61 to 66). Most of the rest were pads boxed in by routed copper of other nets.
- `finish` (layout_finish.py, A* on a 0.05 mm grid): a repair (routed tracks and vias that DRC finds too close to other copper are
  taken out), a free pass (RAIL_2A nets at 0.8 mm), then up to eight rip-up passes. In a rip-up pass a connection with no free way
  may go through other nets' routed (unlocked) copper within 2.5 mm of its two ends, at a cost per cell, if that takes out the
  copper of at most one other net; that net's connection is routed again in the next pass. Cells ripped through before cost more
  each time (negotiated congestion). Every pass starts with the repair, so each state measured is free of conflicts; the state with
  the fewest open connections is kept. Pads, pours and the script's locked copper are never moved.
- What did not work: rip-up without limits (each pass took out 370 to 540 routed segments and the open count rose from 51 to 187);
  rip-up limited to the ends but with any number of victims (the open count stayed between 70 and 100); rip-up limited to one victim
  net (2 or 3 connections per pass, the count stayed at 48 to 51). The connections left open need two or more other nets moved, mostly
  round the supervisor U12, whose fan-out ring the autorouter filled with passing tracks. `FINISH_RIP_PASSES=0` runs `finish` without
  rip-up passes (repair, one free pass, ground, tidy).
- Then ground, then a tidy step: zero-length tracks, repeated vias and dangling stubs are removed from `layout_routed.json`.
- CHG_INT (U2 pin 21) had no way out at all on B.Cu: the BAT_IC band to pins 22/23 on one side, PROG on the other, the BAT_IC pour
  above. It now leaves inward to a tented 0.45/0.2 via under the package (`layout_route.py`); for that via the bootstrap link of SW2 on
  In2 under the IC is 0.5 mm wide (was 0.8; it carries the bootstrap charge only).

### Re-build behaviour with copper (tested)

- Tested 2026-12-04 on a scratch copy of this folder with the routed board of commit c790a9b: offline `ato build` kept every track
  (2666), via (621), zone (43: outlines and fills) and footprint (272), compared by net, layer and coordinates to 1 um. Then
  `outline.py` and `place` changed none of them, and `route` drew the same tracks, vias and zone outlines again (the filled area
  differed by 0.1 mm2 in 10251 mm2: the filler's rounding). Repeated on commit f946fcc (2702 tracks, 630 vias): the same, and the
  filled area identical. So after an `ato build` the order stays `outline.py`, `place`, `route`.

### Open connections (stage 2's state, kept for the record; stage 3 below supersedes it)

KiCad's DRC lists 53 unconnected items: 51 signal connections on 38 nets and 2 ground islands. Coordinates are board millimetres
(KiCad's, Y down); "track" and "via" are the ends of routes already drawn. Each line: net, the two items that are not joined.

```
+3V3_AON: R116.1 (115.4,79.6) - J16.1 (122.3,79.5)
+3V3_AON: TP1.1 (137.6,81.2) - U9.24 (139.9,87.6)
+3V3_AON: U8.5 (109.4,111.8) - track (110.3,114.5)
+3V3_AON: via (130.7,79.3) - J16.1 (122.3,79.5)
AON_SW: C1.2 (142.2,81.7) - U1.5 (146.3,80.8)
BUZZ: R119.1 (137.2,108.8) - U12.2 (142.8,89.2)
CC2_SNS: track (150.7,97.3) - R45.2 (193.7,84.3)
CHG_BTST1: C11.1 (163.0,114.5) - U2.4 (165.4,110.9)
CHG_CE: U12.25 (148.8,98.2) - U2.13 (163.1,108.8)
CHG_ILIM: track (153.7,109.3) - U2.17 (163.8,107.2)
CHG_INT: U12.30 (151.2,98.2) - R10.2 (132.0,101.0)
CHG_INT: U2.21 (165.4,107.1) - U12.30 (151.2,98.2)
CHG_PROG: R12.1 (151.2,108.8) - U2.20 (165.0,107.1)
CHG_QON: track (142.7,113.5) - U2.12 (163.1,109.2)
CHG_STAT: R14.2 (162.1,87.3) - U12.1 (142.8,88.8)
CHG_STAT: U2.1 (166.6,110.9) - LED1.1 (181.5,105.1)
CHG_STAT: U2.1 (166.6,110.9) - R14.2 (162.1,87.3)
DROP_R_SCL: track (163.5,81.8) - U9.11 (134.1,81.1)
DROP_R_SDA: track (140.8,80.2) - track (136.1,81.4)
FAN_THR: track (133.9,113.8) - U12.62 (145.8,86.8)
FAN_TLM_BUF: U13.2 (139.3,92.0) - track (122.8,105.1)
FLOW_INT: U12.4 (142.8,90.2) - R81.2 (174.9,86.8)
GND: Zone 'GND pour bottom' (156.9,67.9) - Zone 'charger PGND' (169.7,108.4)
GND: Zone 'GND pour top' (156.9,67.9) - Zone 'charger PGND' (169.7,108.4)
IMU_INT: U12.21 (146.8,98.2) - U10.4 (148.7,94.8)
LED_STAT: LED2.2 (139.7,98.2) - U12.34 (154.2,95.8)
MOT_B_IN1: track (129.4,96.0) - U12.14 (142.8,95.2)
MOT_B_IN2: U12.15 (142.8,95.8) - U5.2 (124.4,97.0)
MOT_B_IN2: U5.2 (124.4,97.0) - R43.1 (120.6,100.5)
MOT_L_IN1: U12.38 (154.2,93.8) - track (111.9,94.9)
MOT_R_IN1: U12.27 (149.8,98.2) - U7.3 (185.3,97.5)
MOT_R_IN2: U12.28 (150.2,98.2) - U7.2 (184.1,97.5)
MUX6_SDA: TP15.1 (137.9,72.8) - U9.17 (139.9,83.0)
MUX_RST: R86.1 (134.7,73.3) - U9.3 (134.1,86.3)
MUX_RST: U9.3 (134.1,86.3) - U12.33 (154.2,96.2)
SCL: U2.14 (163.1,108.4) - track (156.3,95.5)
SDA: TP12.1 (128.4,86.7) - track (138.5,87.0)
SDA: U3.4 (156.3,96.0) - R39.2 (144.7,107.5)
SDA: track (157.0,96.0) - U2.15 (163.1,108.0)
SPI_MOSI: U10.14 (149.5,96.5) - R83.1 (178.7,87.2)
SPI_MOSI: U12.59 (147.2,86.8) - U10.14 (149.5,96.5)
SPI_SCK: U10.13 (150.0,96.5) - R84.1 (167.3,79.5)
SPI_SCK: U12.22 (147.2,98.2) - U10.13 (150.0,96.5)
SUP_BUZZ_PZ: R119.2 (135.7,108.8) - BUZZER1.1 (144.5,81.9)
SUP_QON_RD: D7.2 (139.1,110.8) - U12.3 (142.8,89.8)
TOF_INT: R87.2 (128.8,73.2) - U12.20 (146.2,98.2)
TOF_SCL: U9.5 (134.1,85.0) - track (135.5,76.0)
V5_BST: R109.1 (167.9,84.0) - U15.6 (167.9,84.0)
V5_SS: C86.1 (167.1,81.8) - U15.7 (167.9,84.5)
VIS_EN: R112.1 (184.3,79.7) - U15.2 (169.3,84.5)
VIS_EN: U15.2 (169.3,84.5) - U12.13 (142.8,94.8)
VIS_RX: R102.1 (129.2,109.2) - U12.41 (154.2,92.2)
VIS_TX: U12.40 (154.2,92.8) - R104.1 (184.8,83.7)
```

What would fix them:

- 22 of them end at the supervisor U12 (LQFP-64 on top). The autorouter ran tracks along U12's four sides inside its
  fan-out band, so the pins left over have no room for a via. Fix: route U12's fan-out first (a short stub and a via for every
  signal pin, staggered in the 1.8 mm band, locked like the other pre-routes), then autoroute again, then `finish`.
- The charger's signal pins (U2 1, 12 to 15, 17, 20, 21) are hemmed in by the power pours round U2 and by routes that pass close.
  CHG_INT already has its via under the package; the others need the same (vias under U2 between the pin rows, where In2 allows)
  or a hand route in KiCad.
- The rest are long signals crossing the board (motor driver inputs U5, U7, SPI from the gyro U10 onward, the camera UART,
  the 5 V regulator's BST and SS pins at U15, +3V3_AON at the Tag-Connect J16 and at U8, U9's I2C mux lines): each needs one or two
  routed nets moved, which the grid router's rip-up passes did not manage without opening as many as they closed. By hand in KiCad
  they are a few hours' work; the stored routes are then read back with a small script (or the whole board is routed by hand).
- Ground: the ground pads of C21 (on top, among the PMID and VSYS pours over the switch-node tracks on In2) and C27 (0402 by U2)
  sit in pour islands with no room for a via. They need a ground via or track drawn by hand (or the capacitors moved).
- Also to widen by hand: the RAIL_2A tracks the autorouter necked to 0.1 mm (+3V3_AON, +5V_VIS at J4, and V5_SW on B.Cu, the 5 V
  regulator's switch node, which carries the inductor current).
- J19 pin 1 (fan signal ground, underneath): its spokes into the bottom pour are cut by routes close by; a tie to a via did not fit.

## Layout, stage 3: power copper and escapes before routing, routed again (2026-12-04)

Stage 2 left 53 open connections, power copper the autorouter had necked to 0.1 mm, switch-node strips far too hot at a 3 A input
and manufacturing files from that unfinished board. Stage 3 stopped the files, drew the power copper and a way out of every fine-pitch
pin by script before any routing, routed again from there and settled the non-routing errors where a rule can say what is meant.

### Order of use (since stage 3)

    python3 ../outline.py                    # after every ato build
    python3 layout_main.py place             # stackup, rules (.kicad_pro, .kicad_dru), every footprint
    python3 layout_main.py escape            # ONLY if the placement or the tables changed: pin escapes -> layout_escape.json
    python3 layout_main.py preroute          # ONLY then: motor outputs and the regulator rails -> layout_preroute.json
    python3 layout_main.py autoroute <dir>   # ONLY then: Freerouting, 10 passes (about an hour) -> layout_routed.json
    python3 layout_main.py finish            # ONLY after autoroute: the finisher (signals and ground only) -> layout_routed.json
    python3 layout_main.py route             # all copper: tables, escapes, pre-routes, stored routes, stitching, fill
    python3 layout_main.py check             # placement and copper checks, kicad-cli DRC
    python3 layout_main.py pictures
    python3 layout_main.py fab               # refused (nothing written) while the DRC shows an unconnected item or an error

The order matters: the tables' vias (`vias_near`) are resolved first, then the escapes are drawn, then the pre-routes, then the late
vias with ties (`via_tie`, J19); each later step is computed on a board that holds the earlier ones, so none of them moves when the
board is rebuilt.

### Manufacturing files stopped

`layout_fab.py` (and so `layout_main.py fab`) runs KiCad's DRC first (all severities, the project's rules) and writes nothing while it
shows any unconnected item or any error; warnings (silkscreen, library mismatch) do not stop it. The old `fab/` came from a board with
53 open connections and was taken out of the repository; `README.md` says the board is not ready to order until `fab/` exists again.

### Charger switch nodes (CHG_SW1, CHG_SW2)

- The problem: in stage 2 each ran 10 to 15 mm on In2 as a 2.0 mm track. In2 is 0.5 oz (0.598 mil); IPC-2221 for an inner layer
  (I = 0.024 dT^0.44 A^0.725, A in mil2) gives about 102 C rise at 3 A. The input can be set to 3 A (SPEC.md, charging) and in boost mode
  the inductor carries the input current.
- 20 C at 3 A needs A = 127 mil2 on In2, a strip 5.4 mm wide. Neither node can have a parallel path on another layer here: F.Cu above
  the charger is the VSYS pour that feeds both fuse holders, B.Cu is the capacitor column of Figure 8-21 between the IC and the
  inductor, In1 is the ground plane. So each node is now an In2 POUR (`SW2_IN2`, `SW1_IN2` in `layout_route.py`):
  - SW2: from under the IC to a via field left of and between XF2's pads (on top) beside the inductor's SW2 pad; 5.4 mm tall where it
    runs along (x 168.2 to 172.3). Rise 20 C at 3 A by IPC-2221.
  - SW1: from under the IC along under the PMID/SYS capacitor column (6.7 mm tall, less the two PMID vias' 1.0 mm holes = 5.7 mm),
    then a leg 5.7 mm wide up to a via field under the inductor's SW1 pad (H2's hole limits the leg on the right). 18 to 20 C.
  - To make room the six VSYS vias moved to the top-left corner of the bottom SYS pour (five now, 0.6 A each, clear of the XT30's
    locating peg), SDRV's In2 leg moved west of SW2, the third PMID capacitor's two vias moved to the left end of the top PMID zone,
    and the SW2 bootstrap capacitor's via moved to the left of C12 (its link is a 0.5 mm In2 track from under the IC).
- Where each pour leaves the IC's edge it is narrower for a short way: SW2 2.05 mm wide for 1.8 mm (SDRV's In2 leg and via above it),
  SW1 about 4.5 mm for 1.4 mm (the two VBUS vias and C27's ground via in it). Under the IC the copper is what the QFN allows: the pin
  (0.2 mm wide) to its two vias. IPC-2221 is a long-track model and says nothing useful about these short necks beside the IC; they are
  the weak spot of this stage and are listed here, not hidden.
- Vias: under the IC two 0.45/0.2 per node (all there is room for between the QFN's four pin rows). JLCPCB's capabilities page gives an
  average hole plating of 18 um; applying IPC-2221's outer-layer formula to the barrel (A = pi (d + t) t = 19 mil2) gives 19 C at
  1.5 A each. At the inductor 0.6/0.3 vias (A = 28 mil2): SW2 seven (0.43 A each, under 1 C), SW1 five (0.6 A each, about 1 C).
- New switch-node area (check, pours and tracks, pads not counted): SW1 about 154 mm2, SW2 about 60 mm2 (stage 2: 53 and 41 mm2). It is
  the price of 20 C at 3 A on 0.5 oz copper; the pours lie on In2 under the bottom side's ground and power pours (0.21 mm away) and
  above the core, In1's ground plane beyond. If the input current is held to 1.5 A by firmware the 2 mm strips of stage 2 would have
  been 21 C; the pours make the board independent of that setting.

### Regulator rails (RAIL_2A: AON_SW, V5_SW, +3V3_AON, +5V_VIS)

- Stage 2 let the autorouter route them, and its "necked retry" took parts of +3V3_AON, +5V_VIS and V5_SW (the 5 V regulator's
  switch node, on B.Cu) down to 0.1 mm.
- Now `preroute` routes every rail connection with a dual-width grid router (`layout_finish.finish_rails`): 0.8 mm (the class width)
  with 0.6/0.3 vias, except within 1.0 mm of a pad, where the track may neck to 0.2 mm (0.45/0.2 via) where 0.8 mm does not fit (an
  IC pin at 0.5 mm pitch, a 0402 pad). No via on a pad of its own net. The routes are stored in `layout_preroute.json` and drawn locked.
  The rail pins get no escape (they neck straight from the pad).
- `check` lists every run of rail copper narrower than 0.8 mm, joined through vias, with the pad it starts at: 32 runs, all 0.2 mm; 30 are 1.0 mm or shorter, two are longer: 1.52 mm between U10's pins 8 and 10 (round its
  no-connect pin 9, LGA at 0.5 mm pitch) and 1.31 mm at R3 (the 3.3 V regulator's feedback divider). Both carry only small currents
  (U10's supply, a divider) but are reported, not excused. All 50 rail connections are routed.
- The autorouter ignores RAIL_2A as well as PWR_5A, PWR_3A and MOTOR_1A; the finisher routes signals and ground only. A power, rail or
  motor connection left open stays open and is reported, it is never routed thin.

### Escapes (`layout_main.py escape`, `layout_escape.json`)

- For every pin with a net of U12, U2, U9, U10, U15, U5, U6 and U7 (not power, rail or motor nets, not single-pad nets, not the
  middle thermal pads, not pins already joined to drawn copper): a stub from the pin and a 0.45/0.2 tented via, found by a greedy
  search straight out first (0.35 to 2.5 mm beyond the pad's tip), then sideways; each via must clear every pad, track, via, hole,
  other net's pour (all layers), the board edge, and the bodies of leadless packages (QFN, LGA, SON) on either side. With 0.5 mm pitch
  this staggers the vias in two rows by itself.
- Result (pins that needed one): U12 46 of 51, U2 4 of 15, U9 20 of 24, U10 7 of 10, U15 2 of 6, U5 0 of 5, U6 2 of 5, U7 5 of 5
  (83 escaped). No room: U12 15, 24, 27, 32, 47; U2 1, 4, 11, 13, 14, 16, 17, 18, 19, 20, 27 (the QFN is hemmed in by its own
  capacitors and the power pours); U9 13, 15, 16, 20; U10 12, 13, 14; U15 2, 6, 7, 8; U5 1, 2, 3, 4, 7 (its passives and VMOT pour).
- In the router's copy only, each escaped pin gets a keep-out (no track, no via, any net) on the IC's own layer from its pad's tip to
  just beyond its via, so that passing tracks can no longer fill the fan-out band (what boxed in 22 of U12's pins in stage 2).

### Ground and thermals

- C21 (third SYS 10 uF, top) and C27 (VBUS 0.1 uF, 0402 by U2) had their ground pads on pour islands with no via. C21: a ground via
  above its ground pad (between the two switch-node pours on In2, into the bottom PGND strip and In1) and a 0.4 mm tie. C27: a ground
  via at its ground pad, below the corner pin STAT.
- J19 pin 1 (fan signal ground, through hole): routes near it cut its spokes into the bottom pour. `via_tie` puts a ground via beside
  it (after the escapes and pre-routes, so it cannot land on them) and a 0.4 mm tie to it on both outer layers.

### The errors that are not routing

- Sense taps of PACK+ and BAT: they carry no current and are meant to be 0.25 mm. `layout_route.sense_tap_areas` draws a rule area
  "Sense taps PACK+ BAT" that hugs exactly those tracks (0.1 mm round each); the .kicad_dru rule "PACK+ and BAT sense taps (no load
  current) at least 0.25 mm" applies to a PACK+ or BAT track entirely inside it. Any other PACK+ or BAT track still has to be 2.0 mm.
  The 12 track-width errors are gone for that reason; a sense tap drawn thinner than 0.25 mm would still be reported.
- Q1's gate-to-source pad gap: 0.14 mm, the stock KiCad footprint `VSON-8_3.3x3.3mm_P0.65mm_NexFET` itself (pads 3 and 4 at 0.64 mm
  pitch, 0.50 mm wide). JLCPCB's capabilities page (read 2026-12-04, https://jlcpcb.com/capabilities/pcb-capabilities) gives "SMD pad to
  pad clearance (different nets) 0.15mm". The land pattern is 0.01 mm under the fab's figure, so a rule allowing it would be wrong. NOT
  settled: the footprint needs pads 3 and 4 trimmed to 0.49 mm (or TI's own land pattern for the CSD17575Q3), a footprint change this
  stage was not allowed to make. The DRC error (against the power class's 0.2 mm) stays.
- J19 pin 1 starved thermal: see "Ground and thermals"; gone from the DRC.

### Quick checks (reported, nothing changed)

- J2, J6, J17 at the rear edge (KiCad y 117.0; the fan scroll is 2.2 mm behind it at Y 0, more further out: about 8 mm behind J2 and
  5 to 6 mm behind J17). Measured from the footprints and the STEP models:
  - J2 and J17 (JST S2B-PH-K-S): pads at y 109.58, body by the footprint's silkscreen y 108.06 to 115.91, so the mating face is
    1.1 mm INSIDE the rear edge. The 3D model (HR-PH2.0-WI-2P, a clone's model) is placed with a 2.42 mm offset: in the 3D view its
    pins land 2.42 mm behind the pads and its body reaches y 118.25, 1.25 mm past the edge. Without the offset the model's pins sit on
    the pads and its body spans y 108.13 to 115.83, matching the silkscreen. So the 3D view is wrong, the placement is not.
  - J6 (JST SM06B-SRSS-TB): pins along y 108.85 to 113.85, mounting pads at y 107.55 and 115.15, silkscreen y 107.22 to 115.47: 1.5 mm
    inside the edge. Its model (SR1.00-WS-6P) has its origin at one end of the pin row, 2.5 mm off the footprint's: in the 3D view J6
    reaches y 117.85 (0.85 mm past) and J7, mirrored, looks 2.5 mm short instead.
  - Fix, if wanted: the model offsets in those footprints (not a placement number). The mated plugs and the leads' bends behind the
    edge were not measured (no plug models).
- XT30 polarity: J3 pad 1 = GND, pad 2 = PACK+ (footprint silkscreen "-" beside pad 1, "+" beside pad 2). AMASS's drawing of the
  XT30PW-M (LCSC C431092 datasheet, 3 pages: product overview, specification, installation drawing) shows the outline, the pin and peg
  holes (2 x 1.90 mm at 5.00 mm, 2 x 1.00 mm pegs at 11.00 mm, the pins 3.0 mm from each peg: the footprint matches) and the housing's
  chamfered end, but no "+"/"-" marking and no pin numbers; the hole pattern is symmetric. It cannot be settled from the drawing. The
  pack board has no XT30: its lead leaves from wire pads OUT+ and OUT- (`pcb/pack`), and the female XT30 is put on the lead's end by
  hand, so plus-to-plus depends on how that lead is made. Check the real receptacle's moulded marks and the lead with a meter (README,
  bring-up step 3), as before.
- V5_BST "R109.1 - U15.6 at the same coordinates": R109 (vis5.rbst, the bootstrap resistor, 0402) is auto-placed UNDERNEATH with its
  pad 1 exactly below U15's pin 6 on top (both at 167.86, 84.05: the placer's rule pulls that pad onto the pin). It is a real open
  connection between a top pad and a bottom pad stacked on each other; it needs a via beside the two pads (a via in either pad is not
  allowed). Fix by placement: give R109 a FIXED place 1 mm or so aside (not done: it would change the placement under the pre-routes).

### Routing again from the escapes (one full attempt)

- Freerouting 2.6.0, fresh from the pre-routed board (tables, escapes, motor outputs, rails, all locked), 10 passes, the options of
  stage 2 plus RAIL_2A ignored and the escape keep-outs. Unrouted after passes 1 to 10: 149, 143, 135, 126, 133, 123, 119, 115, 111,
  112 (stage 2, without escapes, 12 passes: 152 ... 94). About 30 minutes (2.5 to 5 minutes a pass). Its fan-out stage escaped
  627 of 802 SMD pins (the rest go by the drawn escapes).
- KiCad after the import: 87 unconnected items, 21 copper-to-edge errors (the router's tracks 0.18 to 0.29 mm from the boss holes'
  circles and the wire-slot cut-outs: its copper_to_edge setting does not cover inner edges).
- Finisher (`FINISH_RIP_PASSES=4`): free pass 88 -> 59 open signal connections; rip-up passes 60 -> 55, 58 -> 55, 56 -> 54, 56 -> 54
  (each pass's repair reopens some); kept 56; ground 3 open, none routed.
- The repair step had never matched a track by its report: KiCad writes "on In2.Cu, length ..." and the pattern took the comma into
  the layer name, so only vias were ever taken out. Fixed (and a track reported at its nearest point, as the edge errors are, is now
  found by net, layer, length and position). The next `finish` took out the 19 tracks too near the edges; their connections did not
  all route again: 61 open signal connections. That is the state kept: more open connections, no copper-to-edge error.
- A second autorouter attempt was not made (time); the finisher's rip-up passes gain 2 to 5 connections each, as in stage 2.

### The state committed (stage 3)

`python3 layout_main.py check` (2026-12-04, rules unchanged except the sense-tap rule above):

- Placement: 0 overlaps, 0 outline or keep-out problems, 0 heights over the limits (no part moved in stage 3).
- Copper: 2649 track segments, 659 vias (231 of 0.45/0.2, 428 of 0.6/0.3), 49 zones (4 of them the sense-tap rule areas); no
  track on In1; narrowest track 0.10 mm (signals only: the autorouter's necked retries on signal nets).
- KiCad's DRC (`--severity-all`): 62 unconnected items: 60 signal connections on 49 nets and 2 ground islands. Errors: 1 (Q1's own
  pads, 0.14 mm, see above). Warnings: 103 silk overlap, 55 silk over copper, 2 silk to edge, 4 dangling tracks and 33 dangling vias
  (escape stubs and vias whose connection is still open), 2 footprints that differ from their library copy.
- Ground islands with no room for a via (`route` lists them; two of them are the two open ground items): J14 pin 2 (top), U2 pin 27
  (a sliver of the bottom pour between the SW pins; the pin also has a track to the PGND strip), C69 pin 2 and C70 pin 2 (bottom,
  the CC sense filter capacitors under U12's bottom pin row).
- So stage 3 ends with MORE open connections than stage 2 (62 against 53), but with the power copper at its class widths, the
  switch nodes at about 20 C, no copper-to-edge error and 1 error instead of 14. Stage 2's count was reached partly by routing
  the rails at 0.1 mm.

### Open connections (stage 3)

From KiCad's DRC on a copy with unique UUIDs (`unique_uuids`; the board's own report names wrong pad copies). Board millimetres,
KiCad's Y down; "track" is the end of an escape stub or of a route already drawn (x 142.8 / 154.2 and y 86.8 / 98.2 are U12's
pin rows: those "tracks" are U12's escapes).

```
+3V3_SNS: R77.1 (158.6,70.4) - track (141.0,72.7)
+3V3_SNS: track (108.4,114.5) - track (107.5,91.8)
AON_BST: R1.1 (146.1,82.5) - U1.6 (146.3,80.2)
AON_SS: C7.1 (140.3,78.5) - U1.7 (146.3,79.8)
BUMP_L: track (137.3,105.3) - track (142.8,93.2)
BUZZ: track (142.8,89.2) - R119.1 (137.2,108.8)
CC2_SNS: track (150.8,98.2) - R45.2 (193.7,84.3)
CHG_BTST2: C12.1 (161.3,107.2) - U2.19 (164.6,107.1)
CHG_CE: track (148.8,98.2) - U2.13 (163.1,108.8)
CHG_PROG: R12.1 (151.2,108.8) - U2.20 (165.0,107.1)
CHG_QON: track (105.4,91.5) - track (139.9,110.9)
CHG_REGN: R11.1 (186.7,109.7) - track (165.0,110.9)
CHG_STAT: R14.2 (162.1,87.3) - U12.1 (142.8,88.8)
CHG_STAT: U2.1 (166.6,110.9) - LED1.1 (181.5,105.1)
CHG_STAT: U2.1 (166.6,110.9) - R14.2 (162.1,87.3)
DROP_R_SCL: R76.2 (163.5,81.8) - U9.11 (134.1,81.1)
DROP_R_SDA: U9.10 (134.1,81.7) - R77.2 (160.1,70.4)
ENC_L_B: track (152.2,85.9) - R57.2 (124.8,107.3)
ENC_L_SW: U8.6 (110.3,111.8) - D11.2 (112.9,112.0)
ENC_R_A: R60.2 (169.5,91.9) - U12.47 (154.2,89.2)
ENC_R_A_CN: R60.1 (169.5,93.4) - J7.2 (189.6,112.8)
ENC_R_B: track (151.0,77.2) - R61.2 (167.8,88.8)
ENC_R_B_CN: R61.1 (169.3,88.8) - R59.2 (190.5,105.4)
FAN_THR: D20.3 (138.0,113.8) - U12.62 (145.8,86.8)
FAN_TLM_BUF: U13.2 (139.3,92.0) - track (122.8,105.1)
FLOW_INT: U12.4 (142.8,90.2) - R81.2 (174.9,86.8)
GND: Zone 'GND pour bottom' (156.9,67.9) - Zone 'GND plane In1' (156.9,67.9)
GND: Zone 'GND pour bottom' (156.9,67.9) - Zone 'GND pour bottom' (156.9,67.9)
IMU_INT: via (148.1,94.8) - U12.21 (146.8,98.2)
LED_STAT: U12.34 (154.2,95.8) - LED2.2 (139.7,98.2)
MON_ALERT: track (131.9,104.6) - U12.32 (152.2,98.2)
MOT_B_IN2: U12.15 (142.8,95.8) - U5.2 (124.4,97.0)
MOT_B_IN2: U5.2 (124.4,97.0) - R43.1 (120.6,100.5)
MOT_B_IPROPI: track (123.1,96.0) - track (158.2,88.5)
MOT_L_IN1: track (111.9,94.9) - U12.38 (154.2,93.8)
MOT_R_IN1: U12.27 (149.8,98.2) - track (185.3,98.5)
MOT_R_IN2: U7.2 (184.1,97.5) - U12.28 (150.2,98.2)
MOT_VREF: track (114.0,97.2) - track (126.9,97.0)
MOT_VREF: track (131.9,96.1) - R62.1 (130.1,91.3)
MUX7_SCL: TP16.1 (117.9,77.5) - U9.20 (139.9,85.0)
MUX_RST: U12.33 (154.2,96.2) - U9.3 (134.1,86.3)
SCL: U12.60 (146.8,86.8) - U3.5 (156.3,95.5)
SCL: U2.14 (163.1,108.4) - U3.5 (156.3,95.5)
SCL: track (139.9,86.3) - TP11.1 (128.3,83.8)
SCL: track (146.8,85.2) - R38.2 (157.6,81.7)
SNS_EN: track (140.1,95.7) - Q7.1 (127.9,85.1)
SPI_MISO: track (147.8,86.8) - via (146.4,95.2)
SPI_MISO: track (167.4,79.6) - track (148.1,83.8)
SPI_MOSI: U10.14 (149.5,96.5) - R83.1 (178.7,87.2)
SPI_MOSI: track (147.2,86.8) - U10.14 (149.5,96.5)
SPI_SCK: R84.1 (167.3,79.5) - U10.13 (150.0,96.5)
SUP_BUZZ_PZ: R119.2 (135.7,108.8) - BUZZER1.1 (144.5,81.9)
SUP_QON_RD: track (139.1,110.8) - track (142.8,89.8)
SWCLK: U12.46 (154.2,89.8) - J16.4 (121.1,78.3)
SWDIO: J16.2 (121.1,79.5) - U12.45 (154.2,90.2)
TOF_INT: U12.20 (146.2,98.2) - R87.2 (128.8,73.2)
TOF_LPN: R88.1 (142.1,70.2) - track (154.2,91.2)
V5_BST: U15.6 (167.9,84.0) - R109.1 (167.9,84.0)
VIS_EN: R112.1 (184.3,79.7) - U15.2 (169.3,84.5)
VIS_EN: U15.2 (169.3,84.5) - U12.13 (142.8,94.8)
VIS_RX: U12.41 (154.2,92.2) - R102.1 (129.2,109.2)
VIS_TX: track (154.2,92.8) - R104.1 (184.8,83.7)
```

Where they end: U12 (by pad or by its escape stub) 28 of the 60 signal items, U2 6 (pins 1 twice, 13, 14, 19, 20), U9 4, U10 3, U15 3 (pins 2 twice
and 6), U1 2 (the 3.3 V regulator's BST and SS: U1 was not in the escape list), U5 2, U3 2; the rest are long signals across the
board.

### What I would try next

1. U12 is still the knot: its escapes exist, but the vias' ways out on In2 and B.Cu are taken by passing tracks round the ring.
   Draw, by script, a second ring: from each escape via a short In2 or B.Cu stub outward to a "breakout" via 1.5 to 2 mm further
   out (four sides, alternating layers), and keep the router out of the whole band on all layers in its copy.
2. Move small parts out of the centre (the task allowed it; not done in stage 3 for lack of time): the CC filter (C69, C70, R44,
   R45) and the motor-current filters (mot.ch_x.cf/rf) under U12's pin rows, the I2C pull-ups and test pads round U9 and J16, toward
   the empty wings. Each move frees a corridor for the U12 and U9 nets and needs a FIXED line in `layout_main.py`.
3. U2: give C12 (BTST2), C17 (REGN) and C27 (VBUS 0.1 uF) FIXED places that leave the left and bottom pin rows open, and put
   R109 (V5_BST) beside, not under, U15's pin 6 (the V5_BST "open at one point" is that: a top pad over a bottom pad).
4. Add aon.u1 (U1) to the escape list (BST and SS are open).
5. Then one more fresh autorouter run (the notes above: about 30 minutes for 10 passes) and `finish` with 4 rip-up passes.
6. Q1: trim pads 3 and 4 of the NexFET footprint to 0.49 mm (gap 0.15 mm, JLCPCB's figure) or take TI's land pattern.

## Layout, stage 4: six copper layers (2026-12-04)

Two routing passes on four layers stalled at 53 and 62 open items; the owner decided on six layers. Stage 4 converts the board,
moves the long power strips out of the signal layers, makes the small fixes left from stage 3 and routes again.

### Stackup (source and figures)

JLCPCB's impedance page (https://jlcpcb.com/impedance, read 2026-12-04) lists the 6-layer stackups; the one named "No requirement"
is the build for an order that names no stackup (as JLC04161H-7628 was for four layers, see stage 1). Layer by layer, as the page gives it:

| Layer | Material | Thickness (mm) |
|---|---|---|
| F.Cu | copper, 1 oz | 0.035 |
| dielectric 1 | prepreg 3313 x 1 (Er 4.1) | 0.0994 |
| In1.Cu | copper, 0.5 oz | 0.0152 |
| dielectric 2 | core (Er 4.6) | 0.55 |
| In2.Cu | copper, 0.5 oz | 0.0152 |
| dielectric 3 | prepreg 2116 x 1 (Er 4.16) | 0.1164 |
| In3.Cu | copper, 0.5 oz | 0.0152 |
| dielectric 4 | core (Er 4.6) | 0.55 |
| In4.Cu | copper, 0.5 oz | 0.0152 |
| dielectric 5 | prepreg 3313 x 1 (Er 4.1) | 0.0994 |
| B.Cu | copper, 1 oz | 0.035 |

About 1.55 mm of copper and dielectric, 1.57 mm with the masks: JLCPCB's 1.6 mm. The named stackup JLC06161H-3313 has the same layers
with a 0.1088 mm middle prepreg. Not checked: whether JLCPCB's order form, with no stackup chosen, prints this name; the page only
says "The PCB will be strictly produced in accordance with the following stackup". ENIG, green mask, no extra-cost option chosen.
JLCPCB's 6-layer page (https://jlcpcb.com/6-layer-pcb) says via-in-pad is free on 6-layer boards and the capabilities page says
filled and capped vias are "the default for 6-layer and above multilayer boards"; the board does not use via-in-pad (its rules
still keep vias off pads), so nothing depends on it. (Stage 6: this was wrong. The autorouter and the finishing router had put vias on
pads of their own net, 125 on the board of stage 5; see "Vias on pads" in stage 6. The board does depend on filled and capped vias.)

Limits on 6 layers (https://jlcpcb.com/capabilities/pcb-capabilities, read 2026-12-04; the multilayer rows are the same as for four):

| Row on JLCPCB's page | Figure | In this board |
|---|---|---|
| Min. track width and spacing (1 oz), multilayer | 0.09 / 0.09 mm | 0.10 / 0.10 board minimum, classes 0.15 or more |
| Min. via hole size / diameter | 0.15 / 0.25 mm; 0.2 or 0.25 mm holes with a diameter under 0.45 mm cost more | 0.45/0.2 and 0.6/0.3 vias |
| Via hole to track | 0.2 mm | 0.2 (board rule) |
| Via to via (hole to hole) | 0.2 mm | 0.25 |
| PTH to track | 0.28 mm (0.35 recommended) | 0.28 (.kicad_dru) |
| Inner layer via hole to copper clearance | 0.2 mm | 0.2 (board rule) |
| Inner layer PTH pad hole to copper clearance | 0.3 mm | NEW in stage 4: .kicad_dru rule on the inner layers |
| SMD pad to pad clearance (different nets) | 0.15 mm | classes 0.15 / 0.2 |
| Annular ring, multilayer | 0.15 mm minimum, 0.20 recommended | 0.15 (.kicad_dru) |
| Copper to routed board edge | 0.2 mm | 0.3 |
| Hole plating | 18 um average | used for the via estimates |

The inner-layer PTH rule was not in the rules before stage 4; it only tightens (its DRC found nothing on this board).

### Layer plan

| Layer | Use (stage 4) | Stage 3 (four layers) |
|---|---|---|
| F.Cu | top parts, signals, the VSYS, VBUS, VMOT and regulator pours | the same |
| In1.Cu | solid ground plane, no track (0.0994 mm under the top) | the same (0.21 mm under the top) |
| In2.Cu | signals; the charger's two switch-node pours (SW1, SW2) and the short inner links of the tables (SDRV, the sense pair to the INA228, the bootstrap links); the VSYS strip along the front edge to the 3.3 V regulator | signals and every inner power strip (VMOT across the centre under U12, VBUS down the right side, VSYS along the front, the switch nodes) |
| In3.Cu | signals only | (did not exist) |
| In4.Cu | second ground plane (0.0994 mm over the bottom side), with two islands of power copper: the VMOT strip to the west drivers and the VBUS strip down the right side | (did not exist) |
| B.Cu | bottom parts, signals, the charger's and the drivers' pours | the same |

Why so:
- The VMOT strip was the wall of stage 3: 2.9 mm of VMOT on In2 straight across the board under U12's lower pin row, so U12's lower
  escape vias had no way out on In2. In4 is not a routing layer, so a strip there costs the router nothing but the via spots inside
  it. In4 is kept solid ground (no strip) under U12, the charger with L2 and every power-stage capacitor (the BAT capacitors
  included) and the two regulators with their inductors and capacitors: `check` measures it (the courtyards of `IN4_SOLID` in
  `layout_route.py` against the strips' fill) and says whether the In4 ground is one piece.
- That leaves no straight way for VMOT: U12 sits between the charger (rear) and the regulators (front), and its escape vias stand
  just outside its pin rows on all layers. The VMOT strip therefore runs from four new vias north of XF2's VMOT pad west under the
  shunt and the ship FET, turns at U12's bottom-right corner (between the corner, the last right-hand escapes and the XT30's left
  locating peg, about 3.1 mm wide there), runs 1.5 mm behind U12's lower pin row (beyond its escape vias), past the fan fuse holder
  and behind J19's pins to the vias of U5, C44 and U6. It ends at both sides, so the In4 ground stays one piece round it.
- VBUS down the right side (6.2 mm, under J7) is the same rectangle as before, on In4 instead of In2.
- The VSYS strip along the front edge stays on In2: on In4 it would pass under L1's front edge and the 5 V regulator's input
  capacitors (In4 is to stay solid ground under both regulators), and at the front edge it costs the signals little: In3 is free
  over it.
- The rails (RAIL_2A) prefer the outer layers now (inner steps cost 1.3 in `finish_rails`; stage 3 made In2 cheaper): +3V3_AON
  has 41.5 mm on inner layers (6.3 mm on In2, 35.2 mm on In3), stage 3 had 110 mm on In2.

### Q1 land pattern (CSD17575Q3)

- TI's recommended PCB pattern (data sheet SLPS489A, 7.2; the figure read from the PDF): eight pads 0.50 x 0.63 mm at 0.65 mm pitch,
  outer pad edges 3.50 mm apart, the drain pad 1.90 mm deep plus 0.41 mm fingers (2.31 mm) by 2.45 mm with three 0.15 mm notches,
  0.56 mm between the drain pad and the source/gate row. The leads (b) are 0.28 to 0.40 mm wide (7.1).
- The draft of TI's pattern matched KiCad's stock `VSON-8_3.3x3.3mm_P0.65mm_NexFET` to within 0.02 mm (stock: pads 1-4 at x -1.44
  and 0.64/0.66 mm pitch, drain pad 0.005 mm further out, notches 0.16 mm), and its paste pads are the stock ones.
- Pads 1-4 narrowed to 0.45 mm (their paste with them, paste = pad): gate-to-source gap 0.20 mm (stock 0.14, under JLCPCB's
  0.15 mm for SMD pads of different nets; the PWR_5A class asks 0.2 of CHG_BAT_IC, which is the source). A 0.45 mm pad still covers
  the widest lead (0.40 mm) with 0.025 mm on each side.
- The file keeps its name (`parts/Texas_Instruments_CSD17575Q3/VSON-8_3.3x3.3mm_P0.65mm_NexFET.kicad_mod`), so the part file is
  unchanged (its comment still describes the 0.5 mm stock pads: .ato files were not to be changed in this stage).
- Swapped as stage 2 did (trap: a footprint changed at an existing address): Q1 removed with pcbnew (`RemoveNative`), `ato build
  --no-keep-net-names`, a plain `ato build`, `outline.py`, `place`. Designator kept (Q1), pads 1-3 CHG_BAT_IC, 4 CHG_SDRV, 5 BAT;
  `readback.py` wrote `netlist.md` byte-identical to the committed one (equal to commit 3180807's).
- DRC: the clearance error of stages 2 and 3 is gone.

### Placement changes

- R109 (vis5.rbst) has a FIXED place underneath at (168.9, 83.6), its pad 1 0.54 mm from U15 pin 6 instead of exactly under it;
  `place` now skips an AUTO entry whose part is in FIXED.
- C12 (chg.cbtst2) moved from the left of U2's top-left corner (where it stood beside pins 14 and 15) to above that corner,
  (160.7, 106.47), turned 180 degrees: BTST2 pad toward pin 19, the SW2 pad and its via to the west.
- C17 (REGN) and C27 (VBUS 0.1 uF) were looked at and left in place: C17 stands below pins 5 to 8, of which 6 and 7 (D+/D-) are not
  connected and 5 is its own pin; C27's ground via was what boxed in STAT (pin 1), and moving that via 0.5 mm (with a hand-drawn STAT
  escape, as CHG_INT) was enough.
- C12's place is 0.21 mm lower than first tried (106.68): at 106.47 the check found its box 0.00 and 0.02 mm from the BAT
  capacitors' boxes (C9, C8), under the 0.2 mm gap; moving it moved only C10 (0.25 mm).
- The greedy placer then moved about 40 small parts that are placed after those (by the "net" rule); the straight-line ratsnest
  of the signals grew from 2921 to 2953 mm (1 %). No part listed in FIXED moved (beyond the two above).
- No part was moved out of the centre (step 2 of stage 3's list): not needed so far, see below.

### Escapes

- U1 (aon) added; leadless packages (U2) may escape inward under their own body after every outward spot failed; an escape via may
  pass through another net's pour if the pour stays 3 mm wide both ways through the via (the VSYS pour over the charger).
- Result: U12 47 of 51 (no room: 24 MOT_R_ISNS, 27 MOT_R_IN1, 32 MON_ALERT, 47 ENC_R_A), U2 10 of 13 (17 ILIM, 19 BTST2, 4 BTST1;
  STAT by the tables), U9 19 of 23, U10 8 of 9, U15 1 of 5, U1 1 of 4, U5, U6, U7 5 of 5 each: 101 pins.

### Routing (stage 4)

- `preroute`: the six motor outputs (0 open) and all 50 rail connections in one round; 37 necked runs, two over 1 mm (1.52 mm at
  U10 pins 8/10, 1.40 mm at R3), as in stage 3.
- Freerouting 2.6.0, fresh from the pre-routed board, 20 passes, routable layers F.Cu, In2.Cu, In3.Cu, B.Cu, the options of stage 3
  (`layout_route.autoroute`, `passes=20, threads=4`). "Unrouted" after passes 1 to 20: 95, 91, 76, 73, 67, 61, 62, 48, 46, 52, 48,
  46, 47, 43, 43, 42, 49, 52, 44, 41 (58 minutes; 2.2 to 4 minutes a pass). It was still finding a new best at pass 20, so more
  passes might have paid a little; the run was not repeated. For comparison: four layers in stage 3, 10 passes: 149 ... 112; the
  trial with In3 simply added and VMOT still on In2 (scratch, 13 passes): 136, 113, 105, 93, 106, 97, 86, 86, 79, 72, 74, 72, 74.
- KiCad after the import (with the tables, escapes, pre-routes, stitching): 20 unconnected items (all signals), 5 copper-to-edge
  errors (router tracks 0.2 to 0.3 mm from the boss holes and cut-outs), no other error.
- `finish` (stage 3's finisher, now on F.Cu, In2.Cu, In3.Cu and B.Cu; its vias may not pass another net's strip on In1 or In4):
  first run with the defaults (two free passes, then eight rip-up passes with at most one victim net within 2.5 mm of the ends):
  24 open before the free pass (the import's 20 plus the repair's), 15, then 14; the rip-up passes gained nothing (14, 13, 14 ...).
  CHG_BTST1 then went into the tables (below): 13 open, 0 errors (commit 5338a17).
- Second run, `FINISH_RIP_PASSES=6 FINISH_RIP_NETS=3 FINISH_R_LOCAL=4` (a rip-up may take out up to three nets within 4 mm of the
  ends): 13, 12, 11 after the free passes, then 9 to 10 after each rip-up pass, the next pass's repair reopening 2 to 5 of them
  each time (11, 12, 13, 15, 11, 12 open before passes 3 to 8); kept 10.
- Third run after C12's 0.21 mm move (`FINISH_RIP_PASSES=2`, the same settings otherwise): its repair took out the routed copper
  now too close to C12 and C10; 12 open before the free passes, 9, 10 after them, 9 after the rip-ups (10 and 11 before each);
  kept 10. That is the state committed.

### Hand-drawn in the tables (stage 4)

- CHG_STAT: pin 1 to a via between the VBUS and PMID copper (C27's ground via moved 0.5 mm for it).
- CHG_BTST1: pin 4 down between REGN and the VBUS copper (0.15 mm), left above C17, down to C11's BTST pad. The grid router treats
  a pour's drawn outline as fixed copper; KiCad's fill gives way to the track, and the DRC finds no clearance error.
- Tried on scratch copies and NOT used (the probe adds copper, refills and runs the DRC):
  - AON_BST through a via under U1's body (between its pin rows): the bottom side has the sounder's pad right under it.
  - V5_BST through a via under U15's body, with VIS_EN moved to a second via there: clear of every pad and pour, but it takes the
    place of routed copper of five nets (VIS_EN's own way out under the body, which the second via replaces, and ENC_R_A on B.Cu,
    SPI_MOSI, +3V3_SNS and CAM_LED on In3, which would then have to find other ways); not tried in full.
  - AON_FB along the bottom from its via to R3: crosses SUP_BUZZ_PZ, and the VSYS vias of the 3.3 V regulator's input stand between.

### Order of use (since stage 4)

As in stage 3; the commands are the same, the scripts handle six layers:

    python3 ../outline.py                    # after every ato build
    python3 layout_main.py place             # 6-layer stackup, rules (.kicad_pro, .kicad_dru), every footprint
    python3 layout_main.py escape            # ONLY if the placement or the tables changed -> layout_escape.json
    python3 layout_main.py preroute          # ONLY then: motor outputs and the regulator rails -> layout_preroute.json
    python3 layout_main.py autoroute <dir>   # ONLY then: Freerouting (10 passes by default; stage 4 used
                                             #   R.autoroute(board, dir, passes=20, threads=4), about an hour) -> layout_routed.json
    python3 layout_main.py finish            # the finisher (signals and ground only); FINISH_RIP_PASSES, FINISH_RIP_NETS and
                                             #   FINISH_R_LOCAL set its rip-up passes (stage 4: 6, 3, 4 mm worked best)
    python3 layout_main.py route             # all copper: tables, escapes, pre-routes, stored routes, stitching, fill
    python3 layout_main.py adopt             # (since stage 5) only after routing by hand in KiCad: board copper -> layout_routed.json; then route
    python3 layout_main.py check             # placement and copper checks (now with the In4 plane), kicad-cli DRC
    python3 layout_main.py pictures          # six copper pictures (copper_1_top ... copper_6_bottom)
    python3 layout_main.py fab               # refused while the DRC shows an unconnected item or an error

(Stage 6 changed no command. It added the table HOLD to `layout_main.py`, edited `layout_escape.json` and `layout_preroute.json` by hand
for single pins and one track, and `check` now also counts the vias on pads: see "Layout, stage 6".)

Trap (stage 4): `pgrep -f "layout_main.py finish"` in a waiting shell loop matches the loop's own command line, as `pkill -f`
does (stage 2): wait on the log file instead.

### Power paths that moved (IPC-2221, inner layers 0.5 oz, k = 0.024; the limit stays 20 C at the design current)

| Path | Layer | Drawn width | Current | Rise | Vias |
|---|---|---|---|---|---|
| VMOT west (XF2 to U5 and U6) | In4 | 3.1 mm at the turn by U12's corner; 3.75 to 5 mm elsewhere | 2 A (two drivers, 1 A limit each) | 20 C at 3.1 mm | four 0.6/0.3 north of XF2's VMOT pad (0.5 A each, under 1 C by the barrel estimate of stage 3); two at U5's bottom pour, two at C44, two at U6 (0.5 A each) |
| VBUS down the right side | In4 | 6.2 mm | 3 A | 16 C | unchanged (four at the fuse, four at the rear strip) |

- Vias of other nets stand in the VMOT strip: 30, of which 11 are locked copper (the tables' sense and BAT-tap vias under the
  shunt, escapes, pre-routes, ground) and 19 routed (the strip was widened twice after the routing, under the shunt and behind
  J19, so it now also covers vias placed when it was narrower). Measured across the strip's fill, the copper left is 3.35 mm or more along the shunt (x 159..173), 3.75 mm behind U12,
  2.6 mm at the turn (x 157.2), 2.4 to 2.7 mm at three vias west of J19 (x 124..137). For 2 A, 2.4 mm is about 30 C by IPC-2221;
  these are necks of about one via's width, where IPC-2221 (a long-track model) says little, as with stage 3's switch-node necks
  beside U2. Reported, not hidden. The finisher's own vias may no longer pass through the strips (`layout_finish.PLANE_LAYERS`);
  the autorouter's may (its DSN sees the In4 copper only as a plane).
- The VBUS strip has seven vias of other nets in it (all routed); 4.45 mm or more of copper is left across it (about 27 C at 3 A
  at 4.45 mm, again a neck one via wide).
- Nothing else of the power copper moved: the charger's switch-node pours (In2, 20 C at 3 A), the outer pours and tracks, and the
  VSYS strip along the front (In2) are as in stage 3; `check` prints the full table.

### The state committed (stage 4)

`python3 layout_main.py check` (2026-12-04):

- Placement: 0 overlaps, 0 outline or keep-out problems, 0 heights over the limits; 16 decoupling and power-stage capacitors over
  3 mm (largest C3, 6.56 mm, the 3.3 V regulator's second input capacitor underneath); top 84 footprints (51.0 % of 4582 mm2),
  bottom 184 (37.9 %).
- Copper: 3242 track segments (F.Cu 744, In2.Cu 678, In3.Cu 446, B.Cu 1374; none on In1 or In4), 714 vias (200 of 0.45/0.2, 514 of
  0.6/0.3), 50 zones (4 of them the sense-tap rule areas); narrowest track 0.10 mm (signals: the autorouter's necked retries).
- In4: the ground plane is one piece of 3518 mm2 plus seven rings of 0.2 to 0.5 mm2 round ground vias that stand inside the strips
  (each on its via); no strip under U12, the charger's power stage or the regulators.
- Rail necks: 29 runs, two over 1 mm (1.52 mm between U10's pins 8 and 10, 1.40 mm at R3), as in stage 3.
- Ground-pour islands with no room for a via (listed by `route`; none is an open item): U2 pin 27, R114 pin 2, C69/C70 pin 2.
- KiCad's DRC (`--severity-all`): **10 unconnected items, all signal connections; 0 errors.** Warnings: 102 silk overlap, 55 silk
  over copper, 2 silk to edge, 1 dangling track and 9 dangling vias (escapes and stubs of connections still open), 2 footprints that
  differ from their library copy (J1, J16, known).
- `netlist.md` read back from the board: identical to the committed one (equal to commit 3180807's).
- Not done, because the board is not at zero: `fab` (it would refuse anyway), the pictures (the `*.png` in this folder are still
  stage 3's four-layer pictures; `pictures` now writes six copper pictures, `copper_1_top` to `copper_6_bottom`), the rebuild test.

### Open connections (stage 4)

From KiCad's DRC on a copy with unique UUIDs; board millimetres, KiCad's Y down; "track" is the end of a route or escape stub
already drawn.

```
AON_BST: R1.1 (146.1,82.5) - U1.6 (146.3,80.2)
AON_FB: R3.2 (142.4,79.2) - track (146.3,79.2)
CHG_BTST2: C12.1 (161.1,106.7) - U2.19 (164.6,107.1)
CHG_ILIM: track (154.0,109.9) - U2.17 (163.8,107.2)
CHG_INT: track (149.5,105.3) - track (144.6,108.8)
ENC_R_B: U12.57 (148.2,86.8) - R61.2 (169.6,88.6)
MUX7_SCL: TP16.1 (117.9,77.5) - U9.20 (139.9,85.0)
MUX_RST: U12.33 (154.2,96.2) - track (141.4,82.3)
SWDIO: J16.2 (121.1,79.5) - U12.45 (154.2,90.2)
V5_BST: U15.6 (167.9,84.0) - R109.1 (168.2,83.6)
```

Why each is open:

- At the two regulators (AON_BST, AON_FB at U1; V5_BST at U15): the TPS62933's BST, SS and FB pins sit on the same side as SW, and
  the switch-node copper (the SW pour to the inductor, the inductor's big pad) and, below them, the rail pre-routes leave no spot for
  a via within reach on that side; R1, R3 and R109 are on the other side of the board or behind the SW copper. A via under the
  SOT-583's body fits between the pin rows only for U15 (under U1 the sounder's pad is right below). See "What I would try next".
- At the charger (CHG_BTST2 pin 19, CHG_ILIM pin 17): both pins stand between neighbours whose escapes took the only spots above
  the top pin row (vias at 163.4, 164.2 and 165.0, between the row and the BAT capacitor C8); inward, under the package, the In2
  link from the SW2 via to C12's SW2 via (0.5 mm, a table track) and the SW2 and INT vias leave no room.
- CHG_INT: two routed pieces 6 mm west of the charger are not joined; it was routed after the second run and opened in the
  third (after C12's move), whose two rip-up passes did not get it back.
- The long ones (ENC_R_B, MUX7_SCL, MUX_RST, SWDIO): across or round U12, where every layer is full; the rip-up passes routed them
  at times but their repair reopened as many as they closed (9 to 15 open from pass to pass).

### What I would try next (stage 4)

1. U15 (V5_BST): the probe above: a via under U15's body for V5_BST and a second one for VIS_EN, as tables, then `finish`; the
   four routed nets that pass there must find other ways.
2. U1 (AON_BST, AON_FB): place R1 (aon.rbst) and C1 (aon.cbst) as TI's own layout does, on top right at pins 5 and 6 (the bootstrap
   pair between SW and BST), and R3 beside pin 8 on top; or allow via-in-pad for those two resistors' pads (JLCPCB says via-in-pad is
   free on 6-layer boards and fills and caps every via there by default; the rules here forbid vias in pads, so that is the owner's
   decision).
3. U2 (BTST2, ILIM): give BTST2 and ILIM their escapes before the others in the escape order (or forbid the escape of pin 18
   upward), or run C12's SW2 link on In3 round the corner instead of under it, which frees a spot under the package for pin 19.
4. The long ones round U12: a fresh autorouter run from this board with more passes (stage 4's run was still finding a new best at
   pass 20: 43, 43, 42, 49, 52, 44, 41) and then `finish` with the stage-4 settings; or move U9's pull-ups and test pads (MUX7_SCL's
   TP16, J16's position) out of the front-left corner (stage 3's step 2, not done).
5. Then `fab`, the pictures, the rebuild test, and the documents (README's order list and bring-up notes are already written for six
   layers).

## Layout, stage 5: closing the open connections by hand (2026-12-04)

Stage 4 left 10 open connections and no DRC error. Stage 5 worked connection by connection on that board (no fresh autorouter run
on it): copper drawn by hand in the tables of `layout_route.py` (locked), the routed copper in the way taken out by the finisher's
repair step, the displaced nets routed again by `finish`, and a state kept only when `check` showed no more open items than before.
**Result: 5 open connections, 0 errors**; the manufacturing files, pictures and rebuild test were therefore not made (see the end
of this section).

### What closed each connection

| Connection (stage 4) | How it was closed |
|---|---|
| AON_BST (U1.6 - R1.1) | Tables: pin 6 to a 0.45/0.2 via in the 0.83 mm gap between U1's right pin row and L1's SW pad (0.22 mm to the pad), on In2 down past the SW copper to a second via, up to R1 pad 1 on top. AON_SS (pin 7), whose routed via stood there, moved to a via of its own in the same gap, above the BST via, with a hand-drawn bottom run to its routed rest. |
| AON_FB (R3.2 - FB) | Tables: a via beside R3 (underneath, pad 2), an In2 track below the 3.3 V regulator's VSYS vias to FB's escape via. The In3 +3V3_AON rail and the In2 VSYS strip leave only this way. |
| CHG_BTST2 (C12.1 - U2.19) | Tables: NTC's (pin 16) and PROG's (pin 20) escapes redrawn (NTC's via 0.15 mm left and 0.1 mm up, PROG's 0.1 mm right and 0.4 mm up; `ESCAPE_REDRAWN` keeps the stored ones out), so that pin 19 goes straight up between the BATP and PROG vias to a via left of C8's BAT_IC pad, on In2 above C8's ground via to a via above C12, down to C12 pad 1. The SW2 link to C12 stays as it was. |
| CHG_ILIM (U2.17 - divider) | Tables: pin 17 straight up between the NTC and BATP vias to a via below C8's ground pad. From that via to the ILIM divider (R8, R9, 10 mm west) a path found by a rip-up search (see below), stored in `layout_routed.json`: In2 under the pin row and round the PROG via, west above BTST2's In2 link, then top and bottom to the divider. It took the spot of the ground via of C8's and C10's pour island, which got a via of its own in the tables. |
| CHG_INT (two routed pieces) | The finisher's free pass joined them (first run of this stage). |
| CHG_PROG (opened by the moved escape) | An In3 path from the moved via under the charger to PROG's routed rest (no other net touched), stored in `layout_routed.json`. |
| V5_BST, ENC_R_B, MUX7_SCL, MUX_RST, SWDIO | **Still open**, see below. |

Parts moved: none. Via in a pad: none (the rules still keep vias off pads) (stage 6: wrong as written; this stage's board holds
125 vias on pads of their own net, most of them routed: see "Vias on pads" in stage 6). No design rule, check or exclusion was changed; no
track on In1 or In4; `netlist.md` read back from the board is identical to commit 3180807's. The VMOT strip on In4 has the same
30 vias of other nets in it as in stage 4 (none of them moved, none added). Measured again across the strip's fill through each of
those vias (the shorter of the two directions, sampled every 0.01 mm): narrowest 2.47 mm (ground via at 137.32, 106.70), 2.48 mm
(BUZZ, 137.31, 108.29), 2.76 mm (ground, 157.26, 97.53), 2.82 mm (LED_STAT, 157.40, 95.75), against 3.1 mm drawn: the same vias
as stage 4 reported, reported again, not fixed (no re-routed net of this stage passed there).

### Placement at the regulators (asked for, not possible here)

TI's layout for the TPS62933 puts the bootstrap parts on the IC's side at BST/SW and the divider at FB. Measured on the board:
- U1: on top, right of R1 there is 1.39 mm between R1's box and C5's (an 0603 box here is 1.47 x 2.93 mm, plus the 0.2 mm gap),
  left of it 1.12 mm; L1's pad is 0.83 mm from U1's pins; underneath, the sounder's 12 x 12 mm body covers the whole area.
- U15: on top, L3's pad is 0.73 mm from the pins; above U15 the free area is about 1.3 x 2.3 mm between L3, R82 and H4's screw
  keep-out; underneath, R109 already sits under pin 6 (its pad 0.54 mm from the pin) and C80 under U15's lower half: what is missing
  there is a spot for the via, not a better place for the parts.
So R1, C1, R3, R109 and C80 stayed where they are.

### The rip-up search (scratch tool, not in the repository)

The finisher rips routed copper only within 2.5 to 4 mm of a connection's ends and starts from the pad of the open item, so it did
not use a via drawn in the tables as a start (CHG_ILIM and CHG_PROG: "no path"). A scratch script (outside the repository) built on
`layout_finish.py` (`Grid`, `obstacles`, `astar`, `conflicts`) searched from the drawn via, through other nets' routed copper anywhere
in the box at a cost per cell, listed the nets it would displace, and when that list was acceptable took them out of
`layout_routed.json` and stored the path there. PROG: no net displaced; ILIM: one ground via. The routes are plain stored routes:
`route` draws them again, nothing depends on the script. Its findings for the connections still open (number of other nets whose
routed copper the cheapest way passes, at a high cost per cell): MUX_RST 14, ENC_R_B 8, SWDIO 19 (low cost), MUX7_SCL 9 to 11.

### Tried and not kept

- V5_BST through a via under U15's body (stage 4's probe): it closes V5_BST, but VIS_EN (pin 2) then has no way out under the body;
  sent right past pin 1 to a via below U15 and back north on In2 and the top layer, it cuts FLOW_CS (underneath), ENC_R_A
  (underneath), +3V3_SNS and SPI_MOSI (In3) and a ground tie. After `finish` (6 rip-up passes) VIS_EN, FLOW_CS and ENC_R_A were
  open: 11 in all, so the U15 change was taken out again and the stored routes restored to stage 4's before the next run.
- ILIM on the bottom layer only: closes ILIM but its only way takes the via spot of the BATP filter capacitor C10 (no other spot
  for that via): 6 open, not kept; the In2 way above was kept instead.
- A Freerouting run of 30 passes on a scratch copy (fresh from the pre-routed board of stage 4, 2 threads, 59 minutes): unrouted
  after passes 1 to 30: 102, 87, 79, 70, 65, 50, 55, 50, 50, 50, 49, 46, 40, 39, 38, 36, 36, 35, 35, 35, 36, 37, 29, 29, 35, 32, 33,
  29, 35, 34 (stage 4's 20 passes ended at 41). Its result, with this stage's tables, through `finish` (stage-4 settings):
  18 open before the finisher's free passes, 6 after them, 5 after its rip-up passes (stopped during the sixth); then PROG's In3
  path as above and a ground via tie at J3 pad 1 (a starved thermal there): **4 open (CHG_ILIM, MUX7_SCL, V5_BST, ENC_R_B), 0
  errors** -- it routes MUX_RST and SWDIO, which the hand-finished board does not. NOT adopted: it replaces every routed track
  of the board, and its vias in the VMOT strip on In4 leave less copper than stage 4's (33 vias of other nets in the strip
  instead of 30; narrowest copper across the strip through one of them 2.18 mm at BUMP_L's via (138.18, 105.21) against 2.47 mm on
  the kept board, same measurement). That trade (one connection less open against a narrower 2 A neck) is the owner's to make;
  the run's files were in the session's scratch folder only.

### Hand routing in KiCad and `adopt`

`route` draws the copper again from the tables, the escapes, the pre-routes and `layout_routed.json`, so a track drawn or moved by
hand in KiCad is lost at the next `route` unless it is stored. `python3 layout_main.py adopt` stores it. Steps:

1. Open `layouts/default/default.kicad_pcb` in KiCad, route with the interactive router (tracks and vias on the signal layers; In1 and
   In4 are ground planes), save. Do not move or change a part: `adopt` refuses then.
2. `python3 layout_main.py adopt` (about 2 minutes). It prints the tracks and vias stored, how many are new and gone against the old
   file by net, and how many locked items it found that no script draws.
3. `python3 layout_main.py route`, then `check`.

How it tells scripted from routed copper (from the order in `layout_route.build`: tables, escapes, pre-routes, all locked; then the
stored routes, unlocked; then, from the result, ground stitching vias, island vias and ground ties, locked):
- First it runs `place` on a scratch copy and compares every footprint (address, reference, side, place, angle, pad nets) and the net
  names with the board. Any difference: it stops and changes nothing.
- Then it builds the board with no stored routes (`build(routed=False)`: no stitching either) on a scratch copy. Tracks and vias of the
  real board that are not in it (compared by net, layer, width or via size and exact coordinates) and are unlocked are routed copper.
- The locked ones among the rest are the stitching, island vias and ties, or hand copper. It builds twice more, once from the unlocked
  copper found and once from the old file, and takes a locked item that is in neither build as hand-drawn copper. That is stored too,
  and `route` draws it unlocked from then on.
- `layout_routed.json` is rewritten: `source` says it was adopted from the board and when, and keeps the autorouter's line; the other
  keys (`finished_by_script`, `ripped_up`) stay as they were (they describe the last `finish`). Items that stay keep their order.

Limits: a scripted item that someone deleted in KiCad comes back at the next `route` (the tables own it); a hand edit that blocks a
stitching via only changes where `route` puts stitching; `adopt` does not run the design-rule check, `check` does.

### Open connections (stage 5)

From KiCad's DRC on a copy with unique UUIDs; board millimetres, KiCad's Y down.

```
ENC_R_B:  U12.57 (148.25,86.83) escape stub - R61.2 (169.56,88.57)
MUX7_SCL: TP16.1 (117.86,77.47) - U9.20 (139.86,84.97)
MUX_RST:  U12.33 (154.18,96.25) escape via (157.45,96.40) - track (141.45,82.32) on In2
SWDIO:    J16.2 (121.08,79.53) - U12.45 (154.18,90.25) escape via (155.65,90.25)
V5_BST:   U15.6 (167.86,84.05) - R109.1 (168.15,83.60) underneath
```

Why each is still open:
- V5_BST: the only spot for its via is under U15's body, which is VIS_EN's only way out (above). The corridor east and north of
  U15 (VIS_EN, FLOW_CS, ENC_R_A, ENC_R_B, CHG_STAT, the In3 sensor lines) is full on all four signal layers.
- ENC_R_B: from U12's top row east to R61 it has to pass the same corridor at U15 (its cheapest way passes eight other nets).
- MUX_RST, SWDIO: across U12's ring and the front-left corner; every way passes the routed copper of many other nets.
- MUX7_SCL: from U9's pin 20 (no escape room in stage 3 or 4) to TP16 in the front-left corner, across the +3V3_AON rail to J16
  on top and the sensor lines on the inner layers.

### What I would try next (stage 5)

1. The U15 corridor as one hand-drawn group: V5_BST under the body, VIS_EN out to the right as above, then FLOW_CS, ENC_R_A and
   ENC_R_B drawn by hand too (each needs a new way round U15, R109/C80 underneath and the VSYS input copper), before `finish`.
2. The front-left corner (MUX7_SCL, SWDIO, MUX_RST): move TP16 (MUX7_SCL's test pad) next to U9 and J16 (the Tag-Connect) nearer
   U12 through FIXED entries, which frees the corner; each move needs the placement diff checked (the greedy placer moves the
   parts placed after it) and the +3V3_AON rail pre-route to J16 redone.
3. Then `fab`, the pictures, the rebuild test and the documents, as stage 4's list says.

## Layout, stage 6: the last five connections, order files (2026-12-04)

Stage 5 left five connections open (ENC_R_B, MUX7_SCL, MUX_RST, SWDIO, V5_BST) and no error. Stage 6 was allowed four moves the
earlier stages were not: a pin change on the supervisor for a plain GPIO signal, moving the small parts at U15 and the spare-channel
test pads, a via in a pad, and, as a last resort for MUX7_SCL only, taking the two test pads of spare channel 7 out.
**Result: 0 unconnected items, 0 errors; `fab/` is written.** Four connections are routed; the fifth (MUX7_SCL) is gone because its
test pad is gone (the last resort, below).

### What closed each connection

| Connection (stage 5) | How it was closed |
|---|---|
| MUX_RST (U12.33 - U9) | **Pin change:** MUX_RST moved from pin 33 (PB13) to pin 55 (PD5), on the top pin row, the side facing U9. Escape straight up from the pin to a via at (149.25, 85.35); bottom layer north-west to a via at (146.95, 82.8); In3 west across the In2 tracks of ENC_R_B and MUX6_SDA to a via at (137.0, 82.4) under U9's body; bottom layer to the inner end of U9 pin 3. 19.7 mm, all 0.2 mm. Nets that gave way by short re-routes: SPI_MISO (In2, 7.3 mm round the new escape via), MOT_L_IN2 (bottom, 0.075 mm aside), TOF_INT (In2, 7.6 mm), BARO_D_SDA (its via from (137.476, 82.746) to (137.5, 82.95), now 0.45/0.2), AON_SS (In3, about 0.1 mm aside over 6 mm). |
| V5_BST (U15.6 - R109.1) | **Parts moved, via in a pad:** R109 and C80 changed places underneath; pin 6 leaves by its inner end, runs under U15's body between the pin rows (0.10 mm for 1.7 mm) and ends in a 0.45/0.2 via at (168.4, 85.9) inside pad 1 of R109. VIS_EN's stub under the body (0.10 mm, as before) is drawn 0.2 mm further right so that both fit. Tables (`layout_route.py`). Nets that gave way: ENC_R_A's bottom run between the pads (now one run, 0.15 mm for 1.4 mm between C80's pads; its second, 0.10 mm run round R61 is gone), V5_FB's bend at R110 (0.5 mm later). |
| ENC_R_B (R61.2 - U12.57) | Routed: from R61 pad 2 up the bottom-layer channel east of R109 and C80 to a via at (170.0, 82.7), In3 west (north of SPI_MOSI's In3 track) to a via at (146.95, 84.05) on its own In2 track at the supervisor. 29.5 mm, 0.2 mm, two 0.45/0.2 vias. FLOW_CS's bottom run in that channel moved 0.3 mm east (x 170.577 to 170.875). |
| MUX7_SCL (TP16.1 - U9.20) | **Not routed. Last resort taken: the two test pads of spare channel 7 (TP16 `sns.tp_s7_scl`, TP17 `sns.tp_s7_sda`) are removed**, so U9 pins 19 and 20 carry net names (MUX7_SDA, MUX7_SCL) with nothing else on them, and MUX7_SDA's route (26 mm) is gone too. Why, below. |
| SWDIO (J16.2 - U12.45) | Routed, after the removal above, along the lane MUX7_SDA had: top layer from J16 pad 2 east (y 81.7 to 82.7) to a via at (129.7, 83.3), In3 past U9 to a via at (143.9, 85.45), In2 under the supervisor's top pin row (y 86.7) and round its top-right corner to a via at (157.8, 90.05), top layer to the escape via of pin 45. 46.2 mm, three 0.45/0.2 vias, no other net moved; 0.2 mm wide except 1.6 mm on In3 beside DROP_L_SDA and 0.2 mm on In2 beside DBG_TX's via, which are 0.15 mm. |

### The pin change (MUX_RST)

- `supervisor.ato`: `u1.PD5 ~ mux_rst` (pin 55), `u1.PB13 ~ nc_pb13` (pin 33, spare); `main.ato`: the spare net is `SUP_NC_PB13` (was
  `SUP_NC_PD5`). `netlist.md`: U12.33 SUP_NC_PB13, U12.55 MUX_RST; nothing else changed in it by this.
- Why pin 55: of the free pins, 50 to 56 are on the top row, the side toward U9. `REVIEW-control.md`'s pin table (from AN2606) gives
  the ROM bootloader's state of each: PD0 pull-up, PD1 push-pull, PA2 push-pull; PD2, PD3, PD5, PD6, PA8 none; PB15 pull-down. In that
  table PD5 and PD6 are plain FT pins; PD2, PD3, PA8 and PB15 carry further letters in their I/O type (FT_cs, FT_ds, FT_fcs), which
  this stage did not look up. So PD5 or PD6; a probe of each found the same way out, and pin 55's escape goes straight up. Pin 5
  (PC15) was not considered: no data-sheet copy is in the repository.
- What changes electrically, from the documents in the repository only: on PB13 the bootloader itself pulled MUX_RST down; on PD5 the
  bootloader does nothing, and in reset and in the bootloader the 470 k pull-down R86 alone holds MUX_RST low (it was already there for
  reset). NOT checked against ST's documents in this stage (none is in the repository, and nothing was fetched).
- Escapes: `escape` was not run again (it would compute every pin anew). In `layout_escape.json` the stub, via and keep-out of pin 33
  were taken out and those of pin 55 put in, as `layout_route.escapes` computes them for that pin on the board without routes (stub to
  (149.25, 85.35), via there; the same call still finds no room for U12 pins 24, 27, 32, 47).

### Parts moved or removed

| Part | Was | Is | Why |
|---|---|---|---|
| R109 `vis5.rbst` (bootstrap resistor, 0603, bottom) | (168.9, 83.6), 0 deg | (169.05, 85.9), 0 deg | its pad 1 under a spot below U15 where a via of V5_BST clears every layer |
| C80 `vis5.cbst` (bootstrap capacitor, 0603, bottom) | (168.755, 85.825), 180 deg | (168.9, 83.75), 180 deg | where R109 was; its V5_SW pad 0.34 mm from the switch node's via |
| TP16 `sns.tp_s7_scl`, TP17 `sns.tp_s7_sda` (top) | (117.863, 77.475), (117.863, 80.575) | removed | last resort for MUX7_SCL |

Every other footprint is where main (commit cc3e854) had it: compared by address, side, place, angle and pad nets (`place`, then a
scratch comparison with main's board file): 270 footprints, the differences are the three rows above and U12's two pads.

How the others were kept in place:
- `layout_main.py`, new table **`HOLD`**: a part of AUTO, or of neither table, is put at the place given there *at its own turn in the
  placing order*. A FIXED line does not do that: FIXED parts are put down first, which changes the nearest-pad distances every later
  part sees. Tried: FIXED lines for twelve parts that had moved made 76 parts move; the same twelve in HOLD moved none. HOLD holds
  C80's new place and the old places of R86 (the pin change moved it 0.04 mm), of twelve parts the exchange at U15 would move (C82,
  R111, R76, R77, R80, R79, R81, R83, R89, R90, R95, TP24: 0.003 to 0.5 mm, R90 and R95 to the other side) and of R116.
- `RESERVED["F"]` got the rectangle of the two removed pads (their boxes with the 0.3 mm gap), so that the parts placed after them find
  the board as before; R116, right beside it, needed a HOLD line as well (the rectangle is not cell for cell the pad's box).
- After any change of FIXED, AUTO or HOLD: compare every footprint with the committed board before routing anything.

### Why MUX7_SCL was not routed

- Pin 20 has a way out since vias may sit in pads: a 0.45/0.2 via at the outer end of its pad (140.35, 84.975) clears the top layer and
  In2; on In3 it sits on MUX7_SDA's own track, which would have had to move.
- TP16 cannot stand beside U9. Searched on main's board with the placer's own occupancy test (0.05 mm steps, both sides, within 16 mm
  of pin 20): on top no place with the fan-out bands kept free; ignoring the bands, one pocket (x 143.41 to 143.66, y 84.03 to 84.18,
  inside the supervisor's fan-out band), where the pad would lie on the 3.3 V regulator's AON_BST_CAP track and AON_SS's track and
  via; underneath one pocket (x 146.11 to 146.26, y 90.13 to 90.18) under the supervisor, on FAN_THR's track and LED_STAT's via. On
  the whole board (0.25 mm steps) the free top places for a test pad are on the two wings (x under 105 or over 186), at (122, 105 to
  106) and where the two pads stood.
- To TP16 where it stood (22 mm west, north of the +3V3_AON rail to J16): the cheapest way found passes the routed copper of six nets
  (TOF_INT, TOF_SDA, TOF_SCL, BARO_D_SCL, DROP_R_SDA, MUX7_SDA). In a scratch trial, routing those again touched 14 nets and ended
  with five nets in pieces (BARO_B_SDA, ENC_R_B, MUX6_SDA, MUX_RST and MUX7_SCL itself). Not kept.
- So `sensing.ato` lost `tp_s7_sda` and `tp_s7_scl` (2 footprints, 270 left; 21 test pads). Spare channel 6 keeps its pads (TP2, TP15).
  Firmware must never select channel 7: nothing is on it and it cannot be probed.

### Vias on pads: the board had them already

Stage 4 and stage 5 wrote that the board has no via in a pad. That was wrong. Measured in this stage on main's board (cc3e854): **125
vias touch an SMD pad of their own net** (81 with the centre inside the pad; 13 of 0.45/0.2 mm, 112 of 0.6/0.3 mm): 107 drawn by the
autorouter and the finishing router (neither keeps a via off a pad of its own net; only the escape search, `vias_near` and the rail
router do), 15 thermal vias in the three drivers' pads, and three from the tables and pre-routes (CC1 at J1.A5, MOT_L_A at J6.6, MOT_B_A
at U5.6). Stage 6 added one: V5_BST in R109 pad 1. None touches a pad of another net. `check` now counts them and writes the list to
`build/vias_on_pads.txt`. **The board must be ordered with filled and capped vias** (`README.md`, "How to order"); stage 4 read on
JLCPCB's pages that this is the default and free on 6-layer boards, which was NOT checked again in this stage and must be checked on
the order form.

The via of this stage, by layer (distance from its copper to the nearest copper of another net, measured on the routed board):
F.Cu 0.215 mm (V5_FB track), In1 0.250 (ground plane), In2 0.98 (a ground via), In3 0.219 (CC2_SNS track), In4 0.250 (ground
plane), B.Cu 0.325 (ENC_R_A track; the via lies wholly inside R109's pad 1).

All 126 (132 lines: six vias touch two pads), from `build/vias_on_pads.txt`: pad, net, x, y (board millimetres), pad/drill, where on
the pad, who drew it:

```
BUZZER1.2  GND             154.715   84.392  0.60/0.30  on the edge of the pad  routed
C7.1       AON_SS          140.140   78.450  0.45/0.20  centre in the pad  routed
C7.2       GND             140.257   76.524  0.60/0.30  on the edge of the pad  routed
C10.1      CHG_BATP        161.370  108.677  0.45/0.20  on the edge of the pad  routed
C17.2      GND             162.601  112.911  0.60/0.30  centre in the pad  routed
C29.2      GND             156.750   93.375  0.60/0.30  centre in the pad  routed
C39.2      GND             149.200  100.175  0.60/0.30  centre in the pad  routed
C40.2      GND             152.558   95.793  0.60/0.30  on the edge of the pad  routed
C41.2      GND             125.012  104.514  0.60/0.30  on the edge of the pad  routed
C43.2      GND             130.019   96.409  0.60/0.30  on the edge of the pad  routed
C47.2      GND             117.271   98.842  0.60/0.30  on the edge of the pad  routed
C47.2      GND             117.871   99.800  0.60/0.30  centre in the pad  routed
C47.2      GND             117.961   98.842  0.60/0.30  on the edge of the pad  routed
C50.1      MOT_R_ISNS      144.417  100.087  0.45/0.20  centre in the pad  routed
C58.2      GND             137.325  106.700  0.60/0.30  centre in the pad  routed
C59.2      GND             131.442   83.457  0.60/0.30  centre in the pad  routed
C61.2      GND             149.841   92.167  0.60/0.30  on the edge of the pad  routed
C63.2      GND             142.323   85.825  0.60/0.30  centre in the pad  routed
C65.1      +3V3_SNS        136.566   98.343  0.60/0.30  centre in the pad  routed
C66.1      +3V3_SNS        134.221   93.887  0.60/0.30  centre in the pad  routed
C71.2      GND             144.020   94.977  0.45/0.20  on the edge of the pad  routed
C88.1      +3V3_SNS        132.350   74.698  0.60/0.30  centre in the pad  routed
C89.2      GND             119.050   84.425  0.60/0.30  centre in the pad  routed
C90.2      GND             183.213   85.316  0.60/0.30  on the edge of the pad  routed
C91.2      GND             177.650   75.490  0.60/0.30  centre in the pad  routed
D2.6       VIS_MOD_TX      165.600   79.875  0.60/0.30  centre in the pad  routed
D5.2       GND             133.225   91.445  0.60/0.30  centre in the pad  routed
D10.3      GND             132.901  113.343  0.60/0.30  on the edge of the pad  routed
D11.1      +3V3_ENC_L      112.249  110.948  0.60/0.30  on the edge of the pad  routed
D14.1      +3V3_ENC_R      200.260  109.732  0.60/0.30  on the edge of the pad  routed
D14.2      ENC_R_SW        197.073  108.700  0.60/0.30  on the edge of the pad  routed
D15.3      ENC_R_B         139.833   71.164  0.60/0.30  centre in the pad  routed
D17.1      DROP_L_SDA      115.397   86.655  0.60/0.30  on the edge of the pad  routed
D17.3      DROP_L_SCL      114.750   84.925  0.60/0.30  centre in the pad  routed
D18.3      DROP_R_SCL      182.660   81.493  0.60/0.30  centre in the pad  routed
D19.1      FLOW_MISO_L     179.861   79.919  0.60/0.30  centre in the pad  routed
J1.A5      CC1             193.291   90.339  0.45/0.20  on the edge of the pad  drawn by the script (locked)
J6.6       MOT_L_A         111.130  113.700  0.60/0.30  centre in the pad  drawn by the script (locked)
J8.MP      GND             131.442   83.457  0.60/0.30  centre in the pad  routed
J8.MP      GND             136.438   84.350  0.60/0.30  centre in the pad  routed
J9.3       BUMP_L_LEAD     132.000   90.170  0.60/0.30  centre in the pad  routed
J10.5      GND             131.290   97.960  0.60/0.30  centre in the pad  routed
J11.3      DROP_C_SDA      119.250   86.644  0.45/0.20  centre in the pad  routed
J11.4      DROP_C_SCL      120.250   86.375  0.60/0.30  centre in the pad  routed
J11.MP     GND             116.196   84.016  0.60/0.30  centre in the pad  routed
J11.MP     GND             121.550   83.850  0.60/0.30  centre in the pad  routed
J12.2      GND             110.311   85.471  0.60/0.30  on the edge of the pad  routed
J12.3      DROP_L_SDA      111.050   87.374  0.60/0.30  on the edge of the pad  routed
J12.3      DROP_L_SDA      111.292   85.532  0.60/0.30  on the edge of the pad  routed
J13.2      GND             180.500   82.600  0.60/0.30  on the edge of the pad  routed
J13.4      DROP_R_SCL      182.660   81.493  0.60/0.30  centre in the pad  routed
J14.2      GND             183.213   85.316  0.60/0.30  on the edge of the pad  routed
J14.5      FLOW_MISO_L     180.100   84.390  0.60/0.30  centre in the pad  routed
J14.7      FLOW_INT_L      178.100   84.390  0.60/0.30  centre in the pad  routed
Q4.1       SNS_DIS_G       121.562   85.700  0.60/0.30  centre in the pad  routed
Q4.2       GND             121.550   83.850  0.60/0.30  centre in the pad  routed
Q5.1       SUP_QON_PULL    145.385  112.544  0.60/0.30  centre in the pad  routed
Q7.2       GND             127.027   87.203  0.60/0.30  on the edge of the pad  routed
R4.2       GND             192.364   91.270  0.60/0.30  centre in the pad  routed
R15.1      CHG_REGN        150.438  113.900  0.60/0.30  on the edge of the pad  routed
R21.1      CAM_LED_OUT     184.600   77.344  0.60/0.30  on the edge of the pad  routed
R39.2      SDA             145.353  107.461  0.60/0.30  on the edge of the pad  routed
R40.2      MOT_B_ISNS      156.750   91.125  0.45/0.20  centre in the pad  routed
R42.1      MOT_B_IN1       129.468   94.869  0.60/0.30  centre in the pad  routed
R48.1      MOT_L_IN1       111.880   95.587  0.60/0.30  on the edge of the pad  routed
R48.2      GND             111.880   93.400  0.60/0.30  centre in the pad  routed
R49.1      MOT_L_IN2       105.120   94.400  0.60/0.30  centre in the pad  routed
R49.2      GND             105.120   92.900  0.60/0.30  centre in the pad  routed
R54.2      ENC_L_A_CN      112.636  106.820  0.45/0.20  centre in the pad  routed
R55.1      +3V3_ENC_L      105.860  109.560  0.60/0.30  on the edge of the pad  routed
R57.2      ENC_L_B         124.225  106.668  0.60/0.30  on the edge of the pad  routed
R59.2      ENC_R_B_CN      190.594  105.537  0.60/0.30  centre in the pad  routed
R64.2      BARO_B_SCL      138.197   78.676  0.60/0.30  centre in the pad  routed
R66.2      BARO_D_SCL      136.378   72.240  0.45/0.20  on the edge of the pad  routed
R69.1      BUMP_L_LEAD     133.581  106.746  0.60/0.30  centre in the pad  routed
R75.1      +3V3_SNS        113.011   82.352  0.60/0.30  centre in the pad  routed
R77.1      +3V3_SNS        158.573   70.405  0.60/0.30  centre in the pad  routed
R81.2      FLOW_INT        175.564   86.189  0.60/0.30  on the edge of the pad  routed
R82.1      FLOW_MISO_L     167.646   78.680  0.60/0.30  on the edge of the pad  routed
R82.2      SPI_MISO        167.872   79.564  0.60/0.30  on the edge of the pad  routed
R83.1      SPI_MOSI        178.650   87.152  0.60/0.30  centre in the pad  routed
R83.2      FLOW_MOSI_L     178.656   85.658  0.60/0.30  centre in the pad  routed
R87.2      TOF_INT         128.850   73.207  0.60/0.30  centre in the pad  routed
R88.2      TOF_LPN_L       140.115   69.773  0.60/0.30  on the edge of the pad  routed
R89.2      TOF_SCL         115.183   78.603  0.60/0.30  centre in the pad  routed
R92.2      SUP_LED_A       139.716  112.876  0.45/0.20  centre in the pad  routed
R102.1     VIS_RX          141.171  114.596  0.60/0.30  centre in the pad  routed
R103.1     VIS_MOD_TX      136.100  114.950  0.60/0.30  centre in the pad  routed
R104.2     VIS_MOD_RX      187.025   85.787  0.60/0.30  centre in the pad  routed
R106.2     FAN_THR_OUT     129.059  111.252  0.60/0.30  on the edge of the pad  routed
R108.1     FAN_TLM_IN      130.070  114.126  0.60/0.30  on the edge of the pad  routed
R108.2     FAN_TLM_BUF     129.358  112.643  0.60/0.30  centre in the pad  routed
R109.1     V5_BST          168.400   85.900  0.45/0.20  centre in the pad  drawn by the script (locked)
R110.2     GND             169.610   86.800  0.60/0.30  centre in the pad  routed
R112.1     VIS_EN          179.909   76.422  0.60/0.30  on the edge of the pad  routed
R113.2     GND             189.500  107.067  0.60/0.30  centre in the pad  routed
R118.1     SNS_ILIM        137.353   95.929  0.60/0.30  centre in the pad  routed
R119.1     BUZZ            137.309  108.285  0.60/0.30  on the edge of the pad  routed
SW1.1      CHG_QON         104.323   91.450  0.60/0.30  on the edge of the pad  routed
TP4.1      CHG_INT         131.318  101.094  0.45/0.20  centre in the pad  routed
TP5.1      GND             177.650   75.490  0.60/0.30  centre in the pad  routed
TP7.1      MON_ALERT       128.775  105.088  0.60/0.30  centre in the pad  routed
TP11.1     SCL             128.547   83.456  0.60/0.30  centre in the pad  routed
TP15.1     MUX6_SDA        137.863   72.775  0.60/0.30  centre in the pad  routed
TP22.1     GND             125.012  104.514  0.60/0.30  centre in the pad  routed
TP23.1     NRST            125.557   83.504  0.60/0.30  on the edge of the pad  routed
U3.1       GND             157.257   97.531  0.60/0.30  on the edge of the pad  routed
U5.6       MOT_B_A         125.330  102.350  0.60/0.30  centre in the pad  drawn by the script (locked)
U5.9       GND             124.950   99.200  0.60/0.30  centre in the pad  drawn by the script (locked)
U5.9       GND             124.950  100.300  0.60/0.30  centre in the pad  drawn by the script (locked)
U5.9       GND             125.000   99.750  0.60/0.30  centre in the pad  drawn by the script (locked)
U5.9       GND             125.500  100.250  0.60/0.30  centre in the pad  drawn by the script (locked)
U5.9       GND             125.550   99.700  0.60/0.30  centre in the pad  drawn by the script (locked)
U5.9       GND             126.803   98.822  0.60/0.30  on the edge of the pad  routed
U6.9       GND             108.928  100.246  0.60/0.30  centre in the pad  routed
U6.9       GND             109.200  101.050  0.60/0.30  centre in the pad  drawn by the script (locked)
U6.9       GND             109.450  100.550  0.60/0.30  centre in the pad  drawn by the script (locked)
U6.9       GND             109.950  100.050  0.60/0.30  centre in the pad  drawn by the script (locked)
U6.9       GND             110.000  100.600  0.60/0.30  centre in the pad  drawn by the script (locked)
U6.9       GND             110.550  100.550  0.60/0.30  centre in the pad  drawn by the script (locked)
U7.9       GND             184.150  100.800  0.60/0.30  centre in the pad  drawn by the script (locked)
U7.9       GND             184.450  101.300  0.60/0.30  centre in the pad  drawn by the script (locked)
U7.9       GND             184.700  100.800  0.60/0.30  centre in the pad  drawn by the script (locked)
U7.9       GND             185.000  101.300  0.60/0.30  centre in the pad  drawn by the script (locked)
U7.9       GND             185.250  100.800  0.60/0.30  centre in the pad  drawn by the script (locked)
U8.3       +3V3_SNS        108.430  113.618  0.60/0.30  on the edge of the pad  routed
U9.16      BARO_D_SCL      139.562   82.425  0.45/0.20  centre in the pad  routed
U11.10     +3V3_SNS        107.900   89.618  0.60/0.30  on the edge of the pad  routed
U11.4      BARO_B_SDA      108.500   93.382  0.60/0.30  on the edge of the pad  routed
U11.5      GND             109.100   92.700  0.45/0.20  centre in the pad  routed
U12.64     FLOW_CS         144.446   87.648  0.60/0.30  on the edge of the pad  routed
U16.3      +3V3_SNS        192.220  112.800  0.60/0.30  centre in the pad  routed
```

### Power copper

- No track on In1 or In4 (`check`). No new via stands in the VMOT or the VBUS strip on In4: all new vias are north of y 91, the VMOT
  strip is south of y 95.6, the VBUS strip east of x 186.
- Measured as in stage 5 (copper left across the strip's fill through each via of another net, the shorter direction, 0.01 mm steps),
  on main's board and on this one: VMOT 30 vias then, 29 now (the old escape via of MUX_RST's pin 33 at (157.45, 96.4) is gone);
  narrowest 2.47 mm at the ground via (137.32, 106.70), then 2.48 mm at BUZZ (137.31, 108.29), both unchanged; at the turn by U12's
  corner the two vias that stood in a row with the removed one now leave 3.40 mm (ground, 157.26, 97.53; was 2.76) and 3.47 mm
  (LED_STAT, 157.40, 95.75; was 2.82). VBUS: 7 vias, 4.47 mm by this measurement on both boards (stage 4 wrote 4.45).
- V5_SW: the pre-route's 0.8 mm bottom track to C80's old place is taken out of `layout_preroute.json` by hand (`preroute` was not run
  again: it routes every rail anew); the tables draw 1.0 mm of 0.8 mm track from the switch node's via to C80's new pad. Its neck at
  pin 5 is 0.40 mm of 0.2 mm track (was 0.54 mm). Rail necks otherwise as before: 29 runs, two over 1 mm.
- The bottom VSYS input pour at C82 ("VSYS 5V input (bottom)") gives way to FLOW_CS's moved track: its west edge is at x 171.18
  instead of 170.95, its fill 5.78 mm2 instead of 6.45; its pad and its two vias are untouched (the pour's outline in the tables is
  unchanged). VMOT's In4 strip gained 0.4 mm2 (the removed escape via). Every other power pour's fill equals main's to 0.001 mm2
  on the committed board, but only because of the next point.
- **The fills of adjoining pours are not the same from one `route` to the next** (found in this stage; it was so before). Where two
  pours of different nets and equal priority overlap or come within their clearance, KiCad lets the one with the larger identifier
  (UUID) win, and `route` draws every pour anew with a random identifier. Three runs of `route` on the same files gave: VSYS top
  225.24, 225.24, 225.55 mm2 (227.75 on main's board); PACK+ XT30 to shunt (top) 18.48 each time (17.04 on main; it then reaches to
  x 168.43 instead of 168.09, into the top VSYS strip to the 5 V regulator, which is drawn from x 168.3 and 3.1 mm wide);
  VMOT right top 57.42, 57.04, 57.04; VBUS top at the fuse 23.35, 23.78, 23.78; BAT shunt to ship FET 14.68, 14.42, 14.68;
  charger BAT_IC 23.20, 23.33, 23.08; charger SYS 28.56, 28.68, 28.68; PMID third capacitor (top) 10.92, 10.92, 10.61; and two
  more by 0.005 mm2. The sum over all zones hides it (it changes by 0.1 mm2, which stage 2 took for the filler's rounding).
  **The committed board is a run in which the pours' identifiers have the same order as on main's board file**: a scratch script
  called the same `layout_route.build` and handed it the pour objects in that order, so that no power pour is filled differently from
  the board stage 5 checked, except the two named above. (This was so until 2026-12-04; see the next paragraph.)
- 2026-12-04, fixed: every pour now has its own priority, old priority x 100 + its place in `POUR_ORDER` in `layout_route.py` (the
  list is the committed board's pours sorted by old priority, then by identifier, so each pair that meets has the winner it had in
  the committed board; `add_zone` raises an error for a pour not in the list). No outline, net, layer, clearance or setting changed.
  Proof: `route` run three times in a row; after each run the filled area of every zone and layer (46 zone-layers, pcbnew) equals
  the committed board's to 0.001 mm2 (largest difference 0.0000 in all three runs), among them VSYS top 227.7535, PACK+ XT30 to
  shunt (top) 17.0372, VMOT right top 55.9463, VBUS top at the fuse 23.7797, BAT shunt to ship FET 14.4163, charger BAT_IC 23.4540,
  charger SYS 28.5618, PMID third capacitor (top) 10.9209 mm2. `check`: 3396 track segments, 731 vias, 50 zones, 0 unconnected items,
  0 errors other than unconnected items and silk. `fab` after the change: the drill files differ from the committed ones only in the
  date lines; the copper layers hold the same drawing commands in a different order (the flash and region order follows the zones'
  new order), so the committed `fab/` was kept.
- 0.10 mm track added: V5_BST under U15, 1.7 mm. VIS_EN's stub under U15 is 3.1 mm of 0.10 mm, as its routed stub was. 0.15 mm
  added: ENC_R_A 1.4 mm between C80's pads, SWDIO 1.8 mm in two places. (The board has long 0.10 mm tracks from the autorouter's necked
  retries since stage 2, VIS_EN's whole route among them; none was added.)

### Tools and traps of this stage

- **`ato build` twice after a pin change too.** The first build (plain or `--no-keep-net-names`) left J7.5 and U7.8 (MOT_R_B, a net
  that was not touched) without a net; the second build bound them. Used both times here: `--no-keep-net-names`, then a plain build,
  then `readback.py` and a comparison of `netlist.md` with the committed one.
- **A route may take the only spot of a ground island's via.** The stitching and island vias are placed after the routes, so a search
  on the board without them sees their spots as free. ENC_R_B's first way put a via at (150.95, 84.3), the one spot of the island via
  of C5's ground pad (the 3.3 V regulator's output capacitor, at (151.01, 84.35)): `route` then listed "F.Cu at 149.66, 84.10 (C5.2)"
  as an island without a via and KiCad reported an unconnected ground item. Not kept. After that the searches ran on a board with
  the island vias and ties in place and only the grid stitching left out. Watch `route`'s island list after every change.
- **The grid must lie on the 0.05 mm lattice.** `layout_finish.finish` starts each search grid at the open item's position less
  the margin, so its nodes are off the lattice the tables and escapes are drawn on; between two escape vias 1.0 mm apart a 0.2 mm
  track fits at exactly one x (0.03 mm of play), which such a grid misses. The scratch search snapped its grids to the lattice and
  found MOT_L_IN2's and SPI_MISO's ways round the new escape via at once. `layout_finish.py` itself was not changed.
- The scratch search of stage 5 was written again (outside the repository, on `layout_finish.py`'s `Grid`, `obstacles`, `pull`,
  `conflicts`, with the search loop in C because the Python one takes a minute on a 30 x 30 mm box): from pads, vias or a whole net's
  copper, through routed copper of other nets at a cost; a connectivity test per net without KiCad's DRC; a search that keeps
  0.2 mm where it is clear and necks to 0.15 mm where only that is. Results went into `layout_routed.json` as plain routes and into
  the tables; nothing depends on the scripts. `conflicts` adds 0.03 mm to the clearance, the grid 0.01 mm: a track exactly 0.175 mm
  from a via is reported as displaced though it is clear.
- A start cell snapped to the lattice next to an old track end left a 0.05 mm stub 0.147 mm from a via (KiCad: clearance error);
  replaced by one segment from the old end. Every state was checked with KiCad's DRC (`check`) before it was committed.
- `check`'s line "narrowest track that is not a sense tap" names the first of several equally narrow tracks in the board file's
  order; after an `ato build` the order differs and the line may name another one (AON_SW, +3V3_AON and +5V_VIS each have 0.2 mm
  necks inside and outside courtyards, listed in full under the rail necks). The copper is the same.

### The state committed (stage 6)

`python3 layout_main.py check` (2026-12-04):

- Placement: 0 overlaps, 0 outline or keep-out problems, 0 heights over the limits; 16 decoupling and power-stage capacitors over 3 mm
  (as before); top 82 footprints (50.8 % of 4582 mm2), bottom 184 (37.9 %); with the four holes 270.
- Copper: 3396 track segments (F.Cu 756, In2.Cu 735, In3.Cu 499, B.Cu 1406; none on In1 or In4), 731 vias (221 of 0.45/0.2, 510 of
  0.6/0.3), 50 zones; narrowest track 0.10 mm. 126 vias on pads (above). 112 ground stitching vias, 3 island vias, 18 ground ties, the
  same three islands without room for a via as before (U2 pin 27, R114 pin 2, C69/C70 pin 2; none is an open item).
- In4: ground plane 3508 mm2 in one piece plus seven rings round ground vias in the strips; no strip under U12, the charger's power
  stage or the regulators.
- KiCad's DRC (`--severity-all`): **0 unconnected items, 0 errors.** Warnings: 97 silk overlap, 53 silk over copper, 2 silk to edge,
  7 dangling vias, 2 footprints that differ from their library copy (J1, J16). The dangling vias are escape vias whose route leaves
  the pin on the top layer and does not use the via: FLOW_CS (144.75, 85.7), FAN_TLM (145.25, 85.35), CHG_STAT (141.7, 88.75),
  SWDIO (155.65, 90.25), IMU_CS (155.3, 90.75), VIS_RX (155.65, 92.25), MOT_L_IN1 (155.3, 93.75).

Verified in this stage:
- Rebuild from the committed state: offline `ato build`, `outline.py`, `place`, `route`, `check`: the same 270 footprints (place,
  side, angle, pad nets), the same 4127 tracks and vias (net, layer, width, coordinates, lock), the same 50 zone outlines, filled area
  13872.14 mm2 before and 13872.25 mm2 after, the same DRC counts. (The fills of single pours differ from run to run: "Power copper"
  above. The pictures and `fab/` were made from the committed board file, drawn after this test.)
- `netlist.md` (`readback.py`) against main's: U12.33 MUX_RST to SUP_NC_PB13, U12.55 SUP_NC_PD5 to MUX_RST, TP16 and TP17 gone (MUX7_SCL
  and MUX7_SDA have one pad each, U9.20 and U9.19), 272 to 270 components, 176 nets as before. Nothing else.
- `pictures` and `fab` ran; `fab/` holds 18 Gerber and drill files (six copper layers, masks, pastes, silkscreens, edge, plated and
  non-plated drill files with maps, job file), `main-gerber.zip`, `main-bom.csv` (58 lines, 207 parts: 49 top, 158 bottom),
  `main-cpl.csv` (207), `hand-fitted.csv` (38), `rotation-check.txt` (39 parts).

Not verified, not done:
- Nothing was looked up on the web in this stage: JLCPCB's filled-and-capped default for 6-layer boards, the stackup the order form
  gives when none is chosen and ST's documents for PD5 rest on what stages 1 to 5 and the reviews wrote.
- The Gerbers were not opened in a viewer or uploaded anywhere. The rotations in the placement file are KiCad's.
- `escape`, `preroute`, `autoroute` and `finish` were not run in this stage; `layout_escape.json` and `layout_preroute.json` were edited
  for the items named above. A later run of `escape` or `preroute` computes everything anew and will not reproduce them line for line.
- No electrical check of the moved bootstrap parts beyond the netlist. R109 is reached from pin 6 through 2.3 mm of track and one via;
  C80's V5_SW pad from pin 5 through 0.4 mm of track on top, the switch node's via and 1.0 mm underneath (TI's layout puts both on the
  IC's side at the pins).

## Review fixes (2026-12-05): four circuit changes and five copper items

A review of the routed board (stage 6) found four circuit points and five layout points. All were worked on the committed board, with
local changes only: no part was moved, no autorouter pass was run, and every route below went into `layout_routed.json`,
`layout_route.py`'s tables, `layout_escape.json` or `layout_preroute.json` (no hand edit of the board file). `check` at the end:
**0 unconnected items, 0 errors, no dangling track or via.**

### Circuit changes

- **Motor current reference switched (C1).** The drivers' reference divider (R63 15 k on top, R62 10 k below, `motor_drive.ato`)
  drew 132 µA from `+3V3_AON` all the time. Its top is now fed from supervisor pin 36, PA8 (`MOT_VREF_EN`): a plain FT_fcs pin, not
  touched by the ROM bootloader; at reset it is an analog input or holds the UCPD dead-battery pull-down, which keeps VREF at 0 V and
  the bridges without current (fail safe). PD6 was looked at first and had no free way out of the pin row then; PC15 cannot source
  current.
  Firmware: drive PA8 high about 10 ms before any motor runs, low when all three are off (`SPEC.md`).
- **Switch faults wired (C2).** The open-drain FAULT outputs of the three TPS2553 were open. The sensor-rail switch (U17) and the left
  encoder-supply switch (U8) go together to pin 5, PC15 (`SW_FAULT`, input with pull-up, EXTI15); the right encoder-supply switch (U16,
  at the right edge) has pin 56, PD6, of its own (`ENC_R_FAULT`, EXTI6). One net for all three was routed first, but U16's way to PC15
  ran 14.3 mm on In3 under the charger's SW1 pour, and a way round it displaced eleven or more routes; from PD6 it routes clear of the
  pours and the holes (68.3 mm, seven vias, 0.1 mm; sixteen nets displaced and all routed again). PB13 would have displaced only two
  routes, but the ROM bootloader sets it (a pull), and pins the bootloader touches were ruled out for these changes.
- **Thermistor lead protected (C3).** The lead runs off the board to the pack; the charger's TS pin has a 6 V absolute maximum. Added
  D3 (TI TPD1E10B06DPYR, X1SON-2, LCSC C48260: 5.5 V stand-off, 10 V clamp at 1 A, 100 nA leakage) at J2 pin 1 and R23 (100 Ω)
  between the connector (`NTC_LEAD`) and the TS network (`NTC`); hot stop 45.6 °C instead of 45.0 °C (`charger.ato`). The ESD2CAN24
  already on the list was considered first: 24 V stand-off for a 6 V pin, and its SOT-23 has no free place near J2. D3 and R23 are in
  the free pocket underneath beside J2 pin 1 (`layout_main.py` HOLD, with nine parts whose placer target the new nets shifted, held
  where they were).
- **Documents (C4).** `REVIEW-power.md`: the discharge alert at 5 A or below (the BQ25798's battery switch is rated 6 A), and the two
  always-on dividers missing from the idle-current table. `SPEC.md`, `REVIEW-control.md` (pin table, EXTI lines), `parts/README.md`,
  `../BOM.md` follow the changes. The supervisor has 7 spare pins now (PA2, PB13, PB15, PD0, PD1, PD2, PD3).

Pads joined by a net, summed over nets as pads less one: 641 before, 647 after (MOT_VREF_EN +1, SW_FAULT +2, ENC_R_FAULT +1, NTC_LEAD
+2, GND +1 for D3, +3V3_AON -1 for R63); KiCad's unconnected items 0 before and 0 after. 272 components, 174 nets (`netlist.md`).

### Copper items

1. **Charger pin 27 (PGND) had no via of its own.** Two 0.6/0.3 vias on the strip at the pin's end (167.7 and 168.45, 109.0), and
   four for the capacitor islands that reached the pin only round the board (`layout_route.py`). Ground copper path from each capacitor's
   ground pad to pin 27, before -> after (`gpath`, on the pad's layer with vias): C27 25.1 -> 5.2 mm, C13 16.5 -> 7.0, C19 28.8 -> 6.7,
   C14 14.8 -> 10.6, C21 24.6 -> 8.5, C15 28.2 -> 8.0, C22 25.4 -> 10.7; C16 3.1, C24 3.0, C20 8.0 unchanged. Pin 27 to its nearest
   ground via: 1.0 mm (before: the strip reached In1 only through the vias at 175.2, 115.2). Four of the new vias stand in capacitor
   ground pads (C13.2, C20.2 centre in the pad; C19.2, C22.2 on the edge): 130 vias on pads now, 126 before. Each leaves a hole of
   about 1 mm in the SW1 or SW2 pour on In2: SW1 151 mm2 (153 before), SW2 56 mm2 (58).
2. **The 3.3 V regulator's ground pin (U1 pin 4) had no via.** A 0.15 mm track from the pin into the gap between the pin rows and a
   0.45/0.2 via under the body between pins 1 and 8; nothing fits beside the pin (the sounder's pad underneath, four In3 tracks and
   the SW copper). Nearest ground via by copper: 7.0 mm before, 1.86 mm after.
3. **The seven dangling escape vias** (FLOW_CS, FAN_TLM, CHG_STAT, SWDIO, IMU_CS, VIS_RX, MOT_L_IN1 at U12) were taken out of
   `layout_escape.json` with their stubs and keep-outs; so was MOT_VREF's escape at U7 pin 4, which the new route made unused.
4. **Copper near the mounting holes** (non-ground top copper and vias within 3.5 mm of a hole's centre). Before: H1 ENC_L_SW track and
   via; H2 MOT_R_IN2 via, CHG_STAT 7 tracks and 2 vias; H3 BARO_B_SCL via, +3V3_AON 0.8 mm track; H4 FLOW_CS track and via, CHG_STAT
   via, VIS_EN via, CAM_LED_OUT track. Rerouted with the holes as keep-outs: CHG_STAT (130.8 -> 132.8 mm), ENC_L_SW, BARO_B_SCL,
   FLOW_CS, VIS_EN, CAM_LED_OUT (lengths within 0.6 mm), displacing ENC_R_A_CN and ENC_R_A, both routed again. **Left:** H2's
   MOT_R_IN2 via (its edge 3.09 mm from the centre; three ways out each displaced four or more routes and left some open) and H3's
   +3V3_AON 0.8 mm rail (drawn by the tables; edge 1.98 mm from the centre).
5. **In3 tracks under the In2 switch-node pours** (CHG_SW1, CHG_SW2). SPI_SCK moved out (12.1 mm under the pours -> 0; 89.2 -> 104.1 mm
   long; MOT_R_IPROPI, MOT_R_IN1 and MOT_VREF displaced and routed again). **Left**, with the reason: CHG_STAT 13.8 mm (a way out exists,
   154 mm, six routes displaced, but it took the only via spot of C45's ground island; with that spot kept free the search displaced
   eight routes before it stopped); VIS_MOD_TX 14.0 mm (nine routes displaced); CHG_REGN 13.7 mm (no way found); MOT_R_IN2 10.2 mm
   (four to nine displaced); +3V3_AON 6.0 mm (table rail, not moved). The new nets (MOT_VREF_EN, SW_FAULT, ENC_R_FAULT) have no copper under the pours and
   none within 3.5 mm of a hole (measured).

### The state committed (review fixes)

`python3 layout_main.py check` (2026-12-05):

- Placement: 0 overlaps, 0 outline or keep-out problems, 0 heights over the limits; 16 decoupling and power-stage capacitors over 3 mm
  (as before); top 82 footprints, bottom 186; with the four holes 272.
- Copper: 3622 track segments (F.Cu 835, In2.Cu 769, In3.Cu 566, B.Cu 1452; none on In1 or In4), 761 vias (264 of 0.45/0.2, 497 of
  0.6/0.3), 50 zones; narrowest track 0.10 mm. 130 vias on pads (the four above added to the stage-6 list). 109 ground stitching vias,
  1 island via, 18 ground ties; islands without room for a via: R114 pin 2 and C69/C70 pin 2 (U2 pin 27 is no longer one). The island
  test in `layout_route.py` now counts an island as joined when one of its ground pads is also covered by another ground fill that
  holds a via.
- In4: the ground plane in one large piece (3487 mm2) and nine small ones. Eight are rings round ground vias; one, 3.5 mm2 at (158.5,
  91.4), is closed in by other nets' vias (among them the new CC2_SNS and ENC_R_FAULT ones) and touches no ground via, yet KiCad's fill
  keeps it (island removal is on; refilled three times, same result) and its DRC reports nothing: a small floating piece, left as it
  is. Some fills of stage 6 showed a 1.76 mm2 piece too. Other nets' vias in the VMOT strip 29 (as before), in the VBUS strip 6 (7
  before).
- KiCad's DRC (`--severity-all`): **0 unconnected items, 0 errors.** Warnings: 97 silk overlap, 53 silk over copper, 2 silk to edge,
  2 footprints that differ from their library copy (J1, J16). No dangling track or via.
- `pictures`, `fab` and `readback.py` ran: `main-bom.csv` (59 lines, 209 parts: 49 top, 160 bottom), `main-cpl.csv` (209),
  `hand-fitted.csv` (38), `rotation-check.txt` (40).

How it was done: the stage-6 scratch search (outside the repository), one connection or one net at a time, with the holes (3.5 mm on
top, vias) and the SW pours (In3) as keep-outs, accepting a result only if no other net was left open and few routes were displaced;
then dangling ends cut back to the last junction and KiCad's DRC on the rebuilt board. Traps: a search that starts on a track's body
leaves a T-junction whose free remnant dangles (cut back, not removed: removing the whole track broke the junctions it fed); a 0.2 mm
route that starts on a 0.1 mm track can break clearance (narrowed to 0.1 mm); `layout_main.py finish` was not used.

Not done: the review's remaining In3 tracks under the pours and the two items at H2 and H3 (above); the firmware for the three new pins.

## Fuses soldered again (2026-12-05)

The three 5 A fuses of the main board (charge input `chg_in.f1`, motors `mot.f1`, fan `vf.f1`) are soldered again, with no holders;
they are machine-placed with the rest. Nets are unchanged. The pack board's blade fuse and its holder are not touched by this.

- **Part:** Littelfuse 0451005.MRL, LCSC C48467, the fuse used before the holders (and pushed into them since 2026-12-03). Littelfuse
  451/453 Series datasheet (revised July 13, 2010), 5.00 A row: 125 V, nominal cold resistance 0.0125 ohm, nominal melting I2t
  5.566 A2s at 8 ms; body 6.10 x 2.69 x 2.69 mm. JLCPCB's listing (looked up 2026-12-05): 5 A, 125 V DC, interrupting rating 50 A,
  I2t 5.566, 46,830 in stock, $0.2394 from 5. The design's reasoning in the three blocks is unchanged (3 A USB-C or fan current is
  60 % of the rating, the motors' 1.95 A 39 %; 125 V against the pack's 12.6 V).
- **Footprint:** stock KiCad `Fuse_Littelfuse-NANO2-451_453` (pads 1.96 x 3.15 mm, 2.95 mm gap, 6.86 mm overall), which is the
  datasheet's "Recommended pad layout"; the supplier's footprint of the old part folder (pads 2.91 x 2.91 mm at +/-2.33 mm) is not.
  The part folder is the one of 2026-12-03, hand-edited (`parts/README.md`).
- **Designators:** F1 (charge input), F2 (motors), F3 (fan), for XF1, XF2, XF3. A plain build swapped the footprints in place and
  kept the XF references, so the three footprints were taken off the board with pcbnew and the board built twice (offline); atopile then
  gave them F1..F3 and `place` put them at the holders' centres and angles (its table is by address).
- **Placement:** the smaller fuses moved the placer's targets of D1 and TP14 (placed by connection to the fuse pads) and freed room
  that drew C21 and C22 1 mm closer to the charger, with six parts after them: ten HOLD entries keep all of them where they were
  (`layout_main.py`). Every footprint other than the fuses is at the same place, side and angle as before (compared).
- **Copper:** the fuse pads lie inside the holders' pads. `layout_route.py` keeps the holders' pad boxes as copper of the same nets
  (`HOLDER_PAD`: in the VBUS_RAW, VBUS, VSYS and VMOT pours, and a new pour "VFAN at the fuse" under the fan track's start, which
  stays where the holder's pad centre was), and the via searches still see those boxes as pads. Without the last, three groups of
  vias placed by search (VMOT north of F2, VSYS by C23, VBUS south of F1) moved closer to their targets onto other nets' routed
  copper, and the check showed 27 errors and 2 unconnected items; with it every via is where it was. Routed copper is unchanged.
- **Copper at each fuse, measured on the filled boards** (`F.Cu`, the net's pours, pads and tracks; width of the copper across the
  fuse's axis, through the axis, at distances from the fuse centre; same points before and after):

  | Fuse | Pad | Before (holder) | After (soldered fuse) |
  |---|---|---|---|
  | F1 | 1 VBUS_RAW | 4.40 mm from 1.5 to 4.5 mm, 4.78 at 5.0, 5.22 at 5.5 | the same |
  | F1 | 2 VBUS | 4.40 mm from 1.5 to 5.5 mm, 3.48 at 6.0 | the same |
  | F2 | 1 VSYS | 5.18 at 1.5, 5.56 at 2.0, 7.56 to 15.22 from 2.5 to 5.0 | the same |
  | F2 | 2 VMOT | 8.88 from 1.5 to 5.5, 9.10 at 6.0 | the same, except 8.84 at 1.5 (the pad's inner edge, under the fuse body) |
  | F3 | 1 VSYS | 6.48 from 1.5 to 6.5, 4.50 at 7.0 | the same |
  | F3 | 2 VFAN | 3.80 (the pad box) from 1.5 to 5.0; then the 2.0 mm track (1.98 measured) | the same |

  The pads themselves: holder 4.24 x 3.81 mm, fuse 1.96 x 3.15 mm (the fuse's end caps are 2.69 mm wide). The drawn feeds the check
  lists are unchanged: VSYS pour 6.0 mm, VFAN track 2.0 mm, VMOT 4.4 mm, VBUS_RAW band 1.5 mm.
- **Check:** 0 unconnected items, 0 errors; silk overlap 96 (97), silk over copper 50 (53); top side 2220 mm2 of courtyards (48.5 %,
  was 2325 mm2, 50.8 %); 272 components, 174 nets; the copper section of the check is as before but for the designators and one
  more zone. `fab/main-bom.csv` has the fuse (C48467, F1..F3) where the holder (C108518) was; `hand-fitted.csv` is unchanged.
- **Not done:** the render shows no body at F1..F3 (the stock footprint points at KiCad's 3D library, not installed here); a blown
  fuse is now changed with a soldering iron or hot air (`docs/ROADMAP.md`, serviceability).
