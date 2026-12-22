# EXP-0080 — Four ART-009 residuals

DONE · 2026-12-22 · Confirmed for the selected emulator frames

## Prediction and method

If object placement, orientation and layer coverage explain the residuals
from [EXP-0079](../EXP-0079/README.md), using the arcade effect list over
the reconstructed Saturn scene will reproduce both moving panels. For
the edge dots, changing only the underlying arcade map should change the
exposed pixels. All coordinates below are relative to the picture crop.

[check.py](check.py) verifies all four original Saturn compositions against
the stills and all eight unmodified Asia/Japan RGB444 crops against EXP-0079.
The [output](results.txt) lists unequal pixels. For each edge pixel it also
gives the upper tile and attribute, lower map entry, Saturn foreground and
background indices, then Saturn and arcade RGB444.

## Moving objects

Read six eight-byte entries at 708020–70804F, decode their tiles from the
verified GFX region, apply horizontal flips and draw through the Saturn
effect palette behind the remaining foreground objects. The crop begins
at (256 − width/2, 32) in object coordinates. Test list ages 0–4 relative
to the captured PNG. Only age 2 gives zero errors on both sets. This is
a measured offset for this callback and these frames.

- **Adon 03, 3095.** Errors by age are 1150, 887, 0, 791, 1230. Independently,
  move the six Saturn 0130 fragments down one pixel. Errors fall from 955
  to 66. Flip the first fragment (type 71, number 6) horizontally about its
  origin and the last 66 disappear. Its arcade entry at 3093 has attribute
  1120 with bit 5 set. No change to the tile pixels is needed.
- **Birdie 02, 3619.** Errors by age are 365, 249, 0, 165, 200. Of 605
  nontransparent streak pixels at 3617, 423 lie behind the foreground.
  The 182 visible pixels include all 17 positions where the bare scene
  never matched the 12 original frames 3608–3619. Replacing only the six
  streaks resolves all 757 errors. Starting the dump earlier yielded
  another arrangement at 3619 (660 errors against Saturn). Its own list
  at 3617 again reproduces it exactly. The reason for the variation is open.

## Edge controls

The upper 16 × 16 map begins at 904000 and the lower 32 × 32 map at
908000. Both regions have the same selected entries. Controls below
change Asia VRAM after the target snapshot and compare the next two
frames against an untouched run. No persistent binary changes.

- **Ken 02, 3399.** At (32,0), (48,0), (96,0), each Saturn NBG0 cell
  contains one opaque pixel (201, RGB ACF). Disabling NBG0 in the decoder
  exposes BDB, 8B9, DFE, exactly the arcade colours. Arcade upper entries
  A4200000 are empty. In the cells trial, replacing 09BB0100, 09D10100,
  09D20100 at 908020/40/60 with 09000000 makes the dots black and changes
  1683 pixels overall. The first and third cells underlie the three dots.
- **Sodom 01, 2823.** At (0,79) the shared foreground tile 1EF6B has a
  transparent pixel. Saturn NBG1 shows 40D (FA0) underneath. Arcade's
  lower map is entirely empty 09000000 and the hole shows black.
  Changing only 908008 to 09BA0100 turns exactly that pixel white.
  Replacing EF6B000E at 904010 with A4200000 removes the other 255 pixels
  of the foreground tile and leaves that hole black.

## Reproduce

Use EXP-0079 inputs and versions (MAME 0.289, Python 3.13.13, NumPy 2.5.5,
Pillow 13.0.0). SRC-002 and QSound archive hashes and the 20 MiB GFX dump
were rechecked against the catalog and EXP-0079. The runner adapts
EXP-0078's forced ending entry and EXP-0079's silent dummy-video command.
The frame callback saves big-endian 16-bit reads from 800100 (100 bytes
hex), 700000 and 708000 (2000 each), and 900000 (30000). Only the second
object window and tilemaps are used for conclusions.

```sh
e=research/experiments/EXP-0080
for g in sfz2al sfz2alj; do
  for i in 1 5 6 8; do bash "$e/run.sh" "$g" "$i"; done
  TRIAL=long bash "$e/run.sh" "$g" 8
done
for i in 1 6; do
  TRIAL=cells bash "$e/run.sh" sfz2al "$i"
  TRIAL=clear bash "$e/run.sh" sfz2al "$i"
done
for trial in mark one; do TRIAL=$trial bash "$e/run.sh" sfz2al 6; done
./invenv.sh --with pillow python "$e/check.py" > local/evidence/EXP-0080/results.txt
diff "$e/results.txt" local/evidence/EXP-0080/results.txt
```

The exploratory clear trials blank the entire lower map for Ken or upper
map for Sodom. Mark fills Sodom's lower map with 09BA0100. The cells
controls narrow these tests. Local manifest.tsv lists 260 captures and
dumps by path, size and SHA-256. Its recorded hash is
`c73a56c08115e1bba82a6c84e66949cee2df54b73db223caa8dcd18ccc029be9`.
