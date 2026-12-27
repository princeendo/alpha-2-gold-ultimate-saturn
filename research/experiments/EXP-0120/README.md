# EXP-0120 — The 0.7.5 test disc

Task: REL-014
Status: DONE. Run on a console on 2026-12-26; see [EXP-0121](../EXP-0121/README.md).
Confidence: CONFIRMED for the checks below.

## The disc

0.7.4 ([EXP-0118](../EXP-0118/README.md)) with the fixes of
[EXP-0119](../EXP-0119/README.md), which lists the changed bytes. `RELEASE=0.7.5` in
[release.sh](../EXP-0036/release.sh) makes it: Track 1
`7bbbd33184eec0bedf023a59d7656530f0191fa16a0e21a07fcb28f420fa36dd`, 492,337,104 bytes. It is
byte for byte the build `strips5` of EXP-0119.

It has no patch and is not published, for the reason given for 0.7.2.

## Result

Mednafen, 4 MiB, `-sound.volume 0`; "assisted" means that the debugger set lives.

| Check | Run | Result |
|---|---|---|
| Ken's Dramatic Battle course with M. Bison, assisted | `course` | Pass: eight fights and on to the ending, 289 to 300 game loops in 300 frames |
| Arcade as Ken, 600 frames | `arcade` | Pass: 600 game loops |

The meter, voices, beret, cloak and colour copies were checked in EXP-0119, the meter on this
same image and the rest on one that differs from it only in the meter of classic Cammy.

The copy on the homelab has the right checksums.

## Reproduction

```sh
ALPHA2_TRACK1=path/to/alpha2-track1.bin RELEASE=0.7.5 \
    bash research/experiments/EXP-0036/release.sh build
export QA=EXP-0120 GOLD_IMAGE=build/EXP-0120/release
bash research/experiments/EXP-0093/start.sh course
./invenv.sh python research/experiments/EXP-0093/play.py local/evidence/EXP-0120/course \
    menu "row 6" "pick 01,0A" "course toward,toward+a,b,toward,c,x"
bash research/experiments/EXP-0093/start.sh arcade
./invenv.sh python research/experiments/EXP-0093/play.py local/evidence/EXP-0120/arcade \
    menu "row 1" "pick 01" "wait 6000" "save fight" \
    "speed 600 toward,toward+a,b,toward,c,x -" "snap after"
```

[evidence.tsv](evidence.tsv) lists the logs and pictures. They stay local.
