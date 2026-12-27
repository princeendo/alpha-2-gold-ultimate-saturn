# EXP-0122 — The 0.7.6 test disc

Task: REL-015
Status: DONE. Not yet run on a console.
Confidence: CONFIRMED for the checks below.

## The disc

0.7.5 ([EXP-0120](../EXP-0120/README.md)) with the fix of
[EXP-0121](../EXP-0121/README.md), which lists the changed bytes. `RELEASE=0.7.6` in
[release.sh](../EXP-0036/release.sh) makes it: Track 1
`3996a872470a5555c68ff49479c690f0c48cff9b66186e08848fabbf184519d2`, 492,337,104 bytes. It is
byte for byte the build `a` of EXP-0121.

It has no patch and is not published, for the reason given for 0.7.2.

## Result

Mednafen, 4 MiB, `-sound.volume 0`; "assisted" means that the debugger set lives.

| Check | Run | Result |
|---|---|---|
| Ryu's Dramatic Battle course with classic Cammy, assisted | `course` | Pass: eight fights, the ending (main state 1.5; no credits, corrected in EXP-0124), the name entry over GAME OVER as after any clear, and back to the title; 290 to 299 game loops in 300 frames |
| Arcade as Ken, 600 frames | `arcade` | Pass: 600 game loops |

The throws were checked in EXP-0121 on this same image.

The copy on the homelab has the right checksums.

## Reproduction

```sh
ALPHA2_TRACK1=path/to/alpha2-track1.bin RELEASE=0.7.6 \
    bash research/experiments/EXP-0036/release.sh build
export QA=EXP-0122 GOLD_IMAGE=build/EXP-0122/release
bash research/experiments/EXP-0093/start.sh course
./invenv.sh python research/experiments/EXP-0093/play.py local/evidence/EXP-0122/course \
    menu "row 6" "pick 00,classic" "course toward,toward+a,b,toward,c,x"
bash research/experiments/EXP-0093/start.sh arcade
./invenv.sh python research/experiments/EXP-0093/play.py local/evidence/EXP-0122/arcade \
    menu "row 1" "pick 01" "wait 6000" "save fight" \
    "speed 600 toward,toward+a,b,toward,c,x -" "snap after"
```

[evidence.tsv](evidence.tsv) lists the logs and pictures. They stay local.
