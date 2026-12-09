# EXP-0051 — Classic Cammy's beret overlay (CAM-017)

Task: CAM-017
Status: IN_PROGRESS
Confidence: SUPPORTED (Task 1 facts; no image byte changed yet)

Plan: [CAM-017 beret sprite](../../../docs/superpowers/plans/2026-12-09-cam-017-beret-sprite.md).

## Observation and hypothesis

Colin chose the extra beret sprite in bank `510` (EXP-0050). Hypothesis: for
each stock part with beret pixels, a classic object can draw one extra part
(same command, colour bank `510`, a beret-only cell) without changing Alpha
Cammy or any other object.

## Inputs, tool versions, and configuration

- Image: CAM-015 default build `build/EXP-0048/image` (Track 1
  `d6cc93eb0a3f187080895f927b58b375e30006f6e0c716b7e4d985814bab658c`); its
  `0.BIN` (`f0756dd7…01c5`) and `PL1E_CHA.BIN` (404,000 bytes) as in EXP-0049.
- Arcade runs: EXP-0043 image and checkpoints, as EXP-0050.
- Mednafen 1.32.1 agent build via EXP-0028 `launch.sh` (`-sound.volume 0`).
- NWD (read-only): `tools/sh2/disasm.py`, `tools/memory/mcs_extract.py`.
- Tools here: `trace_pcs.py` (PC/read/write breakpoint log per frame, with
  the ASCII name at R4), `state_mem.py` (big-endian RAM/VRAM from a state),
  `facts.py` (the constants below). EXP-0050 `watch_banks.py` gained
  `w:A-B` write-watch ranges.

## Task 1: draw-path and memory facts

Commands (one run directory per state, as EXP-0050):

```bash
./invenv.sh python -B research/experiments/EXP-0051/trace_pcs.py RUN P-jump.mc0 40 pc 06013B4A 06011D64 06011A6A 060120A4
./invenv.sh python -B research/experiments/EXP-0051/trace_pcs.py RUN P-S.mc0 30 pc 06011A6A 06011B9E 06011D64 06011E9C
./invenv.sh python -B research/experiments/EXP-0050/watch_banks.py RUN fight1-active 32000 510 w:002F714A-002FF9FF
```

1. **Parts.** `0x06011050` (r4 = object) calls the part loop `0x0601193C`.
   All nine Training poses use only its variant C (cell read `0x06011D64`,
   108–222 hits per 30 frames; the other three variants: none). Per part it
   writes a 32-byte command at `r12`: CTRL (flips from `r8 >> 10 & 0x30`),
   PMOD `r10`, COLR `@(32,r15)`, SRCA = slot table `0x0606325C`[`@(28,r15)`++]
   × 16 + `@(16,r15)`, SIZE `0210`, XY, `FFFF`; then at `0x06011E6A` it
   appends `r8` (cell & `0x3FFF`) to the decode list `@(20,r15)` at index
   `@(24,r15)`++, and `r8`++ for the next cell of the run. The object is the
   caller's `r11`, saved at `r15 + 68`.
2. **Order and decode.** In a frame the part loop runs first; the decoder
   `0x06013B4A` (R4 CHA base, R5 offset table, R6 list, R7 count) runs after
   it, called through the literal `0x06010FBC`, only when the frame's cells
   are not already in VRAM (60 idle frames: no call; jump and spiral: about
   one frame in three). It writes 128 bytes per listed cell from
   `0x06005000`; `0x060134F4` then moves them to VRAM by slot. The writes
   first seen at `0x060008F0` were the interrupt dispatcher's stack.
3. **Slots and commands.** The slot table has 104 entries (blocks of eight);
   no frame needs more than 64 parts even with overlays (at most 5 beret
   cells in a frame). Commands go to `0x06056038` (count `0x06056034`, each
   object adds its part count first), DMA'd to VDP1 `0x25C00000` as
   count × 32 bytes with no limit check; the buffer runs to the decode list
   at `0x0605E074` (1,025 commands).
4. **Colour.** `0x0601B500` loads a 16-word palette into the shadow
   `0x06053C0C` and a second copy at `0x06054C0C`. No game code wrote bank
   `510` in any run, but in the `ram-*` runs its colour RAM changed at most
   opponent loads (DMA, never on screen). The beret words must be set at
   round init, after those loads.
5. **Blob home.** The planned fixed range `0x002F8000` (zero in 85 states)
   is rejected: P2 CHAs load verbatim at `0x00290B10` (30 states checked),
   and Gen's CHA (455,625 bytes) reaches `0x002FFED9`. CD loads arrive by DMA,
   so the `ram-none`/`ram-4m` write watches (32,000 frames each, nine
   opponents including Gen, no writes) cannot clear it. WRAM-H has no span
   zero in all 793 states larger than 6,944 bytes. The masks and code
   therefore go at the end of `PL1E_CHA.BIN` (offset 404,000): they load with
   Cammy's CHA into her own slot (P1 `0x00200000`, room 188 KB; P2
   `0x00290B10`, room 51,920 bytes; a mirror match shares P1's copy). The
   per-side CHA bases are `0x0604F35C` (u32 P1, P2).
6. **Loader.** CHA loads call `0x0600BC00` through literal `0x0600DC90`
   (EXP-0019's animation wrapper, owned by that component; it acts on the
   return address `0x0600DC48`). With the blob in the CHA, no loader hook is
   needed.

## Gate (Task 1 Step 7): GO

Slots, VRAM, command space and a bank are available; the masks and code fit
in Cammy's CHA slot on either side; the hook sites are the variant C append
(`0x06011E6A`, 18 bytes), the decoder literal (`0x06010FBC`) and the
round-init hook (Task 3), with two 64-byte `0.BIN` caves for guard stubs.
The plan's Step 5 hand poke was folded into Task 4's RAM proof (ruling in
the plan ledger). Risks carried to Task 6: variant D (`0x06011E9C`) frames
would show a green beret; `CLDEMOW.Z` data (`0x002F6FF8`) overlaps the tail
of Cammy's P2 slot, so a demo or winner screen could overwrite the masks
of a P2 Cammy.

Evidence: `local/evidence/EXP-0051/` (`trace-*`, `ram-*`).

## Task 2: beret masks

```bash
./invenv.sh python -B research/experiments/EXP-0051/beret_masks.py build/EXP-0048/image-files build/EXP-0051/masks
```

325 frames, 459 masked cells (of the 471 beret cells; 12 lose every pixel or
conflict), 12 conflicting cells as EXP-0049. `masks.bin` is 26,528 bytes
(5,920 u16 index entries, then 459 × 32-byte masks), SHA-256
`004db039b02ddbcfc1b0432ae5bbbd04b6ecf20f818163bbf9ad21a8533d44d2`.
`contact-R2.png` (2880 × 2992, SUIT body, masked pixels in R2) SHA-256
`c610f9f0ce74aa7afc6e0381183a5311e63e4f904b6ceaf453a45d392f03f696`.
Colin's review of the sheet is pending (Step 5); a few frames show a small
red patch at the hip to check.

## Task 3: the arcade suit and bank `510`

The PLAYER.Z round-init cave (EXP-0047 H4) had no free bytes, so its G2 copy
became a call to a new hook, H2b, in the 64 zero bytes of `0.BIN` at
`0x06049F6C` (`design_hooks.suit_cave`). For a classic object, H2b writes
SUIT (`C735 B2B1 A22C 9188 8108`) into that side's save buffer, colours 8–C.
It also writes R2 (`801F 801A 8015 8010 800A`) to bank `510`, colours 8–C,
in both the shadow (`0x0605463C`) and the second copy (`0x0605563C`). It
keeps r1, r2 and r14. `design_hooks.py` checks every hook's stock bytes
against the default image; its branch and literal scan is unchanged.
The hook list is now 14 hooks, 387 bytes, 347 of them changed.
