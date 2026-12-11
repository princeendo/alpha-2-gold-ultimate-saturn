# EXP-0056 — Classic Cammy's select-screen cue (CAM-018)

Task: CAM-018
Status: IN_PROGRESS
Confidence: SUPPORTED (Task 1 facts; no image byte changed yet)

Plan: [CAM-018 select cue](../../../docs/superpowers/plans/2026-12-11-cam-018-select-cue.md).

## Observation and hypothesis

EXP-0055 found why the third Start press shows nothing: both select-screen
colour copies (`SELECT.Z` `0x06069D8C` for the portrait, `0x0606932E` for
the small sprite) run only when the cell byte changes, and classic's `9E`
maps back to `1E`. Colin (2026-12-10/11): on the classic press, both the
large portrait and the small sprite show classic Cammy: green suit, red
beret. Hypothesis: each image's beret parts can be pointed at a spare
colour bank by data (the part's palette field), so classic needs only
colour writes on the classic press, plus layout edits and, where a part
mixes beret and suit pixels, split cells.

## Task 1: how the select screen draws her (2026-12-11)

Inputs: the EXP-0054 default image (Track 1 `e946180b…ff00`), Mednafen
1.32.1 agent build via `EXP-0025/launch.sh` (quiet profile, no cart),
checkpoint `cammy-p2.mc0` (`a0268b8b…aca6`; Arcade roster, P1 on Cammy
after two presses, from EXP-0055 `select_probe.py`).
[select_draw.py](select_draw.py) `c16e9606…1fdd`.

- **Parts** (`commands.log` `a2c3190b…21f9`): all 16×16 4bpp normal
  sprites. Small sprite: bank `0x60`, 21 parts. Portrait: bank `0x62`
  41 parts, `0x63` 30 parts (hair, beret, collar), `0x64` 5 parts.
- **Rebuilt every frame.** The command list changes as the small sprite
  animates (8 distinct frames, 176 cells in 240 frames; `cells.log`
  `a2354077…b337`). A write watch on a part's colour word in the work-RAM
  command list fires in `0.BIN` `0x06011F4C` (PR `0x06011984`), the
  general object sprite builder. It computes each part's colour as the
  object's colour word (`+28`) + `0x600` + 16 × the part's 5-bit palette
  field (with an override from object bytes `+12`/`+13`, `0x06011F06`).
  So a part's bank is data.
- **Colour use** (`cells.log`): the small sprite uses all 16 indices; the
  portrait's bank `0x63` uses all 16. Neither has a spare index for a
  beret shade.
- **Which cells hold the beret** (`cellmap-*.png`; suit/beret indices red):
  portrait bank `0x63`: the top ten cells (`53400`–`53780`, `53080`,
  `53100`) hold only beret pixels in 9–15; the collar's 9–15 pixels are in
  other cells; cell `53200` has a few 9–15 pixels (not identified). Small
  sprite: the beret is in the top head cells, and cells round it also hold
  suit pixels (`cellmap-sprite-0.png` `fdafb100…b350`, `-1` `389ec3a5…4dd0`,
  portrait `95510ca0…77ef`).
- **Spare banks** (`free.log` `41c6c100…5490`; P1 only, one frame state):
  painting each bank red changes nothing for `0x40`–`0x5F`, `0x61`,
  `0x65`–`0x67` (P2's sprite and portrait banks), `0x7A`, `0x7C`, `0x7E`,
  `0x7F`. A part reaches bank (colour word / 16) + 0x60 + field, at most
  31 above its base, so the reachable spares are `0x7A`, `0x7C`, `0x7E`,
  `0x7F` unless the colour word changes. Not yet checked: P2 joined, the
  cursor flash, the random cell, other fighters' frames.

## Reproduction

```sh
ev=$PWD/local/evidence/EXP-0056
cue="$PWD/build/EXP-0054/image/Street Fighter Collection (USA) (Disc 2).cue"
f=research/experiments/EXP-0056/select_draw.py
for m in commands cells cellmap free; do
  bash research/experiments/EXP-0025/launch.sh $ev "$cue"
  ./invenv.sh --with pillow==13.0.0 python -B $f $ev $m > $ev/$m.log
  kill "$(cat $ev/mednafen.pid)" "$(cat $ev/fifo-holder.pid)"
done
```
