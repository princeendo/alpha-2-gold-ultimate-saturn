# EXP-0060 — Classic Cammy's red beret in the timer portrait (CAM-020)

Task: CAM-020
Status: IN_PROGRESS (investigation done; the build waits on Colin's choice)
Confidence: SUPPORTED (Mednafen observation and offline mock-ups; no image
byte changed)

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

## Conclusion and uncertainty

The timer portrait cannot be fixed by EXP-0059's dispatcher change: it is
a separate 48×33 image in her fight bank, built from HUD tiles, and its
beret shares indices 8–C with her eyes and collar. The beret is confined
to rows 0–11, so a row split (A) can recolour only the beret without
touching stock pixels. Waiting on Colin's choice between A and B, and on
finding code space. Not checked: P2's face rows (flipped, assumed the same
rows), Training and Versus HUDs, 4 MiB.

## Reproduction

```sh
ev=$PWD/local/evidence/EXP-0060
cue="$PWD/build/EXP-0054/image/Street Fighter Collection (USA) (Disc 2).cue"
cp local/evidence/EXP-0055/classic-none/fight1-active.mc0 $ev/classic/
bash research/experiments/EXP-0025/launch.sh $ev/classic "$cue"
./invenv.sh python -B research/experiments/EXP-0060/hud_dump.py $ev/classic > $ev/classic/hud.log
./invenv.sh --with pillow==13.0.0 python -B research/experiments/EXP-0060/hud_mock.py $ev/classic $ev/hud-mock.png
```
