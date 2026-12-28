# EXP-0144 — The 0.7.9 test disc

Task: REL-018
Status: DONE. Not yet run on a console.
Confidence: CONFIRMED for the checks below.

## The disc

0.7.8 ([EXP-0139](../EXP-0139/README.md)) with the fixes of
[EXP-0140](../EXP-0140/README.md) and [EXP-0141](../EXP-0141/README.md), the partner's super
combos of [EXP-0142](../EXP-0142/README.md) and the second cursor of
[EXP-0143](../EXP-0143/README.md), which list the changes. `RELEASE=0.7.9` in
[release.sh](../EXP-0036/release.sh) makes it: Track 1
`2797e917b5f1211177b2098599b789bcf10d0b4d35abc548909bfaba401348f5`, 492,339,456 bytes. It is
byte for byte build `nine` of EXP-0143.

It has no patch and is not published, for the reason given for 0.7.2.

## Result

Mednafen, `-sound.volume 0`.

| Check | Cartridge | Run | Result |
|---|---|---|---|
| Arcade as Ken, 600 frames | 4 MiB | `arcade` | Pass: 600 game loops |
| The same | none | `nocart` | Pass: 600 game loops |
| A Dramatic Battle course as Ken with Evil Ryu, each fight won with help from the debugger | 4 MiB | `course` | Pass: eight fights, the ending and the title; 281 to 298 game loops in 300 frames |

The copy on the homelab has the right checksums.

## Not checked

- The changes were each checked in their own experiment, not again here.
- A console, and the salute of EXP-0137 on this disc. The unit tests of that fix pass.

## Reproduction

```sh
ALPHA2_TRACK1=path/to/alpha2-track1.bin RELEASE=0.7.9 \
    bash research/experiments/EXP-0036/release.sh build
export QA=EXP-0144 GOLD_IMAGE=build/EXP-0144/release
GOLD_CART=extram4 bash research/experiments/EXP-0093/start.sh arcade
./invenv.sh python research/experiments/EXP-0093/play.py local/evidence/EXP-0144/arcade \
    menu "row 1" "pick 01" "wait 6000" "save fight" \
    "speed 600 toward,toward+a,b,toward,c,x -"
```

`nocart` is the same with `GOLD_CART=none`. `course` takes the steps `menu "row 6"
"pick 01,00+2" "wait 6000" state "course toward,toward+a,b,toward,c,x"`: two presses of Start
on Ryu give Evil Ryu. [evidence.tsv](evidence.tsv) lists the logs. They stay local.
