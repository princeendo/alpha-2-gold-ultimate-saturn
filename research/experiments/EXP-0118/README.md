# EXP-0118 — The 0.7.4 test disc

Task: REL-013
Status: DONE in Mednafen. Not run on a console.
Confidence: CONFIRMED for the checks below.

## The disc

0.7.3 ([EXP-0116](../EXP-0116/README.md)) with the two fixes for tearing of
[EXP-0117](../EXP-0117/README.md), which lists the changed bytes. `RELEASE=0.7.4` in
[release.sh](../EXP-0036/release.sh) makes it: Track 1
`9dc24491b7a2e3ecfeeec9bea7e05977effeabb9fcba12868e14fc0a63e1cca2`, 492,337,104 bytes. It is
byte for byte the build `late2` that EXP-0117 measured.

It has no patch and is not published, for the reason given for 0.7.2.

## Result

Mednafen, 4 MiB, `-sound.volume 0`; "assisted" means that the debugger set lives.

| Check | Run | Result |
|---|---|---|
| Ken's Dramatic Battle course with M. Bison, assisted | `course` | Pass: eight fights and on to the ending. For the speed see below |
| Arcade as Ken against Adon, 900 frames (one fix is in all modes) | `arcade`, `arcade2` | Pass: 900 game loops in 900 frames; the picture is right |
| Arcade, 1200 blanks with [late.py](../EXP-0117/late.py) | `arcade2` | No cut, late or torn frame |

## Speed, and a fault of the tool

The course printed 288 to 310 "loops in 300 frames". More loops than frames cannot be, and
they came back with the line scroll fix and went without it, so it looked like a fault of the
disc. It is not. `speed` in [play.py](../EXP-0093/play.py) logged the instruction at
`0x06010300`, and an interrupt that lands there logs it twice; the fix moved the interrupt's
end by a few cycles. An event log of 200 frames had at most one pass of the main loop in each.
`speed` now logs `0x0600E65C`, and says 298 and 300 in 300 for the fight that said 306.

Passes of the main loop from the same saved fight, the fixes taken out in memory:

| Fight | Frames | Disc | Line scroll fix out | Both out |
|---|---|---|---|---|
| Ken and Bison, Adon, no input | 480 | 477 | 477 | 476 |
| Course fight 5 | 600 | 592 | 592 | |
| Course fight 6 | 600 | 593 | 593 | |
| Course fight 7 | 600 | 569 | 569 | |

So the fixes cost no speed. Loop counts of earlier experiments made with `speed` may be too
high by a few in 300. Putting the stock line count back in memory stopped another
fight; the likely cause is half of the old code in the cache, as both discs run.

## Location

The homelab, `Inbox/Archives/Alpha2GoldUltimate-Saturn-2026-12-26-v074-test`, with a
`README.txt` of what to try and `SHA256SUMS`. All files passed `sha256sum -c` there.

## Open

Whether the tearing on a console is gone (DRA-014).

## Reproduction

```sh
ALPHA2_TRACK1=path/to/track1.bin RELEASE=0.7.4 \
    bash research/experiments/EXP-0036/release.sh build
export QA=EXP-0118 GOLD_IMAGE=build/EXP-0118/release
bash research/experiments/EXP-0093/start.sh course
./invenv.sh python research/experiments/EXP-0093/play.py local/evidence/EXP-0118/course \
    menu "row 6" "pick 01,0A" "course toward,toward+a,b,toward,c,x"
bash research/experiments/EXP-0093/start.sh arcade
./invenv.sh python research/experiments/EXP-0093/play.py local/evidence/EXP-0118/arcade \
    menu "row 1" "pick 01" "wait 6000" "save fight" \
    "speed 900 toward,toward+a,b,toward,c,x -" "snap after"
./invenv.sh python research/experiments/EXP-0117/late.py \
    local/evidence/EXP-0118/arcade 1200 local/evidence/EXP-0118/arcade/fight.mc0
```

[evidence.tsv](evidence.tsv) lists the logs and pictures. They stay local.
