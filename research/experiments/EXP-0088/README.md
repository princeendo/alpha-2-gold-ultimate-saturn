# EXP-0088 — Can Saturn Gold have Dramatic Battle?

Task: DRA-001
Status: DONE (feasibility study; no game change)
Confidence: CONFIRMED for the measured facts below. The verdict is a judgement.

## Question

Arcade *Zero 2 Alpha* has Dramatic Battle: two fighters against one, all three
on screen. Is it hidden in the Saturn game, and if not, can it be added?

## Verdict

**It is not hidden, but adding it looks feasible with a 4 MiB cartridge.** It is
a large project: the Saturn engine has two fighter slots, and a third has to be
built. Stage 1 below decides whether to go on.

## The arcade version

Asia 960826 set (`sfz2al`), decrypted code read from stock MAME 0.289.

- It has four fighter slots: `FF8400`, `FF8800`, `FF8C00` and `FF9000`.
- The setup at `0053CE` is short. It sets the mode word `FF8138` to 2 and the
  stage, and points each fighter at an opponent (word at slot `+38`): both
  partners at the third slot, the third slot at P1.
- The engine then branches on `FF8138`. Hits are checked pair by pair (for three
  fighters, `00F030`: P1-P3, P2-P3, P3-P1, P3-P2, so partners cannot hit each
  other).

## What the Saturn has

Stock files of the untouched disc, base `0x06008000` for `0.BIN`
([survey.py](survey.py)).

| Finding | Evidence | Effect |
|---|---|---|
| No third slot | P1 `0x0604F584` and P2 `0x0604F984` are followed at once by a pool of 40 effect objects (`0x0604FD84`, 144 bytes each), cleared and run by `0.BIN` | The mode must be built. A third slot needs a new address |
| The arcade's opponent link survives | Slot `+0x40` holds the opponent's address in saved fights | A fighter can be aimed at any slot |
| Fighter code mostly uses that link | 19 fighter files: 362 uses of `+0x40`, 7 of P1's fixed address, 0 of P2's | Moves should need little change |
| Shared code often does not | `0.BIN` loads P1's address 102 times and P2's 23 times; `PLAYER.Z` 26 and 10, against 98 uses of the link. About 85 functions, many in menus and result screens | The main work |
| Fighter code can be moved | Each fighter's P1 and P2 files differ only by `0x1D000` added to 895-1,606 addresses | The pair of files is a complete relocation table for a third copy |
| Work RAM is full | Zero in every sampled fight: at most 17 KiB in a row in high RAM (the unused end of the drawing-command list, [EXP-0092](../EXP-0092/README.md)), 33 KiB in low RAM | A third fighter needs 57-113 KiB of code and 180-579 KiB of cells, so it must live in the cartridge |
| Cells already load from the cartridge | [EXP-0017](../EXP-0017/README.md) | Known to work in Mednafen and, in a release, on a console |
| Sprite memory | In 83 fight states a fighter draws at most 6.4 KB of cells in a frame, from its own area. The rest of VDP1 memory holds data, live or stale | Room for a third area is not proven |
| CPU time | The main CPU waits out about 48-57% of a typical frame and 28-42% of the busiest one sampled ([idle.py](idle.py): four fights, 20 frames each, no cart) | Probably enough for one more fighter, but tight in busy frames |

The pool at `0x0604FD84` first looked like a third slot, because it sits exactly
one slot after P2. Reading the code that clears it showed otherwise.

## Precedent

Reported, not checked here: *Street Fighter Alpha* on Saturn had a hidden
two-on-one [Dramatic Battle](https://segaretro.org/Street_Fighter_Alpha:_Warriors%27_Dreams/Hidden_content),
though the page may describe another version's inputs. *Alpha 2 Gold*
[left the mode out](https://en.wikipedia.org/wiki/Street_Fighter_Alpha_2).
Disc 1 of *Street Fighter Collection* is *Super Street Fighter II*, so it is no
help here.

## Risks, largest first

1. **Code in the cartridge is slower than in work RAM.** The third fighter's
   code may need to go in work RAM and something else move out.
2. **Sprite memory** for a third animated fighter, plus its colours: P1 and P2
   have fixed colour banks and there is no third.
3. **Shared code** that assumes two sides: hits, throws, pushing apart, camera,
   facing, super freezes, KO, round end, life bars (the arcade has one shared bar,
   not two: [EXP-0092](../EXP-0092/README.md)).
4. **Three pads or a CPU partner.** The game reads two pads, enough for two
   humans against the CPU. One human needs a CPU partner.
5. **Sound memory** has about 4 KB spare with two fighter banks loaded
   ([EXP-0009](../EXP-0009/README.md)). The third fighter would be mute, or share
   a bank.

## Plan

Each stage is its own experiment and can end the project. Stage 1 passed in
Mednafen: [EXP-0089](../EXP-0089/README.md). It also corrects the CPU estimate
above and finds that artwork unpacking on the second CPU is the likely limit.
Stages 2 to 5 passed too: [EXP-0090](../EXP-0090/README.md),
[EXP-0091](../EXP-0091/README.md), [EXP-0092](../EXP-0092/README.md) and
[EXP-0093](../EXP-0093/README.md).

| Stage | Goal | Go on if |
|---|---|---|
| 1. Room and speed (DRA-002) | In a debugger-driven fight with 4 MiB, run a third copy of one fighter's code from the cartridge, not drawn | Frames are not dropped in busy fights |
| 2. Third body (DRA-003) | Draw it: third sprite area and colour bank, standing and walking | Three fighters show without corrupting effects or the stage |
| 3. Contact (DRA-004) | Two-on-one hits, pushing, throws, facing and camera, following the arcade's pair list | A full round can be won and lost by both sides |
| 4. Rules and screens (DRA-005) | Life bars, KO, round and match end, CPU partner, two pads | A match runs from start to result with one and two humans |
| 5. Menu and fallback (DRA-006) | A Mode Select row, selection, and a clear refusal without 4 MiB | The normal checks pass and other modes are unchanged |

Smallest useful version: two partners against M. Bison on one stage, with fixed
fighters (Ryu and Ken, as reported for *Alpha*), no story and no ending.

## Limits

The CPU figure is an estimate: the loop count is measured, its 7 cycles are
assumed, and super combos and the second CPU were not measured. Function and
reference counts come from pattern matching, so they show scale, not an exact
list. The memory states cover Arcade fights only. Nothing was run on a console.

## Reproduction

```sh
./invenv.sh python research/experiments/EXP-0088/survey.py build/EXP-0065/stock-files \
  local/evidence/EXP-0086/clear-face3-*/fight.mc0
bash research/experiments/EXP-0088/idle.sh NAME none STATE.mc0 ...
```
