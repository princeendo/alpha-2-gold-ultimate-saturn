# EXP-0138 — The partner spends the super meter

Task: DRA-028
Status: DONE. Colin confirmed it on a console with 0.7.8, with M. Bison as the partner.
Evil Ryu, on our own AI, does supers too, but less often.
Correction: this change broke the pictures of the opponents' lines; see
[EXP-0140](../EXP-0140/README.md).
Confidence: CONFIRMED for the cause and the counts below.

Colin saw on a console that the partner seldom does super combos.
[EXP-0137](../EXP-0137/README.md) measured it.

## Cause

The CPU plays scripts. It draws one from a table of 96 numbers, of which a fight uses only
32: the ones from the slot's byte `+0x21A` on. The game deals that byte before a fight, and
only to its own two fighters. In Dramatic Battle the opponent had `40` in all eight fights of
a course, and the partner `00`. For Sakura the first 32 are all the same script, so the
partner played one script of four.

| Slot's byte | What it is | Set by | Opponent | Partner, before |
|---|---|---|---|---|
| `+0x21A` | which 32 of the 96 choices | `0x0601D078` | `40` | `00` |
| `+0xC7` | difficulty, `00` to `1F`; scripts compare it | `0x0601CBBA` | `1F` | `10`, a human's |
| `+0x24F` | made of the difficulty at a round's setup (`0x06081A10`) | setup | `04` | `00` |
| `+0x205` | which table, as life or time runs out | `0x0601CFF8` | `00` to `06` | `00` |

## Fix

In [dramatic.py](../EXP-0093/dramatic.py), `supers`: before a partner whom the stock CPU plays
is updated, they get the opponent's first three bytes, and the stock routine `0x0601CFF8` is
run for them. The difficulty also adds to the damage of hits (`0x06098E40`), so it goes back
to `10` after the update.

Our own AI, for Cammy, Evil Ryu and others without scripts, now also tries a super one time
in four when it is close or at mid range with a level of meter (`think`).

This is cartridge code; no stock byte is changed.

## Result

Mednafen, 4 MiB, `-sound.volume 0`. Every meter and life is kept full by the debugger and P1
stands still. Build `b`, Track 1
`428830b97ea91769e4e3fab04518babc4341f0292c99d800d6aab6c38a9b3354`. Cammy was measured on
build `a`, which lacks only `+0x24F`; her AI does not use it.

| Partner | Opponent | Before | After |
|---|---|---|---|
| Sakura, stock CPU | stands still | 1 super in 5,820 frames | 10 in 8,610 |
| Sakura, stock CPU | fights | 5 in 11,340 (Sakura) | 6 in 9,240 (Gen) |
| Cammy, our AI | fights | 1 in 3,150 | 6 in 6,660 |

For comparison, Sakura as the opponent did 19 in 11,340 frames against P1 standing still.
Against an opponent who fights the partner's gain is small: many attempts open with a kick or
a jump that does not get through. The two rows with Sakura had different opponents.

| Check | Result |
|---|---|
| Ken's course with M. Bison, assisted | Pass: eight fights, the ending and back to the title; 285 to 297 game loops in 300 frames |
| Ryu's course with Cammy, assisted | Pass: eight fights, the ending and back to the title; 290 to 300 game loops in 300 frames |

The new unit tests fail without the changes.

## Not checked

- How often it happens in a normal match, where the meter is shared and seldom full.
- Whether the damage of the partner's throws changed. It is counted while they move, when the
  difficulty is the opponent's.
- Other partners' counts, a match with Evil Ryu, and a console.

## Reproduction

The build is as in [EXP-0137](../EXP-0137/README.md#reproduction). The scripts are in the
evidence folder: `new.py` starts a pair, `sc.py` counts supers (`c5` as the last argument
makes the opponent stand still), `fld.py` and `co.py` compare the bytes, `tb.py` prints the
tables. [evidence.tsv](evidence.tsv) lists the logs. They stay local.
