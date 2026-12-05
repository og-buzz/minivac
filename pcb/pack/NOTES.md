# pcb/pack: notes

How atopile 0.15.9 behaves in this project (ready-made components, naming nets from outside, `--no-keep-net-names`, offline builds, part creation and its rate limit, traps) is written in
`../board/NOTES.md`; read it before changing a module. The seeded copy was pruned to this pointer. SPEC.md lives in `../board/SPEC.md` ("Three boards", "The pack's harness").

Specific to this board:
- Every part is in `parts/` (made with `ato --non-interactive create part`, or hand-made in `parts/parts.ato` from stock KiCad footprints): the build needs no network (tested with a closed proxy).
- `main.ato` names every net by path (`prot.n3` is `PROT_VC3` and so on); the protector module sets none.
- `ato build` keeps the Edge.Cuts drawings and footprint positions, but resets the pad Value texts, the hole locks and the auxiliary origin (tested): run `outline_rect.py` after every build.
- `outline_rect.py` writes its drawings' UUIDs into title-block comment 9 (as `../outline.py` does); its file differs by UUIDs between runs, not by geometry.
- Fuse (changed 2026-12-03): the 15 A fuse is no longer soldered. `parts/Keystone_3549_2` is the holder (Keystone 3549-2, horizontal-entry mini blade holder, LCSC C3206081), made with `ato --non-interactive create part -s C3206081 -a`
  (the manufacturer-name search "Keystone Electronics:3549-2" found nothing; the LCSC number did, at the first try) and then hand-completed: its footprint is redrawn from Keystone's mounting detail (catalog M65 page 42) and its two clips are
  signals `clip_a` (pins 1 and 4) and `clip_b` (pins 2 and 3), so `main.ato` writes `pack_pos ~ f1.clip_a`, `f1.clip_b ~ out_pos`. The atopile address stays `f1`; the designator is `XF1`.
  The old part folder `Littelfuse_0451015_MRL` was removed with its `fp-lib-table` block (regenerate with `ato create part -s "Littelfuse:0451015.MRL" -a` if ever needed).
  The build stopped in "Loading PCB" when the part at address `f1` changed, as `../board/NOTES.md` says: the old footprint was removed with pcbnew (`RemoveNative`) first, then `ato build --no-keep-net-names` and a plain `ato build` ran clean.
  The blade fuse itself (Littelfuse 0297015.WXNV, C151095) is not in the design: it is in `../BOM.md` as a part to buy and push in by hand.
  Alternatives considered (all from Keystone catalog M65 pages 42 and 43): 3568 (through hole, vertical, 30 A, 7.4 mm holder but about 16 mm with the fuse), 3588 (SMT, vertical, 20 A, LCSC C3206309, 303 in stock), 3557-2 (low-profile mini, vertical, 30 A, LCSC C2680614, stock 0),
  3569 (SMT horizontal clips, 20 A, about 4 mm high, no insulator, not in the LCSC database searched). Micro2/Micro3 blade holders for a circuit board were not found.
- Wire pads: `WirePad18AWG` and `WirePadSense` in `parts/parts.ato` (designator prefix W, so `place_new.py` counts W as connector-like in its report).
- The only stock footprints copied: MountingHole_3.2mm_M3, TestPoint_Pad_1.5x1.5mm, SolderWire-1sqmm_1x01_D1.4mm_OD2.7mm, SolderWire-0.15sqmm_1x01_D0.5mm_OD1.5mm (unchanged, from KiCad 9's libraries, CC-BY-SA 4.0 with the KiCad exception; see `parts/README.md`).

## Layout by script (2026-12-03): what was learnt

Scripts: `layout_pack.py` (rules, placement, copper, fill), `check_pack.py` (copper necks and silkscreen by cause), `fab_pack.py` (fab files).
Order of use: `ato build` -> `outline_rect.py` -> `layout_pack.py` -> `readback.py` / `check_pack.py` / `fab_pack.py`. No autorouter: every track,
via and zone is a line in the tables of `layout_pack.py`.

- **What `ato build` does to a laid-out board** (tested twice, offline, the second time on the finished board; counts and fills compared before and after):
  KEPT: every track, via and zone (names, priorities, the two rule areas) and the zone fills as they were (the fills are not recomputed: after a pad change
  they no longer match, so run `layout_pack.py`, which refills); footprint positions and rotations; hidden references; title-block comments 8 and 9 and
  the ungrouped drawings. RESET: the Value texts of the wire and test pads (the labels), the auxiliary origin (to 0,0), and the locks of h1 and h2
  (`../board/NOTES.md` says locks are kept; here they were not). Untouched: `default.kicad_pro`, `default.kicad_dru`, `fp-lib-table` (md5 before and after).
  atopile rewrites every footprint's text in the board file (layer order, `locked no` lines), so expect a large git diff after a build even when nothing moved.
  `outline_rect.py` then `layout_pack.py` gave back a board identical to the one before the build.
- **A footprint changed at an existing address, same pad names** (R14, pads moved and resized in the `.kicad_mod`): a plain offline `ato build` swapped it in place,
  position and rotation kept; no removal with pcbnew was needed. Files under `parts/` were byte-identical after the build (md5).
- **Repeatability:** KiCad writes board items sorted by UUID, and new items get new random UUIDs (`m_Uuid` cannot be set from Python), so two runs of
  `layout_pack.py` write the same items in a different order. Compared with the UUIDs masked and the top-level items sorted, two runs are identical.
  The script owns all copper: it removes every track, via and zone and draws them again; its User.Drawings are tagged by UUID in title-block comment 8.
- **Duplicate UUIDs:** atopile copies the UUIDs of a footprint's graphics, fields and pads from the `.kicad_mod` into every copy, so all R0603s share them,
  all C0603s, all test pads and so on. KiCad's DRC report (text and JSON) names items by UUID and therefore often names the wrong copy (silk of "R12" against
  the label of "W8", 12 mm apart). The counts are right; `check_pack.py` measures the silk itself and says which footprint each finding belongs to.
- **pcbnew 9.0.8 calls that worked:** `PCB_TRACK`, `PCB_VIA` (`SetWidth(int)` still works beside the padstack API), `ZONE` with `SetLocalClearance`,
  `SetMinThickness`, `SetPadConnection(ZONE_CONNECTION_THT_THERMAL)` (spokes on through-hole pads, solid on SMD pads), `SetIslandRemovalMode(ALWAYS)`,
  `SetAssignedPriority`, `SetZoneName`; rule areas with `SetIsRuleArea(True)` and `SetLayerSet` of an `LSET` holding F_Cu and B_Cu; `ZONE_FILLER(board).Fill(board.Zones())`.
  The filler uses the rules loaded with the board, so `layout_pack.py` writes `default.kicad_pro` (JSON: `board.design_settings.rules`, `net_settings.classes`,
  `net_settings.netclass_patterns`) and `default.kicad_dru` before `LoadBoard`. `board.Save()` does not rewrite the `.kicad_pro`.
- Footprint fields placed by script need `SetHorizJustify` / `SetVertJustify` to centre: R14's reference, rotated, otherwise ran 2.7 mm from its anchor and off the board.
- Several zones of one net that do not overlap stay separate copper; that is how the quiet ground under U1 and the power `PACK-` are one net but join only at the
  `B-` pad. A zone that reaches a through-hole pad on one side only gives one thermal spoke and the DRC says `starved_thermal`; at `B-` the bottom-layer
  zone was moved off the pad and joined by a 2 mm track instead.
- `kicad-cli pcb drc` has no `--schematic-parity=false` form (it prints its help); this board has no schematic, so parity is not run anyway. The custom rule
  "silkscreen 0.15 mm from pads" reports as `silk_overlap`. `kicad-cli pcb render` works without a display (bare board: the STEP models are git-ignored).
- The fuse holder's drawing was read again for the layout: the fuse enters through a long face, not an end, and the footprint's outline was turned 90 degrees
  (README "The fuse holder on the board"). The footprint was corrected on 2026-12-03 (see the next lines).
- R14's footprint (allowed change): pads from 3.0 x 3.4 mm at +-2.55 mm to Yageo's recommended 3.05 x 3.68 mm at +-2.16 mm (PA series data sheet, Fig. 9 / Table 6,
  1 to 4 mohm, 2512, as given by the footprint audit). Only the two pad lines of the `.kicad_mod` changed; the Kelvin lines leave from the inner pad edges into the
  1.27 mm gap. `netlist.md` unchanged after the rebuild.
- 2026-12-03: the holder's outlines are 17.8 x 10.0 mm (x by y) and R14's silk and courtyard follow its new pads. `ato build` dropped one holder silk line that had the same ends as a fab line on another layer (a copy of the board lost it, KiCad reported a library mismatch); it was kept by drawing that silk line the other way round, so check that the board still has seven silk lines on XF1 after a rebuild.
- With the outline right, the label `OUT+` of W6 touches the holder's right silk edge (one `silk_overlap`, one finding of `check_pack.py`); the holder's courtyard is 0.05 mm wide at the x ends because 0.25 mm touches hole H2's courtyard.
- Thermistor R16 (2026-12-05): a hand-made part (`parts/KUU_KNTC0603_10KJ3380`) built offline with `ato build` twice; the board kept the reference R16 although the part's prefix trait would give a new one, and the part replaced the resistor at that address in place (footprint swap, position kept). Its TS net runs on the bottom layer (see README "Thermistor and temperature cut-off").
