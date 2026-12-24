# EXP-0102 — A 0.5.0 test disc

Task: REL-006
Status: DONE (a test disc; no package)
Confidence: CONFIRMED in Mednafen for the checks below. Not run on a console.

## Question

Colin asked for a 0.5.0 test disc with the eight-fight Dramatic Battle
([EXP-0100](../EXP-0100/README.md)) and the partner pick
([EXP-0101](../EXP-0101/README.md)) turned on. Does the normal builder make it, and do
the other modes still work?

## Build

The builder's `--dramatic` takes a third value, `course`, for both. `on` still gives
0.4.0 and the default is still `off`. `RELEASE=0.5.0` in
[release.sh](../EXP-0036/release.sh) uses it, for the `build` stage only: there is no
patch, package or release record.

| Image | Track 1 SHA-256 |
|---|---|
| 0.5.0 test (482,811,504 bytes) | `44795c0e07c508b7b27635a9adb1885dfe8d9b4584cc74254c5d4cd130cf85ff` |
| `--dramatic on`, rebuilt as a check | `d1b778ab7b093dcd99ee566be905e88523f9db1c5cd7c4c897759f2b3b915078`, as 0.4.0 |

The first is byte for byte EXP-0101's build `h`, so that record's runs on `h` count here.
Three files differ from 0.4.0: `0.BIN`, `SELECT.Z` and `DRAMA.Z`.

## Checks

Mednafen 1.32.1 with `-sound.volume 0`. "Assisted" means the debugger lowered the
opponent's life.

| Check | No cart | 1 MiB | 4 MiB |
|---|---|---|---|
| Cammy selection in every mode, cold boot | pass | pass | pass |
| Arcade as P1, cold boot, assisted clear to the title, then 6,000 attract frames | Classic Cammy; stock Bison | not run | Cammy |
| Arcade as P2, past Dhalsim, Shin Akuma and Bison to the title | not run | not run | Classic Cammy |
| Cammy as P2 in Versus, then a mirror, to Quit | pass | not run | pass |
| Classic mirror, two rounds, Quit | pass | not run | pass |
| Gen Music, Zangief, Rose and Ryu routes | pass | not run | pass |
| Dramatic Battle's row is dimmed and the cursor passes over it | pass | pass | not applicable |
| Dramatic Battle from a cold boot: Adon with Cammy, first fight | not offered | not offered | pass |
| Its last fight won, then Arcade with Sakura in the same boot, two fights (`after`) | not offered | not offered | pass: one pick, no partner, Arcade's own course settings |

EXP-0101 has the mode's own runs on this Track 1: every partner, the continue and all
eight fights. No run logged an SH-2 exception. Both music routes match EXP-0097's logs but for frame numbers and life. The first
`routes-extram4` run stopped at
the wrong menu row, because it was started without `GOLD_UP=5`; the count above is the
second.

## Not covered

A physical Saturn. The checks of [EXP-0097](../EXP-0097/README.md#release-checks) that are
not in the table were not repeated.

## Reproduction

```sh
RELEASE=0.5.0 bash research/experiments/EXP-0036/release.sh build
export QA=EXP-0102 RELEASE=0.5.0
printf '%s\n' cammy-extram4 classic-none select-{none,extram1,extram4} \
  {p2,mirror}-{none,extram4} routes-none p2-classic-extram4 bison-none |
  xargs -P 3 -n 1 bash research/experiments/EXP-0084/qa.sh
GOLD_UP=5 bash research/experiments/EXP-0084/qa.sh routes-extram4
```

[evidence.tsv](evidence.tsv) lists the logs and pictures. They stay local.
