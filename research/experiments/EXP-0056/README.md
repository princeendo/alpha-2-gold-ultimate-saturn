# EXP-0056 — Classic Cammy's select-screen cue (CAM-018)

Task: CAM-018
Status: IN_PROGRESS
Confidence: SUPPORTED (Task 1 facts; no image byte changed yet)

Plan: [CAM-018 select cue](../../../docs/superpowers/plans/2026-12-11-cam-018-select-cue.md).

## Observation and hypothesis

EXP-0055 found why the third Start press shows nothing: both select-screen
colour copies (`SELECT.Z` `0x06069D8C` for the portrait, `0x0606932E` for
the small sprite) run only when the cell byte changes, and classic's `9E`
maps back to `1E`. Colin (2026-12-10/11): on the classic press, both the
large portrait and the small sprite show classic Cammy: green suit, red
beret. Hypothesis: each image's beret parts can be pointed at a spare
colour bank by data (the part's palette field), so classic needs only
colour writes on the classic press, plus layout edits and, where a part
mixes beret and suit pixels, split cells.

## Task 1: how the select screen draws her (2026-12-11)

Inputs: the EXP-0054 default image (Track 1 `e946180b…ff00`), Mednafen
1.32.1 agent build via `EXP-0025/launch.sh` (quiet profile, no cart),
checkpoint `cammy-p2.mc0` (`a0268b8b…aca6`; Arcade roster, P1 on Cammy
after two presses, from EXP-0055 `select_probe.py`).
[select_draw.py](select_draw.py) `c16e9606…1fdd`.

- **Parts** (`commands.log` `a2c3190b…21f9`): all 16×16 4bpp normal
  sprites. Small sprite: bank `0x60`, 21 parts. Portrait: bank `0x62`
  41 parts, `0x63` 30 parts (hair, beret, collar), `0x64` 5 parts.
- **Rebuilt every frame.** The command list changes as the small sprite
  animates (8 distinct frames, 176 cells in 240 frames; `cells.log`
  `a2354077…b337`). A write watch on a part's colour word in the work-RAM
  command list fires in `0.BIN` `0x06011F4C` (PR `0x06011984`), the
  general object sprite builder. It computes each part's colour as the
  object's colour word (`+28`) + `0x600` + 16 × the part's 5-bit palette
  field (with an override from object bytes `+12`/`+13`, `0x06011F06`).
  So a part's bank is data.
- **Colour use** (`cells.log`): the small sprite uses all 16 indices; the
  portrait's bank `0x63` uses all 16. Neither has a spare index for a
  beret shade.
- **Which cells hold the beret** (`cellmap-*.png`; suit/beret indices red):
  portrait bank `0x63`: the top ten cells (`53400`–`53780`, `53080`,
  `53100`) hold only beret pixels in 9–15; the collar's 9–15 pixels are in
  other cells; cell `53200` has a few 9–15 pixels (not identified). Small
  sprite: the beret is in the top head cells, and cells round it also hold
  suit pixels (`cellmap-sprite-0.png` `fdafb100…b350`, `-1` `389ec3a5…4dd0`,
  portrait `95510ca0…77ef`).
- **Spare banks** (`free.log` `41c6c100…5490`; P1 only, one frame state):
  painting each bank red changes nothing for `0x40`–`0x5F`, `0x61`,
  `0x65`–`0x67` (P2's sprite and portrait banks), `0x7A`, `0x7C`, `0x7E`,
  `0x7F`. A part reaches bank (colour word / 16) + 0x60 + field, at most
  31 above its base, so the reachable spares are `0x7A`, `0x7C`, `0x7E`,
  `0x7F` unless the colour word changes. Not yet checked: P2 joined, the
  cursor flash, the random cell, other fighters' frames.

## Task 2 (part): where the part data lives, and the bank budget (2026-12-11)

[select_draw.py](select_draw.py) now `2bf45acf…8d82` (adds `runs`, and a
first bank for `free`).

- **Objects.** A PC log on the builder entry `0x0601193C` shows two calls
  per frame for P1: part list `0x0607B312` with object `0x06050F84` (the
  portrait) and `0x0607D00E` with object `0x06051014` (the small sprite).
  Both lists lie inside `SELECT.Z` (base `0x06066000`, end `0x0608B2A8`),
  so they are disc data.
- **Portrait record** `0x0607B30E`: `u16 0x4C` (76 cells), `u16 6`, rows
  `0x0607D412`, then 12 runs `(u16 first cell, u16 field, u16 count-1)`
  from `0x0607B318`: `0655 3 0A`, `0660 4 0`, `0661 3 3`, `0665 4 3`,
  `0669 3 8`, `0672 2 0`, `0673 3 1`, `0675 2 1`, `0677 3 1`, `0679 2 5`,
  `067F 3 1`, `0681 2 1F` (field-3 cells: 30, as the commands show).
- **Bank override.** Object bytes `+12`/`+13` (`0x06011F06`): the portrait
  has `FF`/`00`, which adds `+13` to each run's field (P2's portrait banks
  are 3 higher); the small sprite has `01`/`00`, which **replaces** every
  part's field with `+13` (P2: bank `0x61`). So today the sprite's
  per-part fields are ignored.
- **Run 0 is the beret.** Moving run 0 (11 cells) to field `0x1E` and
  painting bank `0x7E` red reddens the beret and the hair cells on top of
  it and nothing else (`runs-1e-7e-0.png` `2ff98e70…de7e`); moving every
  field-3 run reddens the collar too (`runs-1e-7e-0-2-4-6-8-10.png`
  `7d2bd06f…5266`). A bank copied from `0x63` with 9–15 red would give a
  red beret with the stock hair.
- **No wrap.** Field `0x21` (bank `0x81`) does not draw bank `0x01`: the
  run shows garbled colours (`runs-21-01-0.png` `5de57331…d54d`). Banks
  `0x00`–`0x02` are unused on this frame (`free-all.log` `2b9619c7…959c`:
  only `0x1B`, `0x1C`, `0x22` change below `0x40`) but cannot be reached.
- **Budget.** The reachable spare banks are `0x7A`, `0x7C`, `0x7E`,
  `0x7F`. A portrait beret needs a pair (P1, P1 + 3): only (`0x7C`,
  `0x7F`). A small-sprite beret needs (P1, P1 + 1): only (`0x7E`, `0x7F`).
  Both need `0x7F` for P2, so the two P2 berets cannot both have a bank of
  their own with the stock add values.

## Task 2 (cont.): code space and the revised design (2026-12-11)

- **Space.** `0.BIN` has 12 free bytes (`0x0600BC74..BC7F`); `SELECT.Z`
  has no free run. A builder hook in `0.BIN` (`0x06011F06`) would run in
  fights too, so its code would have to be resident: there is no room.
- **Past `SELECT.Z`'s end.** `SELECT.Z` is loaded at its exact size (RAM
  past `0x0608B2A8` does not match the last sector's padding).
  `SELECT.Z`'s own variables sit at `0x0608B2A8..0x0608B2C3` (21 literal
  uses; stores at entry-time sites such as `0x06067264`, `0x06066CF0`,
  `0x0606A538`). From the roster through cursor moves, four presses and the
  confirm, `0x0608B2C0..0x0608F2BF` had no CPU read or write and did not
  change; in a fight the area holds other code (reads at `0x06012BCC` and
  others), so a fight reloads it. Growing `SELECT.Z` puts select-only code
  there. Risk: the grown file sets `0x0608B2A8..B2C3`'s starting values,
  which stock leaves from the previous overlay; the gate must show the
  select screen behaves as before.
- **Revised design (no builder hook).** The bank pairs collide only because
  P1 and P2 share one portrait record. A select-time hook can give P2's
  portrait a duplicate of Cammy's record (in the grown `SELECT.Z`) with its
  own beret field. Banks: P1 portrait beret `0x7C` (field `0x1C`), P2
  portrait beret `0x7A` (duplicate record, field `0x17`, + 3), small-sprite
  beret `0x7E` / `0x7F` (field `0x1E`, + 0 / + 1, once the sprite object
  uses add mode). All four distinct, exact stock colours, and every new
  code path runs only on the select screen.
- **Rejected:** sharing one beret bank between the P2 portrait and sprite
  (the portrait's beret cells use all 16 indices, so the sprite's blues
  have no room); bank wrap past `0x7F` (above).

## Task 2 (cont.): the small sprite (2026-12-11)

[select_draw.py](select_draw.py) now `f502f9cc…dc32` (adds `tops`).

- **Mode.** `SELECT.Z` `0x0606908A` sets the sprite object's `+12` = 1
  (replace) and `0x060690B4` its `+13` = the side byte `+0xA1`; the
  portrait gets `+12` = `FF` at `0x06069AA8` and `+13` = 3 for P2 at
  `0x06069AC6`. The builder (`0x060119A8`) reads a record header word: low
  byte = type (0, 2, 4, 6), high byte = the record's field for types
  without per-run fields; `+12` ≥ `0x80` adds `+13`, `1..0x7F` replaces.
- **Frames.** The sprite's 8 frames are type-4 records (`u16 cells, u16 4,
  u32 rows, runs (u16 cell, u16 count-1)`) at `0x0607CF8A`, `CF9E`,
  `CFAA`, `CFBE`, `CFCA`, `CFD6`, `CFEE`, `D00E` (21–24 cells), so there
  is no per-part field today. Rewriting Cammy's 8 records as type 6 (in the
  grown `SELECT.Z`) gives each run a field.
- **Beret cells.** In every frame the beret is exactly the 8–12 pixels in
  the top row of cells (2 or 3 cells, 20 cells in all; `tops.log`
  `3cac2a81…e246`): repainting those pixels in VDP1 VRAM removes the whole
  beret, the back pixel in the left cell included, and leaves the suit
  (`tops.png` `8becdf9f…16c1`; frame maps `sprite-frames.png`
  `d7bc3d59…d766`, `sprite-tops.png` `f4e3bb13…0eca`). No cell needs
  splitting; the top-row cells also hold hair and skin, so the beret bank
  is a full copy of the sprite bank with 8–12 changed.

## Task 3–5 preview: colour mock-up (2026-12-11)

[mock_colours.py](mock_colours.py) `f156f1a7…7dc2` loads `cammy-p2.mc0` (no
cart, EXP-0054 image), saves the stock frame, then pokes the classic look
and saves the same animation frame again (`mock.log` `117c0e7f…4f0b`):

- **Portrait, in the emulator:** run 0's field → `0x1C`; bank `0x7C` = bank
  `0x63` with 9–15 on R2; sweater (bank `0x62` 10–15) and collar (bank
  `0x63` 9–15) on SUIT. The stock portrait has 6–7 shades per set and the
  ramps 5, so each set maps onto its ramp by brightness rank with linear
  interpolation (words in `mock.log`).
- **Sprite:** bank `0x60` 8–12 = SUIT in the emulator; the beret pixels
  (8–12 in the beret cells) are painted R2 on the screenshot, as bank
  `0x7E` will draw them (45 pixels in the shown frame).
- Result (`mock-sheet.png` `cfe3dad0…c219`, `mock-head.png`
  `4c76ebd3…6225`): red beret and green suit on both images; skin, hair,
  eyes, braid and the tie unchanged; no other cell changes.

Facts found on the way:

- The sprite's parts have the VDP1 horizontal-flip bit (`CMDCTRL` `0x0010`),
  and the screen shows a command list one frame later, 8 lines lower (VDP1 y
  + 8 = screenshot y; all 2,227 sprite pixels match).
- Beret cells must be named by **record cell number**, not by VRAM address
  (frames share cells): `19CF 19D0 19E4 19E5 19F9 19FA 1A0D 1A0E 1A0F 1A24
  1A25 1A26 1A3C 1A3D 1A46 1A47 1A4F` — the top row of each of the 8 frames
  (`sprite-cellnos.png` `33c20326…e3f6`). Shared cells (`19E5`, `19FA`,
  `1A0F`) are beret cells in every frame that uses them.

## Reproduction

```sh
ev=$PWD/local/evidence/EXP-0056
cue="$PWD/build/EXP-0054/image/Street Fighter Collection (USA) (Disc 2).cue"
f=research/experiments/EXP-0056/select_draw.py
for m in commands cells cellmap free "free 00" "runs 1e 7e 0" "runs 1e 7e 0 2 4 6 8 10" "runs 21 01 0" tops; do
  bash research/experiments/EXP-0025/launch.sh $ev "$cue"
  ./invenv.sh --with pillow==13.0.0 python -B $f $ev ${=m} > "$ev/$m.log"  # zsh; free 00 -> free-all.log
  kill "$(cat $ev/mednafen.pid)" "$(cat $ev/fifo-holder.pid)"
done
```
