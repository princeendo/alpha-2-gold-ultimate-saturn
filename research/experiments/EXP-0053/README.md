# EXP-0053 — Room for a Cammy ending (CAM-006 draft plan, Task 1)

Task: CAM-006
Status: DONE
Confidence: SUPPORTED (sampled, stock, no cart; no image byte changed)

Plan: [CAM-006 draft](../../../docs/superpowers/plans/2026-12-10-cam-006-cammy-ending.md), Task 1 (research only, runs before approval).

## Observation and hypothesis

A Cammy ending needs room for the five tables one entry longer (route A,
about 560 bytes) or branch code (route B), plus a 31st routine, message and
layout records (EXP-0052). Hypothesis: `ENDING.Z` has no internal free
space, but the RAM after its load end (`0x06080458`) is not used while the
ending and credits run, so the new data can be appended to `ENDING.Z`.

## Controlled change and prediction

No change. A static scan of stock `ENDING.Z` for fill runs, a static search
for callers of the second sound reader `0x0602FC66`, and a replay of the stock
Bison clear checkpoint that samples `0x06080458..0x060FFFFF` every 300 frames.

## Inputs, tool versions, and configuration

As EXP-0052: stock `0.BIN` `01f65b36…64537d` and `ENDING.Z` `ed33b131…1a1b20`
from `build/EXP-0041/files/` (443 files), checkpoint `clear-s155.mc0`
`9d71f5ad…3d4816`, Mednafen 1.32.1 agent build via `EXP-0025/launch.sh`
(isolated `gold-us` profile, dummy SDL drivers, `-sound.volume 0`, no cart).
[stable_ram.py](stable_ram.py) `894363ba…491a`.

## Observed result and evidence

- `ENDING.Z` (107,608 bytes) ends at `0x06080458` and holds no run of `00`
  or `FF` of 64 bytes or more. There is no fill to reuse inside the file.
- No stock file holds a literal, `bra` or `bsr` to `0x0602FC66` (the
  function holding the second sound read `0602FC70`). The only byte matches
  are inside three `.MUS` files. With EXP-0052's trace, where it never ran,
  it is probably unreached; a computed call is not ruled out.
- From the first sample (frame 300 after the checkpoint, after the pack
  loads at 270) to frame 9,905 (main state `0001 0005 0004 0001`, credits),
  `0x0608048C..0x060FEA87` (516,740 bytes) never changed. Run to frame 16,206
  (main `0004 …`, past the ranking), only `0x0609E880..0x060FEA87` (387,712
  bytes) stayed unchanged: something after the credits writes the lower part.

| File (`local/evidence/EXP-0053/bison-none/`) | Bytes | SHA-256 |
| --- | ---: | --- |
| `stable-9900.txt` | 259 | `1a02865f1eb520bb6c848d5cf0065ceb3108a461130bcffbfebed4b217a5c784` |
| `stable-16200.txt` | 367 | `b0678f2e13c8e9e9be2daca66553d75797bd40e999c61921b3bb5567327869dd` |

## Conclusion and uncertainty

Supported: data appended to `ENDING.Z` would load into RAM that the stock
ending and credits leave unchanged, and that only later states overwrite,
so either route can keep its tables and code in an extended `ENDING.Z`.

Not established: whether the leftover contents of that RAM are read during
the ending or credits (unchanged is not unread; needs a read watch); the
largest `ENDING.Z` the loader accepts; a Cammy clear and a 4 MiB run; the
callees of Bison's steps and the placement-table grammar (Task 1's other
items). Samples every 300 frames can miss a write that is later restored.

## Task 1, second part: how Bison's ending draws (same checkpoint)

Scripts in this folder, all run on `clear-s155.mc0` in the same quiet
profile: [load_order.py](load_order.py), [picture_objects.py](picture_objects.py),
[vdp2_scenes.py](vdp2_scenes.py), [layout.py](layout.py), [plane.py](plane.py).

- Load order (`local/evidence/EXP-0053/load-order/load-order.txt`
  `0dc0b6aa…`): `ENDING.Z`'s head is in RAM at checkpoint +82 frames, its tail
  at +103, and the pack loader `0x0600E430` first runs at +104. Tables
  appended to `ENDING.Z` are in RAM before anything reads them.
- Bison's routine `0x060699CC..0x06069CDC` is a step machine through
  `0x06079FA8` (2 steps) and `0x06079FB0` (7 sub-steps). Each scene calls
  `0x0603015C(r4 = message list 0x06079F30, r5 = timing lists 0x06079F9C,
  r6 = scene)`. A message is 20 bytes: a line count (`01`/`02`), a zero word
  and three pointers to 36-character lines ending `00 FF FF FF`. The timing
  lists hold 3, 6 and 5 entries of `0x00C0` frames; `FFFF` ends scenes 1 and
  2 and `8000` the last. The routine refers to data only through these four
  literals; its branches are PC-relative.
- The pictures: scene 2's lab and the picture under scenes 1 and 3's sprites
  are VDP2 NBG0 (16x16 characters, 16 colours, map `0x18` = VRAM `0x18000`,
  pack chunk 2 offset `0x10000`), seen through the window at screen
  (80..271, 24..135). Scene 2 shows plane (96..287, 32..143); scenes 1 and 3
  show (96..287, 288..399), changed by the scroll writes to the register
  shadow `0x060539C0` (+0x70/+0x74/+0x80/+0x84). [plane.py](plane.py)
  reproduces the scene-2 screen from VRAM and the CRAM shadow `0x06053C0C`
  (mean error 3.0 of 255).
- Palette banks: `0x00`–`0x1F` of the colour chunk are identical in all 18
  packs. Bison's NBG0 uses `0x20`–`0x2F`, NBG1 `0x40`–`0x42`, NBG2 0 and 1,
  sprites `0x60`–`0x7F`.
- Sprite layout records (D-056 grammar): the placement rule is "previous
  tile's x + dx" per row (`cmd & 0x400` = next row, `(cmd & 0xFF) + 1`
  tiles), which matches record `0x000` 71/71. [layout.py](layout.py) encodes
  and decodes it.

These findings set the CAM-006 design carried out in EXP-0054: draw all three
panels in the NBG0 plane where the scenes already look, and blank Bison's
sprite tiles.

## Reproduction

```sh
exp=research/experiments/EXP-0053
run="$PWD/local/evidence/EXP-0053/bison-none"
mkdir -p "$run" && cp local/evidence/EXP-0039/bison-none/clear-s155.mc0 "$run/"
bash research/experiments/EXP-0025/launch.sh "$run" \
  "$PWD/local/disc_images/saturn_gold_us/Street Fighter Collection (USA) (Disc 2).cue"
./invenv.sh python -B "$exp/stable_ram.py" "$run" clear-s155.mc0 9900 300 > "$run/stable-9900.txt"
kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")"
# Relaunch, then the same with 16200 for stable-16200.txt.
```
