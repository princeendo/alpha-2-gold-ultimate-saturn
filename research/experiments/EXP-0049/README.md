# EXP-0049 — How a Cammy fight frame is drawn (classic red beret)

Task: CAM-016
Status: DONE
Confidence: SUPPORTED

Plan: [CAM-016 red beret](../../../docs/superpowers/plans/2026-12-09-cam-016-red-beret.md).
Task 1 (find), Task 2 (price list) and Task 3 (the decision sheet for Colin)
are recorded below.

## Observation and hypothesis

Classic Cammy (CAM-015) wears the G2 green on body indices 8–C, and that
range also covers her beret and leg marks. The body bank `0x700` has no free
index. A red beret is cheap only if her beret is drawn by sprite parts that
carry their own colour word and hold no leotard pixel (case A). Otherwise
(case B) a red beret needs repainted art or a second sprite.

## Controlled change and prediction

No image byte changed, and nothing was poked. EXP-0048's `Built` session
does load checks only. Prediction: one of A or B holds for every frame of
her set.

## Inputs, tool versions, and configuration

- Image: the CAM-015 default build `build/EXP-0048/image`, Track 1
  `d6cc93eb0a3f187080895f927b58b375e30006f6e0c716b7e4d985814bab658c`.
- Files read from it (`build/EXP-0048/image-files`):

  | File | Bytes | SHA-256 |
  |---|---:|---|
  | `0.BIN` | 291,368 | `f0756dd777685a4fe326b813a9000b96f6492a65af1b9938773ef49d149801c5` |
  | `PL1E0.Z` | 83,803 | `f8ce5abfb427e40cabacde861c6723b21a7524e07274d9957cb5e482b812203c` |
  | `PL1E_CHA.BIN` | 404,000 | `26e375f4dab56c4601794c760a56f3671deb30bdde5f74afe4719db676a0c56f` |

- Mednafen 1.32.1 agent build, launched by EXP-0028 `launch.sh` (always
  `-sound.volume 0`, isolated profile). The cart is set by `GOLD_CART`:
  `none` or `extram4`. Each run's `cart.txt` records `Cart: None` or
  `Cart: 4MiB Extended RAM`.
- NWD tools, read-only, rev `876cd71`: `tools/sh2/disasm.py`,
  `tools/mednafen/agent.py`, `tools/memory/mcs_extract.py`.
- New tools, all in this folder:
  - `frame_parts.py`: VDP1 part pixels, colours, census, render, command walk,
    body map, components, banks.
  - `cha_codec.py`: the CHA cell decoder.
  - `frame_set.py`: frame entries and layouts.
  - `set_census.py`: validation and whole-set census.
  - `contact.py`: beret contact sheets.
  - `parts_leg.py`: the per-pose emulator leg.
  - `colour_writer.py` and `watch.py`: breakpoint logs.
  - `hook_space.py` and `bank_map.py`.
- Tests: `tests/unit/test_exp0049_frame_parts.py`, `test_exp0049_frame_set.py`
  and `test_exp0049_hook_space.py`. They use synthetic data only.

## Procedure and exact commands

```bash
ev=$PWD/local/evidence/EXP-0049
cue="$PWD/build/EXP-0048/image/Street Fighter Collection (USA) (Disc 2).cue"
# Step 3: per-pose dumps, classic (no cart, 4 MiB) and Alpha (no cart).
run() { R=$ev/$1; mkdir -p $R; GOLD_CART=$2 bash research/experiments/EXP-0028/launch.sh $R "$cue"; sleep 2
        ./invenv.sh python -B research/experiments/EXP-0049/parts_leg.py $R $3 $4 > $R/$3.log 2>&1
        kill $(cat $R/mednafen.pid) $(cat $R/fifo-holder.pid); grep -m1 "Cart:" $R/mednafen.log > $R/cart.txt; }
run parts-none none P & run parts-4m extram4 P4 & run parts-alpha none PA alpha & wait
# Step 4: the colour word's RAM copy and writer, then R11 at the builder.
R=$ev/writer-none   # holds a copy of parts-none/P-idle.mc0 (and P-jump.mc0 etc.)
./invenv.sh python -B research/experiments/EXP-0049/colour_writer.py $R P-idle.mc0 0080 3700 BE90 4
./invenv.sh python -B research/experiments/EXP-0049/colour_writer.py $R P-idle.mc0 0080 3700 BE90 1 06011D2C
./invenv.sh python -B research/experiments/EXP-0049/watch.py $R P-jump.mc0 60 read 00200000-00262A20
./invenv.sh python ../night_warriors_deluxe/tools/sh2/disasm.py build/EXP-0048/image-files/0.BIN \
    --base 0x06008000 --start 0x06011C40 --end 0x06011DB0      # and 0x06013AE0..0x06013CA0
# Step 5: validate the walker on every dump and census the set; contact sheets.
./invenv.sh python -B research/experiments/EXP-0049/set_census.py build/EXP-0048/image-files \
    "$ev/parts-*/*.vdp1" > $ev/set-census.txt
./invenv.sh python -B research/experiments/EXP-0049/contact.py build/EXP-0048/image-files build/EXP-0049/contact
# Steps 6 and 7.
./invenv.sh python -B research/experiments/EXP-0049/bank_map.py "$ev/parts-*/*.vdp1" > $ev/bank-map.txt
./invenv.sh python -B research/experiments/EXP-0049/hook_space.py build/EXP-0048/image-files \
    $ev/parts-none/P-spiral.mc0 > $ev/hook-space.txt
```

The poses are idle, crouch, jump, stand-x, stand-c, crouch-c, block, Spiral
Arrow and Cannon Spike, in Training with Cammy on P1 against Ken.

## Observed result and evidence

### Step 1–2: the parser and the render

`frame_parts` reads 4bpp colour-bank, 4bpp lookup-table and 8bpp parts. Two
details differ from the plan:
- The 8bpp bank masks follow the mode: mode 2 is `0x7C0`, 3 is `0x780`,
  4 is `0x700`.
- `draws()` drops the flip bits, so `walk()` returns each command's control
  word in the same order.

Cammy's crouch frame was rendered with the state's CRAM, with RGB555 levels
scaled `<< 3` as Mednafen does. It matches the screenshot at all 2,091 of
her pixels at offset (0, +8).

### Step 3: the parts per pose

- Every Cammy part is a 16×16 4bpp colour-bank tile with `pmod 0080` and
  `colr 3700`, and every part in a frame carries the same colour word.
- There are 17–30 parts per pose.
- In 5 of 9 poses (jump, stand-x, stand-c, Spiral Arrow, Cannon Spike) a
  tile that draws beret pixels also draws other 8–C pixels (case B).
- No cart and 4 MiB draw the same frame in each of the nine sampled poses.
  The one difference,
  stand-c, is a neighbouring frame of the same move caught at a different
  moment. Classic and Alpha Cammy draw the same frames.

`Session.save()` runs, saves the state, then pauses, so 18 of 27 agent dumps
are a frame later than their state. All 27 dumps, and all 27 state VDP1
VRAMs, match a walked frame of the set (step 5). The 9 identical pairs show
that the `mcs_extract` VDP1 extraction equals the agent read
(`dump-vs-state.txt`).

### Step 4: who sets the colour word

- The VDP1 shadow command list is in work RAM H. Cammy's first tile record
  is at `0x0605661C`.
- `0x06011D94` (`mov.w r3,@r12`) writes its colour word every frame, called
  from `0x06011984`.
- The word is built once per object at `0x06011D2C`–`0x06011D40`:
  `colr = obj+0x1C (0x3000) + ((obj+0x0B) & 31) * 16 + 0x600`, where obj is
  the player object (R11).
  - P1 `0x0604F584`: `+0x0B = 0x10`, giving `0x3700`.
  - P2 `0x0604F984`: `+0x0B = 0x0B`, giving `0x36B0` (P2's body bank `0x6B0`).
- The part loop (`0x06011D44`–`0x06011D96`) writes that same word into every
  part of the frame. No frame or cell field selects a colour.

Frame data is in the move code `PL1E0.Z`, loaded at `0x060A2C00`, not in
`PL1E0.SET`:
- **Frame entry** (read by the loop at `0x06011D44`): the cell total, a word
  (`0004` in 307 of the 336 raw entries, `0204` in 23 and `0104` in 6; the
  upper byte may be a flag, and the walker ignores it), a pointer to a cell layout, then runs of
  `(w, length − 1)` that add up to the total.
  - Cell number: `w & 0x3FFF`.
  - Bit 14 is an H-flip and bit 15 a V-flip (`>> 10 & 0x30`, into the
    command's flip bits).
- **Layout**: `x0, y0` and a count word, then `(dx, count word)` pairs.
  - A count word adds `w >> 6` (signed) to y and draws `(w & 0x3F) + 1`
    cells 16 px apart.
  - Each later row starts `dx` from the previous row's last cell.
- **Cells**: `PL1E_CHA.BIN` sits verbatim at low RAM `0x00200000`.
  - Cell n's stream starts at the 24-bit big-endian offset at `PL1E0.Z`
    `0x101F8 + 3n`. The table has 5,920 entries, ended by the file size,
    `0x062A20`.
  - The decoder `0x06013B4A` writes 64 words per cell to `0x06005000`
    (control bytes: literal, zero run, or a 1–4 word copy from the
    compressed stream). The words are then moved to VDP1. They are not CPU
    writes: a write watch on the tile area logged none.
  - `cha_codec.py` reads all 5,920 cells, and all 635 live Cammy tiles from
    the 27 dumps equal a decoded cell.

### Step 5: the whole set

`frame_set.frames` finds 325 frames (307 layouts) that use 5,887 of the 5,920
cells. All of them sit in one block, `PL1E0.Z` `0xB640–0xDC08`. Eight gaps in
that block hold no found entry (`B99C–BA5C`, `C984–CA04`, `CF28–D000`,
`D048–D148`, `D1BC–D404`, `D438–D488`, `D570–D5E0`, `D724–D9DC`), so 325 is a
lower bound. Entries with a total over 64 would be missed, and the gaps may
hold the 33 unreached cells. Cells are shared between frames and are sometimes flipped. Every dump
matches one walked frame in cells, relative positions and per-cell flips:
27 of 27, and 27 of 27 again for the states' own VRAM.

- **Census** (`set-census.txt`; the beret is estimated, see below):
  - 293 of 325 frames have a beret candidate, 11,770 beret pixels in all
    (median 38 per frame).
  - 471 cells draw beret pixels. 239 of them also draw other 8–C pixels in
    the same or another frame.
  - 184 frames have such a mixed cell.
- **How the beret was classified**: per frame, the 8–C component (8–150 px)
  with the largest share of pixels next to hair (E–F).
  - Contact sheets (`build/EXP-0049/contact/sheet-0..8.png`): beret red,
    other 8–C white, hair yellow.
  - Checked by eye on sheets 0–3 (160 frames): about 31 frames have the
    candidate misplaced, mostly on a hip or arm in spins, or missed on front
    views. Sheets 4–8 were not checked. Treat the totals as rough (about 1
    frame in 5 wrong), not a measured bound.
  - The trench-coat intro frames draw the coat in 8–C and correctly get no
    candidate.

So the set is case B: the beret has no colour of its own in any frame (one
word per player object), and its cells are shared with leotard pixels in
most frames.

### Step 6: banks (reduced; Training stage, 27 states)

- VDP1 parts use banks `600 610 620 630 640 690 6B0 700 780 7B0`.
- No 16-colour CRAM bank is zero in every state, and VDP2 layers were not
  parsed. So no free bank is known.
- P1's body is `0x700` and P2's is `0x6B0`, as step 4 found.

### Step 7: hook space

`hook-space.txt` lists runs of one fill byte (at least 64 bytes) in the built
files, outside `0x0600B98C..BFFF`. Eight runs have no branch-shaped word and
no aligned literal into them, and stay unchanged in a live round
(`P-spiral.mc0`):

| File | Range | Bytes | Fill |
|---|---|---:|---|
| `PLAYER.Z` | `06097E68–06097ECF` | 104 | `00` |
| `PLAYER.Z` | `06097F13–06097F72` | 96 | `00` |
| `PLAYER.Z` | `06098B00–06098B5F` | 96 | `FF` |
| `PLAYER.Z` | `06098C60–06098CBF` | 96 | `FF` |
| `PLAYER.Z` | `06098834–06098873` | 64 | `00` |
| `PLAYER.Z` | `06099420–0609945F` | 64 | `00` |
| `0.BIN` | `06049F6A–06049FAB` | 66 | `00` |
| `0.BIN` | `060498DC–0604991B` | 64 | `00` |

Eight other runs are referenced or in use. Indexed (table) access was not
checked.

Evidence hashes: `local/evidence/EXP-0049/task1-hashes.sha256` (22 files),
SHA-256 `c9b6506399088b48149c1f40bc5bbeb3f5ff6efb286755a84f59cb92a77ea2d0`.

## Task 2: the price list (branch B)

Task 1 found case B, so there is no RAM-poke proof. No colour word can turn
the beret red without turning the leotard too. Commands:

```bash
./invenv.sh python -B research/experiments/EXP-0049/repaint_cost.py build/EXP-0048/image-files \
    > local/evidence/EXP-0049/repaint-cost.txt
./invenv.sh python -B research/experiments/EXP-0049/mockup.py build/EXP-0048/image-files build/EXP-0049/mock \
    > local/evidence/EXP-0049/mockup.txt
```

`repaint_cost.costs` merges each cell's beret pixels across all 325 frames,
in the cell's own unflipped space. 5,658 of the 5,920 stock cells copy bytes
from earlier cells (up to 8,190 bytes back, found in the final review), so a
moved or edited cell must be re-encoded. `cha_codec.encode_cell` makes a
self-contained stream (zero and literal runs only, round-trip tested). Its
sizes are an upper bound, since the stock encoder also uses copies.

| Option | Frames | Cells | Pixels | Disc bytes | Alpha changes | Needs | Hook |
|---|---:|---:|---:|---:|---|---|---|
| copy-to-D: classic-only copies of beret cells, beret to index D | 293 | 471 | 9,691 | ≤ 43,623 | no | — | classic-only cell remap in the decoder `0x06013B4A` |
| repaint-in-place: stock cells, beret to D | 293 | 471 | 9,691 | ≤ +69,944 (the whole CHA re-encoded) | **yes** (breaks the plan's constraint) | — | none, but the CHA and its offset table are rebuilt |
| second-sprite: a beret-only part per frame, own colour word | 293 | 471 | 9,691 | ~44,784 (full cells; beret-only art would be smaller) | no | a free CRAM bank (none found, Task 1 step 6) | extra part per frame in the draw loop `0x06011D44`, classic only |

Notes on the price list:
- **Conflicts**: 12 cells have a pixel that is beret in one frame and other
  8–C in another. They need per-use copies; most are likely heuristic misses.
  Elsewhere beret pixels never overlap leotard pixels within a cell. So a
  per-cell repaint is consistent, although 239 cells hold both.
- **copy-to-D disc bytes**: 41,268 bytes of self-contained repainted copies
  plus a sparse remap of the 471 cells (5 bytes each, 2,355 bytes). A full
  5,920-entry table would add 17,760 bytes instead.
  - Low RAM may limit the CHA's size more than the disc does. P2's CHA was
    seen loading at `0x00290B10` (EXP-0035), which leaves Cammy 592,656 bytes
    from `0x00200000` as P1.
  - When she is P2, `0x00290B10..0x00300000` is 455,920 bytes, and the stock
    404,000 plus 43,623 would fit. But that slot is not established. Low RAM
    also holds `CLDEMOW.Z` data at `0x002F6FF8` (D-032) and EXP-0025 code at
    `0x002ECC48`, and the stock `PL10_CHA.BIN` (592,643 bytes) is larger than
    the slot. CAM-017 must find where a P2 CHA loads and what else uses
    `0x002F3530..0x00300000` before it grows the file.
- **Pixel counts** come from Task 1's beret heuristic (rough, about 1 frame
  in 5 wrong). A build needs
  hand-checked beret masks.

Red ramps (`swatch-*.png` in `local/evidence/EXP-0049/`, and
`build/EXP-0049/mock/`):
- **Stock body** (`PL1E0.Z` `0x5B2C`, Alpha variant 0): `B20C 8842 D35E C2DE
  B25C A198 9110 808A FB0C E28C CA08 B184 A100 815E DBDE 83DE`.
- **Classic**: G2 in 8–C, `AB08 A286 9A04 9182 8900`.
- **R1** (new, made here): the gauntlets' red hue (D `815E` = 30, 10, 0) with
  lightness stepped like G2. `98DF (31,6,6) 909B (27,4,4) 88B6 (22,5,2)
  8471 (17,3,1) 802C (12,1,0)`.
- **R2** (SSF2T beret red), from two sources that agree (Colin approved the
  download on 2026-12-09):
  - **GIF**: `https://www.zytor.com/~johannax/jigsaw/sf/images/cammy/st01.gif`
    (the Jab button on zytor's Cammy page, Colin's lead), 1,349 bytes,
    SHA-256 `59b669081c0033402e7a2444d4838ef3c60fc0d9f5f5b4e886becdba4ff69ba5`,
    kept in `local/evidence/EXP-0049/r2-gif/`. `gif_palette.py` decodes its
    16-entry table and all 6,696 pixels. The beret's rows use entry 11
    `f05020` (172 px, the beret's own red), plus entries 10 `b07050` and 12
    `905040`, which are shared with skin shadows and outline.
  - **ROM**: SRC-003 `ssf2t.zip` member `sfxe.04a` (524,288 bytes, SHA-256
    `2b5b904a9c3bc948d6765895388e97913cd96953d2e7728c53787fbe6a4a4e1c`, as in
    `references/ssf2_roms.tsv`). The file is byte-swapped. At swapped offset
    `0x4482E` there is a 16-word CPS palette (`0RGB`): `0111 0FEC 0FD9 0EB7
    0D96 0B75 0954 0458 0669 089A 09CA 0CEA 0F52 0FF8 0FFF 0000`. It holds
    all 15 GIF colours (GIF value = level × 16), in a different order. The
    decrypted `ssf2td` `sfxed.04a` has the same block at the same offset.
    The beret red is word 12, `0F52`.
  - **Derivation**: `0F52`'s 4-bit levels scaled to 5 bits give (31, 10, 4)
    for index 8. Indices 9–C are darker by G2's lightness steps (1, 5/6,
    2/3, 1/2, 1/3), because the arcade's own darker beret tones are skin
    browns that this bank cannot share. `915F (31,10,4) 8D1A (26,8,3) 8CF5
    (21,7,3) 88B0 (16,5,2) 846A (10,3,1)`.
  - **Correction (same day): that was the wrong palette.** `st01.gif` and the
    `0x4482E` block are the Jab palette, with a blue-grey suit. A search of
    both sets for every 16-word block with Cammy's skin words (`0111 0FEC
    0FD9 0EB7 0D96` at the start) finds five palettes. The classic one,
    with a green suit, is the only one also in the original SSF2:
    - `ssf2.zip` `ssfe-03b` swapped offset `0x12EDE`;
    - `ssf2t.zip` `sfxe.03c` `0x17FC4` and `sfxe.04a` `0x44D3E` (the same in
      `ssf2td`).

    The palette: `0111 0FEC 0FD9 0EB7 0D96 0B63 0840 | 0440 0462 0684 08A6
    0AC8 | 0F00 | 0FF0 0FFF 0000`. Words 7–11 are the five suit greens
    (darkest first) and word 12 is the beret, pure red `0F00`. The others are
    Jab (`0F52` beret), a purple suit (`0F56`), and a copy of the classic
    with a `0B0A` beret.
  - **R2 is now the classic beret red**: `0F00` → (31, 0, 0) on index 8,
    darker by G2's steps: `801F (31,0,0) 801A (26,0,0) 8015 (21,0,0)
    8010 (16,0,0) 800A (10,0,0)`.
  - **Exact suit (SUIT)**: the five arcade greens on 8–C, brightest first:
    `C735 (21,25,17) B2B1 (17,21,12) A22C (12,17,8) 9188 (8,12,4)
    8108 (8,8,0)`. They are paler and more olive than G2 (`AB08 A286 9A04
    9182 8900`). Skin, hair and outline keep the Saturn stock words; the
    arcade's skin shadows (`0B63`, `0840`) differ and are not matched.

Mock-ups are recoloured renders of walked frames (idle, crouch, stand-x),
not game captures, in `build/EXP-0049/mock/`:

| Look | File | SHA-256 |
|---|---|---|
| Control: classic, green beret | `mock-control.png` | `f7c3c52a0de235f9d7fe81e712c73e49e5ffe1bf1f40251509c11d37d63ada09` |
| copy-to-D: flat gauntlet red | `mock-copy-to-D.png` | `172f3615d3f7bd0a819e71211b6dac558fb5bd8c8d0949c0ed067e8f5128d3fa` |
| repaint-in-place: Alpha variant 0 gets the red beret too | `mock-repaint-in-place.png` | `67c5705fb3a43a4e533b5939291e68ca1999327213dbf7d5fc51ff9281092fbf` |
| second-sprite: R1 shaded red | `mock-second-sprite.png` | `5c3cc02c1e254632306a0fb87d5eb32377474c1b0c38e74785ce78c79d7d5843` |
| second-sprite: R2 (classic `0F00`) on the G2 suit | `mock-second-sprite-R2.png` | `28e6a51b0d9b737d0ec45b0fbc75d7beb63f62a86bb55e5e3bbe8ee7de149de6` |
| exact: arcade suit greens and R2 | `mock-exact-suit-R2.png` | `09031d4b9b0c9f1daa5d56e4a6c4f81a7e5e3238967e036a3d67136976172886` |
| exact suit, fallback beret (flat D) | `mock-exact-suit-copy-to-D.png` | `1a67e31fe60cbc7034ddb19231abc70c7fd3006c9a241c45d3494fd967352909` |

Evidence hashes: `local/evidence/EXP-0049/task2-hashes.sha256` (8 files, with the GIF),
SHA-256 `028f7fa630a0165331fdf10fb2cd92d9b8a357781015636e82c31c9965c59718`.

## Decision sheet for Colin (CAM-017 waits on this)

No image byte was changed. The pictures are recoloured renders of walked
frames, not captures (`build/EXP-0049/mock/`):
- `mock-control.png`: classic Cammy, green beret.
- `mock-copy-to-D.png`: flat red, the gauntlets' index D.
- `mock-second-sprite.png`: shaded red, ramp R1.
- `mock-repaint-in-place.png`: what Alpha variant 0 would look like with the
  stock cells repainted.

Swatches are in `local/evidence/EXP-0049/swatch-*.png`.

Choices:

1. **Option. Chosen (Colin, 2026-12-09): second-sprite if CAM-017 can find
   a CRAM bank for it; otherwise copy-to-D. Never repaint the stock cells.**
   - **copy-to-D** needs no free bank and leaves Alpha unchanged, but gives
     one flat red. A variant to judge in CAM-017: shade the copies with D
     plus the outline 1 and dark skin 7.
   - **second-sprite** gives a shaded red, but needs a CRAM bank that no
     state left free, and an extra part per frame.
   - **repaint-in-place** needs no hook, but it rebuilds the whole CHA and
     gives Alpha Cammy a red beret, which breaks the plan's constraint.
2. **Ramp. Chosen: R2, the SSF2T red (Colin, 2026-12-09).** Colin chose it
   from the `0F52` mock-up. That turned out to be the Jab palette's beret,
   so R2 now means the classic palette's beret, pure red `0F00` (above).
   Colin also asked for the suit to match exactly, so CAM-017 uses SUIT in
   place of G2. See `mock-exact-suit-R2.png`.
   - With the copy-to-D fallback, the beret is the gauntlets' `815E`
     (orange-red), not `0F00`, because the bank has no free index for an
     exact red.
   - SUIT changes classic Cammy's leotard from CAM-015's G2. It is the same
     hook and the same five words, with different values.
3. **Accept or drop these consequences:**
   - With a red beret, classic Cammy no longer looks like kick-button Alpha
     Cammy (lime green) in a mirror match. That settles CAM-015's open design
     note.
   - The HUD face (VDP1 parts at `0x42F68`/`0x43280`, also colour bank
     `0x700`, not CHA cells) keeps the G2 beret under every option, unless
     its own art is changed too.

Hook design for copy-to-D (CAM-017):
- **Cells**: re-encode the 471 repainted cells as self-contained streams
  (stock cells copy bytes from earlier cells, so their stock bytes cannot be
  appended or patched), append them to `PL1E_CHA.BIN`, and add a sparse remap
  (cell number to new offset, about 2.4 KB).
- **Where to hook**: the decoder `0x06013B4A` takes the CHA base (R4), the
  offset table (R5) and the cell list (R6). It is reached through six
  literal-pool entries in `0.BIN` (`0x06010FBC`, `0x0601110C`, `0x06011448`,
  `0x06011570`, `0x060116B4`, `0x060118A0`). The hook goes at the call that
  serves fighter frames: for a classic object (mark `+0x11F`, as CAM-015's
  H2/V3 use), it looks each cell up in the remap before decoding.
- **Code space**: the runs from Task 1 step 7 (up to 104 bytes each in
  `PLAYER.Z`, 64–66 in `0.BIN`).
- **RAM**: not verified. See the price-list note: where a P2 CHA loads, and
  what else uses low RAM up to `0x00300000`, must be checked first. Carts and the 4 MiB path load the same files, and the
  4 MiB path drew the same frames.

## Conclusion and uncertainty

CAM-016 is done (find and price): case B for her whole set. One colour word per player object
(`0x06011D2C`) colours every part, and beret cells share 8–C with leotard
pixels in most frames. A red beret therefore needs changed art (a new index
for beret pixels) or extra drawing, not a colour-word redirect. The price list and the decision sheet
above are for Colin; CAM-017 builds the chosen option.

Uncertain:
- The beret pixel counts come from a heuristic (rough, about 1 frame in 5
  wrong).
- 325 frames is a lower bound (eight gaps in the entry block).
- The CHA's RAM headroom for a larger file is not established.
- The bank map covers one stage and no VDP2 layers.
- Hit and throw poses were not dumped; the set walk covers their frames.
- 33 cells are not reached by any found frame entry.

## Reproduction

Build the CAM-015 default image (EXP-0048), then run the commands above. The
emulator legs need the agent build. `set_census.py`, `contact.py` and
`hook_space.py` need only the built files and the saved dumps and states.
