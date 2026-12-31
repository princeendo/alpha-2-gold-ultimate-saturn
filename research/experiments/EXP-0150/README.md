# EXP-0150 — Linn's own row on the Versus list

Task: LIN-015
Status: DONE
Confidence: CONFIRMED in Mednafen 1.32.1 with no cartridge, 1 MiB and 4 MiB; not seen on a console

## Question

Can Linn have a row on the Versus list, as Cammy has, in place of three presses of Start on
CHUN-LI (EXP-0146)?

## Answer

Yes. The screen has one empty line between CAMMY and TOTAL, and `LINN` is there. From Ryu, one Up
reaches her and two reach Cammy. Start does nothing on her row. Chun-Li's row has only the game's
own versions again. Without a 4 MiB cartridge the list ends with CAMMY.

## Change

[versus_row.py](versus_row.py) puts its code in `LINS.Z`, which the list loads with 4 MiB only.
When it has loaded, it writes these in memory; on the disc they are as before:

| 0.BIN | Was | Is | For |
|---|---|---|---|
| `06015112` | `E512` | `E513` | the last row is 19 |
| `06015604`, `06015608` | `06047B90`, `06047B44` | copies in `LINS.Z` | the tables of fighters, with a 20th row `C4C4FFFF` |
| `06047B24` | `06014E28` | a routine in `LINS.Z` | the first drawing, and her name after it |
| `06047B28` | `060150B0` | a routine in `LINS.Z` | every frame, and her counts after it |
| `060471D4` | eight `00` | ` LINN  #` | her name, after CAMMY's |

On the disc:

| 0.BIN | Was | Is | For |
|---|---|---|---|
| `0600BC74` | eight `FF` | eight `00` | her wins and losses for each side |
| `06015522` | `E204` | `E203` | presses of Start, the game's own again |

`dramatic.resident` no longer writes her entry on Chun-Li's row.

The game counts a fight for the fighter's number, and hers is Chun-Li's. While a side's cursor is
on `LINN`, that side's counts for Chun-Li change places with hers, so the game counts for her.
They change back when the cursor leaves, and before the list is drawn again.

## Checks

| Check | Result |
|---|---|
| The list with 4 MiB, both pads | `LINN` on row 19, wraps both ways, names and cursors as on other rows |
| No cartridge, and 1 MiB | the last row is CAMMY, no `LINN` |
| Start on her row; on Chun-Li's | nothing; the game's three versions, and then the first again |
| Fights: Linn wins as P1 and as P2, loses to Ken, meets Linn | right names and fighters; each counted on her row and in the total |
| Linn wins, then Chun-Li | one win each, on their own rows |
| Arcade, Linn, to the winner's screen | fight, win and winner's screen as before |
| Console exceptions | 0 in every run |
| Other files | `--linn off` still gives Track 1 `36a838da…7a1b` |

The first build showed Linn's win on Chun-Li's row as well, after a fight: the list keeps its
cursors, and drew the counts before they had changed back.

Not checked: the whole Arcade course on this disc.

## Reproduction

With `QA=EXP-0150`, build as in [EXP-0147](../EXP-0147/README.md), start the disc with
`EXP-0093/start.sh`, save Mode Select as `menu.mc0`, and run [list.py](list.py). Files are in
[evidence.tsv](evidence.tsv).
