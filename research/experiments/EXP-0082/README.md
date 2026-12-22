# EXP-0082 — Cammy’s two arcade endings

ART-012 · DONE · 2026-12-22 · Confirmed within two assisted MAME routes

## Question and controls

When the purple field gives way to Bison, does Alpha 3 redraw Cammy?
Compare the foreground before and after translation. Capture X-Men first
as an independent source of reactions and a Classic colour example. The
[profile](../../../docs/cammy_art_profile.md) separates visual interpretation
from measurements.

## Reproduction

Stock MAME 0.289, Python 3.13.13, Pillow 13.0.0, FFmpeg 9.0.1. Use the
[catalogued](../../../references/README.md) Europe sets SRC-004 961004
and SRC-006 980904 plus QSound. Archive SHA-256 checked. Use fresh
per-run directories under local/evidence/EXP-0082. Existing EXP-0081
inputs supply A1 and the earlier gallery. No Mednafen or hardware run.

```sh
e=research/experiments/EXP-0082
b=build/EXP-0082
mkdir -p "$b"
STOP=13400 FIRST=13500 bash "$e/run.sh" xmvsf story 18300 100
INITIALS=1 HIT=1 VALUE=1 STOP=30200 FIRST=30200 bash "$e/run.sh" sfa3 clear 39700 150
bash "$e/encode.sh" xmvsf story 13500 18300
bash "$e/encode.sh" sfa3 clear 30200 38000
./invenv.sh --with pillow==13.0.0 python -B research/experiments/EXP-0081/profile.py
./invenv.sh --with pillow==13.0.0 python -B "$e/review.py"
for f in writes.tsv stills.tsv figure.tsv; do diff "$e/$f" "$b/$f"; done
shasum -a 256 "$b/frames.tsv"
for f in "$b"/*.mp4; do ffprobe -v error -count_frames -show_entries stream=codec_name,width,height,avg_frame_rate,nb_read_frames,duration "$f"; done
```

## Route and verification

The Lua callback counts frames from autoboot. Controls are the EXP-0081
selections with host input disabled and dummy video, background mode and
sound off. Neither game’s story dispatcher was forced. The earlier
no-write controls used `DUMP=1 bash "$e/run.sh" GAME base 5700 150`
for each short name to inspect the two life fields. Temporary 68000 RAM
writes shorten combat. [Write ledger](writes.tsv) gives frame, hexadecimal
address and original/replacement words for every change in the final runs.
No source edits or save states.

- X-Men selects Cammy and Wolverine. Zero FF4610 and FF4E10 for opposing
  fighters, including the last fight against Wolverine. Last write 13282.
  The final duel, Cammy’s memory-loss narration, Psylocke and Delta Red
  identify the route. Stop after the three illustrations as the starfield
  credits begin. The remainder of the staff roll is outside this clip.
- Alpha 3 selects Cammy. During FF8004=4 lower FF8850 to one and use
  forward plus repeated heavy punch. Zero left Honda fighting and FFFF
  stalled the knockout. Bison’s final round shows FINISH at 30150 in the
  pilot. Last change 29660, release controls at 30200. Three name-entry
  presses at 30600, 30620 and 30640 clear the overlay before the portrait.
  Cammy, Bison’s copy dialogue and the Doll rescue establish the route.
  Keep the staff roll because it carries the rescue and final portrait.
  End on GAME OVER before rankings. These are assisted clears.

## Evidence and limits

[Stills](stills.tsv) index unmodified 384 × 224 originals. The local
frames.tsv covers every PNG in both playback intervals, 12,602 files,
1,162,801 manifest bytes, SHA-256
`43be69596f90fa38e8f4606d01b45de89c80a2a7bba5f6517b129fe2697b6570`.
Silent MP4s use 3× nearest-neighbour storage pixels, 15625/262 fps from
MAME’s 8 MHz pixel clock and 512 × 262 timing. Use PNGs for colour work.

| Playback | Decoded frames | Bytes | SHA-256 |
| --- | ---: | ---: | --- |
| xmvsf.mp4 | 4801 | 19581876 | dc4889dc82658241deb66cc994c1eec1c8bba327264ff4a38926070aa22e047a |
| sfa3.mp4 | 7801 | 91672938 | 09d834e96ed2ca32fa585c848363a78f08d7b24ed15c4dc01453b775973bed60 |

Alpha 3 frame 31800, rows 0–127, minus the eight colours sampled at
x=0–119, leaves [25 colours](figure.tsv) and 7,910 pixels. All match
at x−80 in 32100. A1 and 33700 match in (0,35,81,55) as x,y,w,h.
X-Men’s window is (112,32,160,96). Its 16914–16940 sample contains
13 RGB states. Changed colours have R=255, B=0 and G=68 through 204
in steps of 17. No claim about storage or an exhaustive variant survey.
