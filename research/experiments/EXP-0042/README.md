# EXP-0042 — Cammy's Bison pre-final demo (CAM-008)

Task: CAM-008
Status: DONE
Confidence: SUPPORTED (Part 1c: the stand-in gate passes with six redirected per-ID lookups; the box-drop mechanism is inferred, not traced. Part 3: the built image passes emulator gate A–D)

Evidence tier: static disassembly and Mednafen runs. Parts 1 to 1c used
RAM-only data pokes on the v0.1.0 default image (no disc byte changed).
Part 3 ran the built image (Track 1 `100866a5…`, with changed bytes), no
cart and 4 MiB. Emulator and static evidence only. No physical Saturn
result.

Note: CAM-009 ([EXP-0043](../EXP-0043/README.md)) rebased Cammy's pack on
Birdie's and changed `build_demo`. This experiment's own Rose-based results
reproduce at commit `b597067`.

Part 1 only: the next section (four lookups, `DEMO_DATA` at `0x06070000`,
Rose's pack as a stand-in) is the first hypothesis. Parts 1c to 3
supersede it with six lookups and `LAYOUT_BASE = 0x06071000`.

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
- Night Warriors Deluxe, same revision, read-only: `tools/sh2/asm.py`, the
  assembler `build_demo.py` imports at module load (it adds
  `../night_warriors_deluxe/tools/sh2` to `sys.path`; EXP-0025 does the same).
  The default build and `tests/unit/test_exp0042_hooks.py` need this sibling
  checkout at `../night_warriors_deluxe`; without it that test module skips
  with a message, and the default builder (`--cammy-demo final`) fails at the
  import. `--cammy-demo skip` (the release) does not import it. Unchanged.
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

## Part 3 — acceptance gate (2026-12-08)

Emulator runs A–D of the CAM-008 gate (plan Task 5) on the builder's
default image, which carries `--cammy-demo final` (Tasks 2–4). All runs
are P1. No code, pack or disc byte changed for the gate. Evidence tier:
emulator (Mednafen 1.32.1 agent build, as in Part 1) and static (hashes
and pack reads). There is no hardware result: physical sign-off is Colin's.

### Inputs

| Input | Bytes | SHA-256 |
| --- | ---: | --- |
| Track 1 (`build/EXP-0042/image/`) | 481,327,392 | `100866a5e93322e13bb6f4eba0d2f4fd8b9ea16b07e287bd4cfe2aeda141b3fe` |
| Track 2 | 8,662,416 | `77f50b8433e190e1e597fa0fad99cfa15d66c67c56f1a63b161438447bcb5ae2` |
| CUE | 250 | `a5f0d6fd78dd1b3ea0c6089fe3620082785e496014bf8a1bf489c79919671345` |
| `0.BIN` (extracted) | 291,368 | `8c396ca615ff1a5f432175fdb1bb90f04081fca5d518bd69a5610ec22dbefdf6` |
| `BDMUS1E.PAK` | 38,912 | `c01593f48d14aaa8de1fe8657c5697ac49d8bbaec7a00022cab4708d62b863d4` |
| `PL1E0.Z` | 83,803 | `f8ce5abfb427e40cabacde861c6723b21a7524e07274d9957cb5e482b812203c` |
| `PL1E1.Z` | 83,803 | `8d0628024cdb529a0939b3f2541199e1c419403271414dfc78ed97b12ab49b1a` |
| `local/evidence/EXP-0042/build-default.log` | 12,589 | `f6c2dd51a87c4f73a4e8859a97863c3f1e30dcf1aead1e52bcd325fb7c83467d` |

The four file hashes, extracted from Track 1 with `tools.disc.iso9660`,
equal the build log's `patched`/`added` lines. The expected record
addresses were read from the pack, not rebuilt: `BDMUS1E.PAK` chunk 4
(file offset `0x7000`, loaded at `LAYOUT_BASE`) has the speaker string
`01 00 01 00 01 FF` at `0x060711C8`. That puts the record array
(`DemoAddresses.records`) at `0x060711B4`, with entries `060711D4`,
`060711E8`, `060711FC`, `06071210` and `06071224`, whose line pointers
resolve to the five `TURNS` records. `0.BIN` holds the literal
`060711B4` once, at `0x0600BED8` inside `DEMO_CAVE`.

### Harness adaptations

- **`live after demo`.** `demo_trace.py` stops 120 frames after the
  demo-end state, before the fight goes live, so its `live after demo`
  line never prints after a demo (EXP-0041 `final.log` and Part 1c ended
  the same way). As in Part 1c, a second session continued each A and B
  trace with `observe.py … live-after 3000 'until 1.2.2.1' win`, then
  `live-fight 1500 win` (runs `gate-a-live`, `gate-b-live`).
- **D on `/bin/bash` 3.2.** `cammy_checks.sh … none bison` stops at
  `"${unlock[@]}"` (an empty array under `set -u`) before selection. Its
  four commands for `bison` were run by hand without that argument
  ([checks_bison.sh](checks_bison.sh)). The Cammy runs pass `--unlock` and are
  unaffected.
  Fixed after CAM-008: the script now guards the expansion
  (`${unlock[@]+"${unlock[@]}"}`); see the research log, 2026-12-08.
- **Rose.** `arcade_run.py select` offers only Cammy and M. Bison.
  [select_rose.py](select_rose.py) runs it with one Down press fewer
  (Rose's cell is one row above Bison's in the EXP-0029 roster walk). It
  printed `selected 09`.
- **C reselection.** After `cont0a` reached the roster, the
  `cammy_checks.sh continue` key sequence was sent with `fight.py`. For
  Rose the two Start presses were replaced by equal idles (`idle 7`), so
  the stock cell is kept. Then `observe.py … reselect 15` saved
  `reselect-s001.mc0` at its first state, which is the checkpoint traced.
- The A and B traces were run in their own sessions (`gate-a`, `gate-b`),
  apart from the `cammy_checks.sh` runs. Their pre-final checkpoint was
  made as in Part 1 (no `--unlock`), and `observe.py` was stopped 5 s
  after `clear-vs0a.mc0` appeared.

### Observed

| Run | Expected | Observed | Result |
| --- | --- | --- | --- |
| A, `cammy_checks.sh` none | Title after the credits, as EXP-0026 | Route `02 0E 07 10 04 0F 03 0A`, 16 round wins, 7 `CDMWUS1E.PAK`. The challenger guard skipped 7 times. The boss-demo routine (`0x0600B990`) ran and took no skip, then `BDMUS1E.PAK` loaded. `ENDING0A.PAK`, `CONGRA.PAK`, `OPENING.BIN`, title `(2,1,0,0)` at frame 39,137, then 6,000 attract frames. No exception | PASS |
| A, trace (`gate-a`, from `clear-vs03`, route `01 0F 08 0E 04 0B 03 0A`) | `pack` R4 = `BDMUS1E.PAK` | `pack R4 0600BEFC R5 06045678 … BDMUS1E.PAK` at frame 29,364 | PASS |
| | Five draws, speakers `01 00 01 00 01`, records = the array entries, `TURNS` text | m01–m05 at `060711D4`, `060711E8`, `060711FC`, `06071210`, `06071224`, speakers `01 00 01 00 01`, flags `03 02 02 01 02`, every line equal to `TURNS`; `demo-end` at 31,172 | PASS |
| | Both box frames (176 box sprites) | `final-m01` VDP1 list: 176 sprites, CMDSRCA `0x8D70..0x8DB0`, colour `0x67D0`, y 48..96 and 144..192, 205 chunk-2 sprites: the same as `standin3` | PASS |
| | Cammy's cropped portrait upper left in her roster colours; Bison lower right on his turns | m02–m05: the `CROP = (2, 0)` window (blue hat, blonde hair, blue collar, as in `crop-c2r0.png`) upper left; none in m01, as in stock. Bison lower right in all five. Text inside the boxes. m02 = m03 in the portrait area; m04 and m05 differ from them by 401 px, a grey stage shape seen through the mesh box | PASS |
| | Live against `0A`, no exception | `gate-a-live`: same draws, then `live-after` stopped at `(1,2,2,1)` with ids `(1E, 0A)`; `live-fight` won both rounds and loaded `ENDING0A.PAK`. No exception vector in any log | PASS |
| B, `cammy_checks.sh` extram4 | As A | `Cart: 4MiB Extended RAM`. Route `01 0F 08 0E 04 0B 03 0A`, the same hooks and loads as A, title at 39,287 | PASS |
| B, trace (`gate-b`, 4 MiB, from `clear-vs03`) | Same draws and text; portrait and text areas equal to A | The same five records, speakers, flags and lines. 176 box sprites. Portrait pixels and text glyphs equal. The pixel counts that differ (human area 0/0/401/0/401, lower text 0/0/297/0/0, opponent area 244–258, upper text 182–211) are all stage animation through the mesh boxes (a background shape, clouds, the stage figure behind Bison) and Cammy's in-fight sprite behind the lower box (`cmp-a-vs-b.log`). Checked on 4x crops of m03. `gate-b-live`: live `(1E, 0A)`, `ENDING0A.PAK` | PASS |
| C, Cammy (`gate-a`) | Same as Rose; draws as A | Lost from `clear-vs0a` (`CDMLUS0A.PAK`), continue at `(1,3,1,6)`, roster on `0A`. Two Start presses gave `18`, then `1E`. The retry replayed the demo: `BDMUS1E.PAK`, the five A records and lines, 176 box sprites, then `demo-end`. Its shots differ from A's only by the same stage animation (`cmp-a-vs-c.log`) | PASS |
| C, Rose (`gate-c-rose`) | Agrees with Cammy (both replay the demo or both go straight to the fight) | Route `0D 08 0C 05 0E 07 0B 0A` (challenger `14` before Bison). First final: `BDMUS09.PAK`. Lost from `clear-vs0a`, continue, reselected `09`. The retry replayed her stock demo: `BDMUS09.PAK`, four draws from `060AA77C`+, `demo-end` | Both replay: PASS |
| D, Bison (`bison-none-clear`, `bison-final`) | Draw lines equal EXP-0041 `final.log`; no `BDMUS1E` | Route `06 11 01 0F 08 0E 09 00` with challenger `14`; title at 45,044. Trace from `clear-vs14`: `BDMUS0A.PAK`, 4 draws. The draw lines (speaker, record, flag, text) are identical to EXP-0041 `bison-shin/final.log` (`diff` of the draw fields). 176 box sprites at `0x8F60..`. No `BDMUS1E` in either log | PASS |

One logged difference between the two retries: Rose's logs `shin-check`
and `rival-check` (`PR=0x0600BF28`), and Cammy's does not. The likely
cause, inferred and not traced, is the EXP-0026 challenger guard: the
Cammy clears log its skip path (`0x0600BF30`) before every fight, which
would bypass both checks for `1E`. Either way, it is not part of
CAM-008's acceptance.

### Conclusion (Part 3)

Every item of the Task 5 gate (runs A–D) passes in Mednafen, with no cart
and with 4 MiB. The CAM-008 acceptance item "Cammy's Shin Akuma records
still read the generic exchange" is not part of this gate. No Part 3 run
reaches her Shin Akuma scene (superseded by EXP-0066, D-081, where her Shin
Akuma scene plays the generic exchange; P1, no cart and 4 MiB). It rests on static evidence from Task 4:
`PL1E0.Z` and `PL1E1.Z` are unchanged by the demo build. Their hashes in
`build-default.log` (table above) equal the files extracted from the
v0.1.0 release Track 1 (`build/EXP-0042/default-files`, checked
2026-12-08).

Cammy's demo shows the five supplied turns with her cropped portrait, Bison and
both boxes, then the final goes live. After a loss and continue at the
final, the demo replays for Cammy as it does for stock Rose. Stock Bison's
final demo is unchanged from EXP-0041.

Not covered: P2 as the human (`arcade_run.py` selects from P1 only), other
cartridges (1 MiB and others), the rival and Shin Akuma scenes for Cammy (Shin Akuma's superseded by
EXP-0066),
audio, and a physical Saturn.

Guard range: the new final-scene guard (`build_demo.guard_code`) tests for
exactly ID `1E`, while EXP-0026's guard skipped the demo for every ID at or
above `1E`. The narrowing changes nothing today, because no fighter ID above
`1E` exists in the stock tables; an ID added later would get the stock demo
path, not the skip.

### Commands (Part 3)

From the repository root in Bash. The runs used the driver scripts in
`local/evidence/EXP-0042/scripts/`, whose hashes are in the evidence table.
The committed copies here are those scripts:
[gate.sh](gate.sh), [live.sh](live.sh) and
[checks_bison.sh](checks_bison.sh) differ only in line 4 (line 6 for
`checks_bison.sh`), where `cd <absolute checkout path>` became
`cd "$(dirname -- "${BASH_SOURCE[0]}")/../../.."`.
[records.py](records.py) and [cmp.py](cmp.py) were reformatted for ruff
(split imports, line wrapping, a docstring, `Path.read_bytes`,
`zip(strict=True)`) with no change in behaviour: on the same inputs each
gives output byte-identical to its run copy (`records.log`,
`cmp-a-vs-b.log`, `cmp-a-vs-c.log` were made with the committed copies and
checked against the run copies with `diff`).

Build commands. Both need the pinned source disc, `../night_warriors_deluxe`
for the first, and write the logs below (git-ignored). Track 1 SHA-256 of each
output must be:

- default image (`--cammy-demo final`, the builder's default), to
  `build/EXP-0042/image`, log `local/evidence/EXP-0042/build-default.log`:
  `100866a5e93322e13bb6f4eba0d2f4fd8b9ea16b07e287bd4cfe2aeda141b3fe`;
- release image (`--cammy-demo skip`), `release.sh build` writes
  `build/EXP-0036/release` and `local/evidence/EXP-0036/build-release.log`:
  `7671b4fd31eaa1adafb1c1b6d1570b0786e308607ca698a8bdc28255ae2c8136`.

```sh
mkdir -p local/evidence/EXP-0042
./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 python -B -m research.experiments.EXP-0027.build_combined \
  local/disc_images/saturn_gold_us build/EXP-0042/image local/evidence/EXP-0003/track1-files.json \
  local/evidence/EXP-0005/final-isolated/run.wav local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin \
  > local/evidence/EXP-0042/build-default.log 2>&1
bash research/experiments/EXP-0036/release.sh build
```

The gate and checks that follow start from the default image.

```sh
cue="build/EXP-0042/image/Street Fighter Collection (USA) (Disc 2).cue"
ev=local/evidence/EXP-0042
./invenv.sh python -m tools.disc.iso9660 "build/EXP-0042/image/Street Fighter Collection (USA) (Disc 2) (Track 1).bin" \
  --extract build/EXP-0042/image-files > build/EXP-0042/image-track1.json
./invenv.sh python -B research/experiments/EXP-0042/records.py build/EXP-0042/image-files/BDMUS1E.PAK > $ev/records.log
mkdir -p $ev/cammy-none-clear $ev/cammy-extram4-clear $ev/bison-none-clear
bash research/experiments/EXP-0027/cammy_checks.sh "$cue" $ev none cammy > $ev/cammy-none-clear/checks.log 2>&1      # A
bash research/experiments/EXP-0027/cammy_checks.sh "$cue" $ev extram4 cammy > $ev/cammy-extram4-clear/checks.log 2>&1 # B
bash research/experiments/EXP-0042/checks_bison.sh > $ev/bison-none-clear/checks.log 2>&1                                               # D
# gate.sh RUN CART FIGHTER: launch.sh (GOLD_CART), select, observe.py clear 60000 'load fight1-active' win
# until clear-vs0a.mc0; then optionally demo_trace.py final <pre-final> 12000 win, and the C steps:
#   observe.py cont0a 4000 'load clear-vs0a' lose 'at 1.3.1.6=start' 'until 1.1.2.0'
#   fight.py roster <cammy_checks.sh continue keys; Rose: Start presses -> idle 7>
#   observe.py reselect 15; demo_trace.py retry reselect-s001 12000 win
bash research/experiments/EXP-0042/gate.sh "$PWD/$ev/gate-a" none cammy trace cont
bash research/experiments/EXP-0042/gate.sh "$PWD/$ev/gate-b" extram4 cammy trace nocont
bash research/experiments/EXP-0042/gate.sh "$PWD/$ev/gate-c-rose" none rose notrace cont
# live.sh SRC NEW CART: copy SRC/clear-vs03.mc0, launch.sh, demo_trace.py live clear-vs03 12000 win,
# observe.py live-after 3000 'until 1.2.2.1' win, observe.py live-fight 1500 win
bash research/experiments/EXP-0042/live.sh "$PWD/$ev/gate-a" "$PWD/$ev/gate-a-live" none
bash research/experiments/EXP-0042/live.sh "$PWD/$ev/gate-b" "$PWD/$ev/gate-b-live" extram4
run="$PWD/$ev/bison-final"; mkdir -p "$run"; cp $ev/bison-none-clear/clear-vs14.mc0 "$run/"
bash research/experiments/EXP-0025/launch.sh "$run" "$PWD/$cue"
./invenv.sh python -B research/experiments/EXP-0041/demo_trace.py "$run" final clear-vs14 9000 win > "$run/final.log"
kill "$(cat "$run/mednafen.pid")" "$(cat "$run/fifo-holder.pid")"
x() { grep -v '^data' "$1" | grep ' draw ' | sed -E 's/.*draw //; s/ PR [0-9A-F]+//; s/^R4 [0-9A-F]+ R5 [0-9A-F]+ //'; }
diff <(x local/evidence/EXP-0041/bison-shin/final.log) <(x "$run/final.log")
for r in gate-a/final gate-b/final gate-a/retry gate-c-rose/retry bison-final/final; do
  ./invenv.sh python -B research/experiments/EXP-0042/vdp1_list.py $ev/$r-m01-vdp1vram.bin | grep 67D0
done
./invenv.sh python -B research/experiments/EXP-0042/portrait_diff.py $ev/gate-a/final-m0{1,2,3,4,5}.png
./invenv.sh python -B research/experiments/EXP-0042/cmp.py $ev/gate-a $ev/gate-b final final > $ev/cmp-a-vs-b.log
./invenv.sh python -B research/experiments/EXP-0042/cmp.py $ev/gate-a $ev/gate-a final retry > $ev/cmp-a-vs-c.log
```

### Evidence (`local/evidence/EXP-0042/`)

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `scripts/gate.sh` | 2,291 | `b17adee8dfc2994cd1bc70e86dd3758173f13e307a2bc2ff077f6d3adb810c41` |
| `scripts/live.sh` | 979 | `6a16f9cc55fb5f1252af77a58eb905f199522f6b849ee48fd525146176089d1e` |
| `scripts/checks_bison.sh` | 872 | `226825db2c653d7fca56bbfe14740dee8bae9ba89fbe8b6d25c396d6e821a623` |
| `scripts/records.py` | 616 | `2998bef27382fdaff249dca7d5414bf291975070a98403563feb8c9a3e8dcd59` |
| `scripts/cmp.py` | 863 | `61300736a91079c9d1d296d7eb00f60a2e4c196232880f32b29efffd9b90f4f0` |
| `records.log` | 483 | `3448d8cbb541ee77420d968e166ef321b63996c6e1034868d37226c1c7b26be4` |
| `cmp-a-vs-b.log` | 241 | `90a0c0c14a023fa26c7e1af2a44fdfc4aa4199bfbe200e8663e630a925f71da0` |
| `cmp-a-vs-c.log` | 245 | `1e73160b1e59fd60b66d7cee0ac4645f8911f103569d6d68c224cbb14306da2b` |
| `cammy-none-clear/checks.log` | 24,995 | `e7288cd70c3ce0747d44bb6f3cf2005a0ad94152e556cc7bcd7ab116250e7882` |
| `cammy-none-clear/mednafen.log` | 3,559 | `405556838fd1657eec16694e66479793a8da00d559b331c4db92b4ae7b18ca16` |
| `cammy-extram4-clear/checks.log` | 25,300 | `734827e261718ee323a85f3facc5d93debfe04cc0928bf3ed93c3e73f68c80ce` |
| `cammy-extram4-clear/mednafen.log` | 3,596 | `8e4e270199aff61c1fba8c3a5e524d938cc24c8d025974baf8fcee8f3c4a9bdc` |
| `bison-none-clear/checks.log` | 28,643 | `e1cc899d8d8fa81a652332dbe71ee078eef4197583c891e26c21e74f623ea877` |
| `bison-none-clear/mednafen.log` | 3,479 | `0d2e19426adbbde1644f3916d626f31b21c0a34eb24969196d19ebb8ce435980` |
| `bison-none-clear/clear-vs14.mc0` | 2,279,827 | `adb872cc921accfad4bf099d2aa8586d7051eefd3c569b31f309cccfcd8d6ff2` |
| `gate-a/select.log` | 146 | `eb19a77a439e1e019cfbc0aec18a85d5d698aa286536d1af06d8dccc6b8b4be0` |
| `gate-a/observe.log` | 20,233 | `fdef69432fbcd8dc6d32c61fcea27062cfcf31e6443f59070e852f799f847246` |
| `gate-a/mednafen.log` | 4,457 | `b4f70325db99a90918290f9fdf6e36a14fa9bba2bc9ce157928f8b4f737bbcb4` |
| `gate-a/clear-vs03.mc0` | 2,295,570 | `57f7174595a62eb801679228f1dbcb11bc92853f10e7df1c5e2caece52b4ea08` |
| `gate-a/clear-vs0a.mc0` | 2,375,353 | `cf1a943dd3130e690eb89b12f5eaca58b953e7d2abc4eea0826f8e08be7232c3` |
| `gate-a/final.log` | 3,431 | `209f5b2ca4596904191337cb9613c2153d41e7d774d967f1a968c449f940b905` |
| `gate-a/final-m01.png` | 20,235 | `0cb76693309f232fe3a11a11bded2a786dc176c8b983bbfea8d949c0ed07b367` |
| `gate-a/final-m02.png` | 21,064 | `3a5fe8ed1ed5105bfbf90ac2e8768c357de9b15da5a9976c8b5f030ba198bb81` |
| `gate-a/final-m03.png` | 21,243 | `38c12aa072116c0415f358e11011ef218d69595a9b23c1e1c6184c6561adb627` |
| `gate-a/final-m04.png` | 20,455 | `8e29a51f3a143b304a00fcfe3ffe33aec5fd57886073bf3f321e3a6a5c29f5e4` |
| `gate-a/final-m05.png` | 21,302 | `764499dd47722b4df3a4bc2e512d09f62e9c0efa59389bfc95675727a81d57a6` |
| `gate-a/final-m01-vdp1vram.bin` | 524,288 | `8fbe786304a58170549bc716bb6fba3266b296f76bfcaccc98a55e17eb3f2edd` |
| `gate-a/cont0a.log` | 3,155 | `0cbf6c759d590826618df8fc6d71d8974aca213c8004bf8a12dfa68e6079429f` |
| `gate-a/reselect-keys.log` | 1,920 | `1ec52b6270699b63cdea4f0d302ba7ca75b1bab682317550c061029722c9a632` |
| `gate-a/reselect.log` | 294 | `a7aa88f3d9d2f16841425fb658017acd8651c6bc0117b3daaa06247d25b377f4` |
| `gate-a/reselect-s001.mc0` | 2,422,234 | `7f6d9ccb5948009c6d8197d9ccd0de508b96dbc5ccee5fe56c89b9964b6ab112` |
| `gate-a/retry.log` | 3,086 | `d3858f4f834ccdfecd5690c51ebcaca450de28a6f00af3a34fd3ca16002838de` |
| `gate-a/retry-m01.png` | 20,253 | `5313c12c8bf0f1765a9ff8ea6ac6b24d2c59ed0dcdc14338291530a78e5a59b6` |
| `gate-a/retry-m02.png` | 21,151 | `69a126a78d84d4f1121823cf94efd283681f153bedbb0ff705f944825fde622f` |
| `gate-a/retry-m03.png` | 21,374 | `6bcf0c0223f2fa696d7c02bb2ebd0d864c9aae5533a56fec037c2068958dbeb7` |
| `gate-a/retry-m04.png` | 20,359 | `ff44279a84cce2e73bb080269c95fbd5c6e622a58f910894252f5b597f812e85` |
| `gate-a/retry-m05.png` | 21,245 | `beee8a42f50a411537d48a5010f9a856557e91229158afd737e191b92ee1af37` |
| `gate-a/retry-m01-vdp1vram.bin` | 524,288 | `337bc4b1a68dafeff26bf7a25679535cfef999e87be43c87a4ebdcce1dc6f971` |
| `gate-b/select.log` | 146 | `eda46f147b68f2493476f4a3d97e10b5f3417d455c68599bcd8e2e99d790a062` |
| `gate-b/observe.log` | 20,276 | `e4baddf833b695a2c070e75304047fccd5e2a45d65d6f98812040a220208db47` |
| `gate-b/mednafen.log` | 4,218 | `3ac3c8189c420faf360312e05b25d3f113bf8c99e7edc89f5554225cbb94aa27` |
| `gate-b/clear-vs03.mc0` | 2,289,956 | `809ff65165b7de0457acbe2cab8784b5b6e5d9339d39fb3f4e3537644402e2f2` |
| `gate-b/final.log` | 3,431 | `003af470278378aba3bd20f00aaa481647901fa91e0cc5b7078dae4e80735407` |
| `gate-b/final-m01.png` | 20,298 | `d93eddb5f27940f360e39a8a78f052de6c5a0e59d160857e6bf99e2882ac2819` |
| `gate-b/final-m02.png` | 21,112 | `19b879c47387ce504f147bef0deb99809f473fa89f24025659a22e799dcc0076` |
| `gate-b/final-m03.png` | 21,363 | `f81cad679272fef5d08dcd9d4e7cc43ebf79cfd13b30281e569e93fd3409fd9b` |
| `gate-b/final-m04.png` | 20,444 | `cc34e9f94f7bebf1c447aa4dbc31224f7af35f9163cc2e03f6387efe63d1a64e` |
| `gate-b/final-m05.png` | 21,198 | `23dcca23aad27ea2faab5116f94da4630aa07cf0232a2f39823fdcfe0313f55e` |
| `gate-b/final-m01-vdp1vram.bin` | 524,288 | `67ce450ed684e38fae9ea7141f2d5a12ba7c58c204a4f8424eff44c6e493a03c` |
| `gate-a-live/live.log` | 3,389 | `69f7526e7139913fd15912c34a9000bfeea2cc42a6a7d1a11a180792bfbd2702` |
| `gate-a-live/live-after.log` | 379 | `ed71f64c87d734c038b67a356a86ebe99a4d009035749b07b9f56426554397d5` |
| `gate-a-live/live-fight.log` | 2,072 | `5ef350a46781b06ae314ca7ecf056db53e222d409caa6736af00f86f85a3f6b4` |
| `gate-a-live/mednafen.log` | 3,689 | `eb0f036828e1a776d8bbad9f4736bca2ced09a880eb8409cb51b6c07e72e9ee3` |
| `gate-b-live/live.log` | 3,389 | `81c30291097e409c8186b74c1de1aedc78fe381f806c2d1c7181e1a363ab632e` |
| `gate-b-live/live-after.log` | 379 | `d52ef73cce1ff81e03944cd161d9b88e5ad6d79ad404f785767f65626f6dd703` |
| `gate-b-live/live-fight.log` | 2,233 | `5d465876db12e2604ab61f1a7b33771905861cafca08ea0941ba0ca5b72e89a9` |
| `gate-b-live/mednafen.log` | 3,702 | `bdffaefd088e264f79a7fae9fb6b2014647af4ce0e6ea2ad39ca46ec257e68ac` |
| `gate-c-rose/select.log` | 146 | `09e5a0848d3e9da30a594ff78c21df2cb5e768388b80e5ba9991fbfb8548dd90` |
| `gate-c-rose/observe.log` | 22,366 | `9acf842199928e3c96f1b1fa04a16219da525348c50f4d4e21e1f7414852e033` |
| `gate-c-rose/mednafen.log` | 4,293 | `951efc67f9f387b66c1f52225b1b3912a511c56aa288219389932ffae2fb2ce9` |
| `gate-c-rose/clear-vs0a.mc0` | 2,373,792 | `d679d4ff3282b366de484ea07193955bb572bf4fb2cd19cff13ae38d35c99885` |
| `gate-c-rose/cont0a.log` | 2,863 | `f274ed06345d4a5f75635640aa5f480cb74158a0ed9a4b1948572ffba26111f1` |
| `gate-c-rose/reselect-keys.log` | 1,840 | `9d3f877317a3ebb920eeeb0d5a24e89ff36c367cb33d9ea604de03e9fcd0b291` |
| `gate-c-rose/reselect.log` | 279 | `d886f810df340a3b3db09cfec694da81d79b988022985f696984546be084f3f5` |
| `gate-c-rose/reselect-s001.mc0` | 2,415,818 | `c74584244248351386c9010e1afa2f1daf091f7951d118067c478b21c274eb5f` |
| `gate-c-rose/retry.log` | 2,925 | `f54dcae763edac4513c0c79c7a08fa2304bdee445ed370e76af4bc782b464056` |
| `gate-c-rose/retry-m01.png` | 20,187 | `9c91a75a41c546bbbe945d58be52fbdc60ea5f4aa5628f9f16cc5164a1735ec0` |
| `gate-c-rose/retry-m02.png` | 20,492 | `7ad3cd9c9da95028da16f8c7b37ffe0268e63fd74b1f9e72f5d78e5f02d64d51` |
| `gate-c-rose/retry-m03.png` | 20,241 | `2a0ed12fedc0c5bb765ba9d0f9de73edaffb6e0d3387c1bf6c8f650376c8402c` |
| `gate-c-rose/retry-m04.png` | 20,259 | `1ae980bc4b6043c7f50fceacc561baf71e4b87498feccb9d6460a669f9d9d41e` |
| `gate-c-rose/retry-m01-vdp1vram.bin` | 524,288 | `62af18b088fab4245a6763a84436b67d6813ea244f1b764682af6b65546df0d2` |
| `bison-final/final.log` | 3,287 | `5ccbc50499f5e1d74587f86217aec323497fde31b5d6eb3a082a7d6648271602` |
| `bison-final/mednafen.log` | 3,689 | `aa9b22f0024287d4d1451daa0e6c9cf42d4583d7379b30f9efbd1358bc184bca` |
| `bison-final/final-m01.png` | 15,714 | `ba1be820581caf2d1d54e23e180b68d58f59a7aae74e31e914516f50206ae349` |
| `bison-final/final-m02.png` | 15,908 | `6c07fc41d17db959473b09b9e94d95db717b2d414ddd45363fce6f574e150f2c` |
| `bison-final/final-m03.png` | 16,364 | `df6c6d69708f693ae2a0c6939c8344eabc0f264459ca7099d13ec88c6a272bbb` |
| `bison-final/final-m04.png` | 16,103 | `84ac69a324ae645074f7fa5d1616e483406e8eec5fc7b7bd4d2092de2a779702` |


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
