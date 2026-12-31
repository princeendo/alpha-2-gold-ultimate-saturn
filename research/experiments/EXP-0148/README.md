# EXP-0148 — Linn's portrait D on the select, VS and winner screens

Task: LIN-013
Status: DONE
Confidence: CONFIRMED in Mednafen 1.32.1, 4 MiB; not seen on a console

## Question

Can the wider portrait D (192 × 160) take the place of C (144 × 160) on every screen that has
Linn's portrait, in her six costumes, without a reset?

## Answer

Yes. It has 93 cells of 16 × 16 in the winner screen's room for 95, and sits where the game's own
192-pixel portraits do, `(-96, -80)` on all three screens. The rule for costumes in
[screens.py](../EXP-0135/screens.py) works on it as it is: the armour and the collar change;
skin, eyes and hair do not.

**Found on the way: Dramatic Battle's partner.** With Linn as the partner, her figure turned into
Chun-Li and her portrait broke up from the pick until the screen left. The disc of EXP-0147 does
it too. The mode moves the partner's mark from P2's slot to its own place at the pick, for the
opponent must not have it, and the pictures were still drawn by the slot. Now, on the select
screen of Dramatic Battle with only P1 left to choose, P2's pictures go by the kept mark.
The partner did fight as Linn before too.

## Changes to the game

Only `LINS.Z` and its checksum in the loader: the portrait's cells, layouts and rows of colours,
and the test of the partner's mark in the drawing of type 4.

## Reproduce

```bash
# ALPHA2_TRACK1: the disc's own Track 1; AVSP_ROM: the arcade set (see EXP-0129)
QA=EXP-0148 bash research/experiments/EXP-0129/build.sh p3 --linn-wav local/evidence/EXP-0133/cue-a/run.wav --linn-ending-wav assets/linn_ending/music/across_the_gate.wav
GOLD_IMAGE=build/EXP-0148/p3 bash research/experiments/EXP-0093/start.sh RUN
./invenv.sh python research/experiments/EXP-0093/play.py local/evidence/EXP-0148/RUN menu
./invenv.sh python research/experiments/EXP-0148/shots.py local/evidence/EXP-0148/RUN 1 y
./invenv.sh python research/experiments/EXP-0148/rank.py local/evidence/EXP-0148/RUN y
```

`start.sh` runs Mednafen with `-sound.volume 0`. Use a new RUN for each script, with `menu.mc0`
copied to it.

## Checks

Seen in saved pictures. The first disc, `p1`, has the same portrait without the partner's test.

| Screen | Disc | Seen |
|---|---|---|
| Select, P1 and P2 | both | D, P2's mirrored; the six costumes over all runs |
| Dramatic Battle, partner Linn | final | portrait and figure stay Linn's after the pick; fights as Linn |
| Dramatic Battle, partner Chun-Li | final | Chun-Li, also with the last partner's mark still Linn's |
| VS, P1 | X, A, Z `p1`; Y final | D and `LINN` |
| VS, P2 mirrored | A, B `p1`; C final | the same |
| Winner in Arcade, P1 and P2 | both | D, its row of `LINN` hidden by the panel as before; the next map follows |
| Versus, Linn against Linn, to the end | final | back to the list; no picture taken of its winner screen |
| Continue, then the select screen again | both | D |
| Score ranking | final | Linn in olive (Y) in first place, Chun-Li fifth with her own face; then the title |
| Console exceptions | both | 0 in every counted run |

`--linn off` gives Track 1 `36a838da…7a1b`, as before. No full Arcade course on this disc.
