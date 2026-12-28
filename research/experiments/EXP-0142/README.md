# EXP-0142 — Evil Ryu and Cammy use the super meter more

Task: DRA-031
Status: DONE in Mednafen. Not run on a console.
Confidence: CONFIRMED for the cause. The rates come from few supers and vary between runs.

After 0.7.8 Colin asked for partners on our own AI, Evil Ryu and Cammy first, to do supers
more, but not as freely as M. Bison, whom the stock CPU plays.

## Cause

Our AI tried a super one time in four when close or at mid range with a level of meter
([EXP-0138](../EXP-0138/README.md)). For Evil Ryu it entered two quarter-circles forward and
a punch, with the last "forward" in the same frame as the punch. The game needs to see
"forward" at least a frame earlier; without that he throws his ordinary fireball. So he spent
meter only by accident.

The motions are rows of 28 bytes at `0x060975C0` in `PLAYER.Z`. Ryu and Evil Ryu ask for row
24, down, down-forward, forward, twice, for the punch super, and row 23, the same backward,
for the kick super. One trial each, in one state, build `eight`, meter `0x90`:

| Fighter | "Forward" before the punch | Move (state `+6`) | Meter after |
|---|---|---|---|
| Ryu as P1 | 0 frames | `07`, a special | `90` |
| Ryu as P1 | 1 and 3 frames | `08`, a super | `60` |
| Evil Ryu as the partner | 0 frames | `07` | `90` |
| Evil Ryu as the partner | 1 and 3 frames | `08` | `60` |
| The other Sakura (`1D`, five Start presses) as the partner, build `nine` | 0 frames | `07` | `90` |
| The other Sakura as the partner, build `nine` | 1 and 3 frames | `08` | `60` |

Entered with a kick, our AI's motion gave Evil Ryu a super in five of six trials. Why it does
so forward as well as back was not traced; Ryu as P1 needs it backward.

**Rejected on the way:** that Evil Ryu's supers take only a kick. A trial with Ryu, whose
punch super is well known, failed in the same way and showed that the input was at fault.
Also rejected: that the third slot matters, and that byte `+0x238` blocks the punch super.

## Change

- [partner_ai.py](../EXP-0093/partner_ai.py): "forward" is held for three frames before the
  punch of a super. This is for the other Sakura (`1D`), who has the punch super. Evil Ryu
  does the kick super, which was already measured.
- [dramatic.py](../EXP-0093/dramatic.py), `think`: the AI tries a super three times in eight,
  Evil Ryu one time in eight.

This is cartridge code; no stock byte is changed.

## Result

Mednafen, 4 MiB, `-sound.volume 0`, Ken standing still as P1, Gen as the opponent. Every meter
and life is kept full by the debugger, so the counts are higher than in a normal match.

| Partner | Build | Chance | Supers | Frames | In 1,000 frames |
|---|---|---|---|---|---|
| M. Bison, stock CPU | `kick` | | 7 | 6,540 | 1.1 |
| Cammy, as in 0.7.8 (EXP-0138) | `a` | 2 in 8 | 6 | 6,660 | 0.9 |
| Cammy | `more` | 4 in 8 | 12 | 6,450 | 1.9 |
| **Cammy** (P1 is Cammy too) | `six` | 3 in 8 | 11 | 9,990 | **1.1** |
| Evil Ryu, as in 0.7.8, with a punch | `fix` | 2 in 8 | 1 | 6,450 | 0.2 |
| Evil Ryu, with a punch | `more` | 4 in 8 | 1 | 6,450 | 0.2 |
| Evil Ryu, with a kick | `kick` | 4 in 8 | 11 | 6,540 | 1.7 |
| Evil Ryu, with a kick | `six` | 3 in 8 | 24 | 10,800 | 2.2 |
| **Evil Ryu**, with a kick | `seven` | 1 in 8 | 11 | 15,090 | **0.7** |

The bold rows are what the mode has now. `seven` differs from `six` only in Evil Ryu's chance.
Its Track 1 is `af0543ef64b1adedbf8ecfc16ba89941a758f026a227a3568c2bb01ca4705190`. The final build is
`nine`, `2797e917b5f1211177b2098599b789bcf10d0b4d35abc548909bfaba401348f5`, with the "forward" step and
EXP-0143's last fix. In it the other Sakura did 3 supers in 2,130 frames, and Evil Ryu 1 in
each of two runs of 2,130.

## Not checked

- A normal match, where the meter is shared and seldom full, and a console.
- The other fighters on our AI. They have the new chance too.

## Reproduction

Builds are as in [EXP-0137](../EXP-0137/README.md#reproduction). The scripts are in the
evidence folder: `bis.py` starts a pair, `cmd.py` tries commands through pad 2 (`cmd1.py` as
P1), `mot2.py` holds "forward" for 0, 1 and 3 frames, `sc.py` and `sc5.py` count supers. [evidence.tsv](evidence.tsv) lists the logs. They
stay local. The logs of `six` and `seven` are in EXP-0143's evidence folder.
