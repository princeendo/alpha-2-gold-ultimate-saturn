# EXP-0053 — Room for a Cammy ending (CAM-006 draft plan, Task 1)

Task: CAM-006
Status: IN_PROGRESS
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
