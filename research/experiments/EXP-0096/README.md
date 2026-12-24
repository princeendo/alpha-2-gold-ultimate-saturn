# EXP-0096 — Cammy's Arcade run as player 2, and her air guard

Tasks: CAM-026, CAM-038
Status: DONE (the fault found, CAM-038, is fixed in [EXP-0097](../EXP-0097/README.md))
Confidence: CONFIRMED in Mednafen 1.32.1. Not run on a console.

## Questions

1. Does Cammy's Arcade run hold when only pad 2 plays? Every earlier clear used pad 1.
2. Does Classic Cammy take a hit in the air that Alpha Cammy can guard?

All runs used the 0.4.0 image ([EXP-0095](../EXP-0095/README.md), Track 1
`b6cd54c6…feb57`) with `-sound.volume 0`.

## Arcade as player 2

Cold boot, every press on pad 2, her rival counter (P2 `+0xE4`, `0x0604FA68`) poked to 5
and the opponent's life lowered by the debugger.

| Check | Alpha, no cart | Alpha, 4 MiB | Classic, no cart | Classic, 4 MiB |
|---|---|---|---|---|
| Selection and first fight, right look | pass | pass | pass | pass |
| Met Dhalsim, Shin Akuma and Bison, then the ending, credits and title | pass | pass | pass | pass |
| All four ending pictures equal the approved ones | pass | pass | pass | pass |
| SH-2 exceptions | 0 | 0 | 0 | 0 |
| Beret on the map between fights | blue, right | blue, right | **green, should be red** | **green, should be red** |

Her VS and WINNER portraits, exchanges, life-bar portrait and Game Over figure were
looked at in sampled pictures from one Alpha and one Classic run, and are right.

**The fault (CAM-038).** Classic's beret is red on all 32 map pictures of each P1 run in
EXP-0095 and on none of 33 in each P2 run. The map draws the human's figure from sprite
base `0x8800` on either side. The dispatcher at `0x060498DC` (EXP-0059, now EXP-0086's
`fight_colours.dispatcher`) reads that base as P1 and so tests P1's mark, `0x0604F6A3`,
not P2's, `0x0604FAA3`. On a saved P2 map the marks were `00` and `01`; writing `01` to
P1's turned the beret red. It is cosmetic. 0.2.0 and
0.3.0 carry the same base test, so they should show it too; they were not run.

The score ranking draws a Classic run's Cammy in blue for both P1 and P2.

## Air guard

Versus, no cart, Cammy (P1) against Ryu. [airguard.py](airguard.py) throws a light
Hadouken and jumps straight up some frames later, holding away or not. Life starts at 144.

| Jump after the throw starts | Alpha, holding away | Alpha, no input | Classic, holding away | Classic, no input |
|---|---|---|---|---|
| 0 frames | 143 | 138 | 138 | 136 |
| 4 frames | 143 | 138 | 138 | 137 |
| 8 frames | 143 | 137 | 137 | 137 |
| On the ground (control) | 143 | 139 | 143 | 138 |

**Classic cannot guard in the air, as designed.** Holding away, Alpha goes from her jump
into state `01000304`, tucks up and loses 1. Classic stays in `01000301` and is hit.
Both guard the same fireball on the ground. The damage of a hit varies by a point or two.
This agrees with Colin's console report of 2026-12-11.

## Harness notes

- `observe.py` has a `side 2` step, and `qa.sh` has `p2-LOOK-CART` runs.
- The EXP-0083 ending check chose the expected look by the start of the run's name, so
  the Classic runs first failed against Alpha's pictures. It now looks for `classic`
  anywhere in the name.

## Not covered

A physical Saturn, 1 MiB, a P2 continue, the other five colours as P2, a player joining
mid-run, and any attack other than the light Hadouken in the air.

## Reproduction

```sh
mkdir -p build/EXP-0096 && ln -s ../EXP-0095/release build/EXP-0096/release
printf '%s\n' p2-{cammy,classic}-{none,extram4} |
  QA=EXP-0096 xargs -P 4 -n 1 bash research/experiments/EXP-0084/qa.sh
./invenv.sh --with pillow==13.0.0 python -m research.experiments.EXP-0083.check \
  build/EXP-0095/release-files local/evidence/EXP-0096/p2-* --approved build/cammy-v5
r=research/experiments/EXP-0096
for look in cammy classic; do
  bash $r/versus.sh $look none
  ./invenv.sh python -B $r/airguard.py local/evidence/EXP-0096/air-$look -6 0 4 8
done
```

Evidence stays under `local/evidence/EXP-0096/`, listed in [evidence.tsv](evidence.tsv).
