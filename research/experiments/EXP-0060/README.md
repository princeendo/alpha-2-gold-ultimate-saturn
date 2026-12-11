# EXP-0060 — Classic Cammy's red beret in the timer portrait (CAM-020)

Task: CAM-020
Status: DONE (Task 1 observation; Task 2 option A built and accepted)
Confidence: CONFIRMED in Mednafen 1.32.1 (no cart and 4 MiB); no physical
Saturn run

Plan: [CAM023-TEST hardware plan, CAM-020](../../../docs/superpowers/plans/2026-12-11-cam023-hardware.md#cam-020--timer-portrait).

## Observation and hypothesis

EXP-0055 and D-074: in the fight HUD, the portrait next to the timer shows
classic Cammy with a green suit and a green beret. Hypothesis (from
EXP-0059): the portrait might reuse her frame data and EXP-0051's overlay.
It does not: it is a separate image in her fight bank.

## Inputs, tool versions, and configuration

EXP-0054 default image (Track 1 `e946180b…ff00`), Mednafen 1.32.1 agent
build through `EXP-0025/launch.sh` (isolated `gold-us` profile, dummy SDL,
`-sound.volume 0`), no cart. Checkpoints: EXP-0055 `fight1-active.mc0`,
classic `b61f9afd…555b9fbf` (vs Zangief) and plain Cammy
`edb8b733…d96d7d52` (vs Ken). Dumps from the classic state:
`classic/vdp1vram.bin` `78307580…169d98bc`, `classic/workramh.bin`
`1be1d984…2d007692` (taken by the session's inline equivalent of
[hud_dump.py](hud_dump.py); a rerun dumps a different frame of the same
fight, as same-process loads drift, EXP-0059). [hud_mock.py](hud_mock.py)
`5419cf0e…90b74804`.

## Observed result

- **Commands** (one frame, parts with y < 60): the P1 face is one 48×33
  normal sprite, COLR `0x1700` (bank `0x70`), SRCA `0x85ED` (VRAM
  `0x42F68`), at VDP1 (128, 0), plus a 16×8 chin piece (SRCA `0x8650`,
  (160, 33)). P2's face is COLR `0x16B0`, SRCA `0x868D`, at (176, 0),
  flipped (CMDCTRL `0x0010`). Classic and plain Cammy runs give the same
  HUD command list (`hud-pair.png` `bba9c248…3b66736f`).
- **Bank.** Bank `0x70` is also P1's fight sprite bank (P1 parts COLR
  `0x3700`; overlays `0x3510`), so the face takes classic's SUIT greens on
  8–C, beret and eyes included.
- **Emitter.** A write watch on the face command's COLR in the work-RAM
  command list fires in `0.BIN` `0x06010AD0`, a generic "one sprite
  command" routine (`0x06010AB0`: r4 CMDCTRL, r5 COLR, r6 SRCA, r7 size,
  x and y on the stack), called from the HUD block `0x060106F2..0x060107FE`
  (PR `0x0601073A`). Every value there is a constant: P1 COLR literal
  `0x1700` at `0x06010798`, SRCA `0x000085ED` at `0x060107DC`, size
  `0x0621` at `0x0601079A`, x `0x0080`; P2 COLR = P1 − `0x50`.
- **Pixels** (`vdp1vram.bin`): the face uses indices 1–6, 8–C and F
  (7, D and E unused). The beret is every 8–C pixel in rows 2–11 (top
  right, columns 23–41). Rows 12–32 hold her eyes and collar, also 8–C.
  Rows 0–11 hold no 8–C pixel other than the beret.
- **Pixel source.** The faces are built in VRAM from 8-pixel tiles by
  `0x06010B24` (called from `0x060267BA`: tile list `0x0604C63C`, tile
  data `0x06070C00`, destination VRAM), when the fighters load. The
  uncompressed face is not in work RAM, and no disc file holds it raw.
  A `bp write` on VDP1 VRAM fires only on the `0x05C…` mirror.

## Options (offline mock-ups, `hud-mock.png` `f2944744…34c07d64`)

`hud_mock.py` redraws the face from the dumped pixels and the dumped
shadow banks over the classic screenshot (placement VDP1 (128, 0) →
screenshot (128, 8)). Left to right: stock, A, B.

- **A, split by rows (keeps the stock pixels and R2 shading).** Draw rows
  0–11 (SRCA `0x85ED`, size `0x060C`) in a bank holding bank `0x70`'s
  colours with R2 on 8–C, and rows 12–32 (SRCA `0x8611`, size `0x0615`,
  y 12) in bank `0x70`. Only the beret changes. Needs, per side, a classic
  test and one more sprite command in the HUD block, and a bank filled
  each round. Bank `0x51` already holds R2 on 8–C for classic. Its other
  indices could be copied from the classic side's palette where H2b writes
  R2 at round init. A classic mirror match would share one bank between
  the two faces unless a second free bank (EXP-0050: `0x1E`, `0x4F`,
  `0x5F`) is filled for P2.
- **B, repaint the beret in a classic-only face.** Beret pixels 8–A →
  index D (`0x815E`, the gauntlet red), B–C → index 7 (`0x808A`), all in
  bank `0x70`. Flat two-tone and more orange than R2. It needs a
  classic-only tile list and tiles and a hook in the face builder, and it
  repaints stock art, which Colin ruled out for the fight sprite (CAM-017).

**Space.** Both need new resident code. `0.BIN` has 12 free bytes
(`0x0600BC74..BC7F`). EXP-0051's B2 cave is full after EXP-0059, and H2b's
cave has 4 bytes. Option A would need room from compacting the HUD block
in place (compiler code with spare moves) or from a grown overlay whose
tail is proven free in fights, as `SELECT.Z` was for the select screen
(EXP-0056). Neither has been checked.

## Task 2: option A (Colin's choice, 2026-12-11)

### Change

[hud_beret.py](hud_beret.py) `a85dc07d…e39073c5` rewrites the HUD block in
`0.BIN` (216 bytes in three ranges, stock bytes pinned by SHA-256
`c5987f4a…d566079a2`):

- **A `0x060106F2..0x0601078B`:** the eight HUD sprites, same values and
  order, from an 8-byte-per-sprite table (`y << 8 | x`, COLR, SRCA, size;
  CMDCTRL = `x & 0x10`), then `r13 = 0x1690` and `bra 0x06010800` as stock.
  After each face (size `0x0621`) the loop calls the hook.
- **Hook:** side = CMDCTRL (0 / `0x10`); if the classic mark
  `0x0604F6A3` + side × `0x400` is 1, it writes the side's 16-entry VDP1
  look-up table at `0x432C0` + side × 32 (COLR + i, but `0x1518..0x151C`
  for 8–C: bank `0x51`, R2) and enters the emitter at `0x06010ABE` (after
  its PMOD load) with PMOD `0x0088` (look-up-table mode), COLR = table / 8
  (`0x8658`, P2 `0x865C`) and size `0x060C`, reusing the face's SRCA, x, y
  and flip. The extra sprite draws rows 0–11 right after the face, so the
  timer digits stay on top. Room came from the stock calls' spare moves.
- **B `0x0601078E..0x0601079F`:** A's literals (the stock `0x1690` and
  `0x0621` words stay where they were) and the hook's `rts`.
- **C `0x060107D4..0x060107FF`:** the table fill and the emitter entry
  (formerly literals and the eighth call). Outside code still reads
  `0x0601078C` and `0x060107A4..0x060107D0`, which stay; no outside branch
  enters the ranges (static scan of every PC-relative load and branch).

The table area `0x432C0..0x432FF` was zero in the fight dumps and is read
by no fight sprite. The fighter loader may write it at fight load; the hook
rewrites it every frame. The palette is untouched: the table holds palette
codes, so the face's other colours still follow her bank.

### RAM proof (fresh process per pass, [hud_probe.py](hud_probe.py) `8acae2e2…d9b93469`)

The three blocks poked into work RAM, 3 frames advanced:

| Checkpoint | Command list vs stock | Screenshot vs stock |
| --- | --- | --- |
| classic P1 vs Zangief (`fight1-active`) | one new sprite after P1's face (PMOD `0x0088`, COLR `0x8658`, 48×12) | 58 px, all in the beret (155,10)–(167,18) |
| plain Cammy vs Ken | identical | identical |
| classic mirror (EXP-0051 `mirror-none-pf/M-M-live.mc0` `c96d00ef…7cf46493`) | one new sprite after each face (P2 flipped, `0x865C`) | both berets red, suits green |

Logs `classic/probe-new.log` `46cd58e3…b7a3ae08`, `mirror/probe-new.log`
`81a71367…6742f1c6`; sheets `probe-sheet.png` `4007e0d9…3dc2ace0`,
`mirror-sheet.png` `978c2824…25fbc2bf`.

### Build

```sh
./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 --with pillow==13.0.0 python -B \
  -m research.experiments.EXP-0027.build_combined local/disc_images/saturn_gold_us \
  build/EXP-0060/image local/evidence/EXP-0003/track1-files.json \
  local/evidence/EXP-0005/final-isolated/run.wav \
  local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin > $ev/build-image.log
# control: build/EXP-0060/control ... --hud-beret off > $ev/build-control.log
```

- Image: Track 1 `a53d52e913d3a405f6f7cbe268846287e778d2bffaf1f5ccfef000f07186f1b3`.
- Control (`--hud-beret off`): `3db2328e…2ce4`, the EXP-0059 image, so
  EXP-0059's acceptance runs are this control's runs.
- They differ in sector 46 only: 208 user-data bytes plus EDC/ECC.
  `build_combined.py` `8e9fbdab…5f85b47c` (`--hud-beret`, default on with
  the select cue, so with classic Cammy).

### Acceptance ([hud_shots.py](hud_shots.py) `0a9dc328…3d53cced`)

`cammy_checks.sh` on the image, one Arcade run each to the ending
(`2.1.0.0` at frames 42,793, 42,788 and 42,714; exit 0, no exceptions).
Pure-red pixels (R2, green = blue = 0) in P1's beret box on every fight
shot (`hud-shots.log` `d5f58abd…a63ebb64`, `hud-sheet.png`
`847fec09…aacbda13`):

| Run | Fight shots | With red | Shots without red |
| --- | --- | --- | --- |
| classic, no cart | 228 | 201 (max 75) | 27: the navy round-setup screen `1.2.2.0` without the HUD, and state-change shots |
| classic, 4 MiB | 232 | 206 (max 58) | 26: the same |
| plain Cammy, no cart | 232 | 0 | blue beret |
| control (EXP-0059 runs), classic none / 4 MiB / plain | 239 / 233 / 232 | 0 | green, green, blue |

Every opponent and round change in the runs keeps the red beret. Unit
tests: 584 passed.

## Conclusion and uncertainty

The timer portrait is a separate 48×33 HUD image in her fight bank, and
its beret shares indices 8–C with her eyes and collar, but only the beret
uses them in rows 0–11. Drawing those rows again through a look-up table
that sends 8–C to the R2 bank gives classic Cammy a red beret in the
portrait on both sides without touching stock pixels, palettes, Alpha
Cammy or other fighters. Confirmed in Mednafen for Arcade P1 (no cart and
4 MiB) and, by RAM proof, the classic mirror match. Not checked: Training
and Versus runs of the built image (same HUD block), P2-only classic in a
built run, 1 MiB and other carts, and a physical Saturn.

## Reproduction

```sh
ev=$PWD/local/evidence/EXP-0060
cue="$PWD/build/EXP-0054/image/Street Fighter Collection (USA) (Disc 2).cue"
cp local/evidence/EXP-0055/classic-none/fight1-active.mc0 $ev/classic/
bash research/experiments/EXP-0025/launch.sh $ev/classic "$cue"
./invenv.sh python -B research/experiments/EXP-0060/hud_dump.py $ev/classic > $ev/classic/hud.log
./invenv.sh --with pillow==13.0.0 python -B research/experiments/EXP-0060/hud_mock.py $ev/classic $ev/hud-mock.png
# Task 2 RAM proof: one fresh launch.sh process per pass (classic, cammy,
# mirror with M-M-live.mc0), mode stock then new:
./invenv.sh python -B research/experiments/EXP-0060/hud_probe.py $ev/classic fight1-active.mc0 probe-new new 3
# Acceptance after the build above:
c=research/experiments/EXP-0027/cammy_checks.sh
img="$PWD/build/EXP-0060/image/Street Fighter Collection (USA) (Disc 2).cue"
bash $c "$img" $ev/checks none classic > $ev/checks/classic-none.log 2>&1
bash $c "$img" $ev/checks extram4 classic > $ev/checks/classic-4m.log 2>&1
bash $c "$img" $ev/checks none cammy > $ev/checks/cammy-none.log 2>&1
./invenv.sh --with pillow==13.0.0 python -B research/experiments/EXP-0060/hud_shots.py \
  $ev/hud-sheet.png $ev/checks/classic-none-clear $ev/checks/classic-none.log \
  $ev/checks/classic-extram4-clear $ev/checks/classic-4m.log \
  $ev/checks/cammy-none-clear $ev/checks/cammy-none.log > $ev/hud-shots.log
```
