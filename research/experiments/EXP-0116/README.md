# EXP-0116 — The 0.7.3 test disc

Task: REL-012
Status: DONE in Mednafen. Not run on a console.
Confidence: CONFIRMED for the checks below.

## The disc

0.7.2 ([EXP-0113](../EXP-0113/README.md)) with the Dramatic Battle changes of
[EXP-0114](../EXP-0114/README.md) and [EXP-0115](../EXP-0115/README.md). `RELEASE=0.7.3`
in [release.sh](../EXP-0036/release.sh) makes it: Track 1
`4319ef2b04d851af7b96482789ae927d1e10ffad2994ea1a00b79c98c6313730`, 492,337,104 bytes. It is
byte for byte the build `ai6` of EXP-0115.

It has no patch and is not published, for the reason given for 0.7.2.

## Result

Mednafen, 4 MiB, `-sound.volume 0`; "assisted" means that the debugger set lives.

| Check | Run | Result |
|---|---|---|
| Ken's whole Dramatic Battle course with M. Bison, assisted | `course` | Pass: eight fights and on to the ending, 294 to 300 game loops in 300 frames |

## Location

The homelab, `Inbox/Archives/Alpha2GoldUltimate-Saturn-2026-12-25-v073-test`, with a
`README.txt` of what to try and `SHA256SUMS`. All files passed `sha256sum -c` there.

## Known fault

The tearing that Colin saw on a console is still in this disc
([EXP-0117](../EXP-0117/README.md)).

## Reproduction

```sh
ALPHA2_TRACK1=path/to/track1.bin RELEASE=0.7.3 \
    bash research/experiments/EXP-0036/release.sh build
export QA=EXP-0116 GOLD_IMAGE=build/EXP-0116/release
bash research/experiments/EXP-0093/start.sh course
./invenv.sh python research/experiments/EXP-0093/play.py local/evidence/EXP-0116/course \
    menu "row 6" "pick 01,0A" "course toward,toward+a,b,toward,c,x"
```

[evidence.tsv](evidence.tsv) lists the logs and pictures. They stay local.
