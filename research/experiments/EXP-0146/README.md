# EXP-0146 — Linn after Colin's first play on a Saturn

Task: LIN-011
Status: DONE
Confidence: CONFIRMED in Mednafen, 4 MiB; this build has not been on a console

## Question

Colin played the disc of EXP-0136 on a Saturn with a Satiator. Can each thing they reported be
found, changed and shown to work, with every other fighter as before?

## What Colin saw (physical Saturn, disc `4ead0ebd…ab96`)

| Seen | |
|---|---|
| Arcade with Linn | plays fine; reached Shin Akuma, who fought as he should, and lost to him |
| Akuma Mode with Linn | the console reset to the Satiator's screen |
| Look | the outline is too heavy; she breathes from the knees |
| Shots | far too strong and fast; the punch's costs life when blocked |
| Continue | Chun-Li's yell |
| Ending | Bison's tune does not suit it |
| Ranking | Chun-Li in her place |
| Choice | she should be on Chun-Li's square, not Ken's |

## Answer

| Point | Now |
|---|---|
| Outline | her own edge pixels in a dark shade of their colour; nothing is added around her |
| Stance | chest, then hips, sink a row each, and the hair follows; feet and knees stay |
| Square | Chun-Li's, three presses of Start, on the roster and in the Versus list; 4 MiB only |
| Winning quotes | four of her own ([script](../../../docs/linn_arcade_script.md)) |
| *Pulse Pistol* | 1, 2 and 2 shots, slower: 6, 11 and 13 of 144 life (were 14, 16 and 25) |
| *Quick-Draw Shot* | 4 to 5 life; 0 when blocked |
| *Anti-Air Pulse Shot*, *Pulse Barrage* | slower and weaker too: 7 to 8, and 26, 41 and 55 (were 30, 53 and 72) |
| Continue | her own cry, clip `AD`, which *AvP* plays as she comes back |
| Ending | the tune of Ken's ending, cue `22` |
| Ranking | her figure in the costume she was picked in, or her face in a lower place |
| Akuma Mode | the reset is found and fixed |

**The reset.** Her shots had the kinds `22` and `23`. Two tables of the game have 32 rows for a
kind (D-179), and when one of hers met some shots of Akuma's the code read past the end and jumped
to a bad address. The kinds are `24` and `35` now, and the code takes the low five bits, which
are the stock kinds her shots come from.

**A second reset, made here and found before the disc was given out.** All builds before `b7`
reset after a win. The new pictures left a table in `LINS.Z` with an odd length, and the
winner's portrait after it is read by longs. The table is padded now, and the builder checks
all such data.

**The ranking.** A row has the fighter and the costume, not the mark. The select screen now
keeps bit 5 in the costume's copy for Linn. The ranking uses four bits of it, so a disc
without Linn would show Chun-Li. Her pictures come from `LINS.Z`, which a visit to the select
screen has loaded.

**Her name, called.** Clip `06` of *AvP*, which EXP-0133 took for her voice, is the arcade's
announcer. The game itself calls nobody's name on the select screen (D-182).

## Changes to the game's files

| Where | Was | Now | For |
|---|---|---|---|
| `SELECT.Z` `0x060829B6`, `0x0608293E` | `04` | `44`: mark 2, fighter 4 | third press on Chun-Li |
| `SELECT.Z` `0x060829A4`, `0x0608292C` | `44` | `01`, as stock | Ken alone again |
| `0.BIN` `0x06047B57`, `0x06047BA2`, at run time | `FF` | `44` | the Versus list |
| `0.BIN` `0x06015522` | `E203` | `E204` | the list reads a fourth entry |
| `SELECT.Z` `0x06067618`, 122 bytes | the copy of fighter and costume, once a side | a loop with the mark in it | the ranking |
| `PLAYER.Z` `0x060830EC`, `0x06083138` | `650C655F` | `C91F6503` | kinds past 31 |
| `PLAYER.Z` `0x060862F2`, 18 bytes | `640C 8422 4408 4408 4400 600C 340C D00A 644F` | `C91F 6403 8422 4408 4408 4400 C91F 340C D00A` | the same |
| her file `0x14C`, `0x16D6`; `0x154`, `0x205A` | kinds `22`, `23` | `24`, `35` | the same |
| her file, list at `0x3260` | Chun-Li's four quotes | hers | |
| byte 20 of the punch shot's hit record | `01` | `00` | no life for a block |
| `LINN.Z`, `LINS.Z` | EXP-0134's, EXP-0135's | the rest of the table above | |

## Result

Mednafen 1.32.1, volume 0, 4 MiB unless noted. `b7` is the final build.

| Check | Result |
|---|---|
| Arcade as P1, `b7`, nine fights with Shin Akuma | ending, credits, ranking, title; no exception |
| Arcade as P2, `b7`, the same | Shin Akuma won at first: no continue, the ranking, the title. From that fight's saved state, won on the sixth try, then as P1; no exception |
| The ending's sound, recorded | fits Ken's tune 0.96, Bison's 0.09 |
| Ranking after a P1 and a P2 run | Linn, olive as picked with Y and crimson with C; Chun-Li fifth with her own face |
| Ranking, rows written by hand | Linn second and fourth, Chun-Li first and fifth, each with the right picture |
| Winner's screen | Linn's portrait and her quote |
| Continue | Linn: `AD` heard (0.75), none of Chun-Li's; Chun-Li: her own voice and figure |
| *Quick-Draw Shot* at mid screen, `b7` | 5 when it hits, 0 blocked |
| Akuma Mode, Linn against Shin Akuma, random moves | `b6` six runs of 20 minutes, `b7` six of 30, 101 fights and about 13,000 moves: no fault. The old build reset in 3 runs of 6 |
| Training, Survival, Dramatic, Versus, random moves, `b7` | no fault |
| No cartridge, 1 MiB | no Linn on any square or Versus row |
| `--linn off` | Track 1 is `36a838da…7a1b`, as before |

## Not covered

- This build on a console: the [sheet](../EXP-0136/sheet.md).
- Every possible pair of shots. Hers met those of Ryu, Akuma, Shin Akuma, Charlie, Sagat and
  Sakura.
- The ranking after a power cycle, before the select screen has loaded `LINS.Z`: it shows
  Chun-Li there.

## Reproduction

```bash
QA=EXP-0146 bash research/experiments/EXP-0129/build.sh b7 \
    --linn-wav local/evidence/EXP-0133/cue-a/run.wav
export QA=EXP-0146 GOLD_IMAGE=build/EXP-0146/b7
bash research/experiments/EXP-0093/start.sh s1
R=local/evidence/EXP-0146/s1
./invenv.sh python research/experiments/EXP-0093/play.py $R menu
./invenv.sh python research/experiments/EXP-0135/arcade.py $R 1 y
./invenv.sh python research/experiments/EXP-0134/roster.py $R 1
```

Files are in [evidence.tsv](evidence.tsv).
