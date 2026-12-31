# EXP-0131 — Linn's specials and supers

Task: LIN-005
Status: DONE
Confidence: CONFIRMED in Mednafen; not run on a Saturn

> **Changed by [EXP-0146](../EXP-0146/README.md)** after Colin's first play on a console: all
> her shots are slower and weaker, and the *Pulse Pistol* fires two at most.

## Question

Can five specials and three supers run from added code in the fighter's file, on both sides
and for the CPU, and leave the stage, the shots and the game's speed as they were?

## Answer

Yes. [specials.py](specials.py) describes them; one routine of [kit.py](../EXP-0130/kit.py)
runs them all. Same numbers on P1 and P2, against a Linn who stands (first strength, second,
third, or level 1 to 3):

| Move | Input | Hits | Life | Hits and life if blocked |
|---|---|---|---|---|
| Pulse Pistol | `QCF` + P | 1, 2, 3 | 14, 16, 25 | 1, 2, 3 for 2, 4, 4 |
| Anti-Air Pulse Shot | `DP` + P | 1 on a jumper | 12, 9, 8 | 1, 2, 3 for 2, 4, 5 |
| Senkuu Zan | `QCB` + P | 1, 2, 3 | 13, 17, 22 | 1, 2, 3 for 2, 4, 6 |
| Ground Cyclone | `QCB` + K | 1, knocks down | 10, 12, 14 | 1, 2, 3 for 2, 4, 6 |
| Flying Knee | `QCF` + K | 1 | 11, 12, 15 | 1 for 2 |
| Pulse Barrage | `QCF` twice + P | 6, 10, 15 | 30, 53, 72 | all, for 6, 10, 15 |
| Hyper Senkuu Zan | `QCB` twice + P | 3, 5, 7 | 23, 33, 45 | all, for 5, 6, 8 |
| Cyber Rush | `QCF` twice + K | 5, 7, 9 | 34, 46, 56 | all, for 6, 8, 10 |

| Check, P1 and P2 | Result |
|---|---|
| Drawing commands, third level | At most 418 with Pulse Barrage, 371 and 351 with the others; the limit is 1,024 |
| After each super | No dimming (`+0x15D` 0), no shot counted (`+0x238` 0) |
| K.O. by each super | `G+0x64` armed, `90` or some frames later `8D` |
| Custom Combo with a pistol, a sword and a cyclone in it | Gauge 144 to 0, life 144 to 99, clean at the end |
| Alpha Counter | Gauge 144 to 72, 14 life; the kick one was tried on P1 only |
| Throw, and being thrown | 15 life each |
| 7,200 frames of CPU against CPU, both Linn | No crash, at most 395 commands, clean. They used four specials and two supers; never the Flying Knee or Hyper Senkuu Zan |
| 600 frames, both busy | 599 main loops; stock Chun-Li 603 |

## What the code needed to know

- **Commands.** Entry `+0x40` asks the matcher `0x0607D120` for a row of `0x060975C0`: `QCF`,
  `QCB` and `DP` with P or K are rows 0 to 4, `QCF` and `QCB` twice with P are 24 and 25.
  There is no `QCF` twice with K, so the buttons in row 24's last long are swapped from
  `00100070` to `00200700` while it is asked, and put back.
- **A super's level is the number of punches or kicks pressed**, 1 to 3.
- **Blocking.** The other side can block only if the box record of the frames *before* the hit
  says that something comes: its fourth word, the reach in pixels and a kind (`C0` a special,
  `D8` a super). Without it, holding back did not block.
- **Several hits.** Two bytes of the 32 of a hit decide. Byte 18 is the hit's own number: the
  same is not taken twice. Byte 24 is how many hits of the move may have landed before; the
  game counts them in the other slot's `+0x280` (`0x06084C70`) and refuses the hit if there
  were more. Stock moves count both up.
- **Life when blocked** needs `0x80` in bytes 8 and 26, and `01 02 00 83` in bytes 20 to 23.
- **A K.O. by a super** counts for the rival (D-060) if byte 22 is not 0; the supers use
  stock super hits, so it is.
- The CPU starts specials 0, 3, 4, 8 and 9 of the stock routines by number, so its table has
  hers in those places.

## Rejected on the way

- The reach of the sword as the reason why its second blow missed. The boxes overlapped by 30
  pixels; byte 24 was 0.
- A crash with the CPU on both sides after some 600 frames. It was the test: it raised life
  above the end of the bar (`+0x5E`), and the stock bar code resets the console (D-117).
- Custom Combo as `LP+LK` (the roadmap). On this disc it is HP with HK, for stock Chun-Li too.

## Not covered

- The look of each move beside the arcade's, which is LIN-006.
- The CPU in Arcade: here two players' slots were given to it (`+0xC5`). It cannot choose the
  Flying Knee, which has no stock number.
- That the rival counter `+0xE4` itself goes up; only what arms it was read.

## Reproduction

Build and start as in [EXP-0130](../EXP-0130/README.md), then fill both gauges:

```bash
R=local/evidence/EXP-0131/n1
./invenv.sh python research/experiments/EXP-0093/play.py $R "load f" \
    "poke p1+BE 0090" "poke p2+BE 0090" "idle 2" "save m"
./invenv.sh python research/experiments/EXP-0131/measure_specials.py $R m 1
./invenv.sh python research/experiments/EXP-0131/checks.py $R m 1
```

Files are in [evidence.tsv](evidence.tsv).
