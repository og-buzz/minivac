# pcb/pack: notes

How atopile 0.15.9 behaves in this project (ready-made components, naming nets from outside, `--no-keep-net-names`, offline builds, part creation and its rate limit, traps) is written in
`../board/NOTES.md`; read it before changing a module. The seeded copy was pruned to this pointer. SPEC.md lives in `../board/SPEC.md` ("Three boards", "The pack's harness").

Specific to this board:
- Every part is in `parts/` (made with `ato --non-interactive create part`, or hand-made in `parts/parts.ato` from stock KiCad footprints): the build needs no network (tested with a closed proxy).
- `main.ato` names every net by path (`prot.n3` is `PROT_VC3` and so on); the protector module sets none.
- `ato build` keeps the Edge.Cuts drawings and footprint positions, but resets the pad Value texts, the hole locks and the auxiliary origin (tested): run `outline_rect.py` after every build.
- `outline_rect.py` writes its drawings' UUIDs into title-block comment 9 (as `../outline.py` does); its file differs by UUIDs between runs, not by geometry.
- Fuse: `parts/Littelfuse_0451015_MRL` was made with `ato create part -s "Littelfuse:0451015.MRL" -a` (found at the first try, supplier number C44480; footprint FUSE-SMD_L6.1-W2.6, the one the main board's 5 A fuse uses).
- Wire pads: `WirePad18AWG` and `WirePadSense` in `parts/parts.ato` (designator prefix W, so `place_new.py` counts W as connector-like in its report).
- The only stock footprints copied: MountingHole_3.2mm_M3, TestPoint_Pad_1.5x1.5mm, SolderWire-1sqmm_1x01_D1.4mm_OD2.7mm, SolderWire-0.15sqmm_1x01_D0.5mm_OD1.5mm (unchanged, from KiCad 9's libraries, CC-BY-SA 4.0 with the KiCad exception; see `parts/README.md`).
