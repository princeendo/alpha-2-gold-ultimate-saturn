# EXP-0169 — The same conversion on each system, and the faces in the tables of scores

Tasks: LIN-022, Task 2 of the [Linn add-on plan](../../../docs/superpowers/plans/2027-01-01-linn-addon.md),
and LIN-026. Task 3 of the plan will add to this record.
Status: both parts below DONE. Not yet run on a physical Saturn.
Confidence: CONFIRMED by test on three systems (part 1) and in Mednafen (part 2)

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

Not covered: her colours (`linn.py`, `math.dist`) and the placing of pieces. They move to
the tool in Task 4, which needs them in this test.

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
