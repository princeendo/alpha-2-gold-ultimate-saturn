# EXP-0169 — The same conversion on each system, her own data apart from the set's, and the faces in the tables of scores

Tasks: LIN-022, Tasks 2 and 3 of the [Linn add-on plan](../../../docs/superpowers/plans/2027-01-01-linn-addon.md),
and LIN-026.
Status: all three parts below DONE. Not yet run on a physical Saturn.
Superseded: the hashes of the discs with Linn here. They changed with a fix in [EXP-0172](../EXP-0172/README.md).
Confidence: CONFIRMED by test on three systems (part 1), in Mednafen (part 2) and by rebuilding
with a changed set (part 3)

## 1. Does her conversion give the same bytes on Windows, macOS and Linux?

The add-on tool publishes one hash for its disc, so each player's computer must make the
same bytes. `sin`, `cos`, `tanh` and `log2` may differ in their last bit between systems.

**Before:** no, not safely. The filter in `sounds.half` has weights that are symmetric, so
where a clip steps by one level a sample falls on a tie and the last bit decides it. With
that bit moved at random, 7 to 16 of the 97,519 bytes of her real clips changed in each of
six tries.

**Change:** the weights are rounded to whole numbers of 1/2^24. A tie is then exact, and
rounds the same way everywhere. None of the real clips' bytes changed on this Mac, so there
was nothing to compare by ear. The same six tries now change 0 bytes.

[The test](../../../tests/unit/test_linn_conversion_golden.py) uses made-up clips and
pictures only: a pinned SHA-256, the same with the last bits moved (it gave a different
hash for each seed before the change), and no value of `louder` or of the weights within
1e-9 of a tie. `.github/workflows/conversion.yml` runs it, by hand only.

| System | Python | Result |
|---|---|---|
| `ubuntu-latest` | 3.12.16 | 6 passed |
| `windows-latest` | 3.12.10 | 6 passed |
| `macos-latest` | 3.12.10 | 6 passed |

[Run 53241473148](https://github.com/princeendo/alpha-2-gold-ultimate-saturn/actions/runs/53241473148),
commit `268fc6c`.

Her colours and the placing of pieces came into this test with Task 4 ([EXP-0170](../EXP-0170/README.md)).

## 2. Whose small face is in a row? (LIN-026)

**Fault:** EXP-0168 found that Linn's and Chun-Li's faces change places when the player is
not first. Her code took an object's `+102` as its row, and it is its place on the screen.
It also read the score's rows for the three other tables, which share the faces.

**Found:** the game keeps the row of each place in five bytes at `0x0609E879`. The four
tables are 80 bytes each from `0x06046314`:

| Table | After a game | In the title's loop, `0x06063CC4` |
|---|---|---|
| `06046314` score | `0x0604F366` is 7 | 0 |
| `06046364` Versus | 8 | 1 |
| `060463B4` Survival, clear time | 7, and `0x0604F3B7` is not 0 | 2 |
| `06046404` Survival, score | 8, and the same | 3 |

`0x0604F385` is 1 in the title's loop.

**Change:** `face_costume` in [screens.py](../EXP-0135/screens.py) finds the table and the
row. In `LINS.Z` only: 18 sectors of the full disc differ from EXP-0168's, all in that file,
and the public disc is the same byte for byte.

| Disc | Track 1 SHA-256 |
|---|---|
| public | `4d1158d8d2d76fa069f29f4dfbef91a813c00f2b544fc4a3028892191e9418af` |
| full | `d3c2e323ea81ca00f9cc695d1e6854db98c2a9d1a307692f97ced5bb0ad04d71` |

Build options as in [EXP-0168](../EXP-0168/README.md). Checks, full disc, 4 MiB, Mednafen
1.32.1 as in EXP-0089, from a game played to its end on this disc:

| Check | Result |
|---|---|
| All four tables after a game, the player in each of five places, Linn in different rows of each | 20 pictures, each face and figure right |
| The same tables in the title's loop | 4 pictures, all right |
| A game played to its end, player fourth, `verify.py rank 2` | faces right, no exception |

**Fault of this change, fixed the same day:** it gave the name `SURVIVAL` in `screens.py` a second
value (`0x33`), so her figure as the partner in Dramatic Survival no longer tested
`0x0604F3B7` and could have drawn as the first opponent (LIN-020). The checks above ran on
that disc, `b2753db2…20a8`. The disc in the table differs from it in one long of `LINS.Z`, that
address. The unit test now has the partner's figure too; it failed before the fix. Not
checked in Mednafen again.

[The unit test](../../../tests/unit/test_exp0169_faces.py) runs the routine for each table,
by both ways in, and each place.

[tables.py](tables.py) writes the rows, the player's place and Survival's byte to memory
to reach each case, and prints who should be in each row to compare with its pictures.
Not covered: a physical Saturn, and a Survival or Versus table reached by play.

## 3. Which bytes of her packs come from the arcade set?

The code that builds `LINN.Z` and `LINS.Z` now notes where it puts each thing it takes from the
set. [marks.py](marks.py) checks each note against the bytes and writes a recipe
([recipe.py](../../../tools/linn_addon/recipe.py)): where each run of a pack comes from, and our
own bytes. Every build with `--linn on` makes it and stops if it finds bytes of the set in it.
`--linn-recipe PUBLIC_TRACK1 OUT` writes it, and the recipe stays under `build/`.

| Bytes from | `LINN.Z` | `LINS.Z` |
|---|---:|---:|
| the set: cells | 304,061 | 11,493 |
| the set: clips | 97,519 | 15,719 |
| the set: places of a frame's pieces | 9,320 | 238 |
| the set: colours, the same dimmed, and our face in them | 1,120 | 1,176 |
| `PL040.Z`, `PL041.Z`, `PL040.SET` on the player's disc | 242,949 | 3,146 |
| ours, in the recipe | 76,621 | 142,152 |
| all | 731,590 | 173,924 |

| Check | Result |
|---|---|
| The full disc with the notes in, against the one before | the same, `d3c2e323…4d71` |
| The packs put together again from the recipe, in each build | the same, byte for byte |
| 16 bytes or more, 6 different, that are in our bytes and in the set's | none |
| The same build with the set's pens, colours, places or sounds changed as they are read ([altered.py](altered.py)) | no byte of ours changes |

The last row finds what is *worked out* from the set, which no search for copies can. At first
491 bytes of ours changed with the colours: the face over her life bar (792 bytes), our own art
(`hud/A.txt`) with each pixel as the number of the nearest of her fight colours. The
review of the tool held that to the plan's rule, that no such byte is in the recipe. The recipe
now has our drawing, and the player's computer finds the nearest colours.

The disc with Linn and no theme, which the add-on makes, is Track 1
`a9f71b958ee7d42485a3a992745ad8c2a14002e9b1027c2e5f403c695f074130`. `--linn on` with no
`--linn-wav` now has the theme's two files on it, silent, as the public disc does.

```sh
# b169.sh is the command of EXP-0168 with the options given here
sh b169.sh linn --linn on --avsp-rom AVSP_ZIP --linn-recipe PUBLIC_TRACK1 build/EXP-0169/linn.recipe
# the same with EXP-0169.altered WHAT in place of EXP-0027.build_combined, for each WHAT
PYTHONPATH=. ./invenv.sh python research/experiments/EXP-0169/compare.py \
    build/EXP-0169/linn.recipe build/EXP-0169/{pens,colours,places,sounds}.recipe
```
