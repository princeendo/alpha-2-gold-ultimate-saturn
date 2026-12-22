# EXP-0074 — Dan's ending scenes drawn from his scene routine

Task: ART-004
Status: DONE
Confidence: SUPPORTED (one ending of 18: Dan's three scenes equal the captures pixel for pixel; emulator only)

## Observation and hypothesis

[EXP-0073](../EXP-0073/README.md) decoded the ending pictures but placed
every layer by fitting it to a captured still. Hypothesis: one scene routine
(Dan's, `0x0606A09C`) and the tables it reaches hold everything needed to
draw his scenes: scroll positions, palette loads, and which sprite records
go where. Drawing them from disc data alone then reproduces the captured
stills exactly.

## Controlled change and prediction

No image byte changed. Prediction: [scenes.py](scenes.py), which reads only
`0.BIN`, `ENDING.Z` and `ENDING0C.PAK`, gives the picture window of each of
Dan's three stills pixel for pixel, and the window rectangle itself.

## Inputs, tool versions, and configuration

- `0.BIN` and `ENDING.Z` as in EXP-0073; `ENDING0C.PAK` 208,896 bytes
  `f721d8c0b7efc6cb9b6a61737427d829080dec4f3ad05e3eea109170582e56fc`.
- Stills `0C-Dan-01`–`03` and `index.csv` from EXP-0072 (frames 300, 894,
  1490 of Dan's ending).
- Disassembly for reading only: the Night Warriors Deluxe SH-2 decoder
  (`../night_warriors_deluxe/tools/sh2/disasm.py`, read-only, revision
  `876cd71`, MIT, unchanged), as in EXP-0052. `scenes.py` does not use it: it
  asserts the instruction words and literals it relies on.
- Run-time leads: [trace.py](trace.py) drives the EXP-0063 Beetle Saturn
  core (identity and reason in EXP-0072) from `clear.state` with fighter ID
  `0C`, sound discarded, and logs the VDP2 register shadow `0x060539C0`
  and the palette buffer `0x06053C0C` through the core's memory pointer. It
  also saved high work RAM at frames 300, 894 and 1490. These RAM reads
  were not checked against a stock debugger dump; they only pointed at what
  to read and confirm the scroll and palette writes below.
- Python 3.13.13, Pillow 13.0.0, NumPy 2.5.5.

## Procedure and exact commands

```sh
py() { ./invenv.sh --with pillow==13.0.0 --with numpy==2.5.5 python -B "$@"; }
exp=research/experiments/EXP-0074
ENDINGS_EVIDENCE=local/evidence/EXP-0072 py -u $exp/trace.py 12 300 894 1490 \
  2>&1 | grep -E '^[0-9]+ |^end' > local/evidence/EXP-0072/trace-0C.log
python3 -I ../night_warriors_deluxe/tools/sh2/disasm.py build/EXP-0073/files/ENDING.Z \
  --base 0x06066000 --start 0x0606A09C --end 0x0606A3BC
py $exp/scenes.py build/EXP-0073/files build/endings/scenes \
  build/endings/stills build/endings/index.csv
```

## Observed result and evidence

**Dan's routine** (`0x0606A09C`–`0x0606A3BB`, entry from `0x0604EBF4[0C]`)
is a step machine: sub-step handlers from `0x0607A54C[word 0x0604F36C]`.
What it writes, and the frame the trace saw it:

| Step | Code | Writes | Trace |
| --- | --- | --- | --- |
| Start | `0606A0B0` | Shadow `+20` = `000F` (all four layers on), NBG0 scroll (`+70`, `+74`) = (`10`, `300`), NBG2 scroll (`+90`, `+92`) = (`10`, `100`), NBG1 scroll 0; makes objects 5–8 | Frame 278 |
| Scene 2 | `0606A1F0` | NBG0 y scroll = `200` | Frame 875 |
| Scene 3 | `0606A250` | NBG0 y scroll = `100`, NBG2 y scroll = 0; 22 palette banks from `0x0607A194` to banks `20`–`35` (`0x0601B500(source, 2, n)`); makes object 9 | Frame 1471 |

Each scene also calls `0x0603015C(messages 0x0607A4FC, timings 0x0607A540,
scene)` for the text, as Bison's routine does (EXP-0053).

**Picture objects.** `0x0601C13A` gives a free object; the routine sets its
type `0x63` and a number. The handler (`0x0606D510`, states from
`0x0607DB94`) reads entry *number* of a table of 85 twelve-byte entries at
`0x0607D674`:

| Word | Meaning |
| --- | --- |
| 0, 1 | x, and y (stored as `0x100 − y`) |
| 2 | Animation: pointer `0x0607DA70[word]` |
| 3 | High byte to object `+0E` (0 for 76 entries, 2 for 9), low byte to `+09` (draw list 3–7) |
| 4 | Colour word (`5000` for 81 entries, `7000` for 3, `2000` for 1) |
| 5 | Bytes to `+0C` and `+0D` |

An animation is 12-byte frames `(frames shown, flags, record offset)`; flag
`8000` marks the frame it rests on, and offset `FFFF` shows nothing. 38 of
the 85 have more than one frame. The record offset is into the ending's
layout block (EXP-0073). The screen origin routine `0x0601381C` gives
(x − 16, y − 16) for an object with `+0E` = 0; a non-zero `+0E` subtracts a
scroll position from `0x06046580[+0E]` (read, not tested).

Dan's objects: 5–8 show records `0000`, `000C`, `0018`, `0024` for one
frame and then nothing, and are freed at the next scene (EXP-0075);
object 9 at (192, 96) rests on record `0030`, the
67-tile foreground of scene 3.

**Model and result.** With these rules `scenes.py` draws each screen:

- NBG1 (pages 2 and 3, priority 2), NBG0 (page 4, priority 3), sprites of
  colour word `5xxx` (above NBG0), NBG2 (pages 0 and 1 as 8x8 cells,
  priority 4: the blue frame and text box). The priorities are the
  per-fighter bytes `03 02 04 07` at `0x0604EAD0[0C]`.
- A layer shows plane row (784 − y scroll + screen row) and column (x
  scroll + screen column). 784 fits both NBG0 and NBG2 in all three scenes
  and agrees with D-070.
- An object's origin is (x − 16, 240 − y) (`0x0601391C`), and its record's
  tiles are placed from there. Corrected in
  [EXP-0075](../EXP-0075/README.md): this first read (x − 32, 256 − y),
  two measured offsets that made up for a swapped x and y in EXP-0073's
  placement decoder.
- The picture window is the hole in NBG2.

| Scene | Window from NBG2 (screen) | Curated crop (frame, 8 lines lower) | Window pixels equal |
| --- | --- | --- | ---: |
| 1 | 80, 16, 192x96 | 80, 24, 192x96 | 18,432 of 18,432 |
| 2 | 80, 16, 192x96 | 80, 24, 192x96 | 18,432 of 18,432 |
| 3 | 64, 16, 224x128 | 64, 24, 224x128 | 28,672 of 28,672 |

Against the full captured frames the whole screen is equal in rows 0–159;
the only unequal pixels are the text glyphs in the box (rows 168–199),
which the script does not draw. Scene 3 was 84.1% in EXP-0073's fit: its
"table and floor strips" were a limit of that fit, not a run-time effect.

| File (ignored `build/endings/scenes/`) | Bytes | SHA-256 |
| --- | ---: | --- |
| `0C-Dan-scene1.png` | 7873 | `de7e1fa52861813b3830413230e0e45e2b12531a14459813de167d34d6e2263b` |
| `0C-Dan-scene2.png` | 12868 | `b2c9883f3b8e500e62ea24ac5f939566accbaa5e66edcb95482327d9ba4f43c0` |
| `0C-Dan-scene3.png` | 16668 | `9afb3f408cb833d507b41639708dd105ff5d9192fe0617caa2c1e93421040092` |
| `objects.csv` | 5199 | `877f1703cfa8b16e94922817d46de5208815ba4056b591be6692a2bccf87fbcb` |

Trace log `local/evidence/EXP-0072/trace-0C.log`
`fc87a247d7e79249eab008005a8982f2018f33aea3edbcf4dcce9f52ad097464`.

## Conclusion and uncertainty

The hypothesis holds for Dan: his routine, the object table and his pack
are enough to draw all three scenes without a capture.

Limits:

- One ending. The other 17 routines are not read; many make objects of
  other types with their own handlers (EXP-0075).
- The scene facts are entered by hand in `scenes.py` and asserted against
  the bytes; nothing executes the routine.
- Taken from the trace or measured, not found in code: the constant 784,
  the common display set-up (map registers `18`, `10`/`14`,
  `02`; character and plane sizes), and sprite priority 3 for colour word
  `5xxx`.
- A drawn scene is its resting state: objects that show for one frame
  (Dan's 5–8), fades and the text are left out. When objects 5–8 are
  restarted is not known.
- NBG1 is empty in Dan's pack, so its scroll rule is untested.
- Emulator only; RAM reads through the core were not validated against a
  stock debugger dump.

## Reproduction

Run the commands above after EXP-0073's extraction and EXP-0072's stills.
`scenes.py` alone needs only the three disc files; it stops if a byte it
relies on differs.
