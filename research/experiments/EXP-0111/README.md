# EXP-0111 — The older Alpha 2's art gallery in Gold's leftover viewer

Task: GAL-001
Status: DONE for the feasibility question
Confidence: CONFIRMED in Mednafen for the checks below. Not run on a console.

## Question

Gold keeps the viewer of the 1996 Saturn Alpha 2's gallery, but not its pictures
(D-129). Can the pictures of that disc be shown by Gold's viewer, and do they fit?

## Source

Colin's copy of Street Fighter Alpha 2 (USA) for the Saturn (T-1213H, V1.000, 1996-09-06),
from a ZIP. A 7z of the same disc has the same two tracks. Originals stay local.

| File | Bytes | SHA-256 |
|---|---:|---|
| ZIP | 418,616,445 | `4dc6e472c19ff8b16c9e577671de1a3861204826cc4f62e925bad92ad4382fe5` |
| Track 1 | 465,691,296 | `3a15dbd24c3cf3dc2b3ddfc96753926c7fe8f0fe8fca2f5a0e907b79be71be2b` |
| Track 2 | 8,664,768 | `65c30b9da03f365089a059b4f90ad2e1b0a609a7c2e05f75a890e5217dfce7d1` |
| CUE | 249 | `23f0391c9d6d1082e3d1efb9a3fd67255825c7b56672ef63dd1eae79a2fa7fab` |

## Findings

- The disc has all 100 pictures, `SS001.PAK` to `SS100.PAK`, 81,920 bytes each: a plain
  352 by 224 bitmap of 256 colours, then its palette at `0x13800`.
- The two viewers, `OMAKE.Z`, are the same size and differ in 162 bytes, from `0x11A` on:
  the addresses they use. `OMAKE.SET`, the sound, is the same.
- The older game's Mode Select always draws its seventh row, ILLUSTRATIONS, and lets the
  cursor reach it. Its action loads the viewer without a test. So nothing had to be
  unlocked (read from the code, not played).
- **Room on the disc:** the pictures take 4,040 sectors. Track 1 is then 209,320 sectors;
  a 74-minute disc holds 333,000.
- **Room in the file list:** Gold's CD library lists at most 460 files (`0x060169BC`); the
  older game's lists 650. A build has 453 with the directory's own two, so 100 more do not fit.

## Change

[gallery.py](gallery.py), through `--gallery TRACK1` in
[build_combined.py](../EXP-0027/build_combined.py), off by default:

- `SSALL.PAK` holds all the pictures, and `SS001.PAK` the first. That is two files, not 100.
- In `OMAKE.Z`, the routine that makes a picture's file name (`0x06066CB8`, 102 bytes,
  stock start `4F22E653 D229E764`) now finds `SS001.PAK` in the library's list and sets its
  sector to that of `SSALL.PAK`, the next file, plus 40 for each earlier picture. The name's
  place at `0x06067204`, 13 spaces in stock, holds `SS001.PAK`.

[EXP-0112](../EXP-0112/README.md) adds the way in from Mode Select. For these checks, the debugger changed the program
that Mode Select's OPTION row loads from 7 to 8 (`0x0602772A`).

## Result

Mednafen, 4 MiB, `-sound.volume 0`, Track 1 `7ae9ba24bb141b4dc03953a85eb6a2bb36e5b5833f5e0b7f5e1cb6879e5a7441`.

| Check | Run | Result |
|---|---|---|
| Pictures 1, 51, 99 and 100 | `g4`, `g5` | Each is shown, and 4,096 bytes from its middle in video memory match the older disc's file. |
| Left, right and a button | `g2`, `g5` | The number changes with left and right, wraps from 1 to 100, and the button loads that picture. |
| EXIT | `g5`, `g6` | Leads to the title screen, not to Mode Select. |
| After EXIT | `g6` | Mode Select, then an Arcade fight, Rose against Birdie. |
| The library's list | `g6` | All 453 files of the disc are in it, each with its right sector, down to the last, `WARNING.PAK`. With the directory's own two that is 455 of 460. |

Two early runs tested nothing or too soon: `g1` opened Arcade by a wrong menu row, and in
`g4` pictures 100 and 99 were read before they had loaded. `g5` repeats those two with a
longer wait. `g3` stopped on a script error.

## Not covered

- A physical Saturn, and other cartridges.
- The other 96 pictures in the game. All 100 were decoded and looked at off the disc.
- Music and sound in the viewer.
- Sharing. The pictures are from another disc, so a public patch would carry them. They
  stay out of Git, and out of a patch unless Colin decides otherwise.

## Reproduction

```sh
./invenv.sh python -B -m research.experiments.EXP-0027.build_combined \
    local/disc_images/saturn_gold_us build/EXP-0111/a \
    local/evidence/EXP-0003/track1-files.json \
    local/evidence/EXP-0005/final-isolated/run.wav \
    local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin \
    --cammy-demo final --colours on --dramatic talk --gallery "$ALPHA2_TRACK1"
```

The builder now also adds the menu row. For the Track 1 above, use commit `97bf2b4`.

[evidence.tsv](evidence.tsv) lists the logs and pictures. They stay local.
