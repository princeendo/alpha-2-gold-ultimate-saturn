# EXP-0105 — Dramatic Battle after its first console run

Task: DRA-012
Status: DONE for the faults marked fixed (a build option; in no release). One is open.
Confidence: CONFIRMED in Mednafen for the fixes. None has run on a console.

## Reports

Colin played the 0.6.0 test disc on a physical Saturn on 2026-12-24. Dramatic Battle ran,
a loss and a continue with new fighters worked, and the eight fights led to the right
ending. The faults, with what was found in Mednafen:

| Report | Cause | State |
|---|---|---|
| The screen stays orange after P1 is beaten by a super combo | The game starts a super combo's finish at P1's knockout, and only the next round ends it | Fixed: it waits for the knockout that ends the round |
| The partner turns orange when the opponent is beaten by a super combo | The finish repaints colour row `5F`, which the partner used | Fixed: row `1E` |
| The opponent cannot pass P1's body | Pushing did not look at P1's life | Fixed |
| The partner is drawn in front of P1 | Both were in drawing group 7, partner last | Fixed: group 5, between P1 and the shades |
| An empty second box in the opening line | The talk makes a box for each speaker | Fixed: one box |
| No dimming for the partner's super combo | The game asks byte `+0x15D` of its two slots | Fixed: P1's slot shows the partner's byte for the frame, and all others wait |
| P1 gets blue shades during the partner's super combo | The shades replay a side's last 32 places and poses, and the partner's side is P1's | Fixed: the partner has its own list, and its own shades |
| No win mark when the partner wins | The winner's victory pose writes it, and P1 was out | Fixed |
| The partner has P1's voice | Each side has one voice bank, and the partner's side is P1's | Fixed in [EXP-0107](../EXP-0107/README.md) |
| Horizontal lines over the picture, Rose and Zangief against Sakura | Not reproduced | Open (DRA-014) |
| A face like a negative at the end of the score ranking | Akuma's head, drawn in greys behind the scores; the original disc shows the same | Not a fault, unless Colin meant another face |
| Cammy's mid-boss came at the fourth fight | The stock rule (D-060): five rounds won by super combo, which can be reached in the third match | Not a fault |

The select screen and Cammy's ending are in [EXP-0106](../EXP-0106/README.md).

## Change

All in [dramatic.py](../EXP-0093/dramatic.py) and only with a partner that is not a copy,
so 0.4.0 still builds byte for byte. The new code is on the cartridge. New pointers:

| Address | Stock | What the new routine adds |
|---|---|---|
| `0x06085D84`, `0x060768CC` | `0x06028AE8`, `0x06028B86`, a super combo's finish | Skipped while a partner stands and the opponent is not out |
| `0x0601F55C` | `0x06022B3C`, keeps the two sides' places | The third's place and pose too |
| `0x06046570` | `0x060114AC`, draws a shade | The third's, from its own tiles |

The stock shade routine draws only poses still in a side's 80-tile cache. The partner has
32 tiles, so its shades take its present pose at the older places.

## Result

Build `fix9`, Track 1
`e5880b291c97ded97d5351674b2d0d2ae16e601e55ea5d6b43b8adfc0fca8463`, the same as `fix8`.
Mednafen with 4 MiB and `-sound.volume 0`; `before` is 0.6.0. "Assisted" means the
debugger set life or meter.

| Check | Run | Result |
|---|---|---|
| P1 out by a super combo; the opponent passes the body | `k3` | Colours come back, the fight goes on, no wall |
| Opponent out by a super combo | `w1` | The partner keeps its colours |
| Opening line | `t2`, `tk1` | One box |
| Ken's super combo as the partner | `u3`, `t8` | The stage dims, the others wait; blue shades behind him and none on P1 |
| Ryu's as P1 | `u8` | His own shades as before |
| Partner wins with P1 out | `wm4`, `w0` before | The mark shows and stays in the next round |
| Last fight, ending, ranking, title | `en9` | Pass |

## The horizontal lines

Every frame was pictured for 240 frames with Rose first and 180 with Zangief first, on
Sakura's own stage: none shows a line (`l1`, `l8`). One idea was that a large pose does
not fit in the partner's 32 tiles and is drawn from tiles not yet filled. The cache
refused no pose in 500 frames of Zangief's normal moves (`ti2`), so this is rejected for
those moves. What is left is timing that only a console shows. This pair on this stage
is also where the game most often misses a frame (3% on 0.6.0, against 1% for Ryu and
Guy: [EXP-0107](../EXP-0107/README.md)), which may be related. A picture or clip is needed.

## Reproduction

```sh
python -B -m research.experiments.EXP-0098.build choose build/EXP-0105/fix9 course talk
export QA=EXP-0105 GOLD_IMAGE=build/EXP-0105/fix9
bash research/experiments/EXP-0093/start.sh NAME
```

Then [play.py](../EXP-0093/play.py), as in EXP-0103.
[evidence.tsv](evidence.tsv) lists the pictures. They stay local.
