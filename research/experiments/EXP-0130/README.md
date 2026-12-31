# EXP-0130 — Linn's normals and the Quick-Draw Shot

Task: LIN-004
Status: DONE
Confidence: CONFIRMED in Mednafen; not run on a Saturn

> **Changed by [EXP-0146](../EXP-0146/README.md)** after Colin's first play on a console: the
> *Quick-Draw Shot* is weak and slow and costs nothing when blocked; her shot kinds are `24`
> and `35`.

## Question

Can Chun-Li's 18 normals carry Linn's fists, feet and sword, with a pistol shot on forward
with HP, and keep the stock timing?

## Answer

Yes, on both sides. The stock animations keep their lengths and records; the pictures, the
boxes and the trails of the sword are new.

[kit.py](kit.py) adds moves to a fighter file, [normals.py](normals.py) uses it for these,
[moves.py](moves.py) draws a file's animations with their boxes, and
[measure.py](measure.py) plays each move three ways. The build is EXP-0129's.

| Move | First touch | Hitstop | Life | Free after a hit: Linn / stock |
|---|---|---|---|---|
| LP, MP, HP | 4, 4, 7 | 8, 10, 11 | 5, 9, 12 | 21/21, 28/28, 31/31 |
| LK, MK, HK | 6, 7, 8 | 8, 9, 12 | 8, 11, 13 | 27/27, 34/35, 40/40 |
| Low LP, MP, HP | 5, 6, 9 | 8, 9, 11 | 5, 8, 13 | 23/23, 26/25, 40/40 |
| Low LK, MK, HK | 6, 7, 7 | 7, 10, 11 | 6, 7, 13 | 24/24, 30/29, 42/42 |
| Jumping | 6 to 10 | 6 to 10 | 8 to 13 | 24 to 28, both |
| Forward with HP, from afar | 12 | | 6 | 33, new |

- Frames, from the button. P1 and P2 give the same numbers, but for a frame here and there.
- Every normal is blocked for no life, with the hitstop and recovery of a hit, and ends
  cleanly when it misses. Close, forward with HP is the throw, as in the stock game.
- 600 frames with both sides busy: 599 main loops; stock Chun-Li logs 603 on the same disc
  and plan (an interrupt can log one twice, EXP-0118).

## What the code needed to know

- Entries `+0x04` (Z+`0x242`, a human) and `+0x88` (Z+`0x2870`, the CPU) of the function table
  run each frame of a normal on the ground. **In the air nothing of the fighter's file
  runs**, so there the slash is part of the picture, not an object of its own.
- A sword trail is an object of the projectiles' code that hits nothing. It must not count
  as a shot of hers (`+0x238`), or she could not fire during it.
- Hits are 32 bytes each from the literal at Z+`0x4890`. New ones are a longer copy of the
  table, from number `7F` on.
- Boxes are 16 bytes from Z+`0xCF68`: numbers for head, body, legs, hit and push, then more.
- While she aims, stock boxes `191`, `192` and `194` put her head behind her; box 197 fits.

The effects use colour rows `71` (flash) and `72` (arcs and bolts) for P1, `6C` and `6D` for
P2. The roadmap had them the other way round.

## Corrected later

Her shots now have kinds of their own (`22`, `23`), and `+0x9C` of a shot is `FF`. With
Chun-Li's kinds and `7F` they could reset the console ([EXP-0134](../EXP-0134/README.md)).

## Not covered

A cancel of each normal into each special, and other opponents than Linn and Chun-Li.

## Reproduction

```bash
QA=EXP-0131 bash research/experiments/EXP-0129/build.sh s12
export QA=EXP-0131 GOLD_IMAGE=build/EXP-0131/s12 GOLD_CART=extram4
bash research/experiments/EXP-0093/start.sh n1
./invenv.sh python research/experiments/EXP-0093/play.py local/evidence/EXP-0131/n1 menu
bash research/experiments/EXP-0129/versus.sh local/evidence/EXP-0131/n1 f 02 02
./invenv.sh python research/experiments/EXP-0130/measure.py local/evidence/EXP-0131/n1 f 1
```

Marks `04 04` instead of `02 02` give stock Chun-Li. Port 2 had no Y and Z in
[pads.py](../EXP-0028/pads.py) and [launch.sh](../EXP-0028/launch.sh); they are there now.
Files are in [evidence.tsv](evidence.tsv).
