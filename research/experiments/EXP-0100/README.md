# EXP-0100 — Can Dramatic Battle run through P1's Arcade opponents?

Task: DRA-009
Status: DONE (a build option; not in any release)
Confidence: CONFIRMED in Mednafen for the runs below. Not run on a console.

## Question

[EXP-0093](../EXP-0093/README.md)'s mode is one match with M. Bison. Colin wants it to be
like Arcade, as in *Alpha 3*: eight fights, with the opponents P1 would meet in Arcade.

## Finding

The mode runs on Akuma Mode's flag, and the game treats that as a course of one fight.
Behind it the stock game already fills in P1's Arcade course and, after a win, picks the
next opponent. Four bytes in G (`0x0604F384`) hold it back:

| Byte | In the mode | In Arcade | Effect |
|---|---|---|---|
| `G+0x8C` | 1, set at `0x0601E43A` with the flag | 0 | The first win ends the game (`0x0601FD04`); stage `0x12`; no challenger; no continue |
| `G+0xA2` (word) | 0 | 7 | The last opponent's place. At 0 the first one is also the last, on P1's final stage |
| `G+0x5F` | 0 | `G+0x0E`, 1 | 0 goes from the continue screen's loading to game over (`0x0602246C`) |
| `G+0x84` | cleared before, as now | | No talk before a fight |

## Change

`course=True` in [dramatic.py](../EXP-0093/dramatic.py), or `course` after the partner in
[EXP-0098's build](../EXP-0098/build.py). Without it the mode is as in 0.4.0.

- **Before each fight** (the `opponent` hook, `0x0601EABC`) the four are set as in Arcade.
  The opponent the course has picked stays, and the stage is theirs from `0x0604B452`,
  or P1's own for the last (`0x060234E6`).
- **Challengers.** With `G+0x8C` clear, Start on pad 2 would call one. `0x06049920`
  (`0601D1FE`) now points at `join`, which does nothing for P2 in this mode.
- **Text.** In a fight `0x0602EEE0` (`060430F4`, PRESS START) shows DRAMATIC.

## Result

Yes. Both courses ran all eight fights in the stock order, each on the opponent's own
stage and the last on P1's final one, with the world map between them. (IDs are the
game's fighter numbers.)

| Run (4 MiB) | Result |
|---|---|
| Ryu with Ken (`ken2`) | `06 0F 0C 0E 10 01 0B 02`: Sodom, Dhalsim, Dan, Rolento, Zangief, Ken, Sagat, Akuma; "all clear", score entry, title |
| Bison with a copy (`copy2`) | `0D 02 11 04 10 05 09 00`: Sakura, Akuma, Gen, Chun-Li, Zangief, Adon, Rose, Ryu; the same end |
| Main loops in the first 300 frames of each fight | 299 or 300, but Ryu, Ken and Zangief 296, and one count of 310 that is not explained |
| Lose, Start on the continue screen, the same fighter (`cont5`) | Same opponent again, partner still there |
| The same, but choosing Rose (`cont4`, `G+0x5F` set by hand) | Rose's own course begins, with Ken |
| Lose, no Start at the right time (`cont2`, before the continue fix) | Game over, title |
| Start on pad 2 in a fight (`start2`) | Nothing; the fight goes on |
| Start on pad 2 in Arcade (`arcjoin`) | A challenger joins, as in stock |
| Ryu and Ken against Ken (`kens`) | The partner is purple, the opponent red |

The two courses ran on the builds before the continue and colour changes (`ken2`,
`copy2`). `cont5` and `arcjoin` used `ken3`; `kens` and a cold boot to the first fight
used the last build, `ken4`.

## Faults found and fixed

- **Only one fight, on the wrong stage.** Clearing `G+0x8C` alone left `G+0xA2` at 0.
- **Two red Kens.** The partner's colours only avoided P1's. If the opponent is the same
  fighter as the partner, they now avoid the opponent's (`0x0605496C`).

## Limits

- Mednafen only. The driver won each fight by lowering the opponent's life.
- The talk before the last fight, rivals and the hidden Shin Akuma fight are left out,
  since the talk scenes are made for two fighters.
- No ending. After the last win comes "all clear", then the title.
- P1 can meet the partner as an opponent: Ryu's courses have Ken in them.
- The partner is chosen when the disc is built (DRA-010).

## Reproduction

```sh
./invenv.sh pytest -q tests/unit/test_exp0093_dramatic.py
./invenv.sh python -B -m research.experiments.EXP-0098.build 01 build/EXP-0100/ken4 course
```

Start it as in [EXP-0098](../EXP-0098/README.md#reproduction), then run `play.py` with
`menu "row 6" "pick 00" "wait 3000" "course PLAN" hooks`. Evidence stays under
`local/evidence/EXP-0100/`, listed in [evidence.tsv](evidence.tsv).
