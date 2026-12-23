# EXP-0089 — Can a third fighter's code run from the cartridge at full speed?

Task: DRA-002 (stage 1 of the [EXP-0088 plan](../EXP-0088/README.md#plan))
Status: DONE
Confidence: CONFIRMED in Mednafen for the four fights below. Not run on a console.

**Corrected by [EXP-0092](../EXP-0092/README.md).** The addresses in `0x06059C00`–`0x0605DFFF` below
belong to the game's list of drawing commands and were free only by luck. The
code here now uses others. The numbers below come from the version in commit
`30543d8`.

## Question

Work RAM has no space for a third fighter's code. Is code in the 4 MiB
cartridge fast enough for the game to keep one loop per frame?

## Result

**Yes, stage 1 passes.** A third, undrawn fighter ran from the cartridge in four
fights for 300 frames each, and the game never missed a frame. Its update cost
about 2.2% of a frame, and 3.5% at most.

| Fight (4 MiB, opponent by fighter ID) | Case | Loops in 300 frames | Third fighter: median, highest | Spare time: median, lowest |
|---|---|---|---|---|
| Cammy, opponent 09 | no third | 300 | — | 52.7%, 13.2% |
| | work RAM | 300 | 1.4%, 1.9% | 52.4%, 16.8% |
| | cartridge | 300 | 2.2%, 3.4% | 51.7%, 15.2% |
| | cartridge, fast bus | 300 | 1.7%, 2.6% | 52.2%, 16.2% |
| Classic, opponent 0A | no third | 300 | — | 52.8%, 18.1% |
| | work RAM | 300 | 1.3%, 2.0% | 51.7%, 15.5% |
| | cartridge | 300 | 2.2%, 3.5% | 51.6%, 13.7% |
| | cartridge, fast bus | 300 | 1.7%, 2.6% | 51.6%, 14.7% |
| Classic, opponent 0E | no third | 300 | — | 52.6%, 29.2% |
| | work RAM | 300 | 1.3%, 1.9% | 51.3%, 17.1% |
| | cartridge | 300 | 2.2%, 3.5% | 50.9%, 15.8% |
| | cartridge, fast bus | 300 | 1.7%, 2.6% | 51.1%, 16.7% |
| Cammy, opponent 14 | no third | 300 | — | 53.3%, 32.2% |
| | work RAM | 300 | 1.3%, 1.9% | 52.8%, 27.8% |
| | cartridge | 300 | 2.2%, 3.4% | 52.5%, 26.1% |
| | cartridge, fast bus | 300 | 1.7%, 2.5% | 52.7%, 27.1% |

The lowest values are not a like-for-like cost: the third fighter shifts the
game's later choices, so the heavy frames differ between cases.

## What stage 2 must solve

Moves are cheap. Both real fighters' updates together take about 2% of a frame.
Drawing is the likely limit.

- Some single frames drop from about 50% spare to under 20%. In the one profiled
  (fight 09), the largest extra item was the main CPU waiting at `0x06010D74` for
  the second CPU, which unpacks fighter artwork (`0x06013C4C`, job pointer
  `0x0605399C`).
- A new pose explains only part of it. With no new pose the median spare time
  was 54.1%, with one 50.9%, with two 43.6% ([poses.py](poses.py), 197 frames).
- If a third fighter also cost half of everything else the game does, which
  overstates it, 15 of 1,192 frames would run over.

So stage 2 needs a third artwork job for the second CPU, and probably a rule
that spreads new poses over frames.

## Method

[probe.py](probe.py) edits an EXP-0087 save state. The game image is unchanged.

- The third slot (`0x0605A800`) starts as a copy of P1, faces P2 and gets P1's
  input. It went through 30-32 distinct state and animation pairs in the runs,
  against P1's 31-38.
- The code copy is at `0x02480000`. Its 1,357 addresses are moved using
  the differences between the fighter's P1 and P2 files.
- Shared code calls a fighter through a table of 44 pointers per side
  (`0x0600C000`). The hook swaps the third fighter's table in, calls the
  per-fighter update `0x0607609E`, and swaps P1's back. That time is included.
- The hook replaces the pointer to the update `0x06075D38` at `0x0601F558`.
  Three more hooks time the main loop with the CPU's timer. The timer gave
  59,832-59,833 counts a frame, as the console's clock predicts.
- "Spare" is the wait for the next frame. The loop's second wait, for a fixed
  point in the frame, is not counted.
- "Fast bus" sets `ASR0` to `23301FF0`, the usual RAM-cartridge value. The game
  leaves the slower `1FF01FF0`.

Mednafen 1.32.1 normally fetches cacheable code for free, which would hide the
cartridge's cost. [mednafen-icache.sh](mednafen-icache.sh) turns on its full
cache emulation.

Rejected on the way: patching the wait loops themselves. A state is saved while
the CPU is inside one, so it resumed in changed code and crashed.

## Not covered

- A real console. Mednafen's cartridge timing is a model.
- The third fighter's drawing, hits, throws and effects.
- Any third fighter but Cammy, super combos on purpose, and Versus.

## Reproduction

```sh
e=local/evidence/EXP-0087 s=research/experiments/EXP-0089/run.sh
bash $s cammy-vs09 $e/cammy-extram4/clear-vs09.mc0
bash $s classic-vs0a $e/classic-extram4/clear-vs0a.mc0
bash $s classic-vs0e $e/classic-extram4/clear-vs0e.mc0
bash $s cammy-vs14 $e/cammy-extram4/clear-vs14.mc0
bash $s poses-vs09 $e/cammy-extram4/clear-vs09.mc0 poses
```
