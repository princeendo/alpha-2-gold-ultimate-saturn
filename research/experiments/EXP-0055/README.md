# EXP-0055 — Reproduce the classic Cammy play reports (CAM-018, CAM-019, CAM-020)

Task: CAM-018, CAM-019, CAM-020
Status: DONE (reproduction); CAM-018 trace added 2026-12-10
Confidence: VERIFIED in Mednafen (observation only; no image byte changed)

## Observation and hypothesis

Colin reported from play on 2026-12-10 (TASKS.md): the third Start press
on the Bison cell (classic Cammy) changes nothing on the select screen
(CAM-018); her beret is not red on the next-opponent map (CAM-019) or in
the portrait next to the round timer (CAM-020). Hypothesis: all three
reproduce in Mednafen on the default image, with regular Cammy unchanged.

## Change and configuration

No image change. Harness only: `EXP-0025/arcade_run.py select classic`
presses Start three times on the Bison cell (CAM-015's classic mark `9E`)
and every `select` now saves `press-N.png` after each press;
`EXP-0027/cammy_checks.sh` accepts `classic`.

Image: the EXP-0054 default build, Track 1 `e946180b…ff00`. Mednafen 1.32.1
agent build through `EXP-0025/launch.sh` (isolated `gold-us` profile, dummy
SDL drivers, `-sound.volume 0`), no cart. `arcade_run.py` `322873c1…abd0`,
`cammy_checks.sh` `76bc512b…04e9`.

## Observed result

| Screen | Classic Cammy | Regular Cammy (control) |
| --- | --- | --- |
| Select, after her last press (`press-3.png` `d0fbc8d1…4982`; control `press-2.png` `20d9996c…7435`) | Same as regular: blue suit and beret on the large portrait and the small sprite. Of the 40 commonest colours in that region, 40 match the control and none is green. | Blue |
| Fight, HUD portrait by the timer (`fight1-active.png` `6b4ba9fa…c435`; control `fe0c7c58…c435`) | Green suit, **green** beret | Blue suit, blue beret |
| Next-opponent map (`first-015.png` `8cddd78e…c67f`; control `first-014.png` `96a1fabf…161d`) | Green suit, **green** beret | Blue suit, blue beret |
| Fight sprite | Green suit (red beret as in EXP-0051) | Blue |

Both runs selected ID `1E` (`0x0604F626`) and won the first match (logs
`classic-first.log` `d3229665…d0b6`, `cammy-first.log` `e00a0a6e…b417`).
The classic run's course differs (`48` against `00`), as CAM-015 expects.
Side by side: `compare.png` `f6e6650c…787d`, zoomed `zoom.png`
`256d6b0f…9911` (all under `local/evidence/EXP-0055/`).

## Conclusion and uncertainty

All three reports reproduce. The select screen does not react to the classic
mark at all. The map figure and the HUD portrait take classic Cammy's suit
colours but not the red beret: consistent with D-067 (beret and suit share
colour indices 8–C) and D-068 (the red beret is an extra part drawn only for
fight sprites). Not checked: 4 MiB, P2, the WINNER and continue screens, and
which code draws the map figure and HUD portrait.

## CAM-018 trace: why the select screen ignores the third press

[select_probe.py](select_probe.py) (`2ae5562d…e54f`; `groups` mode added later) replays the classic
run's `roster.mc0` on the same image, moves to the Bison cell and presses
Start three times.

- **Where the portrait colours come from.** A write watch on the two copies
  of Cammy's select colours in work RAM (`0x0605484C`, `0x0605584C`; found
  by searching RAM for her 96 roster bytes) fires only in the `SELECT.Z`
  copy loop `0x06069DE0..0x06069DF4` (PR `0x06069C32`), on press 1 (ID `18`)
  and press 2 (ID `1E`), never on press 3 (`watch-write.log`
  `28fc1c68…b9b9`). The loop is `0x06069D8C`: it copies 48 words from VDP2
  VRAM `0x25E73680` plus an offset from the 12-byte per-ID record at
  `0x0604F02C` (indexed by the colour choice at `+0xCC`) into the CRAM
  shadow buffers at `0x06053C0C + 0xC00` and `0x06054C0C + 0xC00`.
- **Why press 3 changes nothing.** Its caller `0x06069C18` runs the copy
  only when the cell byte at `+0x48` differs from the one stored at `+3`.
  The chooser maps the classic mark `9E` back to `1E` (CAM-015 H1b), so the
  third press leaves the byte unchanged and no copy runs, although the mark
  `0x0604F6A3` becomes 1. EXP-0046's ID ≥ `0x18` palette table
  `0x0604F1AC` and the select records `0x060477FC` are not read on the
  select screen at all (`watch-read.log` `036f5be4…260c`).
- **Stock does give alternates a cue.** Bison's ID `18` gets a different
  portrait (grey suit) on the same screen (`select-forms.png`).
- **A recolour is enough for the large portrait.** Swapping blue and green
  in the 19 blue-dominant colours of the 48 (indices 10–16, 25–31, 42–46)
  in both buffers turns the large portrait green on the next frame
  (`mock-before.png` `4d3fc3a5…ca59`, `mock-after.png` `832a037a…5fc8`,
  `mock.log` `176c350c…5603`). Her beret goes green with the sweater, and
  indices 42–46 include her eyes, so a real palette needs hand-picked
  entries. The small sprite beside the roster did not change: it takes its
  colours from elsewhere (traced below).
- **Portrait banks** (`groups` mode, `groups.png` `ec0000de…b313`): the 48
  words are CRAM banks `0x62`–`0x64` (shadow `+0xC40`). Bank `0x62`'s
  10–15 is the sweater, bank `0x63`'s 9–15 (48-index 25–31) is the beret
  **and** the collar cells round the tie, bank `0x63`'s 1–8 is the hair,
  bank `0x64`'s 10–14 the eyes. So beret and collar share colours, but by
  cell: a red portrait beret needs its cells pointed at a spare bank (a copy
  of `0x63` with 9–15 red), not a palette change alone.
- **Small sprite** (`watch-bank60.log` `fbfcb944…977e`): it uses CRAM bank
  `0x60` (P1). `SELECT.Z` `0x0606932E` copies 16 words from VDP2 VRAM
  `0x25E77340` + the per-ID u16 at `0x0604EFEC` + 160 × the colour choice
  (`+0xCC`) into both shadows and sets the upload flag `0x06053C07`; its
  caller `0x06069226` has the same cell-byte test, so press 3 skips it too.
  Painting each index red (`sprite-indices.png` `71004560…2f22`,
  `sprite-heads.png` `25416176…c67c`) shows her suit on 8–12 and the beret
  sharing those indices, as on the fight sprite (D-067). A red beret there
  needs extra sprite parts, as CAM-017 drew for fight objects.

Design consequence: a cue needs (1) a refresh on the press that sets the
mark, since the stock trigger only fires on a cell-byte change, and (2) a
classic colour set for the 48 words. Whether the small sprite changes too
and how the colours look are Colin's choice. Colin (2026-12-10): change
both the portrait and the small sprite, with green suit and red beret.

## Reproduction

```sh
ev=$PWD/local/evidence/EXP-0055
cue="$PWD/build/EXP-0054/image/Street Fighter Collection (USA) (Disc 2).cue"
for f in classic cammy; do
  run=$ev/$f-none
  bash research/experiments/EXP-0025/launch.sh $run "$cue"
  ./invenv.sh python -B research/experiments/EXP-0025/arcade_run.py $run select $f --unlock > $ev/$f-select.log
  ./invenv.sh python -B research/experiments/EXP-0026/observe.py $run first 5000 'load fight1-active' win > $ev/$f-first.log
  kill "$(cat $run/mednafen.pid)" "$(cat $run/fifo-holder.pid)"
done

# CAM-018 trace (needs roster.mc0 from the classic run above, copied into probe/)
run=$ev/probe; f=research/experiments/EXP-0055/select_probe.py
bash research/experiments/EXP-0025/launch.sh $run "$cue"
./invenv.sh python -B $f $run watch write 0605484C-0605484F 0605584C-0605584F > $run/watch-write.log
# relaunch between modes:
#   $f $run watch read 0604F1E0-0604F1EB 060477FC-0604787B > $run/watch-read.log
#   $f $run mock > $run/mock.log
#   $f $run groups 10 11 12 13 14 15 16 25-31 42-46 0-9 17-24 32-41 47
```
