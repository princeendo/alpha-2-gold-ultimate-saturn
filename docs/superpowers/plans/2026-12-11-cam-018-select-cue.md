# CAM-018: classic Cammy's select-screen cue

Colin (2026-12-10/11): when the third Start press on the Bison cell picks
classic Cammy, the select screen must show it. Both the large portrait and
the small sprite change to her classic look: the arcade suit greens (SUIT,
CAM-017) and the red beret (R2 `0F00`). Any press or cursor move that
leaves classic restores the stock look. Record: [EXP-0056](../../../research/experiments/EXP-0056/README.md).

## Facts this rests on

- EXP-0055: both colour copies run only on a cell-byte change; the chooser
  (CAM-015 H1b/H1c, `SELECT.Z` `0x06068FE8`..`0x0606900D`) sets the mark
  `+0x11F` on every press. Portrait: 48 words, banks `0x62`–`0x64` (P1),
  `0x65`–`0x67` (P2). Small sprite: 16 words, bank `0x60` (P1), `0x61`
  (P2). Upload flag `0x06053C07`.
- EXP-0056 Task 1: parts are drawn by `0.BIN`'s object builder; a part's
  bank comes from its 5-bit palette field. Spare reachable banks (P1
  only): `0x7A`, `0x7C`, `0x7E`, `0x7F`.

## Tasks

- [x] **1. How both images are drawn** (EXP-0056 Task 1).
- **Design (Colin 2026-12-11: red everywhere; revised after Task 2).** Code
  goes in an extension of `SELECT.Z` (select-only; `0.BIN` has no room).
  Beret banks: P1 portrait `0x7C`, P2 portrait `0x7A` (a duplicate of
  Cammy's portrait record, chosen for P2), sprite `0x7E` / `0x7F`.
- [x] **2. Where the part data lives** (portrait record, objects, bank
  override, code space: EXP-0056). Still open for Task 4: the sprite
  frames' format and where its cells come from.
- [x] **2b (was 2).** Find each object's colour word and
  the part lists (portrait layout runs, the small sprite's 8 frames): file,
  offset, format, and whether other fighters share them. Re-run the
  spare-bank check with P2 joined, the cursor on every cell, the random
  cell, and through the selection hand-off. Find code space for Task 5
  (`SELECT.Z`, `0.BIN` unclaimed runs).
- [x] **2c. Small sprite** (EXP-0056): type-4 frame records with no
  per-part field; the beret is the top-row cells' 8–12 pixels in every
  frame, so no split is needed. Build: Cammy's 8 frames as type-6 records
  (top-row cells field `0x1E`), sprite object `+12` = `FF` (add) for
  every fighter (type-4 records keep field 0 + side).
- [x] **2d. Colour mock-up** (EXP-0056 `mock_colours.py`): classic look
  poked in RAM for P1, shown to Colin; ramps mapped by brightness rank.
- [x] **3. Portrait beret.** Point the beret parts' palette field at a
  spare bank per side, filled with a copy of bank `0x63` for stock and with
  9–15 red for classic. Prediction: stock Cammy's portrait is unchanged
  pixel for pixel.
- [x] **4. Small-sprite beret.** For each of the 8 frames, list the beret
  parts; where a part mixes beret and suit pixels, split it into two cells
  (beret-only and the rest) in Cammy's select data. Point the beret parts
  at a spare bank per side (a copy of bank `0x60` for stock; 8–12 red for
  classic). Prediction as in Task 3.
- [x] **5. Trigger and colours.** On the press that sets the mark, write
  the classic colours (suit greens and the red beret banks) into both CRAM
  shadows and set the upload flag; any change of cell byte runs the stock
  copies and restores the stock look.
- [x] **6. Gate.** On the built image, no cart and 4 MiB: P1 and P2 select
  classic and see the cue; the next press, a cursor move and a re-entry
  restore stock; regular Cammy, Bison, ID `18` and another fighter match
  the stock image's select screen; the classic fight, map and ending runs
  still pass (EXP-0051/0054 legs). Physical sign-off is Colin's.

Done (EXP-0056 "Build and gate"): portrait berets on banks `0x7C`/`0x7A`;
the small sprite moved to base bank `0x30` (`0x7E` is the 2P marker's bank
with P2 joined) with berets on `0x4E`/`0x4F`; no cell needed splitting; the
trigger is a key change (other, Cammy, classic) in state 2 of each object.
Not run: Versus and Training select screens, other carts.
