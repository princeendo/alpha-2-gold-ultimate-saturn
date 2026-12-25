# EXP-0113 — The 0.7.2 test disc

Task: REL-011
Status: DONE in Mednafen. Not run on a console.
Confidence: CONFIRMED for the checks below.

## The disc

0.7.1 ([EXP-0110](../EXP-0110/README.md)) with the older Alpha 2's gallery
([EXP-0111](../EXP-0111/README.md)) and its row on Mode Select
([EXP-0112](../EXP-0112/README.md)). `RELEASE=0.7.2` in
[release.sh](../EXP-0036/release.sh) makes it: Track 1
`eea36dec98737f5c26756b2e0851a4199194c689be85f5d35f3a2d9ad1b75338`, 492,320,640 bytes. It is
byte for byte the build that EXP-0112 checked.

It has no patch, and is not published. A patch would carry the pictures of another disc,
which is Colin's decision (GAL-001).

## Result

The checks of EXP-0112 are of this same image. The pictures move the files after them on
the disc, so two long checks of 0.7.1 were run again. Mednafen, 4 MiB, `-sound.volume 0`;
"assisted" means that the debugger set lives.

| Check | Run | Result |
|---|---|---|
| Ryu's whole Dramatic Battle course with Dan, assisted | `course` | Pass: eight fights, the ranking and the game-over screen, then the title sequence. 295 to 300 game loops in 300 frames, as in 0.7.1. |
| Cammy's ending, her first fight made the last | `ending` | Pass: her ending, the credits and the congratulations picture. The last message goes to black after about 375 frames, as in 0.7.1. |

## Location

The homelab, `Inbox/Archives/Alpha2GoldUltimate-Saturn-2026-12-25-v072-test`, with a
`README.txt` of what to try and `SHA256SUMS`. The three disc files passed `sha256sum -c` there.

## Not covered

- A physical Saturn.
- Versus, Training and Survival beyond their select screens on this disc.

## Reproduction

```sh
ALPHA2_TRACK1=path/to/track1.bin RELEASE=0.7.2 \
    bash research/experiments/EXP-0036/release.sh build
export QA=EXP-0113 GOLD_IMAGE=build/EXP-0113/release
bash research/experiments/EXP-0093/start.sh course
./invenv.sh python research/experiments/EXP-0093/play.py local/evidence/EXP-0113/course \
    menu "row 6" "pick 00,0C" "course toward,toward+a,b,toward,c,x"
```

[evidence.tsv](evidence.tsv) lists the logs and pictures. They stay local.
