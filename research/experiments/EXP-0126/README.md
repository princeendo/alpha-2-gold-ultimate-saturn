# EXP-0126 — The 0.7.7 test disc

Task: REL-016
Status: DONE. Not yet run on a console.
Confidence: CONFIRMED for the checks below.

## The disc

0.7.6 ([EXP-0122](../EXP-0122/README.md)) with `--branding ultimate`: the title and the
credits line of [EXP-0124](../EXP-0124/README.md) and the loading screen of
[EXP-0125](../EXP-0125/README.md), which list the changed bytes. `RELEASE=0.7.7` in
[release.sh](../EXP-0036/release.sh) makes it: Track 1
`fed3887fa4763101b81506c8327332eb95b26631f405df42ffb3887db0decebb`, 492,337,104 bytes. It is
byte for byte the build `ultimate` of EXP-0125.

It has no patch and is not published, for the reason given for 0.7.2.

## Result

Mednafen, `-sound.volume 0`; "assisted" means that the debugger set lives.

| Check | Cartridge | Run | Result |
|---|---|---|---|
| Ryu's Dramatic Battle course with classic Cammy, assisted | 4 MiB | `course` | Pass: eight fights, the ending, the name entry, back to the title sequence; 281 to 300 game loops in 300 frames |
| Arcade as Ken, 600 frames | 4 MiB | `arcade` | Pass: 600 game loops |
| The same fight lost, assisted; the countdown, GAME OVER, the title | 4 MiB | `arcade` | Pass: the word is on the title |
| GALLERY from Mode Select, then EXIT to the title | none | `gallery` | Pass: the word is on the title |

The last two are the ways back that EXP-0125 had not covered. Neither shows the stone
loading screen, only `NOW LOADING` on black.

The copy on the homelab has the right checksums.

## Rejected on the way

The first lost fight stood still after the knock-out. The script did it: a beaten fighter's
life is `0xFFFF`, and it set any life above 1 to 1, over and over. With life set once a
round the match goes on.

## Not checked

- The credits were not watched again on this build; EXP-0124 did so on the one before
  it, and only the place of one later line, `TAKAPON`, has changed since.
- A console, and how much of the title a television hides.

## Reproduction

```sh
ALPHA2_TRACK1=path/to/alpha2-track1.bin RELEASE=0.7.7 \
    bash research/experiments/EXP-0036/release.sh build
export QA=EXP-0126 GOLD_IMAGE=build/EXP-0126/release
bash research/experiments/EXP-0093/start.sh course
./invenv.sh python research/experiments/EXP-0093/play.py local/evidence/EXP-0126/course \
    menu "row 6" "pick 00,classic" "course toward,toward+a,b,toward,c,x"
bash research/experiments/EXP-0093/start.sh arcade
./invenv.sh python research/experiments/EXP-0093/play.py local/evidence/EXP-0126/arcade \
    menu "row 1" "pick 01" "wait 6000" "save fight" \
    "speed 600 toward,toward+a,b,toward,c,x -" "load fight" \
    "weak 1" "until 1.2.2.0 3000" "wait 3000" "weak 1" "until 1.3 3000" "watch 3000"
GOLD_CART=none bash research/experiments/EXP-0093/start.sh gallery
./invenv.sh python research/experiments/EXP-0093/play.py local/evidence/EXP-0126/gallery \
    menu "press up" "press up" "press up" "press a" "idle 300" "snap open" \
    "press start" "idle 130" "press down" "press a" "idle 900" "snap title"
```

The lost fight and the gallery were driven by scratch scripts with the same steps; the
commands above for those two were not run as written.

[evidence.tsv](evidence.tsv) lists the logs and pictures. They stay local.
