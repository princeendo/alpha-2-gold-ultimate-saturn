# EXP-0106 — Start on Bison's square, and time to read Cammy's ending

Tasks: CAM-039, CAM-040, CAM-025
Status: DONE (in the default build; in no release)
Confidence: CONFIRMED in Mednafen for the checks below. The changes have not run on a
console.

## Reports

Colin, on a physical Saturn with the 0.6.0 test disc (2026-12-24):

- Start on Bison's square gives classic Bison, Cammy and classic Cammy, but further
  presses show several Bisons before Cammy comes back.
- Cammy's ending and its classic colours work, but the messages go by too quickly.

## Start on Bison's square (CAM-039)

**Cause.** The select screen counts presses from 0 to 5 and has a grid of fighters for
each count ([EXP-0047](../EXP-0047/README.md)). Bison's square has four forms, so counts
4 and 5 show Bison and classic Bison again, and count 0 then shows them a second time.
EXP-0047 had noted this break at the wrap. EXP-0062 looked for stale colours and did not
find any, because there are none: these are the two Bisons' own colours.

| Press | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|---|
| Before | `0A` | `18` | `1E` | classic | `0A` | `18` | `0A` | `18` | | |
| After | `0A` | `18` | `1E` | classic | `0A` | `18` | `1E` | classic | `0A` | `18` |

**Change.** [start_cycle.py](start_cycle.py): a press while the side is on classic Cammy
(slot `+0x11F`) sets the count to 0. No other square sets that mark, so the squares with
six forms keep them. `SELECT.Z` has the count step twice.

| Place | Stock | New |
|---|---|---|
| `0x060683CA`, 38 bytes | `8554 934D 600D …` | `8458 C808 8D0C …` |
| `0x0606B3D6`, 38 bytes | `8554 9328 600D …` | `8458 C808 8D0C …` |
| `0x0606846A`, `0x0606B42C` | `0800` (Start, used only here) | `011F` |

## Cammy's ending (CAM-040)

Each message stayed for 192 frames (3.2 seconds), Bison's own pace. It is now 352 frames
(5.9 seconds): `TIMING` in [ending.py](../EXP-0054/ending.py). The twelve messages take
32 seconds longer. Other endings are unchanged.

## Result

Mednafen, 4 MiB, `-sound.volume 0`. Images are EXP-0105's builds, with Dramatic Battle.

| Check | Run | Result |
|---|---|---|
| Arcade, P1, before | `y1` | The order in the table's first row |
| Arcade, P1, after, 9 presses | `y2` | The second row; portrait, figure and name match each form |
| Dramatic Battle's partner pick, after | `y5` | The same |
| Survival and Akuma Mode, after | `y6`, `y7` | Bison and classic Bison only, as before |
| Training, after | `yt` | The same as in Arcade |
| Classic Cammy's ending, last fight assisted | `en9` | The six messages followed on pictures stay 330 to 390 frames (one picture a second); then credits, ranking and title |

`--start-cycle off --ending-pace stock` still gives 0.3.0 (`2fdc8f13…4bf8c7`) and 0.4.0
(`d1b778ab…15078`) byte for byte.

## Not covered

A physical Saturn; P2's select screen; no cartridge and 1 MiB. Versus is unchanged: it
has its own list.

## Reproduction

```sh
python -B -m research.experiments.EXP-0106.start_cycle   # prints the new code
```

Build with `research.experiments.EXP-0027.build_combined`; both changes are on by default.
[evidence.tsv](evidence.tsv) lists the pictures. They stay local.
