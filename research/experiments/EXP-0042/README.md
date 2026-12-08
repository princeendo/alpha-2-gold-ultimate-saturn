# EXP-0042 — Cammy's Bison pre-final demo (CAM-008)

Task: CAM-008
Status: IN_PROGRESS
Confidence: SUPPORTED (Part 1c: the stand-in gate passes with six redirected per-ID lookups; the box-drop mechanism is inferred, not traced)

Evidence tier: static disassembly of the v0.1.0 default image, plus
Mednafen runs from a Cammy checkpoint on that image with no cart. Part 1
used RAM-only data pokes. No disc byte changed. No physical Saturn result.

## Observation and hypothesis

The stock pre-fight demo ([EXP-0041](../EXP-0041/README.md)) reads four
per-ID lookups for the human: the BDMUS pack name (`0x06046064`), its
transfer list (`0x060458D8`), the portrait layout (`0x0604B6B0`) and the
final scene index (`0x0604B472`). None is valid for Cammy (`1E`), and the
release image skips her demo (EXP-0026 literal `0x0601EC3C`).
Hypothesis for Part 1: with those four lookups valid, the stock demo runs
for human `1E`, shows Bison as the opponent, and reads its records, speakers
and layout from one `DEMO_DATA` blob at `0x06070000` through all five
messages. Rose's pack (ID `09`, final opponent Bison) stands in for
Cammy's. Her portrait chunk is only `0x3000` bytes, so `0x06070000`+ is
outside it.

## Controlled change and prediction

Part 1 changes only RAM data, applied by EXP-0041 `demo_trace.py` right
after loading the pre-final checkpoint. [standin.py](standin.py) prints the
pokes and first checks that the image holds the stock values they replace
(it also checks Rose's tables and Cammy's list pointer). Offsets are from
`0x06000000`:

| Offset | Stock (default image) | Poke | Purpose |
| --- | --- | --- | --- |
| `0x70000` | (RAM, not in a pack chunk for Rose) | 476 bytes: `demo_data(0x06070000, rose)` (`0x1D0` bytes) then `06042280 06045658 06070198` | Records, speakers, text, Rose's layout copy at `0x06070198`; Rose's name, transfer and layout words at `0x060701D0..DB` |
| `0x1EC3C` | `0600B990` (EXP-0026 skip) | `060234DE` | Stock scene routine for this run |
| `0x4B490` | `1E` | `09` | Scene index for `1E` |
| `0x4B5FD` | `00 01 00 01 FF 00` | `01 00 01 00 01 FF` | Scene 09 speakers (overwrites scene 0A's first byte) |
| `0x0E3D8` | `06046064` | `06070158` | Names table so that `[1E]` = `0x060701D0` |
| `0x0E3D4` | `060458D8` | `0607015C` | Transfer table so that `[1E]` = `0x060701D4` |
| `0x245F4` | `0604B6B0` | `06070160` | Layout table so that `[1E]` = `0x060701D8` |
| `0xA80B0` | Cammy list +`0x70..0x80` | `06070020 06070034 06070048 0607005C 06070070` | Five record pointers |

Prediction (plan Task 1): the control replay has no `demo-setup` hit and
goes live against `0A`. The stand-in loads `BDMUS09.PAK`, draws five
messages with speakers `01 00 01 00 01`, records `0x06070020 + 20k` and the
`TURNS` text; Rose's portrait is identical in all five shots, Bison's
portrait is lower right on `01` messages, the text is inside the boxes, and
the final goes live after the demo with no exception.

Rewrapped wording (`TURNS` in [demo_data.py](demo_data.py), 32 characters,
one record per turn): 3, 2, 2, 1 and 2 lines.

## Inputs, tool versions, and configuration

| Input | Bytes | SHA-256 |
| --- | ---: | --- |
| Release Track 1 (`build/EXP-0036/release/`) | 481,282,704 | `7671b4fd31eaa1adafb1c1b6d1570b0786e308607ca698a8bdc28255ae2c8136` |
| Release Track 2 | 8,662,416 | `77f50b8433e190e1e597fa0fad99cfa15d66c67c56f1a63b161438447bcb5ae2` |
| Release CUE | 250 | `a5f0d6fd78dd1b3ea0c6089fe3620082785e496014bf8a1bf489c79919671345` |
| `0.BIN` (extracted) | 291,368 | `58415866a17c4f74b468955ba9b4c5fcb88ca1c5652531cb7aa7472308e728b4` |
| `BDMUS09.PAK` | 34,816 | `0543c39689113297b2218727761414196d0380e3da59a9689dee5b59440b2383` |
| `PL1E0.Z` (Cammy, P1 overlay) | 83,803 | `f8ce5abfb427e40cabacde861c6723b21a7524e07274d9957cb5e482b812203c` |
| `build/EXP-0042/default-track1.json` | 120,642 | `36903aa102c929da53a61be246e60c789affd77cc63560321452b282b1ebcce7` |

- Mednafen 1.32.1 agent build `2fc3d547354b4506c59da282d0aeedda63ac02b515d9c5150648ed738b0aeaaf`,
  started by the EXP-0025 `launch.sh` (SDL dummy video and audio,
  `-sound.volume 0`, `-ss.cart none`, isolated profile from
  `local/mednafen/gold-us`).
- Python 3.13.13, pytest 9.2.0, ruff 0.17.6 through `./invenv.sh`.
- Night Warriors Deluxe at `876cd71192cd0c6e6df979bf402169d14db3471d`
  (MIT), read-only: `tools/sh2/disasm.py` run in place with `python3 -I`,
  validated in EXP-0041. Unchanged.
- Scripts here: [constants.py](constants.py), [demo_data.py](demo_data.py),
  [standin.py](standin.py); diagnostics [probe_objects.py](probe_objects.py),
  [vdp1_list.py](vdp1_list.py), [portrait_diff.py](portrait_diff.py); tests in
  `tests/unit/test_exp0042_data.py`.

## Procedure and exact commands

See Reproduction. The control and stand-in commands are the plan's, run
under Bash. The fault then got three diagnostic steps, one question each:
a repeat with logged write watchpoints on the blob and on the portrait
globals (`watchd`), a static read of the faulting routines, and a repeat
with a write watchpoint on the frame word the fault used (`watchf`).

## Observed result and evidence

### Checkpoint

The Cammy run selected `1E`, course `10`, route `04 0C 11 08 05 10 03 0A`.
`observe.py` saved `clear-vs04` … `clear-vs03`, then `clear-vs0a` (the
final). A `clear-vs13` checkpoint was also saved between `vs11` and `vs08`;
it is not used. `clear-vs03` is the pre-final checkpoint.

### Control (`control.log`, 12,000 frames)

No `bdmus-load` or `demo-setup` hit. `CDMWUS1E.PAK`, `NEXTUS0A.PAK`,
`STDEMO.PAK`, `STAGE0A.PAK` and `PL0A0.SET` loaded, and the final went live
against `0A` (its two rounds started at frames 29,037 and 29,567 and were won on time). The run then went on
to `ENDING0A.PAK` until the budget. Matches the prediction.

### Stand-in (`standin.log`) — gate FAILED

| Expectation | Observed |
| --- | --- |
| `pack` R4 = `BDMUS09.PAK` | Yes: `bdmus-load` at frame 40,364, then `pack R4 06042280 R5 06045658 BDMUS09.PAK` |
| Demo setup runs for `1E` | Yes: `demo-setup` at 40,906, `message` at 40,907 |
| Five draws, speakers `01 00 01 00 01`, records `0x06070020 + 20k`, `TURNS` text | **Only one.** m01: speaker `01`, record `06070020`, flag `03`, the three `TURNS[0]` lines exactly |
| m01..m05 shots: Rose portrait, Bison portrait, text in boxes | **None taken.** No demo frame was displayed; `standin-exception.png` (5 frames later) still shows the stage |
| `live after demo` against `0A`, no exception | **No.** CPU address error (vector 9, handler `0x06036EC4`) in the same frame as m01 |

Exception registers: `R4=0607079B R9=0607079D R5=R11=R14=06050B04
R1=0605E060 R2=FA400000 R6=00008800 PR=060112CC`. The stacked PC
(`0x06009F48`) is `0x06012BD0`.

### Cause of the fault

- **Faulting read.** `0x06012BCC mov.w @r9+,r0` in the routine at
  `0x06012BAC`, with r9 = r4 = `0x0607079B` (odd). That routine reads
  layout words (`count`, …).
- **Caller.** The portrait object `0x06050B04` is dispatched through
  `0x0604655C[obj+0x7F]` (= 8) to `0x06011642`, which computes
  r4 = `[0x0605E064]` + the signed word at `[obj+0x18]+4`, and
  r6 = (`[0x0605E060]` + `0xFA400000`) >> 3 = `0x8800` (matches R6).
  `PR=0x060112CC` is the return from `bsr 0x06011340` at `0x060112C8`.
- **Base.** The demo setup stores `0x0604B6B0[ID]` to `0x0605E064` and
  `0x05C44000` to `0x0605E060` (`0x0602457C..0x0602458E`). In `watchd`
  that store is `R1=06070198`, the stand-in layout copy.
- **Offset.** `[obj+0x18]` = `0x0604EDDC`, so the word is at `0x0604EDE0`.
  0.BIN holds `0000` there; in RAM it was `0603`. `watchf` caught the one
  write, at frame 46,308 inside the demo setup: `0x06031FBC
  mov.w @(r0,r2),r3` with r0 = `0x0604EDF4`, r2 = `2*ID` = `0x3C`, r3 =
  `0x0603`, stored by `0x06031FBE` to `0x0604EDE0`.
- **The fifth per-ID table.** `0x0604EDF4` is 30 halfwords, an offset from
  the layout pointer per ID (`09`: `0x0070`, `0A`: `0x00CC`; values
  `0x0070..0x00F0`). Index `1E` reads `0x0603`, the high half of the
  pointer `0x06031F50` that follows at `0x0604EE30`. Its only literal is
  `0x06032038`. The object's frame entry at `0x0604EDDC` also gets a
  second word at `+4`; the stride `12*` the object's byte `+3` suggests one
  entry per side.
- **Second portrait record.** At Rose's layout + `0x70` (`0x06071FF4`)
  chunk 4 holds a second record: `0058 1D00 060720FA`, then words `0057`,
  `0058`, … Bison's layout + `0xCC` has the same shape (`0058 1D00
  060722E2`). Part 1 copied only the first record, so even a valid offset
  would have pointed into the blob's tail. Its format was not decoded.

Nothing else wrote into the blob between the pokes and the fault. `watchd`
logged three blob writes, all from the draw routine `0x0601B1AA` (PCs
`0x0601B1C4`, `0x0601B1EC`, `0x0601B1F0`), which fills a record's x, y
and colour fields (EXP-0041). The
other three lookups and the records worked: the right pack loaded, and the
first record and speaker were read from `DEMO_DATA`.

## Conclusion and uncertainty

Part 1's gate fails. The stand-in reached the first draw from `DEMO_DATA`
and then faulted, because the demo uses a fifth per-ID lookup the plan did
not list: the halfword table `0x0604EDF4[ID]` (offset of a second portrait
record from the layout pointer, one literal at `0x06032038`), and the
portrait object draws that second record too. EXP-0026's exception
`0x06036EC4` (`PR=0x060112CC`, D-033) is the same vector and return
address. Whether that earlier fault was this read was not checked.

Decision this forces (Colin's or the controller's): before Task 2, the plan
needs a `1E` value for `0x0604EDF4` and a copy of the second portrait record
in `DEMO_DATA`. Like the other tables it has no room in place
(`0x0604EE30` follows), so it needs a literal redirect or a hook. The
smallest next check is to rerun Part 1 with that one addition, no other
changes. It was run as [Part 1b](#part-1b--the-fifth-lookup-2026-12-07).

Not established: the second record's format and whether it is the
mouth or talk animation; Bison's portrait (never shown); messages 2–5;
P2 as the human; 4 MiB.

## Part 1b — the fifth lookup (2026-12-07)

The controller ruled that Part 1 is extended with only the fifth lookup:
decode the second record, carry a relocated copy in `DEMO_DATA`, and
redirect the `0x0604EDF4` literal.

### Second portrait record format (static, all 30 stock IDs)

The second record lives at `0x0604B6B0[ID]` + `0x0604EDF4[ID]`. It is
read by the layout interpreter `0x06012BAC`, reached from handler 8
(`0x06011642`, r4 = `[0x0605E064]` + the frame entry's offset, r6 =
`0x8800`, the chunk-2 tiles in VDP1 at `0x44000`). The interpreter reads a
cell count word, then dispatches on the low byte of the next word: 0
(`0x0601310C`), 2 (`0x06013332`), 4 (`0x06012C2E`) or 6 (`0x06012EBC`).
Any other value returns without drawing (`0x060134E0`). The main layout
records are mode 6. The second record is mode 0:

| Offset | Size | Field | Read at |
| --- | --- | --- | --- |
| `+0` | word | cell count n (also the loop count) | `0x06012BCC` |
| `+2` | word | op: low byte 0 = mode; high byte palette (`& 0x1F`) and flip bits (`& 0x60`) | `0x06012C08`, `0x0601310C..` |
| `+4` | long | **absolute pointer** P to the placement stream (relocate) | `0x06013164..0x06013172` |
| `+8` | n words | one cell word per cell: bits 14–15 flip, bits 0–13 cell (CMDSRCA = `0x8800` + 16·cell) | `0x0601327E`, `0x06013286..` |

The stream at P holds no pointers. It is a first `(dx, dy, n-1)` triple of
words, then `(dx, (dy << 6) | n-1)` word pairs, read only until n cells
are placed. There is no terminator. The main record's placement uses the
same encoding. The "step 4, count-1" bytes of the plan are `dy = 16`
packed as `0x0400 | n-1`.

Every stock ID has the same shape: n = 88 (four rows of 22), op `0x1D00`,
stream `0000 0000 0015` + 3 × `FEB0 0415` (x 0..336, y 0..48). That is
184 bytes of record plus 18 bytes of stream. The record ends exactly where
the main record's placement starts. The cells are 5 tiles (corner, edge,
fill with flips) just after the human's portrait tiles: Rose `0x57..0x5B`,
Bison `0x76..0x7A`. This matches the dialogue box frame in the stock
final, 176 box sprites, CMDSRCA `0x8F60..`, colour `0x67D0` in EXP-0041
`final-m01-vdp1vram.bin`. The stored stream can be longer than what is
read (Rose's has a fourth, unread pair). A copy plus relocation of P
carries everything the consumer reads.

### Change and prediction

- `demo_data.py`: `CellBlock(op, cells, first, rows)`, `decode_block`,
  `encode_block`, and `demo_data(..., block=CellBlock)`. The second record
  follows the main layout record at the next 4-aligned address, with its
  stream right after its cells. `DemoData.second` is its address and
  `DemoData.offset` = second − layout, the halfword `0x0604EDF4[1E]` must
  return (even, signed 16-bit).
- `standin.py`: Rose's second record (her layout + `0x70`), decoded from
  chunk 4 and relocated. The tail gains the halfword `0x0038` at
  W = `0x060702A8`, plus one poke. It asserts the stock literal value and
  Rose's offset `0x70` first.

| Offset | Stock | Poke | Purpose |
| --- | --- | --- | --- |
| `0x70000` | — | 682 bytes: blob `0x29C` (layout `0x06070198`, second `0x060701D0`, stream `0x06070288`), the three words at `0x0607029C`, halfword `0038` at `0x060702A8` | as Part 1, plus the second record |
| `0x0E3D8`, `0x0E3D4`, `0x245F4` | as Part 1 | `06070224`, `06070228`, `0607022C` | Same tables, moved with the tail |
| `0x32038` | `0604EDF4` | `0607026C` | Offsets table so that `[1E]` = `0x060702A8` |

Prediction: the Step 7 gate expectations.

### Observed (`standin2`, from `clear-vs03`, 12,000-frame budget)

| Expectation | Observed |
| --- | --- |
| `pack` R4 = `BDMUS09.PAK` | PASS |
| Five draws, speakers `01 00 01 00 01`, records `0x06070020 + 20k`, `TURNS` text | PASS: m01 `01 06070020` (3 lines), m02 `00 06070034`, m03 `01 06070048`, m04 `00 0607005C` "!!", m05 `01 06070070`; every line exact; then `demo-end` |
| No exception | PASS (also through the following fight) |
| Live after demo against `0A` | PASS. `demo_trace.py` stops 120 frames after `demo-end`, before the fight is live, so the same session was continued with `observe.py` (no load): live against `0A` at frame 4,319. The final was won and `ENDING0A.PAK` loaded, as in the control |
| Rose's portrait identical in m01–m05 (x<80, y 16..112) | **FAIL.** m02 = m03 = m04 (same hash). m01 has no portrait (4,816 of 7,680 px differ). m05 differs by 554 px (another pose) |
| Bison's portrait lower right on `01` messages | **FAIL.** Absent in m01, m03, m05; the lower-right region changes by only ~520 px (stage animation) |
| All text inside the boxes | **FAIL.** No box frame is drawn in any shot; the text sits on the stage at the stock rows |

The portrait does not animate between messages: m02–m04 are identical
and only m05 changes. The m05 change is not caused by a frame entry
(`watch2` shows no write to the human entry at m05). Its cause was not
traced.

### Causes

- **Opponent portrait: a sixth per-ID lookup.** `watch2` logged, at every
  message, `0x06031ED4 mov.w r0,@(4,r4)`. It writes `0x0604ECC0[4*ID +
  k]` into the portrait frame entry `0x0604ECA8 + 12*side`. The human
  portrait (object `0x06050C24`, entry `0x0604ECA8`) gets k = 0 when the
  speaker byte is `00`. The opponent portrait (object `0x06050A74`, entry
  `0x0604ECB4`) gets k = 1 in a final when the speaker is not `00`
  (k = 2 when `+0x8B` ≥ 21, 3 when ≥ `0x2A`; `0x06031E40..0x06031EB6`).
  Both portraits are drawn through handler 8 from the *human's* layout
  pointer. `0x0604ECC0` is four halfwords per ID (one literal at
  `0x06031F2C`; *correction from Part 1c: 32 entries, not 30*). Rose: `0000 001C 0044 0044`; Bison: `0000 0028 0054
  00A0`. Rose's `+0x1C` is a 29-cell mode-6 record, matching Bison's
  29-cell portrait, so the final opponent's portrait layout lives in the
  human's own layout block and pack. Index `1E` reads
  `0000 002C 0058 002C`. *(Correction from Part 1c: this is not past the
  table. The table has 32 entries, and entries `1E` and `1F` repeat ID
  `00`'s (Ryu's) offsets. These do not fit Rose's layout block or its
  copy, so the effect described here is unchanged.)* In a final the opponent therefore gets
  layout + `0x2C`, which in the stand-in blob is placement data (count
  `0x0404`, op `0xFFC0`). That op takes the draw-nothing branch, so Bison is
  never drawn. The probe shows the opponent object parked at x = `0x170`
  with offset `0x2C`.
- **Rose missing on m01.** This matches stock behaviour: the human's
  entry is first written when the human first speaks (m02). In stock
  `final-m02`, Ryu likewise first appears on his first line.
- **Box frames: not established.** Both box objects (`0x06050B04`,
  `0x06050CB4`) hold the correct offset `0x38` and on-screen positions.
  `probepc` shows handler 8 and mode 0 running every frame. `probebox`
  shows each box object emitting about 88 cells a frame, x 0..336, past
  the clip at `0x06013286`. The VDP1 command list at m01, m02 and m03
  still has no box sprite, only Rose's 27 portrait sprites. The control
  run `rosebox` changes one value, pointing the halfword at Rose's own
  in-RAM record (offset `0x1E5C` = `0x06071FF4`). It gives the same
  result, so the relocated copy is not the cause. Where the box commands
  are dropped between the work-RAM list and VDP1 was not found.

### Conclusion (Part 1b)

The fifth lookup removes the fault. The stock demo now runs for human
`1E` through all five messages from `DEMO_DATA`, and the final goes live
after it. The text, speakers and records are right. The gate still fails
on the visuals:

- Bison's portrait needs a sixth per-ID lookup, `0x0604ECC0[4*ID + k]`
  (literal `0x06031F2C`), and the portrait records it points to.
- The box frames are emitted but never reach VDP1 VRAM, for a reason
  not yet found.

Decision this forces: before Task 2 the plan needs the `0x0604ECC0` lookup
(four halfwords for `1E`, and the final opponent's portrait record in
`DEMO_DATA` or in her pack's layout block). It also needs the box drop
explained. The smallest next checks: (1) the same stand-in plus a
`0x06031F2C` redirect to Rose's four offsets and copies of her `+0x1C` and
`+0x44` records. (2) For the boxes, a write watch on the box commands'
work-RAM slots and on VDP1 command memory during one frame.

## Part 1c — every per-ID table, one redirect run (2026-12-07)

The controller ruled that the remaining lookups be found in one scan, not
one run at a time, and then redirected together in one stand-in run,
`standin3`. The table list below is the main result.

### Scan method

- **Dynamic.** `observe.py` logged every read of the human ID byte
  (`0x0604F626`, slot `0x0604F584 + 0xA2`), the opponent ID byte
  (`0x0604FA26`) and the scene type byte `G+0x8B` (`0x0604F40F`) for
  4,300 frames from `clear-vs03`. One run used the Part 1b pokes
  (`idreads.log`) and one used none (`idreads-control.log`). The reading
  PCs that appear only in the stand-in are the demo's: `0x0600E2E6`,
  `0x0602457A`, `0x060246D8`, `0x06024774`, `0x060247F2`, `0x06031E46`
  (×5), `0x06031E4C` (×5), `0x06031E98` (×5) and `0x06031FB6` (×2). The
  PCs that appear only in the control are later timeline frames:
  `0x0600B992`, `0x060C1BCC`, `0x06020F0A`/`12` and `0x0600B9C8`.
  `standin3` ran with the same three watchpoints still armed (log mode,
  left over from the control session). It logged the same nine demo PCs
  at the same counts, plus one read of P2's ID at `0x060A599A` in the
  `vs03` win pose (frame 9,562), before the demo loads.
- **Static.** Every user of the literals `0x00A2`, `0x008B`, `0x0604F584`,
  `0x0604F984` and `0x0604F39F` was listed in `0x0600E2B4..0x0600E440`
  (pack loader), `0x06011000..0x06013600` (object draw, handler 8,
  interpreter), `0x0601B000..0x0601C300` (message draw, frame setter,
  spawner), `0x06022C00..0x06024B00` (demo state functions and helpers)
  and `0x06031C00..0x06032100` (portrait and box objects). The scan
  followed IDs passed in registers and the objects the demo spawns:
  - The demo state table `0x0604B694` holds `0x060244CA` (music),
    `0x06024528` (setup), `0x06024906`, `0x06024954` and `0x06024974`
    (message and wait), and `0x060249FC` (end).
  - The setup spawns two type-`0x7F` portrait objects
    (`0x060246A0`/`0x060246B8`). The type table `0x060425B4` holds their
    logic `0x06031D38` at index `0x7F` (states `0x0604EDC0`/`0x0604EDD0`).
  - Each portrait spawns one type-`0x9A` box object at `0x06031D4C`.
    Index `0x9A` of the same table holds the box logic `0x06031F3C`
    (states `0x0604EE30`).
  - Both kinds draw through handler 8 (`0x06011642`) and the layout
    interpreter `0x06012BAC`, with frames set by `0x0601BA04`.

  The other slot reads in those ranges are fight-engine routines
  (`0x0601B714..0x0601B7BE`, `0x0601BF2E..`) or other scenes'
  routines (`0x06022F70..0x0602442C`). No demo-only PC reached them.

### Tables indexed by the human's ID

The human slot is `0x0604F584 + 0x400*(G+0x1B − 1)`. Every table below is
read with that slot's `+0xA2` byte. "1E reads" is the stock image's value
at index `1E`.

| # | Table | Entry | Entries | Literal (at) | Reader | `09` Rose | `0A` Bison | `1E` reads | Selects | Redirect |
| --- | --- | --- | ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | `0x06046064` | u32 | 30 | `0x0600E3D8` | `0x0600E2E6`, pack loader `0x0600E2B4` | `0x06042280` `BDMUS09.PAK` | `0x0604228C` `BDMUS0A.PAK` | `0x00014000` (past the end) | BDMUS pack name | Part 1 |
| 2 | `0x060458D8` | u32 | 30 | `0x0600E3D4` | same | `0x06045658` | `0x06045678` | `0x00011100` (past the end) | its transfer list (4 chunks) | Part 1 |
| 3 | `0x0604B6B0` | u32 | 30 | `0x060245F4` | `0x0602457A`, setup `0x06024528`; stored to `0x0605E064` | `0x06071F84` | `0x06072110` | `0x00004B1C` (past the end) | base of the portrait layout block, for handler 8 | Part 1 (copy in `DEMO_DATA`) |
| 4 | `0x0604B472` | byte | 30 | `0x06023508` (in `0x060234DE`) | ID passed in r4 from `0x060247F2` (final) and `0x060247AA` (rival) | `09` | `0A` | `1E` (past the 30 entries) | speaker string index: `0x0604B5D0 + 5*i` (final), `0x0604B62F + 5*i` (rival) | Part 1 (byte poke `1E` → `09`, scene `09` speakers replaced) |
| 5 | `0x0604EDF4` | s16 | 30 | `0x06032038` | `0x06031FB4..BC`, box state 0 (`0x06031F50`) | `0x0070` | `0x00CC` | `0x0603` (first word of `0x0604EE30`) | box record offset from the layout base; stored to `0x0604EDE0 + 12*side` for both boxes | Part 1b |
| 6 | `0x0604ECC0` | 4 × s16 (k = 0..3) | 32 | `0x06031F2C` | `0x06031EBC..CC`, portrait state `0x06031E18` (ID read at `0x06031E46`) | `0000 001C 0044 0044` | `0000 0028 0054 00A0` | `0000 002C 0058 002C` (entries `1E` and `1F` repeat ID `00`'s) | portrait record offsets from the layout base: k = 0 own portrait, 1 final opponent, 2 rival, 3 `+0x8B` ≥ `0x2A`; stored to `0x0604ECA8 + 12*side + 4` | **Part 1c** |

Table 6 is the only new one. It is read in a 32-entry table, but its `1E`
entry holds Ryu's offsets, which do not fit Rose's layout block (or the
copy in `DEMO_DATA`). Both portrait objects read the *human's* entry.
The side's k depends on the current speaker byte (`[0x06063C80]`) and
`+0x8B` (`0x06031E4C`, `0x06031E98`). The human's turns use k = 0. In a
final, the opponent's turns use k = 1. So Bison's portrait is a record in
the human's own layout block (Rose `+0x1C`, 29 cells), not data indexed by
the opponent.

### Other indices the demo reads

- **Scene type `G+0x8B`** (`0x0604F40F`). At `0x060246D8` and
  `0x06024774` it selects the colour block in `[0x06063C78]`: `0x060737C0`
  (≥ `0x2A`), `0x06073580` (≥ 21), else `0x06073340`. It also selects the
  speaker base: fixed `0x0604B68E`, or `0x0604B62F`/`0x0604B5D0` + 5 ×
  table 4. At `0x06031E4C`/`0x06031E98` it selects k in table 6.
- **Colour index**, slot `+0xCC` (P1) and `+0x4CC` (P2), at
  `0x06024812..0x0602486A`. Times `0x60`, it is added to `0x06073100`
  (the pack's chunk 3, 0x900 bytes) and to the colour block. This is the
  colour button, not the ID.
- **Stage word `G+0x40`** at `0x060244CA`: stage `0x12` requests music cue
  `0x1F`, any other stage `0x1E`.
- **Opponent ID** (`0x0604FA26`): no table indexed by it is read in the
  demo. The box objects also read the human's slot (side bit
  `0x0604F39F`, `0x06031F8E`), so both boxes use the human's table-5
  entry.

### Change and prediction (`standin3`)

The same pokes as `standin2`, plus:

- [demo_data.py](demo_data.py) appends extra mode-6 layout records
  (`portraits`) after the box record. `DemoData.portraits` gives their
  addresses. `decode_layout` now ends the runs when they reach the cell
  count. Rose's `+0x44` rival record runs straight into her box record
  with no `FFFF`.
- [standin.py](standin.py) asserts the stock literal `0x06031F2C` =
  `0x0604ECC0` and Rose's entry `0000 001C 0044 0044`. It decodes her
  `+0x1C` and `+0x44` records from chunk 4 and carries copies in the blob,
  at `0x0607029C` and `0x060702E0`. It appends four halfwords after the
  Part 1b halfword (and a pad): `0000 0104 0148 0148`. These are the
  copies' offsets from the copied layout (`0x06070198`), so they select
  the same records Rose's entry selects in her own block. It then pokes
  `0x06031F2C` ← `0x06070248` (the halfwords at `0x06070338` minus
  `8*0x1E`).

These are data pokes only, as before. The speakers caveat stands: scene
`09`'s speaker string is replaced in place, so a real Rose final in the
same session would read Bison's five turns.

Prediction: all five messages as in `standin2`; Rose on her turns; Bison
lower right on `01` turns; both box frames; live against `0A`.

### Observed (`standin3`, from `clear-vs03`, 12,000-frame budget)

| Gate item | Observed |
| --- | --- |
| Five draws, exact text, speakers `01 00 01 00 01` | PASS: m01–m05 from `0x06070020 + 20k`, every line equal to `TURNS`, then `demo-end` at frame 12,819 |
| `pack` R4 = `BDMUS09.PAK` | PASS |
| Rose's portrait stable across her turns (x<80, y 16..112) | PASS: m02 = m03 = m04 (same hash). m01 has none, as in stock (first shown on the human's first line). m05 differs by 363 px, at x 7..79, y 42..103. A 4× crop shows the same pose, so the difference is the animated stage behind the mesh box |
| Bison's portrait lower right on `01` turns | PASS: drawn in m01, m03, m05 (and kept on m02, m04). The region differs by 182–430 px between shots: the animated stage figure at x 272..284 and the lower box's text |
| Both box frames drawn | PASS: 176 sprites, CMDSRCA `0x8D70..0x8DB0`, colour `0x67D0`, at y 48..96 and 144..192. That is the stock shape (EXP-0041 `final-m01`: 176 at `0x8F60..`, colour `0x67D0`) |
| Live against `0A` | PASS. The same session continued with `observe.py` (no load) went live at frame 12,974 (`standin3-after`). `standin3-fight` won both rounds and loaded `ENDING0A.PAK` |
| No exception | PASS, through the demo, the final and into the ending |

### Why the boxes were missing in Part 1b

The scan explains them. Between `standin2` and `standin3` the only
behavioural change is the table-6 redirect. The blob grew by the two
appended records and the tail moved, but no other value read by the demo
changed. With that redirect the boxes return.

The likely mechanism comes from the VDP1 lists:

- Every drawn record ends with one `CMDSRCA 0x1000`, size `0x0101`
  command. The interpreter's normal exit calls `0x06010AB0` at
  `0x060134CC`.
- Stock `final-m01` and `standin3-m01` both have 5 such commands.
  `standin2-m01` and `probe-m03` have 2.
- In Part 1b the opponent portrait read Ryu's offset `0x2C`. That points
  at a record whose op `0xFFC0` takes the early return
  (`0x06012C2A` → `0x060134E0`), which skips that call.

How a skipped end command drops the box commands later in the same list
was not traced. It no longer matters for the stand-in.

### Conclusion (Part 1c)

The gate passes with data pokes only. On the P1 final path that was run
(plus the static scan of the listed ranges), the demo needs six lookups
indexed by the human's ID (the table above) and no table indexed by the
opponent. The rival, Shin Akuma and P2 paths were not run. Bison's portrait and the box frames both come from the human's
layout block (tables 3, 5 and 6). For Cammy's real data (Task 2 onward)
this means:

- Her layout block needs her own portrait, a final-opponent (Bison)
  portrait record and the box record.
- Tables 5 and 6 need `1E` values. Like tables 1–3, they have no room in
  place: `0x0604EE30` follows table 5 and `0x0604EDC0` follows table 6.

Not covered: P2 as the human, 4 MiB, a stock fighter's demo after these
pokes, and the rival and Shin Akuma scenes (k = 2, 3).

## Part 2 — Cammy's pack and layout block (2026-12-08)

Static build only: no emulator run, no disc byte changed.
[demo_pack.py](demo_pack.py) builds the data CAM-008 needs. Unit tests use
synthetic inputs (`tests/unit/test_exp0042_pack.py`); the real inputs were
checked once with `stock_inputs`.

Pack (`BDMUS1E.PAK`, `0x9800` bytes, chunks padded to 2,048): chunk 1 is
Rose's font; chunk 2 is Rose's `0x3000` bytes plus Cammy's 30 cropped cells
at `0x3000` (cells 96..125), zero-padded to `0x4000`; chunk 3 is Cammy's
palette six times (`0x240`) then Rose's blocks 1-3; chunk 4 is the layout
block at `LAYOUT_BASE` (`0x06071000`). The block holds her own record, then
Bison's, rival and Shin Akuma records (Shin shares the rival record, as
Rose's do), the box record, the four frame halfwords and the dialogue. With
Rose's real records it is `0x34C` bytes (limit `0x20C0`). Records start on
4-byte boundaries (stricter than the 2-byte minimum, so the long pointers
inside them are aligned).

`stock_inputs` against `build/EXP-0042/default-files` passed all asserts:
Rose's transfer list gives chunks `(0, 0x1820) (0x2000, 0x3000)
(0x5000, 0x900) (0x6000, 0x20C0)`; her layout `0x0604B6B0[09]` is
`0x06071F84`; `0x0604ECC0[09]` is `0000 001C 0044 0044`; `0x0604EDF4[09]` is
`0x0070`; her chunk-3 final block equals BDMUS0A.PAK's block 0 (Bison's
colours). Cammy's palette is the 96 bytes at `0x06043DA0`.

### Crop choice (for Colin's review)

`CROP = (2, 0)`: the 5x6 window (80x96 pixels) of Cammy's 10x10 roster grid
(76 cells, 24 missing) starting at column 2, row 0. Bison's stock demo
portrait (EXP-0041 `final-m01.png`) fills about x < 80, y 16..112 with his
head and shoulders. The four candidate windows, rendered at 4x with
`render_crop.py` from `local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin`
(SHA-256 `8cc6166c...a3105e`, checked by `portrait_cells`) and her palette:

| Window | File (`build/EXP-0042/`) | SHA-256 | Framing |
| --- | --- | --- | --- |
| c1 r0 | `crop-c1r0.png` | `08b9ca6406f4651892b355bceae50b6597a415b30a08c4b6d8ef8514ceb9e1c9` | Face on the right edge, pigtail kept, right eye clipped. |
| c1 r1 | `crop-c1r1.png` | `5167b87792bf9488b93653893e033265d02aecbeefa6b8adb61abe6d3a3892b5` | Same, one row lower: hat top cut off. |
| **c2 r0** | `crop-c2r0.png` | `c8acdb3fc24043c8ecd010e39fdb44d6e6f8569f367bc35145945306e785b479` | Hat, both eyes and face centred, neck and tie at the bottom: closest to Bison's head-and-shoulders framing. |
| c2 r1 | `crop-c2r1.png` | `e271d93e7334715b0f376b4648a64ad8b41c68ae084776cc5eb14c76112ae986` | Hat cut off, more torso. |

`crop-full.png` (`c2e6f5626d8319e32e799bfe044edc54db1a892d0a084ad8299ca18647438d3d`)
is the whole grid. The choice is a visual judgment; it is one constant, and
the emulator run (Task 5) shows how it looks in the demo.

Reproduce the renders: `PYTHONPATH=. ./invenv.sh python
research/experiments/EXP-0042/render_crop.py build/EXP-0042/default-files
local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin build/EXP-0042`.

## Reproduction

From the repository root in Bash.

```sh
rel="build/EXP-0036/release/Street Fighter Collection (USA) (Disc 2) (Track 1).bin"
./invenv.sh python -m tools.disc.iso9660 "$rel" --extract build/EXP-0042/default-files > build/EXP-0042/default-track1.json
run="$PWD/local/evidence/EXP-0042/standin"
bash research/experiments/EXP-0025/launch.sh "$run" "$PWD/build/EXP-0036/release/Street Fighter Collection (USA) (Disc 2).cue"
./invenv.sh python -B research/experiments/EXP-0025/arcade_run.py "$run" select cammy > "$run/select.log" 2>&1
./invenv.sh python -B research/experiments/EXP-0026/observe.py "$run" clear 60000 'load fight1-active' win > "$run/observe.log" 2>&1
# Stopped once clear-vs0a.mc0 was saved; clear-vs03 is the pre-final checkpoint.
# pokes.txt is an archived output of standin.py at commit 076f5b5 (Part 1).
# standin.py at HEAD prints the Part 1c pokes instead. To regenerate it
# (byte-identical, SHA-256 9cb7d5a1...d006fb, checked 2026-12-07):
s1=$(mktemp -d); git archive 076f5b5 research/experiments/EXP-0042 | tar -x -C "$s1"
./invenv.sh python -B "$s1/research/experiments/EXP-0042/standin.py" build/EXP-0042/default-files > "$run/pokes.txt"
t="./invenv.sh python -B research/experiments/EXP-0041/demo_trace.py $run"
$t control clear-vs03 12000 win | tee "$run/control.log"
$t standin clear-vs03 12000 win $(cat "$run/pokes.txt") | tee "$run/standin.log"
$t watchd clear-vs03 12000 win $(cat "$run/pokes.txt") \
  watch 06070000-060701DB watch 0605E058-0605E067 | tee "$run/watchd.log"
$t watchf clear-vs03 12000 win $(cat "$run/pokes.txt") watch 0604EDE0-0604EDE1 | tee "$run/watchf.log"
kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")"
d=../night_warriors_deluxe/tools/sh2/disasm.py; bin=build/EXP-0042/default-files/0.BIN
python3 -I $d $bin --base 0x06008000 --start 0x06012BAC --end 0x06012BE0
python3 -I $d $bin --base 0x06008000 --start 0x06011642 --end 0x06011664
python3 -I $d $bin --base 0x06008000 --start 0x06024560 --end 0x06024592
python3 -I $d $bin --base 0x06008000 --start 0x06031F8C --end 0x06031FD6
```

The vector number, stacked PC and the object's `+0x18` pointer were read
with the agent's `bus_read` right after the `standin` and `watchd` runs
stopped (paused one frame after the exception): vector table
`0x06000000..0x060000FF` (entry 9 = `0x06036EC4`), stack `0x06009F40`,
object `0x06050B04` and its frame entry at `0x0604EDDC`.

Part 1b (same run directory and checkpoint; a fresh `launch.sh` before
each group):

```sh
# pokes2.txt is an archived output of standin.py at commit bfc981f (Part 1b).
# To regenerate it (byte-identical, SHA-256 21274b93...ef55d6, checked 2026-12-07):
s2=$(mktemp -d); git archive bfc981f research/experiments/EXP-0042 | tar -x -C "$s2"
./invenv.sh python -B "$s2/research/experiments/EXP-0042/standin.py" build/EXP-0042/default-files > "$run/pokes2.txt"
$t standin2 clear-vs03 12000 win $(cat "$run/pokes2.txt") | tee "$run/standin2.log"
./invenv.sh python -B research/experiments/EXP-0026/observe.py "$run" standin2-after 3000 'until 1.2.2.1' win > "$run/standin2-after.log"
./invenv.sh python -B research/experiments/EXP-0026/observe.py "$run" standin2-fight 1500 win > "$run/standin2-fight.log"
$t watch2 clear-vs03 12000 win $(cat "$run/pokes2.txt") watch 0604ECA8-0604ECBF watch 0604EDDC-0604EDF3 | tee "$run/watch2.log"
p="./invenv.sh python -B research/experiments/EXP-0042/probe_objects.py $run clear-vs03"
$p "$run/pokes2.txt" probe 2 3 > "$run/probe.log"
# pokes2-rosebox.txt = pokes2.txt with the blob's last halfword 0038 -> 1E5C
$p "$run/pokes2-rosebox.txt" rosebox 2 > "$run/rosebox.log"
$p "$run/pokes2.txt" probepc pc=06011642 pc=0601310C pc=06012EBC 3 > "$run/probepc.log"
$p "$run/pokes2.txt" probeclip pc=0601327C pc=06013286 pc=0601310C 3 > "$run/probeclip.log"
$p "$run/pokes2.txt" probebox pc=0601327C pc=06013286 3 > "$run/probebox.log"
kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")"
./invenv.sh python -B research/experiments/EXP-0042/portrait_diff.py "$run"/standin2-m0{1,2,3,4,5}.png
./invenv.sh python -B research/experiments/EXP-0042/vdp1_list.py "$run/probe-m03-vdp1vram.bin"
python3 -I $d $bin --base 0x06008000 --start 0x0601310C --end 0x06013340
python3 -I $d $bin --base 0x06008000 --start 0x06031E18 --end 0x06031ED8
```

Part 1c (same run directory; one `launch.sh` for the whole group):

```sh
bash research/experiments/EXP-0025/launch.sh "$run" "$PWD/build/EXP-0036/release/Street Fighter Collection (USA) (Disc 2).cue"
read -r -a w < "$run/pokes2.txt"; steps=("load clear-vs03")
for ((i=0;i<${#w[@]};i+=3)); do steps+=("poke ${w[i+1]} ${w[i+2]}"); done
o="./invenv.sh python -B research/experiments/EXP-0026/observe.py"
$o "$run" idreads 4300 "${steps[@]}" "read 0604F626" "read 0604FA26" "read 0604F40F" win > "$run/idreads.log"
$o "$run" idreads-control 4300 "load clear-vs03" "read 0604F626" "read 0604FA26" "read 0604F40F" win > "$run/idreads-control.log"
./invenv.sh python -B research/experiments/EXP-0042/standin.py build/EXP-0042/default-files > "$run/pokes3.txt"
$t standin3 clear-vs03 12000 win $(cat "$run/pokes3.txt") > "$run/standin3.log"
$o "$run" standin3-after 3000 'until 1.2.2.1' win > "$run/standin3-after.log"
$o "$run" standin3-fight 1500 win > "$run/standin3-fight.log"
kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")"
./invenv.sh python -B research/experiments/EXP-0042/portrait_diff.py "$run"/standin3-m0{1,2,3,4,5}.png
./invenv.sh python -B research/experiments/EXP-0042/vdp1_list.py "$run/standin3-m01-vdp1vram.bin"
for r in 0x0600E2B4:0x0600E440 0x06011000:0x06013600 0x0601B000:0x0601C300 0x06022C00:0x06024B00 0x06031C00:0x06032100; do
  python3 -I $d $bin --base 0x06008000 --start ${r%:*} --end ${r#*:} |
    grep -E "! 0x(00A2|008B|0604F626|0604FA26|0604F40F|0604F584|0604F984|0604F39F)\b"
done
python3 -I $d $bin --base 0x06008000 --start 0x06031D38 --end 0x06031F3C
python3 -I $d $bin --base 0x06008000 --start 0x06024528 --end 0x06024A90
```

The PC sets were compared by aggregating the `data` lines' `PC=` field per
log (stand-in minus control). `standin3` inherited the three read
watchpoints from the control session (log mode only).

The probe runs were made with `probe_objects.py` growing between them:
the `win` writes were added after a first run without them hit the budget,
then `pc=`, then the per-R11 summary. Only the last state was committed
(bfc981f; unchanged since). `probebox.log` is the only log made with it.
`probe.log`, `rosebox.log`, `probepc.log` and `probeclip.log` came from
earlier, uncommitted states. The committed version accepts the same
arguments and adds the per-R11 lines, but it has not been rerun to
confirm the other lines match.

`pokes.txt` (076f5b5) and `pokes2.txt` (bfc981f) are archived
`standin.py` outputs; their hashes are in the table below.
`pokes2-rosebox.txt` was made by hand from `pokes2.txt` (last blob halfword
`0038` → `1E5C`).

### Evidence (`local/evidence/EXP-0042/standin/`)

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `select.log` | 146 | `167075de2e756f7485f2d7c1167ee6fa3bd6e2d79b16acc726782ea4246bdd45` |
| `observe.log` | 20,305 | `166201610720367680364609690a2221da58c7c5c4c892f31652c653428005f7` |
| `pokes.txt` | 1,132 | `9cb7d5a15d3e248524ddd6e792e9adb72f255f000d669b8b435b2dbe97d006fb` |
| `control.log` | 1,484 | `0f3b97d4967a1e945d5b53d268b1b6bf159257840b8825de9021c5484d6ef690` |
| `standin.log` | 3,511 | `4bc2ce9fd8e3a4874c6bc2673e4469651fe4f885f074589649fdabd61d700eeb` |
| `watchd.log` | 7,425 | `2fed77ba3aa667bd976883bb2e8f60dcd7074183ec04458969532ee294e123b0` |
| `watchf.log` | 3,717 | `c4fa957af89b1e11bdfb7e9cf33f1c4b3d514c959f7ba0be4fd22835d1a33fbc` |
| `standin-exception.png` | 26,140 | `e40b6189eada345b1d45ffe9b8041cc937202ad6e797b5612da8eb7021172592` |
| `fight1-active.mc0` | 2,301,681 | `492e4e4f02852715f57d37725e2ccb53db333532b1afa39dcb8c3e8576cd765a` |
| `clear-vs03.mc0` (pre-final) | 2,424,515 | `e53b1597efa8ea680b822df840c1080e1af5e65df4596df91bd8c3bf7a233f06` |
| `clear-vs0a.mc0` (final live) | 2,400,194 | `3322d7fb97cfb3bdd57b49c0bbae9ae6bba544fac425faf37fd5bdf387c4201b` |
| `mednafen.log` | 4,219 | `06f3e89d54d88cb7278517e4029e333b6af15fb9c2e45253d5099ec53a0634f8` |
| `pokes2.txt` | 1,564 | `21274b93e67c8381dbf2afafa0711841af25de99edec48d53bca10ca8973a61c` |
| `standin2.log` | 5,002 | `5c9d7b5ac40ae9dd7fcc0a50159abbe1979d932d9d7f2d42ac46345002ef55d6` |
| `standin2-m01.png` | 20,720 | `0b85d64f69cc23145fe4c6f874604e95383c924d6fa9c0b0d43036e685563c7a` |
| `standin2-m02.png` | 20,400 | `b72f2cf6d27bb3641b8bb89a37853308f586a891ccd4770c56fc2c0d148ae353` |
| `standin2-m03.png` | 20,884 | `7ff47190242523f29bc0a8dc1cee246c53c6f7bf3ba956e9365149f3953eac3f` |
| `standin2-m04.png` | 19,875 | `8f5b7df2bb430fe699b49ce66876e4bc5edb5496a0713f12340f3c2c7b785f2b` |
| `standin2-m05.png` | 20,892 | `e09ac757ea45375788908a68daf27dc0c2bf7ce5498df5d43938a048e6a103db` |
| `standin2-m01-vdp1vram.bin` | 524,288 | `5675efcbce113ed67a97a07cc8726368b7d2ce8c60a573e90769e287efdd4038` |
| `standin2-after.log` | 379 | `55238316fe3e1528c232155973c1fc38b895289233b28207705c5f3a85ad37df` |
| `standin2-after-vs0a.mc0` | 2,428,771 | `889e18b5f587b653cfc3ad35723c00d1c5a6567c4560226391465807a61e87a0` |
| `standin2-fight.log` | 2,072 | `6ea71c3158435ae751b8a9068c76043e6d14d3b776f1717da851859b1f525c05` |
| `watch2.log` | 6,846 | `803cafad57e708001168f0c37e1c7be71ee807fb92f004f04b5a6a00400fd6cf` |
| `probe.log` | 2,784 | `bfa7668e466c35c4ef44cc29d3cf2a1986d5a6de74295200cc04ce540b9eb90b` |
| `probe-m02-vdp1vram.bin` | 524,288 | `592beffd266eaaa5f1ab89053419e4ac40016eea3c7ffb40fd655985567cf5c0` |
| `probe-m03-vdp1vram.bin` | 524,288 | `2a04377615e15a18cdf67e927ded5b19eafd9ec74e0f37e92db1e5cc5406a9a1` |
| `pokes2-rosebox.txt` | 1,564 | `31ca7eedf0d1936f5d8f8cdf0a4ebd7e680e5f39556f0e060c0eaa9a097b8728` |
| `rosebox.log` | 1,394 | `9198f67cff3ac8a1914fd72f7cd21be24651b878a4430e89fa44d121907de459` |
| `rosebox-m02-vdp1vram.bin` | 524,288 | `1e890d50089d5b1ebd80b340140026a87786a446d7d71385c7d4951f1c96437e` |
| `probepc.log` | 1,784 | `379e33dff192119bfd3f2c60fbee84d3fd197d75bfa47c6054015cfd6d4f3e2b` |
| `probeclip.log` | 1,822 | `37e62601c07e572a54988b64442131ac10bd0caf232ce319c5ee8ac44f082bb7` |
| `probebox.log` | 2,385 | `113354a482591b44d859cdcf50b6654ae784568db9da724d10ef07c8dac35cb0` |
| `idreads.log` | 2,145,614 | `577dacb206a942fddc20435aadde90a6a1de27e69a8acbd0e58eda9b1c30b048` |
| `idreads-control.log` | 2,078,957 | `2093f8e26849f0c0e7ce545928066ec9fc7e50fae08a34140cbde4ea677d7dac` |
| `pokes3.txt` | 1,884 | `7d074036d3ab405a7fe513242d0dc20142f1fe7769dbb77577cf7ebcdadda3c9` |
| `standin3.log` | 1,769,541 | `89405c162dd7f4920cfe0df0c81a0d72a129d74c80cec3ecc7a65f77c522b4b4` |
| `standin3-m01.png` | 20,274 | `f9ac3daa8b07330b5b0129cb3ede3f5a6f0795eeb8deae490de4b304d3fc9203` |
| `standin3-m02.png` | 20,628 | `73086fc8fdb589273f8d0f8c501590f4bf1d341d41895a6ae9cff98812438caf` |
| `standin3-m03.png` | 20,913 | `3e3deb29df66781933728a5bd041e75cd3c443ceabbd54fae1d700e28514e03a` |
| `standin3-m04.png` | 20,003 | `d48e9d36deb3be2715abfd55f84a22f980057407d45a6d736e27b1789521282a` |
| `standin3-m05.png` | 20,882 | `90a3264455748338311553cf0f059e6607448b4f7ca9bc81e668bc23ca3a3f8f` |
| `standin3-m01-vdp1vram.bin` | 524,288 | `0262a36cd51aae325f36f390a29d50ea4e8f1a16fbfcab596fe7821818cfb815` |
| `standin3-m01-vdp2vram.bin` | 524,288 | `a2263e13a31144897248a69e04672c18d2761bf2c32bf761bb358bd207298444` |
| `standin3-after.log` | 383 | `e9941fe6624dac43c637f0045ff338616a759063efb660b4e93f3d0f630260ac` |
| `standin3-after-vs0a.mc0` | 2,428,642 | `fa8bdd4a900ce7946cf53e3845d9e2781b6be402167a05fefe134fb22111cec0` |
| `standin3-fight.log` | 2,098 | `49c2d10a42f21e8da06aee4c250e32ce717087da68290e18f25f5791ebde7cd4` |
