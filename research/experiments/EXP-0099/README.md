# EXP-0099 — Can each Dramatic Battle partner have their own life?

Task: DRA-008
Status: DONE (partner builds only; not in any release)
Confidence: CONFIRMED in Mednafen for the fights below. Not run on a console.

## Question

[EXP-0098](../EXP-0098/README.md)'s partners share one life bar, as in the arcade's
*Zero 2 Alpha*. Colin prefers the *Alpha 3* way: each partner has their own life and
one bar shows whoever was hit last. Colin also wants both names shown, as in *Alpha*.
Can the Saturn game do this, and go on when one partner is out?

## Rules

| Rule | Here | Source |
|---|---|---|
| Life | Each partner's own | Colin; the slots have it already |
| Bar | One, showing whoever was hit last. When that one is out and the bar is empty, the other's | Colin |
| Knockout | The round is lost when both are out | See below |
| Time over | Both partners' life together against the opponent's | See below |
| Super meter | One for both, as before | Not checked for *Alpha 3* |
| Names | The partner's to the left of P1's, both always shown | Colin |

*Alpha 3* itself was not examined. The knockout and time-over rules come from how a
[fan port](https://github.com/tmcleroy/cps2recomp/pull/800) describes its own two against
two mode, so they may differ from the original. Adding both partners' life favours them
on time: together they start with twice the opponent's.

## Result

Yes. In Mednafen the two have their own life, one bar and both names, and either can win
or lose the round alone.

| Test (4 MiB, Ryu and Ken) | Result |
|---|---|
| Ryu out first | Ken fights on, Bison turns to Ken, the bar shows Ken's life |
| Ken out first | Ryu fights on; the round is lost only when Ryu falls too |
| Ryu out, Ken wins alone (`solo5`) | Round won, bonus 12,600 from Ken's 126 life, round 2 starts with both |
| Ryu out, then Ken (`both5`) | Round lost only at the second knockout, round 2 starts with both |
| Bar against the last fighter hit (`bars2`) | 267 of 270 samples; the other 3 are the script's guess before the first hit |
| Time over, 60 and 60 against 82 (`time1`) | Won |
| Both names | "KEN RYU" whole in rounds 1 and 2 |
| Whole match, "all clear", title (`match5`) | MATCH |

The bar and time-over runs used the build before the last fixes (`life2`), which changed
neither.

## How it works

The code is in `own_life` in [dramatic.py](../EXP-0093/dramatic.py), used only when the
build has a partner. A build without one gives 0.4.0's `DRAMA.Z` byte for byte.

- **Knockout.** The hit test sets bit 1 of `0x0604F3D0` when P1's life is below zero, and
  the game ends the round on it. That one instruction is changed, and after each update
  and hit test the bit is set only if both partners are out. The one who is out stays
  down by the game's own code.
- **Bar.** The routine at `0x060257A6` draws both sides' life from the slots. It is run
  with the third's life and trailing end in P1's slot when the bar is the third's. It
  draws only the cells that change, so a switch first fills in all 18.
- **Names.** A name is a 48×8 sprite. The partner's is unpacked by the game's own routine
  (`0x06010B24`) into 192 unused bytes at VRAM `0x42D40` and drawn at x 48, in drawing
  group 6 with the others.
- **Aim and camera.** The opponent and the camera leave out a partner who is out.

| Literal | Stock | Now |
|---|---|---|
| `0x0601FA24` | `06020FC8` | Time over, with both partners' life |
| `0x0604C3C0` | `060257A6` | The bar |
| `0x0604E870` | `0602F064` | The life and time bonus |
| `0x060107AC` | EXP-0093's hook | Draws the name, then goes on to it |
| `0x06084930` | `013CE202` | `013CE200`: P1 out no longer marks the round lost |

## Faults found and fixed

- **No damage after P1 was out.** The first version cleared the bit after the hit test.
  The damage code (`0x06085B88`) ignores a hit while the bit is set, and the test sets it
  before the partner's hits, so neither the partner nor the opponent could lose life. The
  round could then only end on time. Runs `lk1`, `alone-a` and `solo1`.
- **The bonus after a win with P1 out was 6,553,500 points**, and took 848 frames to
  count. The game read P1's life, -1, as 65,535. The count now uses the partner's life
  when P1 is out. Run `solo4`.
- **The partner's name broke in round 2.** It was unpacked every round, but the letters
  are in a buffer (`0x06002000`) that only holds them while the fight loads. It is now
  unpacked once a fight. This was first put down to the win marks using the same VRAM,
  and the name moved to `0x43340`; that was wrong, as the name broke there too (`solo4`)
  and nothing else had written to it (`vram2`). `0x42D40` is blank in all 107 saves
  looked at, with 16 fighters; `0x43340` is used in 22 of them.

## Limits

- Mednafen only, one pair, with life set low by hand to reach each case.
- Names longer than Ken's were not looked at beside each other.
- The timer picture stays P1's: Colin did not want the swap *Alpha* makes.

## Reproduction

```sh
./invenv.sh pytest -q tests/unit/test_exp0093_dramatic.py
./invenv.sh python -B -m research.experiments.EXP-0098.build 01 build/EXP-0098/life5
```

Then start a fight as in [EXP-0098](../EXP-0098/README.md#reproduction), and run
[outs.py](outs.py) with a partner's life, or [bars.py](bars.py). Evidence stays under
`local/evidence/EXP-0098/`, listed in [evidence.tsv](evidence.tsv).
