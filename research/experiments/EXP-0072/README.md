# EXP-0072 — Stock ending stills on macOS and their art style

Task: ART-002
Status: DONE
Confidence: SUPPORTED (emulator captures, measured from composed frames; no pack decode, no physical test)

## Observation and hypothesis

[EXP-0063](../EXP-0063/README.md) captured the 18 stock Arcade endings on a
Windows machine. Its outputs (`build/endings/`, `local/evidence/EXP-0063/`)
are not on the Mac, and no record describes the pictures' art style.
Hypothesis: the EXP-0063 scripts give the same frames with the macOS build
of the same libretro core, and the 86 curated crops are enough to measure
the style. Colin (2026-12-22): re-capture on the Mac, and leave Cammy's
project-added ending out.

## Controlled change and prediction

No image byte changed. `capture.py` and `stills.py` in EXP-0063 now take the
evidence folder from `ENDINGS_EVIDENCE` (default: EXP-0063's), load any
`mednafen_saturn_libretro.*` in it, and also look for the CUE under
`local/disc_images/saturn_gold_us/`. Prediction: each ending reaches the
credits and gives EXP-0063's count of unique frames.

Two picks in `stills.py` changed after the first build (see the result):

| Still | Was | Now | Reason |
| --- | ---: | ---: | --- |
| Rose 01 | 300 | 303 | 300 is three steps before the end of the fade-in; 303 is the first frame after it |
| Adon 02 | 900 | 899 | The kick shows only during a white flash (899–927); 899 is its faintest frame (+15 of 255 a channel), 900 is +30 |

## Inputs, tool versions, and configuration

- Disc: `SRC-001`, unchanged. CUE and both tracks match the
  [source inventory](../../../references/README.md) (checked by SHA-256
  before the run).
- BIOS `mpr-17933.bin`, 524,288 bytes, SHA-256 `96e106f7…330266f` (as EXP-0063).
- Core: Beetle Saturn libretro for macOS arm64, taken from the RetroArch
  install on this Mac (file dated 2026-10-02): `mednafen_saturn_libretro.dylib`,
  10,023,376 bytes, SHA-256
  `1b577c03292fd0cdac96eee9a6e2aaa79864edd0e88d964dbaa4198595f568fc`. Its
  strings name Mednafen `1.32.1`. It is not the Windows nightly EXP-0063 used.
  Reason for the core and not stock Mednafen: as in EXP-0063, the frontend
  reads every video frame and discards audio. No sound is output.
- macOS (Darwin 25.6.0, arm64), Python 3.13.13, Pillow 13.0.0, NumPy 2.5.5.

## Procedure and exact commands

From the repository root, with the core and a link to the BIOS in
`local/evidence/EXP-0072/`:

```sh
p=research/experiments/EXP-0063
export ENDINGS_EVIDENCE=local/evidence/EXP-0072
py() { ./invenv.sh --with pillow==13.0.0 --with numpy==2.5.5 python -B "$@"; }
py -u $p/capture.py 0 > $ENDINGS_EVIDENCE/ryu-run.log 2>&1
py -u $p/capture.py 1 2 3 4 5 > $ENDINGS_EVIDENCE/batch1.log 2>&1 &
py -u $p/capture.py 6 7 8 9 10 11 > $ENDINGS_EVIDENCE/batch2.log 2>&1 &
py -u $p/capture.py 12 13 14 15 16 17 > $ENDINGS_EVIDENCE/batch3.log 2>&1 &
wait
py $p/stills.py $(seq 0 17)   # per-ending frame archives
py $p/stills.py               # 86 crops, overview.png, index.csv, zip
py research/experiments/EXP-0072/profile.py   # style.csv and the summary
```

The first run makes the checkpoint `clear.state` exactly as EXP-0063 does
(same RAM writes, same temporary `892A` → `0009` at `06020460`). The whole
capture took a few minutes.

`profile.py` measures each crop: colours, colours per 16x16 tile, 2x2
checkerboard and flat-fill shares, run lengths, luma and saturation. It
checks itself on a synthetic checkerboard and a flat image before reading
any still.

## Observed result and evidence

**Capture.** All 18 logs end with `01000500040000000000` (credits). The
per-ending unique-frame counts equal EXP-0063's for every ending (1,709,
118, 517, 263, 194, 308, 472, 140, 260, 505, 351, 91, 86, 1,950, 232, 143,
1,174, 109). With EXP-0063's picks unchanged, `ending-stills.zip` was
1,682,580 bytes, the size EXP-0063 records; its SHA-256 differed
(`a6e9b770…4c3dd8`, the zip stores file times). The Windows `index.csv` is
not here, so the crops were not compared hash by hash.

**Crops.** The contact sheet was reviewed by eye: all 86 crops show a
composed picture with no stray layer. With the two changed picks:

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `build/endings/ending-stills.zip` | 1681869 | `7ed2609605b601d00e16e073a81461f6587cc39d912f64eb95e6c7a5024f38ae` |
| `build/endings/index.csv` | 10237 | `a82a8b655057f7cbae873dd9b62cc87a69c3b4c3dc48c54f624dd54c5722da77` |
| `build/endings/style.csv` | 7806 | `0b9c6b0ac4e69d9ab367ab27b74113be7dea486629d5c394d03ecc7d5965dd6b` |
| `local/evidence/EXP-0072/clear.state` | 6322697 | `6fcbf8673ab57b1eb202f9ff0631547d49c4058f4757bf311c5fe49aed559579` |

**What the 86 crops do not hold** (a scan for clean frames unlike every
pick, then a look at samples):

- Pans. Some pictures are larger than their window and scroll: M. Bison 03
  (the frame at 2566 shows the shackled legs below the picked view), Guy 04,
  Birdie 02, Rolento's flag scenes. Each has one window position.
- Animation states: Ryu 03's fire, Rose 01, Zangief 01's background and
  Sakura's later scenes cycle or move; each has one frame. Adon's statue is
  on screen without him at 884–898 and is not a pick.
- Everything outside the picture window (backdrop, frame, text, credits).

The per-ending frame archives in `build/endings/variants/` hold all of
these frames.

**Style, measured over the 86 crops** (`style.csv`):

| Measure | Min | Median | Max | Note |
| --- | ---: | ---: | ---: | --- |
| Colours in a picture | 10 | 49.5 | 101 | 71 of 86 use 64 or fewer |
| Channel levels used | 11 | 16 | 16 | 85 of 86 use only multiples of 16: 4 bits a channel, peak white `F0F0F0` |
| Colours in a 16x16 tile (median tile) | 1 | 7 | 13 | |
| Colours in the busiest tile | 10 | 17 | 26 | Only 30 pictures keep every tile to 15 or fewer |
| Mean horizontal run, pixels | 2.03 | 3.34 | 9.08 | |
| Flat 2x2 blocks, % | 27.2 | 50.6 | 82.2 | |
| Checkerboard 2x2 blocks, % | 0.3 | 4.25 | 20.4 | 9 pictures at 10% or more, 17 under 2% |
| Pixels darker than luma 32, % | 0 | 0.75 | 63.2 | The high values are Akuma's night scenes |
| Pure black pixels, % | 0 | 0 | 0.7 | 84 of 86 have none |
| Darkest luma | 0 | 22.5 | 71 | |
| Brightest luma | 165 | 240 | 255 | 255 only in Adon 02 (the flash) |
| Mean saturation | 0.17 | 0.47 | 0.83 | |

Window sizes: 192x128 (22), 192x112 (22), 224x128 (13), 256x128 (10),
160x112 (5), 192x96 (4), 224x112 (3), 128x128 (2), 160x128 (2), and one each
of 224x96, 192x80 and 128x112.

**Style, by eye from the contact sheet** (not measured):

- Figures are drawn with dark coloured outlines and two to four flat tones a
  surface. Backgrounds use banded gradients, with checkerboard dither in
  skies and glows (Zangief 01–02, Guy 04).
- Framing is close: one or two figures fill most of the window.
- Several scenes reuse a background and change one element (Ryu 01/02,
  Ken 03/04, Rose 04/06, Sakura 04/05, Gen 01/02).
- Some scenes blend a second image over the first (Adon 06, Chun-Li 04).

## Conclusion and uncertainty

The Mac capture reproduces EXP-0063: same frame counts, same crop geometry.
The stock ending pictures are low-colour pixel art on a 4-bit-a-channel
palette, about 50 colours a picture, with almost no pure black and little
dither outside gradients.

Limits:

- Every number is from the composed screen, not from `ENDINGxx.PAK`. A tile
  with more than 15 colours means more than one layer or bank drew it; the
  layers and the real bank counts were not read. `banks_greedy` in
  `style.csv` is a first-fit estimate, not a pack figure.
- One frame a scene. Pans and animation are not in the measures.
- Adon 02 carries the flash's +15 offset.
- Cammy's ending (both looks) was left out on Colin's instruction.
- The 12 fighter IDs that reuse a stock script and pack (EXP-0063) were not
  captured or re-checked.
- Outline weight, shading ramps and hue use were not measured.
- The Windows crops were not compared byte for byte. No physical Saturn.

## Reproduction

Copy or link the core and BIOS into a new evidence folder, then run the
commands above. A new `clear.state` belongs to the core build that made it.
