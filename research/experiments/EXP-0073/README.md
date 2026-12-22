# EXP-0073 — Stock ending pictures decoded from the packs

Task: ART-003
Status: DONE
Confidence: SUPPORTED (static decode of all 18 packs; 57 of 86 captured stills reproduced pixel for pixel; emulator captures only)

## Observation and hypothesis

[EXP-0072](../EXP-0072/README.md) measured the ending pictures from the
composed screen and could not say which layers and colour banks draw them.
D-055 and D-056 give the storage format from one ending (M. Bison).
Hypothesis: every stock ending picture is a set of 16x16-character VDP2
planes in the pack's pattern pages plus VDP1 sprite records in `ENDING.Z`,
and drawing those with palettes read from the disc reproduces the captured
stills exactly. Cammy's project-added ending is out of scope (Colin,
2026-12-22).

## Controlled change and prediction

No image byte changed and no emulator ran. Prediction: for each of the 86
EXP-0072 stills, layers decoded from the disc files, placed where they fit,
give the still's pixels exactly, apart from run-time effects.

## Inputs, tool versions, and configuration

- Disc: `SRC-001` Track 1 (`75207b44…1f60f9`), files extracted with
  `tools.disc.iso9660 --extract`. `0.BIN` 291,368 bytes
  `01f65b36014d66db8e5eed2186ef0a98f8ec908dfe6eb7524b29acb0bf64537d`,
  `ENDING.Z` 107,608 bytes
  `ed33b131b77005efe624968edc94c9ebeae852aa75a768f2d8a8f6c4dc1a1b20`, and
  `ENDING00.PAK`–`ENDING11.PAK`.
- Stills: `build/endings/stills/` and `index.csv` from EXP-0072
  (`a82a8b65…22da77`).
- Python 3.13.13, Pillow 13.0.0, NumPy 2.5.5. `ending_pack.split` from
  EXP-0039 splits the packs.

## Procedure and exact commands

```sh
py() { ./invenv.sh --with pillow==13.0.0 --with numpy==2.5.5 python -B "$@"; }
exp=research/experiments/EXP-0073
./invenv.sh python -m tools.disc.iso9660 \
  "local/disc_images/saturn_gold_us/Street Fighter Collection (USA) (Disc 2) (Track 1).bin" \
  --extract build/EXP-0073/files > build/EXP-0073/track1.json
py $exp/decode.py build/EXP-0073/files build/endings/packs
py $exp/match.py build/EXP-0073/files > build/EXP-0073/match.log
```

[decode.py](decode.py) writes, for each ending, the five pattern pages as
planes and every sprite record of its layout block. [match.py](match.py)
places each page and record in each still twice (by shape, and by the pack's
colours), looks for the colours the still shows in the pack's palette chunk
and in `ENDING.Z`, draws the layer again with the palette found on the disc,
and counts the pixels that are equal. Both scripts check themselves on
synthetic data first. The matcher's random samples are seeded.

## Observed result and evidence

**Layout records.** The header scan finds 350 records in the 18 layout
blocks (`0x0604622C[ID]`), placing 5,638 tiles. The type word's low byte
gives the body and its high byte a palette:

| Low byte | Records | Body |
| --- | ---: | --- |
| `00` | 8 | `count` cell words; palette = high byte |
| `02` | 1 | `count` (cell, palette) pairs |
| `04` | 253 | runs of (first cell, extra); palette = high byte |
| `06` | 88 | runs of (first cell, field, extra) to `FFFF`; palette = field bits 0–4 |

Flips are cell bits 14 and 15 (type `06`: also field bits 5–6, D-071).
EXP-0053's "type `18pp`" is type `04` or `00` with palette `0x18`. Types
`00` and `02` are followed by four bytes this decode does not use. Every
non-empty tile of every picture chunk is referenced by a record, except the
last 0–12 tiles of a pack.

**Pages.** Page 0 is the 8x8-cell backdrop and text box. Pages 2, 3 and 4
are planes of 16x16 characters that hold the pictures; in Ken's pack every
non-empty cell is referenced under that reading. Accepted layers in the 86
stills: page 4 87 times, page 2 31, page 3 3, page 0 5.

**Palettes.** Most layers use the pack's palette chunk as loaded. Nine
stills need colours that are not in the pack: the scene routines load them
from `ENDING.Z` (for example Dan's third scene takes bank `20` onward from
file offset `0x14194`; that address, `0x0607A194`, is a literal at
`0x0606A3A8`, at the end of Dan's routine).
Five stills use pack banks at a whole-bank shift for one layer.

**Match against the stills** (`build/endings/match.csv`, 11,079 bytes,
`0d4235b8e704f36415d8b40ee32d985e1f861376ce8aebd1049509415cd30879`):

| Share of the still reproduced exactly | Stills |
| --- | ---: |
| 100.0% | 57 |
| 99% or more | 65 |
| 90% or more | 75 |
| under 90% | 11 |

Mean 94.6%, median 100%. The 11 under 90%, with what is left (by eye, from
`build/endings/unmatched/`):

| Still | Share | Left over |
| --- | ---: | --- |
| Adon 02, Rose 01 | 0 | White flash; colours cycling |
| Zangief 01 | 53.1 | Background colours cycling |
| Akuma 01 | 61.9 | Grey alley and light beams |
| M. Bison 03, 04 | 81.9, 70.9 | Parts of the machine and face shown in other colours |
| Sodom 02 | 71.6 | The crowd along the top |
| Sakura 03 | 77.2 | The flat grey behind the photo |
| Dan 03 | 84.1 | Table and floor strips |
| Adon 03 | 87.1 | Adon and the flying rocks |
| Akuma 07 | 88.1 | The moon, drawn with a wavy distortion |

**Banks.** In the 65 stills at 99% or more, the reproduced pixels use 2–32
CRAM banks (median 8): 0–23 on pages (median 4) and 0–14 on sprites
(median 4). One still (Zangief 02) uses more than 27. A picture has 1–11
layers (median 3); 13 are pages only and 2 sprites only. The largest record
uses 13 banks.

**Pans.** Pictures wider than the window are whole in the decoded planes
and records: Sakura's wall is one page-4 picture seen at x 220 and 364, and
M. Bison's machine is record `00D0` (51 tiles).

**The other 12 fighter IDs.** IDs `12`–`1D` have the same pack name, layout
block and routine pointer as one of `00`–`11` (tables `0x060461B4`,
`0x0604622C`, `0x0604EBF4`), so they show the same pictures. Their sound
entries were not compared.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `build/endings/packs/records.csv` | 13405 | `4d291e160668287b9f54b07ec9c7d98a80c45e8e13912a0614c205d6b9ed405c` |

Correction ([EXP-0075](../EXP-0075/README.md)): `decode.py` first read a
placement table's two start words as y then x; they are x then y. The
record pictures and `match.csv` did not change. `records.csv`'s `x` and `y`
columns did (first written as 13,380 bytes, `2de06de5…9f65c0ac`).

## Conclusion and uncertainty

The hypothesis holds: a stock ending picture is 16x16-character planes on
pages 2–4 and sprite records, 16 colours a character or tile, with a median
of 8 colour banks. Tiles over 15 colours on screen (D-087)
come from layers lying over each other.

Limits:

- Layers are placed by fitting them to the still, not by reading the scene
  routines. Scroll positions, object positions and which palette block a
  scene loads are therefore known only for the 86 captured frames. Small
  page hits (1–3% of a still) can be chance fits in flat areas.
- Run-time effects are not decoded: flashes, colour cycling, blends, the
  wavy moon. The left-over parts above are classified by eye only.
- `build/endings/packs/` draws planes and records with the pack's own
  palette and sprite bank `0x60`; scenes that load palettes from `ENDING.Z`
  look wrong there. No whole-scene composite is written.
- The bank counts cover the window, at one frame a scene.
- The four bytes after type `00` and `02` records are not understood.
- Emulator captures only (EXP-0072); no physical Saturn.

## Reproduction

Run the commands above after EXP-0072's `stills.py`. Outputs stay in ignored
`build/`: `packs/` (planes, records, `records.csv`), `match.csv`,
`rebuilt/` (the pixels disc data gives) and `unmatched/` (the rest).
