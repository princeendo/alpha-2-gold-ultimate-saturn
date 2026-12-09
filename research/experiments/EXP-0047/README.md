# EXP-0047 — Classic Cammy: find and prove (Part 1, the press count)

Task: CAM-014
Status: IN_PROGRESS
Confidence: CONFIRMED for Part 1 (emulator and static; scope below)

Plan: [CAM-014](../../../docs/superpowers/plans/2026-12-08-cam-014-classic-cammy.md).
No image or disc byte is changed in this experiment. Part 1 makes no RAM
poke either: it only reads and watches. The other CAM-014 tasks record
their parts next to this file (for example [`part3.md`](part3.md)).

## Part 1 facts (for the Task 4 design)

| Fact | Value |
| --- | --- |
| `COUNT` | the select-state byte `state+0x64`; for P1 on the Training roster `state` = `0x06051134` (the chooser's `r4`), so `COUNT` = `0x06051198` |
| `WRAP` | 5: presses give 1, 2, 3, 4, 5, then 0 (`cmp/gt #5` at `0x0606B3EE`, store 0 at `0x0606B3F6`) |
| `CARRY` | none: no work RAM H byte holds the count (or its grid offset) at the live round; the select screen clears `state+0x64` to 0 at main state `1.1.6.4`, before the round |

## Observation and hypothesis

EXP-0029 and EXP-0046 saw the Bison cell step `0A 18 1E` on the default
image. The plan's lead: the `SELECT.Z` chooser `0x06068F9A` returns
`grid[state+0x64]·20 + row[state+0x61]·5 + column[state+0x60]` from one of
two tables of six 20-byte grids, so `state+0x64` is a Start-press count.
Hypotheses, tested one at a time:

1. `state+0x64` counts Start presses and wraps after 5 (six grids).
2. A fifth press gives `14` on the Akuma cell and `1D` on cell `0D`, which
   EXP-0046's four-press survey never reached.
3. The count, or the grid number, survives into the fight somewhere.

## Inputs, tool versions, and configuration

- Default image (CAM-014's subject): EXP-0045 `build/EXP-0045/image`,
  Track 1 `b39f1bc24e7e6e1d454262f8e3db38de38fac9477cae4bf4e58e074d43304853`,
  CUE `a5f0d6fd78dd1b3ea0c6089fe3620082785e496014bf8a1bf489c79919671345`.
  Its `SELECT.Z` (`build/EXP-0045/image-files/SELECT.Z`, 152,232 bytes,
  `32733960c0472c4b7383d5fa7f1db5abfbb0080855d88da1e4124f165b1242f6`)
  differs from stock only in the 56 bytes `0x06068FCE`–`0x06069005` (the
  chooser's table choice, EXP-0029).
- Stock image (step 6): SRC-001 Track 1
  `75207b448782106373899c626596620fc899d0a0b68de93a053d7fb3211f60f9`,
  `SELECT.Z` from `build/EXP-0041/files/` (152,232 bytes,
  `9573ad6248f6adf9a99d3cdc806ae7735ba46d6ef88b179ff2cc2b2834637813`).
- Mednafen 1.32.1 agent build through EXP-0028 `launch.sh`
  (`-sound.volume 0`, port-2 bindings), no cart (`Cart: None`), cold boot,
  empty save.
- Disassembler: Night Warriors Deluxe `tools/sh2/disasm.py` (read-only,
  revision `876cd71`).
- New tools in this directory (Python 3 standard library, run through
  `./invenv.sh`):
  - `press_map.py`: `grids(select, table)` and `cell_cycle(select, table,
    cell)`; prints both grid tables and each cell's cycle.
  - `press_trace.py`: restores a roster checkpoint, presses Start N times
    and logs the count, the fighter byte and the writer PCs; with
    `--confirm` it confirms to a live Training round, logging every
    frame's change to the select state and P1's `+0xA0..+0xA3`/`+0x110`,
    and dumps work RAM H.
  - `carry_diff.py`: lists the bytes where two RAM dumps hold two given
    counts (or their grid offsets `20·count`).
  - Tests: `tests/unit/test_exp0047_press_map.py` (3 synthetic tests,
    written first and seen to fail with `ModuleNotFoundError`).

## Static result: the grids and the counter

`press_map.py` prints the same bytes for the stock and default `SELECT.Z`
(`press_map-stock.txt` = `press_map-default.txt`): the grid tables are not
changed in the default image. Grids 0–5 of Cammy's table `0x06082978`
(the stock table `0x06082900` differs only in byte 17 of grids 2 and 5,
`0A`/`18` in place of `1E`):

```text
grid 0 00 05 04 07 01 0f 11 0d 0e 10 03 08 09 06 0b ff 02 0a 0c ff
grid 1 1b 05 12 07 1a 16 11 0d 0e 15 03 08 09 06 19 ff 02 18 0c ff
grid 2 17 05 1c 07 01 0f 11 0d 0e 10 03 08 09 06 0b ff 02 1e 0c ff
grid 3 00 05 04 07 1a 16 11 0d 0e 15 03 08 09 06 19 ff 02 0a 0c ff
grid 4 1b 05 12 07 01 0f 11 0d 0e 10 03 08 09 06 0b ff 02 18 0c ff
grid 5 17 05 1c 07 1a 16 11 1d 0e 15 03 08 09 06 19 ff 14 1e 0c ff
```

Cycles by cell (row·5 + column; Cammy's table): `0` Ryu `00 1b 17 00 1b 17`;
`2` Chun-Li `04 12 1c 04 12 1c`; `4` Ken `01 1a`×3; `5` Dhalsim `0f 16`×3;
`7` `0d 0d 0d 0d 0d 1d`; `9` Zangief `10 15`×3; `14` Sagat `0b 19`×3;
`16` Akuma `02 02 02 02 02 14`; `17` M. Bison `0a 18 1e 0a 18 1e`
(stock `0a 18`×3); the other cells have one fighter, and `15`, `19` are
`ff`.

**The counter.** `SELECT.Z` has two copies of the cursor handler,
`0x060682C6` and the one that runs on the Training roster (it calls the
chooser from `0x0606B3FE`). They run only on a new press of Start or a
direction (`@(8,r5) & 0xF800`). In the second copy:

```text
0606B3E0  mov #100,r0          ; Start (0x0800) pressed:
0606B3E2  mov.b @(r0,r14),r2   ;   count = state+0x64
0606B3E4  add #1,r2
0606B3E6  mov.b r2,@(r0,r14)   ;   count + 1
0606B3EA  mov #5,r2
0606B3EE  cmp/gt r2,r1         ;   if count > 5
0606B3F6  mov.b r4,@(r0,r14)   ;     count = 0 (r4 = 0)
0606B3FA  mov.b r4,@(r0,r14)   ; a direction without Start: count = 0
0606B3FE  jsr @r3              ; fighter = chooser(state)
0606B40C  mov.b r4,@(r0,r14)   ; state+0x65 = fighter
0606B424  mov.b r4,@(r0,r2)    ; P1 slot +0xA2 = fighter (bit 7 clear)
```

The first copy (`0x060683D4`–`0x06068414`) is the same. `0x06068EA2`
zeroes the count when the state is set up. A scan of `SELECT.Z` for
`mov #0x64,r0` followed by an `r0`-indexed byte access finds only these
two handlers, `0x06068EA2` and the chooser's read (`0x06068F9E`); a
different addressing form would not be found by it.

## Procedure and exact commands

`E=local/evidence/EXP-0047`, `DEF` = the default CUE, `STOCK` = the stock
CUE. Each run: `bash research/experiments/EXP-0028/launch.sh RUN CUE;
sleep 2; …; kill "$(cat RUN/mednafen.pid)" "$(cat RUN/fifo-holder.pid)"`.

1. **Static.** `press_map.py --select build/EXP-0041/files/SELECT.Z >
   $E/press_map-stock.txt`, the same for `build/EXP-0045/image-files/SELECT.Z`
   into `press_map-default.txt`. Disassembly of `0x06068390`–`0x06068440`,
   `0x06068E80`–`0x06068EC0`, `0x0606B3B0`–`0x0606B420` and the chooser
   `0x06068F9A`–`0x0606903C` in both files.
2. **Checkpoint** (default image, run `$E/checkpoints`, a cold boot), all
   EXP-0028 `pads.py` steps (log `checkpoint.log`):
   `idle 600` ×3, `until 2.1.0.0 1200`, `hold start 6`, `idle 120`,
   `hold start 6`, `until 0.1.0.0 600`, `idle 30`, (`hold down 6`,
   `idle 15`) ×2, `hold a 6` (Training row), `until 1.1.2.0 2400`,
   `idle 60`, `save roster-training-default`, `cell 0a`, `idle 30`,
   `read 0604F626 1` (`0a`), `read 0600CC3A 1` (`00`), `read 0604F3B3 6`
   (`00 01 00 00 00 00`, Training), `save bison-cell-default`, `snap`.
   The first attempt failed at `idle 1800` (the agent's 30 s step
   timeout); the cold boot was repeated with three `idle 600` steps.
3. **Count and wrap** (default, run `$E/step5-bison`):
   `press_trace.py $E/step5-bison bison-cell-default 7 --state 06051134`
   (`press_trace.log`). The state address came from the chooser's `r4` on
   a first probe press (`R4=06051134`, `PR=0606B402`). Then, with
   `pads.py`, two presses, one Right and one Left (`move_reset.log`).
4. **Fifth press** (stock, run `$E/step6-stock`, the EXP-0046
   `t2-checkpoint/bison-cell.mc0`, `7593ebd7…e510`):
   `press_trace.py RUN bison-cell 6 --cell XX --state 06051134` for
   `XX` = `02`, `0d` and `0a` (`press_trace-XX.log`).
5. **Carry** (default, run `$E/step7-carry`): two legs with the same
   fighter `1E` from different counts,
   `press_trace.py RUN bison-cell-default 2 --state 06051134 --confirm p2`
   and the same with `5 … --confirm p5`, then
   `carry_diff.py build/EXP-0047/ram-p2.bin 2 build/EXP-0047/ram-p5.bin 5`
   (`carry_diff.txt`). A third leg, 8 presses (count wraps to 2, fighter
   `1E`), separates "holds the wrapped count" from "counts all presses":
   `… 8 --state 06051134 --confirm p8`. The bytes that differ between p2
   and p5 but are equal in p2 and p8 (outside the stack page
   `0x06009000`–`0x06009FFF`) are listed in `p2_p8_same.txt` (inline
   script in Reproduction).
6. **Which table the roster reads** (default, run `$E/step7-carry`): a read
   watch on the `0.BIN` form table `0x06047B34`–`0x06047BDF` over three
   presses, then (positive control) on the grids `0x06082900`–`0x060829EF`
   over two (`form_table_reads.log`).

## Observed result and evidence

**Count and wrap (default image, Bison cell).**

| Press | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `state+0x64` | 0 | 1 | 2 | 3 | 4 | 5 | 0 | 1 |
| fighter `0x0604F626` | `0A` | `18` | `1E` | `0A` | `18` | `1E` | `0A` | `18` |

Every press called the chooser with `r4` = `0x06051134`. The count's
writers were `0x0606B3E6` on every press and also `0x0606B3F6` on the
sixth (the wrap); the fighter byte's writer was `0x0606B424`. The cursor
bytes `state+0x60`/`+0x61` stayed `02`/`03` (cell 17). Moving the cursor
resets the count: after two presses (`02`, `1E`) one Right gave count `00`
(fighter `0C`), and Left back gave count `00`, fighter `0A`.

**Fifth press (stock image).**

| Cell | Fighter after presses 0–6 |
| --- | --- |
| `02` Akuma | `02 02 02 02 02 14 02` |
| `0D` | `0D 0D 0D 0D 0D 1D 0D` |
| `0A` M. Bison | `0A 18 0A 18 0A 18 0A` |

The counts ran 1–5 then 0 on each, with the same writer PCs and state
`0x06051134`. So `14` and `1D` are not gated: they are grid 5's bytes, and
EXP-0046 stopped at four presses. EXP-0046, D-062 and the CAM-012 row of
`docs/known_unknowns.md` are corrected.

**Carry.** All three legs reached the live round (main `1.2.2.1`, ids
`(1E, 01)`, life `144, 144`); the three `pN-live.png` files are
byte-identical. In every leg:

- the select state's count was cleared by the select screen at main
  state `1.1.6.4`: `state+0x60`, `+0x61` and `+0x64` went to `00` on
  frame 206 or 207 of the confirm phase (frame 1 is the first X press),
  with no input that frame. `state+0x65` (the chooser's last fighter) went
  to `00` on frame 2 of the confirm phase;
- P1 `+0xA0..+0xA3` stayed `02 00 1E 00` from the last press to the live
  round; `+0x110` was written `1E` at main `1.1.6.2` (frame 176). The two
  `+0xA2` stores (`0x06068414`, `0x0606B424`) did not run after the
  confirm;
- the select state at the live round (256 bytes from `0x06051134`) was
  the same in all three legs.

Work RAM H at the live round: p2 and p5 differ in 190 bytes, p2 and p8 in
143. `carry_diff.py` found **no byte** holding `02`/`05` or the grid
offsets `28`/`64` (p2/p5). The bytes that move with the press history:

| Address | p2 | p5 | p8 | Reading |
| --- | --- | --- | --- | --- |
| `0x060494A7`, `0x060494A8` | `10` | `13` | `16` | +1 per Start press, not wrapped (0x0E + presses here); a total, not the count |
| `0x0606441D`, `0x06064424` | `14` | `17` | `19` | not linear in presses |
| `0x06053C06` | `00` | `01` | `00` | p2 = p8 |
| `0x06054905`; `0x060548F0`–`F1` | `4E`; `28 D0` | `54`; `20 D4` | `4E`; `28 D0` | p2 = p8 |
| `0x06063C8B` | `01` | `02` | `01` | p2 = p8 |
| `0x060629B4`…`0x060629F0` (7 bytes) | `00` | `80`/`01`/`0D` | `00` | p2 = p8 |

The other differing bytes are the stack page `0x06009Cxx`–`0x06009Fxx`,
the word `0x0604F37C` (`6FD3`/`0D71`/`AB0F`, three different values),
`0x060536EB` (`11`/`AD`/`49`) and the rest of the buffer
`0x06062997`–`0x060629F1`, where p8 matches neither. None of these
bytes holds the count or the grid number. The p2 = p8 group could follow
the wrapped count or the elapsed-frame parity (p5's legs ran 153 frames
longer than p2's, an odd number; p8's 306, even); that was not separated,
because none of them holds the count and the decision rule asks for a byte
that does. So **`CARRY` = none**: the selection reaches the fight only as
the fighter byte (`+0xA2`, `+0x110`), and a classic mark must be made at
selection time (Task 4).

**Which table.** No read of `0x06047B34`–`0x06047BDF` in three presses;
the grid read watch hit once per press at `0x06069008` (the chooser's
`mov.b @(r0,r5),r0`). So on this roster the fighter byte comes from the
`SELECT.Z` grids, not from the `0.BIN` table `0x06047B44` that EXP-0046
called the Start-press form table. What reads that table (EXP-0046 saw
`0x06015544`) was not traced.

## Conclusion and uncertainty

Confirmed (Mednafen, no cart, P1, Training roster): the Start-press
count is `state+0x64` (`COUNT`, `0x06051198` for P1 here), raised by
`0x0606B3E6` on each new Start press, reset to 0 after 5 (`WRAP` = 5) and on
any cursor move. The chooser turns it into a fighter by reading grid
`count` of six 20-byte grids in `SELECT.Z`; on the Bison cell that is
`0A 18 1E 0A 18 1E` on the default image. The fifth press gives the stock
`14` (Akuma cell) and `1D` (cell `0D`), so neither is gated. The count is
cleared before the round and no byte holds it at the live round (`CARRY`
= none).

Consequences for the design (Task 4, not ruled here): six grids give a
cycle of six steps, so a four-step Bison cycle (`0A 18 1E` classic) does
not divide evenly into them; the count, `WRAP` or the grids have to change.
Because the count does not reach the fight, a classic mark has to be set
when the fighter is chosen (for example next to the `+0xA2` store at
`0x0606B424`/`0x06068414`).

Not covered: P2's state address and handler, Arcade and Versus (the
first handler copy `0x060682C6` was not run here), 4 MiB, a physical
Saturn, work RAM L and VRAM (only work RAM H was dumped), what reads the
`0.BIN` table `0x06047B44`, and whether the p2 = p8 bytes follow the count
or frame parity.

## Evidence (`local/evidence/EXP-0047/` unless the path says otherwise)

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `press_map-stock.txt`, `press_map-default.txt` (identical) | 2680 | `98ebeeb7d99b6240e2c72392041e27dc7b30db3d33f3a2a365e5c14c092e7d91` |
| `checkpoints/checkpoint.log` | 2723 | `67b76960bc68242fb1b0d14f07488f3baf1e733005854f3a05e3a0c0ffb8c076` |
| `checkpoints/roster-training-default.mc0` | 2002316 | `ca50382ca83c2f9cc77f75376dad1fb2d974c5dbffc2b5df227d976919f89843` |
| `checkpoints/bison-cell-default.mc0` | 2032166 | `3ae3f2afddca645c290c1348df471930a071debe2c2db17204866a70280a9aa3` |
| `checkpoints/ck-01.png` | 26021 | `13d3b79b5c70b9c83e9dbd51c3db57d7f837d027c5d633bd8c9e70218ba802b1` |
| `step5-bison/press_trace.log` | 863 | `9730aac60c01b942eb1bf7c1125cbd2bd7a9a4615b883a4300c4400f6bfb5dc9` |
| `step5-bison/move_reset.log` | 1874 | `da6952bed60a038e7d88d3fc9ac60a9b94260919c918e1ccf80b3e20c32326d9` |
| `step6-stock/press_trace-02.log` | 762 | `568c983fc8e830cc615e95fac04f0a2ee46d31d59fee768af596e5df49b7bc95` |
| `step6-stock/press_trace-0d.log` | 763 | `ea080164013851a190843b5c24693fc49f95542b35d7ce896a4e809ee78534dc` |
| `step6-stock/press_trace-0a.log` | 764 | `391f5647a36d404004af511d4d33d440dc17aa5681079c9b7d016a3c2eed2ddb` |
| `step7-carry/carry-p2.log` | 13306 | `885096817ba70e38d1296e0eecdd11f721d4c1055f042e94b8252bf6934fd428` |
| `step7-carry/carry-p5.log` | 13533 | `d5249e6639eaa8a65fdbe99a1b765b893c556cfd704caf4a81603406cc2c1d41` |
| `step7-carry/carry-p8.log` | 13878 | `fff0aeab22f7fa6517f7f27a6cdc6a3dd14d99357316eb54871efdc3c358e531` |
| `step7-carry/pN-live.png` (p2, p5, p8 identical) | 31834 | `deb25aa54d2870f5c90208d4773b1f4656522ed81031d5be065e1b49a88e910f` |
| `step7-carry/carry_diff.txt` | 20 | `1c3a1ac568ad3bd8b0f435e274149a80bbbaad53e86873a1f4701602e151c952` |
| `step7-carry/p2_p8_same.txt` | 228 | `70b705e1cb38ee8e4a135df940cc35c891c1500a3193e8eb1d8f6cf23b6ff6ec` |
| `step7-carry/form_table_reads.log` | 328 | `8760c514800149f1cbe530c3b4a7e8577e785f7a43d5f9e448aa8d81e24a0125` |
| `build/EXP-0047/ram-p2.bin` | 1048576 | `e134fca274aa1aa9aaa3bdcd365959746bbac38cbd4cdf11b8ab59e4b88c5a39` |
| `build/EXP-0047/ram-p5.bin` | 1048576 | `faf2f59793fd260401d691937c3cf58f775d47259520352057e3eaed0d6ff0e6` |
| `build/EXP-0047/ram-p8.bin` | 1048576 | `225d5fa9895afd51850e1a352199d22cc3bfcf03cffed893cf45bbaca616210a` |
| `step6-stock/bison-cell.mc0` (copy of EXP-0046's) | 2030163 | `7593ebd72f71a86c9652ff164de8c2d00c98e81f8eada897603893f18ab3e510` |

`checkpoints/bison-cell-default.mc0` is the default-image Training roster
with P1's cursor on the Bison cell (fighter `0A`, 0 presses, count 0). It
is specific to this Mednafen build and image. Later CAM-014 tasks use it
(Task 2 and Task 3 made their own copies in the same directory, which are
not this task's evidence).

## Reproduction

```sh
E=$PWD/local/evidence/EXP-0047
DEF="$PWD/build/EXP-0045/image/Street Fighter Collection (USA) (Disc 2).cue"
STOCK="$PWD/local/disc_images/saturn_gold_us/Street Fighter Collection (USA) (Disc 2).cue"
P="./invenv.sh python -B research/experiments/EXP-0047"
start() { mkdir -p "$1"; bash research/experiments/EXP-0028/launch.sh "$1" "$2"; sleep 2; }
stop() { kill "$(cat "$1/mednafen.pid")" "$(cat "$1/fifo-holder.pid")"; }
$P/press_map.py --select build/EXP-0041/files/SELECT.Z > $E/press_map-stock.txt
$P/press_map.py --select build/EXP-0045/image-files/SELECT.Z > $E/press_map-default.txt
start $E/checkpoints "$DEF"
./invenv.sh python -B research/experiments/EXP-0028/pads.py $E/checkpoints ck \
  "idle 600" "idle 600" "idle 600" "until 2.1.0.0 1200" "hold start 6" "idle 120" \
  "hold start 6" "until 0.1.0.0 600" "idle 30" "hold down 6" "idle 15" "hold down 6" \
  "idle 15" "hold a 6" "until 1.1.2.0 2400" "idle 60" "save roster-training-default" \
  "cell 0a" "idle 30" "read 0604F626 1" "read 0600CC3A 1" "read 0604F3B3 6" \
  "save bison-cell-default" snap > $E/checkpoints/checkpoint.log
stop $E/checkpoints
start $E/step5-bison "$DEF"; cp $E/checkpoints/bison-cell-default.mc0 $E/step5-bison/
$P/press_trace.py $E/step5-bison bison-cell-default 7 --state 06051134 > $E/step5-bison/press_trace.log
./invenv.sh python -B research/experiments/EXP-0028/pads.py $E/step5-bison move \
  "load bison-cell-default" "idle 30" "hold start 6" "idle 45" "hold start 6" "idle 45" \
  "read 06051198 1" "read 0604F626 1" "hold right 6" "idle 14" "read 06051198 1" \
  "read 0604F626 1" "hold left 6" "idle 14" "read 06051198 1" "read 0604F626 1" \
  > $E/step5-bison/move_reset.log
stop $E/step5-bison
start $E/step6-stock "$STOCK"
cp local/evidence/EXP-0046/t2-checkpoint/bison-cell.mc0 $E/step6-stock/
for c in 02 0d 0a; do
  $P/press_trace.py $E/step6-stock bison-cell 6 --cell $c --state 06051134 > $E/step6-stock/press_trace-$c.log
done
stop $E/step6-stock
start $E/step7-carry "$DEF"; cp $E/checkpoints/bison-cell-default.mc0 $E/step7-carry/
for n in 2 5 8; do
  $P/press_trace.py $E/step7-carry bison-cell-default $n --state 06051134 --confirm p$n > $E/step7-carry/carry-p$n.log
done
stop $E/step7-carry
$P/carry_diff.py build/EXP-0047/ram-p2.bin 2 build/EXP-0047/ram-p5.bin 5 > $E/step7-carry/carry_diff.txt
```

The read watches (procedure step 6) ran in `$E/step7-carry` on the default
image with this inline script, once with `06047B34-06047BDF` and three
presses, then with `06082900-060829EF` and two:

```sh
./invenv.sh python -B -c "
import sys; sys.path.insert(0, 'research/experiments/EXP-0028'); import pads
from pathlib import Path
p = pads.Pad(Path('$E/step7-carry')); a = p.agent
a.run(); a.command('loadstate $E/step7-carry/bison-cell-default.mc0', 'pause'); p.advance(30)
a.clear_events(); a.command('bpmode log', 'bp read 06047B34-06047BDF')
for n in range(3):
    p.hold('start', 6); p.advance(45)
    ev = a.events(); a.clear_events()
    print('press', n + 1, len(ev), sorted({l.split('PC=')[1].split()[0] for l in ev}),
          a.read('workramh', 0x4F626, 1).hex())
a.command('bp read')" >> $E/step7-carry/form_table_reads.log
# p2_p8_same.txt
python3 -c "
a, b, c = (open(f'build/EXP-0047/ram-p{n}.bin', 'rb').read() for n in (2, 5, 8))
for i in range(len(a)):
    if a[i] != b[i] and c[i] == a[i] and not 0x9000 <= i < 0xA000:
        print(hex(0x06000000 + i), '%02x %02x %02x' % (a[i], b[i], c[i]))
" > $E/step7-carry/p2_p8_same.txt
```
