# EXP-0136 — Linn's build with every cartridge and in every mode

Task: LIN-010
Status: Mednafen part DONE; the physical Saturn is open
Confidence: CONFIRMED in Mednafen; not run on a console

## Question

Does the build with Linn leave the game as it was without her or without 4 MiB, and does she
hold up in every mode with it?

## Answer

In Mednafen, yes. The console run is Colin's: the disc is in `build/EXP-0136/SFA2G-LIN-010-R2/`
and the steps are in [sheet.md](sheet.md).

The options are in `build_combined.py`: `--linn {on,off}` (off by default), `--avsp-rom` and
`--linn-wav`. With `on` it stops if the ROM set, `--dramatic course` or `talk`, or
`--four-panels on` is missing. Every place she takes in a file is compared with the expected
bytes first, so a clash with another option stops the build.

## Result

Mednafen 1.32.1, image `EXP-0135/a9`, Track 1 `de139241…6cb4`. The test disc is
`EXP-0145/on`, `4ead0ebd…ab96`: 455 of the 457 files are the same, in the same places, and the
other two are Gen's theme, turned the right way round and checked in
[EXP-0145](../EXP-0145/README.md). The runs below were not repeated on it.

| Cartridge | Check | Result |
|---|---|---|
| none | 0 to 3 presses of Start on every square and Versus row | as in 0.7.9; no Linn |
| none | Arcade as Chun-Li, to the title | eight fights, her own talks and ending, no exception |
| 1 MiB | the same presses | as in 0.7.9; no Linn |
| 1 MiB | Arcade as Classic Cammy, to the title | eight fights, her own ending, no exception |
| 4 MiB | the same presses, in five modes | as in 0.7.9, but Ken's third is Linn |
| 4 MiB | Arcade as Linn, P1 and P2, to the title | [EXP-0135](../EXP-0135/README.md) |
| 4 MiB | Arcade as Linn with Shin Akuma; loss and continue | [EXP-0135](../EXP-0135/README.md) |
| 4 MiB | Arcade as Chun-Li, to the title | eight fights, her own talks and ending, no exception |
| 4 MiB | Arcade as Classic Cammy, to the title | eight fights, her own ending, no exception |
| 4 MiB | Versus, Linn–Linn, random moves on both pads, 400 s | no fault |
| 4 MiB | Training, Linn–Linn, random moves on both pads, 400 s | no fault |
| 4 MiB | Survival, random moves, 500 s | eight opponents, Chun-Li among them, no fault |
| 4 MiB | Dramatic, Linn and Linn, random moves, 500 s | five opponents, no fault |
| 4 MiB | Gallery | opens, and steps through its pictures |
| | `--linn off` | Track 1 is 0.7.9's, `2797e917…48f5` |

The squares 15 and 19 pick at random and differ from run to run.
Her moves, sounds, music and voices were measured in EXP-0130 to EXP-0133; the code for them
is the same here.

## Not covered

- A physical Saturn.
- Akuma mode past the choice of fighter, which EXP-0134 has.
- Loading times and speed against a console.
- P2's own runs with no cartridge or 1 MiB.

## Reproduction

```bash
QA=EXP-0135 bash research/experiments/EXP-0129/build.sh a9 \
    --linn-wav local/evidence/EXP-0133/cue-a/run.wav
QA=EXP-0135 bash research/experiments/EXP-0129/build.sh off --linn off
export QA=EXP-0136 GOLD_IMAGE=build/EXP-0135/a9    # GOLD_CART=none or extram1
bash research/experiments/EXP-0093/start.sh f1
R=local/evidence/EXP-0136/f1
./invenv.sh python research/experiments/EXP-0093/play.py $R menu
./invenv.sh python research/experiments/EXP-0134/roster.py $R 1
SQUARE=0A+3 ./invenv.sh python research/experiments/EXP-0135/arcade.py $R 1
./invenv.sh python research/experiments/EXP-0135/mode.py $R 6
./invenv.sh python research/experiments/EXP-0134/monkey.py $R fight 500 6 1
```

Files are in [evidence.tsv](evidence.tsv).
