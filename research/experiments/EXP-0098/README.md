# EXP-0098 — Can Dramatic Battle's partner be a different fighter?

Task: DRA-007
Status: DONE (feasibility; not in any release)
Confidence: CONFIRMED in Mednafen for the fights below. Not run on a console.

## Question

[EXP-0093](../EXP-0093/README.md)'s partner is a copy of P1, because a copy can share
P1's artwork and code. Can the partner be another fighter, with artwork, moves and
colours of their own, at full speed? Colin asked for three separate characters, as
*Zero 3* on Saturn is said to have. That game was not examined here.

## Result

**Yes.** Ryu and Ken beat M. Bison in a whole match, from the select screen to the
title. Chun-Li, Zangief and Rose also worked as partners. The partner is fixed when the
disc is built; there is no choice in the game yet.

Every fighter's files fit ([sizes.py](sizes.py)): at most 115,215 bytes of code for
118,784 of room, and with the largest artwork (Zangief's, 592,643 bytes) about 2.8 MB
of the cartridge stays free.

| P1 and partner (4 MiB) | Input | Main loops in frames | Seen |
|---|---|---|---|
| Ryu, Ken | both attack, then neither | 901 in 900 | Own artwork, colours, moves; hits and is hit |
| Ryu, Chun-Li | the same | 898 in 900 | The same |
| Zangief, Rose | both attack | 589 in 600 | The same; the slowest pair |
| Ryu, Zangief | both attack | 597 in 600 | The same |
| Ryu, Ken | 18 special moves by the partner | 1,109 in 1,116 | Fireball drawn, moves, hits |
| Ryu, Chun-Li | the same | 1,108 in 1,116 | No crash |
| Ryu, copy (0.4.0) | the same | 1,112 in 1,116 | Baseline |
| Ryu, copy (0.4.0) | both attack | 598 in 600 | Baseline |
| Zangief, copy (0.4.0) | both attack | 599 in 600 | Baseline |
| Ken, Ken | both attack | 300 in 300 | P1's fireball works; the partner's did not come out in the one try |

Ryu's pairs miss up to 0.7% of frames, against 0.4% with a copy. Zangief and Rose miss
1.8% against 0.2%, so nearly all of that comes from the different partner. The cause was
not traced; one fight each does not say how it varies. It is the first thing to look at
before this goes into a release.
The life of all three was refilled between special moves, with the red end of the bar.

## How it works

`dramatic.build(files, partner=ID)` in [dramatic.py](../EXP-0093/dramatic.py). Without
`partner` its output is 0.4.0's, byte for byte.

- **Code.** Both sides' files of the partner are loaded and compared, as for a copy,
  before the fight's own two. The moved code goes to `0x02480000`.
- **Artwork.** `PLnn_CHA.BIN` goes to the cartridge at `0x024A0000`. The third's drawing
  code reads that and the partner's own pose tables.
- **Setup.** A fighter's file fills a table of its routines and data at `0x0600C000`
  (side 0). So the third slot is given the partner's number and run through the game's
  round setup, `0x0607616E`, with its call to P1's code (`0x06076338`) pointed at the
  partner's. The table it leaves is kept for the third.
- **Objects.** Fireballs and other objects are run and drawn outside the fighter's own
  update and pick their table by side, so the partner's would use P1's. The lists of
  routines for all four kinds of object now go through one that swaps the table when
  the object belongs to the third, and drawing swaps the artwork the same way.

| Literal | Stock | What it now does |
|---|---|---|
| `0x0601C430`, `0x0601C4D4` | `0603339C` | Fill the copied routine lists with the swapping one |
| `0x0608488C`, `0x0601C55C` | `0600C200`, `06042904` | The same for the lists read in place |
| `0x06011888`, `0x0601187C` | `0600F650`, `0600F696` | Artwork before and after each object |
| `0x06046574` | `060115A8` | Artwork for the kind drawn through a table |

They go in and out with the mode's other hooks.

## Rejected on the way

The first version swapped only two of the four lists. Chun-Li's first special move
reset the console: her projectile (pool `0x06051404`) ran with Ryu's animations and was
drawn from her artwork, and the list of its cells ran over the music player's variables
at `0x06063610`. Those runs are `k1` and `c4` to `c7`. Their fighter was labelled "Ken" by mistake: number
`04` is Chun-Li and Ken is `01`.

## Life bar

The partners still share one bar here, as in the arcade's *Zero 2 Alpha*
([EXP-0092](../EXP-0092/README.md)) and, Colin confirms, *Alpha*. Colin prefers the
*Alpha 3* way, one bar that switches between two lives. [EXP-0099](../EXP-0099/README.md)
adds it, so a partner built from the current code has it; the runs here did not.

## Limits

- Mednafen only. Cartridge speed there is a model, and this depends on it more than a
  copy does.
- Ten seconds or so of play a pair, one whole match. Super combos, the partner's
  throws, time over and a lost match were not checked with a different partner.
- The partner's voice comes from P1's sound bank, so it is P1's or missing. Not heard.
- The name and portrait shown are P1's. Their shadow is not drawn, as before.
- Classic Cammy as a partner of someone else was not tried.

## Reproduction

```sh
./invenv.sh python -m research.experiments.EXP-0098.sizes build/EXP-0097/release-files
./invenv.sh python -B -m research.experiments.EXP-0098.build 01 build/EXP-0098/ken2
export QA=EXP-0098 GOLD_IMAGE=build/EXP-0098/ken2
bash research/experiments/EXP-0093/start.sh NAME
h=toward,toward+a,b,toward,c,-,toward+x,a
w="./invenv.sh python research/experiments/EXP-0093/play.py local/evidence/EXP-0098/NAME"
$w menu "row 6" "pick 00" "wait 3000" "save start" "speed 300 $h -" "speed 300 $h $h"
$w "load start" "win 6000 $h" "watch 4200" hooks
./invenv.sh python research/experiments/EXP-0098/specials.py \
  local/evidence/EXP-0098/NAME local/evidence/EXP-0098/NAME/start.mc0
```

Evidence stays under `local/evidence/EXP-0098/`, listed in [evidence.tsv](evidence.tsv).
