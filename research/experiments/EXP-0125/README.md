# EXP-0125 — "Ultimate" on the loading screen

Task: ULT-002
Status: done in Mednafen on 2026-12-27. Not on a test disc yet, and not run on a console.
Confidence: CONFIRMED in Mednafen.

Colin approved the mock-up on 2026-12-27. `--branding ultimate` in
[build_combined.py](../EXP-0027/build_combined.py) now also changes this screen. Track 1 is
then `fed3887fa4763101b81506c8327332eb95b26631f405df42ffb3887db0decebb`; without the option
the 0.7.6 recipe still gives 0.7.6 byte for byte.

## The change

| File | Changed |
|---|---|
| `NOWLOAD.MAP` | The 65 names under the old and the new word |
| `NOWLOAD.DOT` | 58 tiles: 39 that only the old word's cells used, and 19 at the end (`0x38D8`–`0x38EA`) that no name uses |

Neither file grows, so the loader (`0x0600E4DE`) and `0.BIN` stay as they are. The seven cells
that find no free tile are bare stone. The stone repeats, so they use the stock tile closest
to them, a few speckles off the approved picture.

What "GOLD" covered comes from the same stone at build time: the bars of the "2" from 24
pixels further left, the rest mirrored from the left side. The word has the letters and the
slope of the title's option C, a little further apart, because at this size they ran
together. It is in the stock colours: a light edge at the top left, a dark one at the bottom
right. [loading.json](loading.json), made by [relief.py](relief.py), says which pixels are
which and holds no pixel of the disc; [loading.py](loading.py) builds from it.

## Result

Mednafen, `-sound.volume 0`.

| Check | Cartridge | Run | Result |
|---|---|---|---|
| Mode Select to the fighter select | none, 4 MiB | `u0`, `u4` | Pass: the same picture in both, and it differs from the build with "GOLD" (`g4`) only at the word |
| Fighter select and map to the first fight | 4 MiB | `u4` | Pass |
| Gallery | none | `u0` | Opens without this screen, as before; leaving it was not run |

After Mode Select a black box is at the upper right of the screen. The untouched disc has it
too (`stock`).

## Not checked

- The way back from a fight to the title, and a console.

## Reproduction

```sh
uv run --no-project --with pillow python research/experiments/EXP-0125/relief.py \
    build/EXP-0073/files build/EXP-0125/relief.png
```

Then the 0.7.6 recipe of [release.sh](../EXP-0036/release.sh) with `--branding ultimate`.
[evidence.tsv](evidence.tsv) lists the pictures. They stay local.
