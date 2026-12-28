# EXP-0140 — P1's picture on the opponents' lines

Task: DRA-029
Status: DONE in Mednafen. Not run on a console.
Confidence: CONFIRMED for the cause and the checks below.

Colin saw on a console, with the 0.7.8 test disc, that the line an opponent says before a
Dramatic Battle fight comes with P1's picture: Sagat's words beside Ryu.

## Cause

The change of [EXP-0138](../EXP-0138/README.md). The talk makes the opponent the human while
it loads ([EXP-0103](../EXP-0103/README.md)), at `G+0x1B`, by a constant `HUMAN` = 27 in
[dramatic.py](../EXP-0093/dramatic.py). EXP-0138 gave a new constant, the difficulty of a
human, the same name with the value `0x10`. So the talk wrote `G+0x10` instead, and the game
loaded P1's file. The unit test used the constant by name too, and passed.

Only 0.7.8 has the fault. What the game keeps at `G+0x10` was not looked into; it held 1
after a talk on that disc.

## Fix

The new constant is `HUMANS_ABILITY`. The test of the talk has the game's own address,
`0x0604F39F`, and a new test refuses any constant that the file names twice. Both fail
without the fix. This is cartridge code; no stock byte is changed.

## Result

Mednafen, 4 MiB, `-sound.volume 0`; "assisted" means that the debugger set lives.

| Check | Build | Result |
|---|---|---|
| Ryu with Cammy and Ken with M. Bison, the first line | EXP-0139's `release` (0.7.8) | The fault: P1's picture, on P1's side |
| Ryu's course with Cammy, assisted | `fix` | Pass: the opponent's own picture, on their own side, in all eight fights |
| Ken's course with M. Bison, assisted | `fix` | Pass: the opponent's own picture, on their own side, in all eight fights |

## Not checked

A console.

## Reproduction

The build is as in [EXP-0137](../EXP-0137/README.md#reproduction). `talk.py` in the evidence
folder plays a course and takes three pictures of each talk.
[evidence.tsv](evidence.tsv) lists the pictures and logs. They stay local.
