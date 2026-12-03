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
