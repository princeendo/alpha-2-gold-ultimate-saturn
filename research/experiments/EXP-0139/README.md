# EXP-0139 — The 0.7.8 test disc

Task: REL-017
Status: DONE. Run on a console on 2026-12-27: M. Bison's teleport and supers are right and
nothing tore on Sakura's stage. Evil Ryu, as the partner, does supers, and has his colours
back after a burn. The line before each fight has P1's picture, a fault of this
disc, fixed in [EXP-0140](../EXP-0140/README.md). An opponent
M. Bison in black turns red when burnt, an older fault, fixed in
[EXP-0141](../EXP-0141/README.md).
Confidence: CONFIRMED for the checks below.

## The disc

0.7.7 ([EXP-0126](../EXP-0126/README.md)) with the four fixes of
[EXP-0137](../EXP-0137/README.md) and the partner's super combos of
[EXP-0138](../EXP-0138/README.md), which list the changes. `RELEASE=0.7.8` in
[release.sh](../EXP-0036/release.sh) makes it: Track 1
`428830b97ea91769e4e3fab04518babc4341f0292c99d800d6aab6c38a9b3354`, 492,339,456 bytes. It is
byte for byte build `b` of EXP-0138.

It has no patch and is not published, for the reason given for 0.7.2.

## Result

Mednafen, `-sound.volume 0`.

| Check | Cartridge | Run | Result |
|---|---|---|---|
| Two Dramatic Battle courses to the ending, assisted | 4 MiB | EXP-0138 | Pass, on the identical build |
| Arcade as Ken, 600 frames | 4 MiB | `arcade` | Pass: 600 game loops |
| The same | none | `nocart` | Pass: 600 game loops |

The copy on the homelab has the right checksums.

## Not checked

- The faults of EXP-0137 were each checked on that experiment's build, not again here.
- A console.

## Reproduction

```sh
ALPHA2_TRACK1=path/to/alpha2-track1.bin RELEASE=0.7.8 \
    bash research/experiments/EXP-0036/release.sh build
export QA=EXP-0139 GOLD_IMAGE=build/EXP-0139/release
GOLD_CART=extram4 bash research/experiments/EXP-0093/start.sh arcade
./invenv.sh python research/experiments/EXP-0093/play.py local/evidence/EXP-0139/arcade \
    menu "row 1" "pick 01" "wait 6000" "save fight" \
    "speed 600 toward,toward+a,b,toward,c,x -"
```

`nocart` is the same with `GOLD_CART=none`. [evidence.tsv](evidence.tsv) lists the logs.
They stay local.
