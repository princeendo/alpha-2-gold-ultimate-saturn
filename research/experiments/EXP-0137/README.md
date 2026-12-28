# EXP-0137 — Faults of the partner found with 0.7.7

Tasks: DRA-024 to DRA-028
Status: DONE. DRA-024 and DRA-027 are confirmed on a console. DRA-025 and DRA-026 are closed
on the Mednafen runs before and after the fix (Colin, 2026-12-28), as the pose is rare.
DRA-028 is done in [EXP-0138](../EXP-0138/README.md).
Confidence: CONFIRMED for the causes and checks below, unless a line says otherwise.

Colin's console run of 0.7.7 (2026-12-27) found four faults and raised one question.

| Seen | Cause | Fix |
|---|---|---|
| Partner Cammy's "Come on" at the cloak throw is cut off (DRA-024) | It is two sounds, `6A` and five frames later `70`. The stock game puts them on two channels, we put both on channel 2 | While P1 is up the partner has channels 2 and 6, for the stock 0 and 1. P1 out: the stock channels. The first sound's clips are finished before the second's are copied |
| M. Bison has the wrong colours in partner Cammy's salute (DRA-025) | Win pose 2, about 1 win in 32, loads his second colours into rows `71`–`74`, where our code put the partner's | Those rows are left alone while they hold his |
| The game stops at the win quote (DRA-026) | The same pose. The salute's Bison is an object of the partner's and outlived the mode. The quote drew him from P1's artwork tables, with a negative number of sprites, so the list of sprites never ended | The partner's objects are freed when the mode ends |
| Partner M. Bison's colours in his teleport (DRA-027) | The game paints him teal once at the start and once back at the end. Our code took each frame without a write as the end, so he was teal for one frame | The paint lasts until the game copies P1's usual colours back from `0x0609F2A2`. The unseen first colour of the row is a marker that shows a write |

The code is `voices`, `recolour` and `free_objects` in [dramatic.py](../EXP-0093/dramatic.py)
and `frame` in [contact.py](../EXP-0091/contact.py). The routines are cartridge code; no
further stock byte is changed.

## Result

Mednafen, 4 MiB, `-sound.volume 0`; the debugger sets lives and, for the pose, the random
seed (`1471`). Build `fix2`, Track 1
`0fad1a2943b19ba3be015b11ad8aa2bfe76b7c9f939d9fac46e763cb60a23abe`, 492,339,456 bytes. The
first three rows were run on `fix`, which lacks only the teleport's change.

| Check | Result |
|---|---|
| "Come on", recorded and matched to the clips piece by piece | Every piece of `6A` at one offset, `70` five frames later |
| The salute: Classic Cammy with P1 up, Cammy with P1 out | Bison in his own colours in both |
| The same two matches go on | Win quote, then the map |
| Ken with partner M. Bison, the teleport | Teal from start to end, then his own colours, as when he is P1 |
| Partner Cammy's Cannon Spike with P1 out, recorded | 5 of 5 calls heard (0.36 to 0.50) |
| Classic Cammy burnt by Dhalsim, two runs | Two sets of colours for 36 frames, then her own; P1's row unchanged |
| Arcade as Ken, 600 frames | 600 game loops |
| Ryu's course with Classic Cammy | Eight fights, assisted, and into the ending; 291 to 299 game loops in 300 frames |

The new unit tests fail without the changes.

Before the fix, on the 0.7.7 disc (`EXP-0126/release`), the pose was forced in the same two
cases, `qa` with P1 up and `qb` with P1 out. Both times Bison was white and lilac and the game
then stopped on a dark stage with no quote (`z2-a.png`, `z2-end.png` in each).

## Does the partner hold back super combos? (DRA-028)

Yes, and it is not by design. Sakura as the partner and Sakura as the opponent, with every
meter kept full and P1 standing still. "Chose" counts the CPU script's check of the meter
passing (`0x06082CF6`); it does not always lead to a super, since the script may open with a
kick or a jump.

| Who | Against | Frames | Chose | Supers |
|---|---|---|---|---|
| Opponent | P1, who stands still | 11,340 | 20 | 19 |
| Partner | The opponent, who fights | 11,340 | 11 | 5 |
| Partner | The opponent, who stands still | 5,820 | 1 | 1 |

Both run the stock CPU scripts. Why the partner's choose a super so seldom is not known.

Fighters without CPU scripts (Cammy, Evil Ryu, the other Sakura) have our own AI
([EXP-0115](../EXP-0115/README.md)). It tries a super in 2 of 16 choices, only from 64 to
120 pixels away and not while the opponent jumps. With a full meter Cammy did one in 3,150
frames, in one run.

In play the meter is also shared, so what P1 spends the partner has not.

## Rejected on the way

- Counting supers by the flash flag every six frames: too slow to give a sample.
- That a super chosen and not done is a fault. The two traced opened with a kick and a jump.

## Not checked

- Whether a knockout's sound cuts the cry of a partner who falls first.
- The salute on a console.

Colin later confirmed a shocked partner's colours on a console (2026-12-28).

## Also from the console run

Colin confirms on a Saturn: no strips while playing (DRA-014), throws by and of the partner
(DRA-023), and the look of the "Ultimate" title, loading screen and credits (ULT-001 to
ULT-003).

## Reproduction

```sh
./invenv.sh python -B -m research.experiments.EXP-0027.build_combined \
    local/disc_images/saturn_gold_us build/EXP-0137/fix2 \
    local/evidence/EXP-0003/track1-files.json \
    local/evidence/EXP-0005/final-isolated/run.wav \
    local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin \
    --cammy-demo final --colours on --dramatic talk --gallery path/to/track1.bin \
    --branding ultimate
QA=EXP-0137 GOLD_IMAGE=build/EXP-0137/fix2 bash research/experiments/EXP-0093/start.sh NAME
```

The scripts are in the evidence folder: `new.py` starts a pair, `tele.py` the teleport,
`burn.py` the burn,
`rec2.py` the voices, `sc.py` and `tr.py` the supers. [evidence.tsv](evidence.tsv) lists the
logs, pictures and recordings. They stay local.
