# EXP-0124 — "Ultimate" on the title and in the credits

Tasks: ULT-001, ULT-003
Status: done in Mednafen on 2026-12-27. Not on a test disc yet, and not run on a console.
Confidence: CONFIRMED in Mednafen.

Colin chose option C of [EXP-0123](../EXP-0123/README.md). `--branding ultimate` in
[build_combined.py](../EXP-0027/build_combined.py) turns it on; without it the 0.7.6 recipe
still gives 0.7.6 byte for byte (`3996a872…19d2`). With it, Track 1 is
`fd0d3b51a50f2f36289f34f0fd3957f1085f644a9b5df951656c1ded189c2a3c`.

## What the title reads

| Part | Where | Form |
|---|---|---|
| Sprites of the badge | `OPENING.Z+0x11894` (RAM `0x06079894`) | count, format 6, pointer to the places, then runs {tile, palette, how many more} |
| Their places | `OPENING.Z+0x11A4A` | {dx, dy × 64 + how many more to the right}, each from the sprite before |
| Their tiles | `OPENING.BIN+0xBEC00` | 19 tiles, then five that only say "NULL" |
| Background names | `OPENING.Z+0x261A0` and `+0x271A0` | two pages of 32×32 names, shown 72 to the left and 16 up |
| Background tiles | `OPENING.BIN+0x4E000`, 0x3C20 bytes | from tile 0x36B0, in video memory from `0x6D600`; the rest of the last sector is 0xFF |

`OPENING.Z` runs at `0x06068000`. The sprite routine is `0x06012BAC` in `0.BIN`.

**Over the fire the badge is only in the background.** The sprites are there only over the
sky. The first build changed the sprites and took the badge out of the background, and the
title over the fire had no word at all. So the word has to be in both.

## The change

No file grows, and no code changes.

| Place | From | To |
|---|---|---|
| `0.BIN+0x3DD48` (`0x06045D48`), size of the background tiles to load | `00003C20` | `00004000`, the whole last sector: 31 more tiles, into video memory that is empty on the title |
| `OPENING.Z+0x11894`, the sprite list | 20 sprites in 14 runs | 21 sprites in one run, with the places behind it, inside the old list's 92 bytes |
| `OPENING.BIN+0xBEC00` | 19 tiles and two "NULL" tiles | the 21 tiles of the new badge |
| `OPENING.Z`, background names around the badge | the stock badge | the new badge over the rebuilt logo |
| `OPENING.BIN`, the badge's background tiles and the 31 new ones | the same | the same; nine stay unused |
| `ENDING.Z+0xDB74`, 32 bytes, and x at `+0x153EC` | ` STREET FIGHTER ALPHA 2 GOLD`, `0E` | `STREET FIGHTER ALPHA 2 ULTIMATE`, `0C` |
| `ENDING.Z+0xDE50`, 32 bytes, and x at `+0x154EC` | `TAKAPON` in 28 cells, `0E` | the same place on the screen in 31 cells, `0C`, so that it clears the longer line |

`SATURN ALPHA2 GOLD STAFF` stays, as Colin decided.

What the stock badge covered is copied from the disc: the circle is symmetrical (24 of
2,590 pixels differ, all soft edges), so its right side is its left side mirrored. Only the
ends of the bars of the "2" are drawn. That is cleaner than the fitted curve of the mock-up.
[title.json](title.json), made by [art.py](art.py), holds our own drawing and no pixel of
the disc.

In the background a tile has one palette, so a few soft edges of the circle and the "2" next
to the word are the nearest colour there.

## Result

Mednafen, `-sound.volume 0`. The last fight was assisted, and the first was made the last by
marking the other opponents beaten.

| Check | Cartridge | Result |
|---|---|---|
| Boot, title over the fire, its burning away, attract | none, 4 MiB | Pass: the word is in every scene |
| Title over the sky, Start, Mode Select, a loading screen | none, 4 MiB | Pass |
| Arcade clear as Ken, the credits to the end | 4 MiB | Pass: the line is centred and whole, and no letter is left beside later lines |
| Arcade clear as Cammy, her ending and the credits | none | Pass, the same |
| The build without the option | | Pass: 0.7.6 byte for byte |

These runs were on the build before the last one (`74853350…21a2`), in which `TAKAPON` stood
one cell too far right. Only that line differs.

"PRESS START BUTTON" is printed over the lower left of the word, as stock prints it over
"GOLD".

## Found on the way

Ryu's Dramatic Battle course goes from his ending straight to the name entry, without the
credits. It does so in 0.7.6 too, so [EXP-0122](../EXP-0122/README.md) was wrong that they
were shown. Our own code does it: the hook on the fade step
(`0x0602F9C2`, label `clear` in [dramatic.py](../EXP-0093/dramatic.py)) sets the last step,
which dates from the version with one fight and no ending. A write watch on `0x0604F368`
during the ending caught it at `0x0600B566` (run `drama`). It is not changed here.

## Not checked

- The announcer and the music of the title were not recorded; nothing of theirs is changed.
- A television may hide some of the word's right end.
- A console.

## Reproduction

```sh
uv run --no-project --with pillow python research/experiments/EXP-0124/art.py \
    local/evidence/EXP-0123/title/sprites.bin
```

Then the 0.7.6 recipe of [release.sh](../EXP-0036/release.sh) with `--branding ultimate`.
[evidence.tsv](evidence.tsv) lists the pictures. They stay local.
