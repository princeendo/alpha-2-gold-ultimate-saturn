# EXP-0117 — Tearing in Dramatic Battle

Task: DRA-014
Status: Two faults found and fixed in Mednafen. They are not what Colin sees: see
[EXP-0119](../EXP-0119/README.md).
Confidence: CONFIRMED for the faults and the fixes; the link to the console is REJECTED.

Colin still sees tearing on a Saturn, much of it with Ken and M. Bison and most on
Sakura's stage. It stops in a pause, so they doubt that their RAD2X cable causes it.
EXP-0105's report was also against Sakura (horizontal lines, with Rose and Zangief).

## The two faults

Both are in the stock code. In both, one part of the picture moves on by a frame and
another does not, so nothing shows while the picture stands still, as in a pause.

**1. The fighters stand still for a frame while the background moves.** At every
horizontal blank the game adds one to a count of screen lines (`0x060536FA`, code at
`0x0600F45C`). If the sprites are not drawn when 239 lines have passed, it cuts the drawing
off. The end of the vertical blank sets the count back to 0, and may interrupt the code
that adds to it. If it comes between the load and the store, the store brings the old
count back. The next drawing then looks late at once and is cut off after its first line. The
game keeps the last sprites, but moves the background.

The drawing itself is not slow: it ended by line 65 in the median frame and by 109 at the
latest, with these fighters on this stage.

**2. Some lines of the background move early.** Stages with a line scroll table (Sakura's
is one) copy it to `0x25E7F000` in every vertical blank (`0x06023D42`). The other scroll
values wait until the game's frame is done. In a late frame they do not match. Pictures show
this is small on Sakura's stage: 18 to 20 lines, a few pixels in each.

## The change

| Location | Stock | New | Purpose |
|---|---|---|---|
| `0x0600F45C`, 42 bytes | `COUNT_LINES[0]` in [dramatic.py](../EXP-0093/dramatic.py) | `COUNT_LINES[1]` | The same count, with interrupts off from its load to its store. In all modes |
| `0x0600F43C`, a pointer | `0x06023D42` | the routine `lines` | The table waits for its frame. In Dramatic Battle only |

## Result

Mednafen, 4 MiB, `-sound.volume 0`, both pads walking, 1600 frames a fight
([late.py](late.py)). "Cut" is the first fault and "lines alone" the second.

| Build | Fight | Cut | Late | Lines alone |
|---|---|---|---|---|
| 0.7.3 | Ken and Bison, Sakura | 1 | 9 | 9 |
| 0.7.3 | Ken and Evil Ryu, Sakura | 0 | 3 | 3 |
| 0.7.3 | Ken and Cammy, Zangief (his stage has no table) | 0 | 79 | 79 |
| Fixed | Ken and Bison, Sakura | 0 | 11 | 0 |
| Fixed | Ken and Bison, Zangief | 0 | 59 | 0 |

The cut is too rare for these counts to prove its fix; the unit test does. Late frames are
not fixed: the game shows the last picture once more.

- Before, one frame was caught in pictures (`EXP-0116/x3`, steps 93-1 to 94-0): the background
  scrolls and all the fighters keep their pose and place.
- A unit test puts the interrupt after each instruction of the count. The stock code
  loses the new start at some of them, the new code at none.

## What is not known

- How often this happens on a console. In Mednafen it is rare: 0 to 2 frames in runs of 1200 to 1600. It
  depends on how long an interrupt waits, which the cartridge and the third fighter may
  lengthen, and which Mednafen does not time exactly.
- So there may be another cause. A clip would tell: with the first fault the fighters and
  the background part, with the second only bands of the floor.

## Reproduction

The build is as in [EXP-0114](../EXP-0114/README.md#reproduction). Save a fight, then:

```sh
export QA=EXP-0117 GOLD_IMAGE=path/to/build
bash research/experiments/EXP-0093/start.sh late
./invenv.sh python research/experiments/EXP-0117/late.py \
    local/evidence/EXP-0117/late 1600 path/to/fight.mc0
```

[evidence.tsv](evidence.tsv) lists the logs and pictures. They stay local.
