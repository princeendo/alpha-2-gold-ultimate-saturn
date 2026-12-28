# EXP-0141 — A black M. Bison who turns red

Task: DRA-030
Status: DONE in Mednafen. Not run on a console.
Confidence: CONFIRMED for the cause and the checks below.

Colin saw on a console, with 0.7.8 and Ken and M. Bison against M. Bison, that the opponent
starts in black, to tell him from the partner ([EXP-0115](../EXP-0115/README.md)), and turns
red after he is hit, perhaps by fire.

## Cause

The game keeps a copy of the first three colour rows of each of its two fighters, P1's at
`0x0609F2A2` and P2's at `0x0609F302`, made as a match is set up (`0x0607634E`). After a burn
or a move that paints the fighter, `0x0607CFB4` puts them back from there (D-153). The mode
painted the opponent's rows, but not the copy.

## Fix

In [dramatic.py](../EXP-0093/dramatic.py), `opponent_colours`: the three rows go to the copy
as well, by the game's own routine `0x06028548`, because the copy is not on a long's
boundary. This is cartridge code; no stock byte is changed.

## Result

Mednafen, 4 MiB, `-sound.volume 0`, lives kept full by the debugger. Ken burns the opponent
with Fierce Shoryukens.

| Build | Opponent's body row after a burn |
|---|---|
| EXP-0139's `release` (0.7.8) | The partner's red, for good: the fault |
| `fix` | Burnt four times; his black came back each time, and his picture and line are his own |

The unit test of the colours fails without the fix.

## Not checked

- A shock, and the end of the opponent's own teleport. Both use the same routine.
- Other fighters than M. Bison. The code is the same for all.
- A console.

## Reproduction

The build is as in [EXP-0137](../EXP-0137/README.md#reproduction). In the evidence folder,
`bis.py` starts the fight and `red.py` burns the opponent and prints each change of the row.
[evidence.tsv](evidence.tsv) lists the logs and pictures. They stay local.
