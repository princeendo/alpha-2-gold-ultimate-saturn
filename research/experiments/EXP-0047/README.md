# EXP-0047 — Classic Cammy: find and prove

Task: CAM-014
Status: DONE
Confidence: CONFIRMED for Parts 1–3 (emulator and static; scope in each part);
Parts 4 and 4b are a design, proved by RAM pokes in Part 5 and Task 4b's
own legs (Mednafen only; nothing run on a physical Saturn; see the
conclusion at the end)

Plan: [CAM-014](../../../docs/superpowers/plans/2026-12-08-cam-014-classic-cammy.md).
No image or disc byte is changed in this experiment. Part 1 makes no RAM
poke either: it only reads and watches. Parts 2 (the no-meter switch) and
3 (the fight palette) follow Part 1 below; they were written in parallel
and merged here. Their rejected hypotheses are in `research_log.md`.

## Part 1 facts (for the Task 4 design)

| Fact | Value |
| --- | --- |
| `COUNT` | the select-state byte `state+0x64`; for P1 on the Training roster `state` = `0x06051134` (the chooser's `r4`), so `COUNT` = `0x06051198` |
| `WRAP` | 5: presses give 1, 2, 3, 4, 5, then 0 (`cmp/gt #5` at `0x0606B3EE`, store 0 at `0x0606B3F6`) |
| `CARRY` | none: no work RAM H byte holds the count (or its grid offset) at the live round; the select screen clears `state+0x64` to 0 at main state `1.1.6.4`, before the round. The only press-dependent bytes are the indices and records of the 32-entry sound-command ring (`0x060494A7`/`A8`, `0x06062984`), which every sound request moves (review control, below) |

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
  differs from stock in 50 bytes, all inside the 56-byte span
  `0x06068FCE`–`0x06069005` (the chooser's table choice, EXP-0029).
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
  - `watch_leg.py` (review): logs every write to chosen bytes from a
    roster checkpoint, through N presses and the confirm, to a live
    round. `press_trace.py --rest N` sets the idle frames after each press.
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
   **Review control** (run `$E/step7-control`, a fresh launch): legs p2
   and p5 differ in both presses and time (3 presses of 52 frames each:
   6 held, 1 release, 45 idle; p5's leg ran 156 frames longer). Leg p2pad
   makes 2 presses with 123 idle frames after each, so it has p2's presses
   and p5's elapsed frames (1889 from the checkpoint to the live round,
   equal to p5's): `press_trace.py RUN bison-cell-default 2 --state
   06051134 --rest 123 --confirm p2pad`. The candidate bytes of all four
   dumps are in `control_table.txt`. Then `watch_leg.py RUN
   bison-cell-default 2 060494A7-060494A8` logged every write to the two
   bytes from the checkpoint to the live round (`watch-494A7.log`).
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
143; p2pad differs from p2 in 147 and from p5 in 53. `carry_diff.py`
found **no byte** holding `02`/`05` or the grid offsets `28`/`64` (p2/p5).
The bytes that move with the press history or with time
(`control_table.txt`; p2pad = 2 presses in p5's time):

| Address | p2 | p5 | p8 | p2pad | Follows |
| --- | --- | --- | --- | --- | --- |
| `0x060494A7`, `0x060494A8` | `10` | `13` | `16` | `10` | presses (sound requests), not time |
| `0x060629B4`…`0x060629F0` (7 bytes) | `00` | `80`/`01`/`0D` | `00` | `00` | presses (sound-ring records) |
| `0x0606441D`, `0x06064424` | `14` | `17` | `19` | `17` | time |
| `0x0604F37C` (word) | `6FD3` | `0D71` | `AB0F` | `0D71` | time |
| `0x060536EB` | `11` | `AD` | `49` | `AD` | time |
| `0x06053C06` | `00` | `01` | `00` | `01` | time |
| `0x06054905`; `0x060548F0`–`F1` | `4E`; `28 D0` | `54`; `20 D4` | `4E`; `28 D0` | `54`; `20 D4` | time |
| `0x06063C8B` | `01` | `02` | `01` | `02` | time |

The other differing bytes are the stack page `0x06009Cxx`–`0x06009Fxx` and
the rest of the buffer `0x06062997`–`0x060629F1`.

**What `0x060494A7`/`A8` are.** The control shows they follow presses,
not time, so they were traced (`watch-494A7.log`). They are the two
indices of a 32-entry ring of 6-byte sound commands at `0x06062984`: the
queue routine stores a record and raises `0x060494A8` (`0x060173A0`, then
`and #0x1F` at `0x060173AE`); the drain routine `0x060173F2` sends the
record at `0x060494A7` on (`bsr 0x06017B3C`) and raises that index
(`0x06017418`, `0x0601741E`). From the checkpoint (`01 01`) to the live
round (`10 10`) they rose 15 times: once per Start press (queued from
`SELECT.Z`, `PR=0606B068`, `R4` = `40`), once each for X presses 1 and 2
(`PR=0606B1E2`, `R4` = `41`, `E1`), once for X press 3 (`PR=060180D0`),
and 10 times for the Training menu, NORMAL MODE and the fight intro
(`PR` `060180D0`, `0602C4F4`, `06021D92`, `06075ECA` ×3, `06075EB2` ×2,
`0601C3CA`, `0602B2FC`). So they count sound requests modulo
32, not Start presses: the X confirms, the menu and every voice move them
too, and their value on entering the roster depends on the route (`01`
here). The 7 ring bytes at `0x060629B4`…`F0` are records of the same
ring, so they hold sound history. Neither gives the press count back
without knowing every other sound request since the roster opened.

So **`CARRY` = none**: no byte holds the count or the grid number at the
live round, and the selection reaches the fight only as the fighter byte
(`+0xA2`, `+0x110`). A classic mark must be made at selection time
(Task 4).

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

What this means for the plan's fixed decision (the fourth step uses the
six existing grids): with `WRAP` = 5 and six grids, Bison's grid bytes
become `0A 18 1E C 0A 18` (C = classic Cammy), and the sixth press wraps
the count to grid 0, so the four-step cycle breaks once at the wrap, as
the plan states.
Because the count does not reach the fight, a classic mark has to be set
when the fighter is chosen (for example next to the `+0xA2` store at
`0x0606B424`/`0x06068414`).

Not covered: P2's state address and handler, Arcade and Versus (the
first handler copy `0x060682C6` was not run here), 4 MiB, a physical
Saturn, work RAM L and VRAM (only work RAM H was dumped), and what reads the
`0.BIN` table `0x06047B44`.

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
| `step7-control/carry-p2pad.log` | 13247 | `c365a6f8a2bce577af2ca8412f105e32cd39843b65e9ebf8cb2322eaf73b2134` |
| `step7-control/p2pad-live.png` (same as the pN-live files) | 31834 | `deb25aa54d2870f5c90208d4773b1f4656522ed81031d5be065e1b49a88e910f` |
| `step7-control/control_table.txt` | 490 | `060b006c5208aa302768fd554152108aea4fa3529d566ea5be94d2b42f82be7e` |
| `step7-control/watch-494A7.log` | 6576 | `2b0f421cab1534f62a18928f85165012dab18a9625cc098766594f1259b4ae55` |
| `build/EXP-0047/ram-p2pad.bin` | 1048576 | `fa57c287ecccf59c7a4766fe52fb0508fdd9d1c16520dd2b159e49945ff6da48` |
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
# review control: 2 presses in p5's time, then the sound-ring writers
start $E/step7-control "$DEF"; cp $E/checkpoints/bison-cell-default.mc0 $E/step7-control/
$P/press_trace.py $E/step7-control bison-cell-default 2 --state 06051134 --rest 123 \
  --confirm p2pad > $E/step7-control/carry-p2pad.log
$P/watch_leg.py $E/step7-control bison-cell-default 2 060494A7-060494A8 > $E/step7-control/watch-494A7.log
stop $E/step7-control
python3 -c "
r = {n: open(f'build/EXP-0047/ram-{n}.bin', 'rb').read() for n in ('p2', 'p5', 'p8', 'p2pad')}
addrs = [0x060494A7, 0x060494A8, 0x0606441D, 0x06064424, 0x0604F37C, 0x0604F37D, 0x060536EB]
addrs += [int(l.split()[0], 16) for l in open('$E/step7-carry/p2_p8_same.txt')]
print('addr        p2 p5 p8 p2pad')
for a in addrs:
    o = a - 0x06000000
    print(hex(a), ' '.join('%02x' % r[n][o] for n in ('p2', 'p5', 'p8', 'p2pad')))
for x in ('p2', 'p5'):
    print('p2pad vs', x, 'differ', sum(1 for i in range(len(r[x])) if r[x][i] != r['p2pad'][i]))
" > $E/step7-control/control_table.txt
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

## Part 2 — What turns the meter off for `18` (CAM-014 Task 2)

Task: CAM-014 Task 2
Status: DONE with open questions
Confidence: CONFIRMED for the gauge switch and for the combined
`NO_METER` on Cammy (emulator, matched pokes, static); SUPPORTED for "no
super is overlay code" in `18` (static survey plus runtime PC logs on
`0A` and `18` only)

No image or disc byte is changed. Every change below is a RAM poke in the
emulator.

### Observation and hypothesis

EXP-0046 saw classic M. Bison (`18`) with no gauge and no Psycho Crusher.
The P1 slot differed from `0A` in `+0x0D2` (`00`/`01`), `+0x039`,
`+0x03A`, `+0x077`, `+0x07D` and pointer words (EXP-0046 `ram-0A.bin`,
`ram-18.bin`). H1: slot `+0x0D2 = 01` is the classic flag that removes the
gauge, meter gain and supers.

### Controlled change and prediction

Run `0A` in Training with `+0x0D2` poked to `01`, against the same run
with no poke. If H1 holds, the poked run shows no gauge, `+0xBF` staying
`00` through 20 heavy punches, and no super after `+0xBF = 0x90`.

### Inputs, tool versions, and configuration

- Default image (CAM-014's subject): `build/EXP-0045/image/Street Fighter
  Collection (USA) (Disc 2).cue`, Track 1 `b39f1bc2…4853`. Files from
  `build/EXP-0045/image-files/`:

  | File | Bytes | SHA-256 |
  | --- | ---: | --- |
  | `0.BIN` | 291368 | `6e7889b54688b5a19e47fe289c4c99f69fb19f6a677a15489522b613e77a6c95` |
  | `PLAYER.Z` | 169632 | `0c66d56cfb78f3ba7949cbbd14bfe68f8c3b5118727700fc5d2c3ce0ee88e197` |
  | `PL180.Z` | 62287 | `1a457eb32f9df69f8937e4ec5099feb0adc6f25643895234da8b70b474da2dbe` |
  | `PL0A0.Z` | 75847 | `b7435b396844021f1b54ee31a588957a16a94154d70458b6a7c6e89ebbc617b6` |
  | `PL1E0.Z` | 83803 | `f8ce5abfb427e40cabacde861c6723b21a7524e07274d9957cb5e482b812203c` |

  `PLAYER.Z`, `PL180.Z` and `PL0A0.Z` are byte-identical to stock
  (`build/EXP-0041/files/`). The 0.BIN readers below
  (`0x06024E40`–`0x06024F10`, `0x06025680`–`0x06025760`,
  `0x06025B90`–`0x06025CB4`, `0x06025E80`–`0x060260B4`) are identical in
  stock and default `0.BIN`. So the findings hold for both images; only
  the default image was run.
- Mednafen 1.32.1 agent build (`2fc3d547…`) through EXP-0028 `launch.sh`
  (`-sound.volume 0`, dummy video), no cart (`Cart: None` in every
  `mednafen.log`), the EXP-0046 default-image cold-boot roster save.
- New tool: `meter_probe.py` (this directory). It runs EXP-0046
  `form_trace.py`'s Training leg, logs reads and writes of `+0xD2` (both
  slots) and writes of P1's meter word `+0xBE`–`+0xBF` by PC, and adds
  `--poke ADDR=HEX` at the live round, `--onhit PC:ADDR=HEX` (a logged PC
  breakpoint whose hit writes the bytes; the agent's `onhit` command as
  used by NWD EXP-0010 `force.py`), `--custom KEYS`, `--pc PC`, and (fix
  round) `--move NAME=KEYS:FRAMES,...` and `--read A-B`. Writes are listed
  per caller (`PR`). Tests: `tests/unit/test_exp0047_meter_probe.py` (17
  synthetic tests of the argument parsing and the store/load opcode
  split). Final `meter_probe.py` 15537 bytes,
  `f01725f40e69dc0853625888d96ab6af7de37127fec38a2aef719d07c77fefca`.
  Runs A–H and `task2-cc-explore` ran before `--pc` was added, I and J
  before `--move`/`--read`. The default custom-combo input changed from
  X+Y+A to Y+Z+C after `task2-cc-explore`. The default move (the Psycho
  Crusher) and the leg are unchanged.
  Nothing else changed.
- Static: EXP-0044 `scan_e4.py --offset` (unchanged; for `PLAYER.Z` and the
  overlays its module `BASE` was set to the load address, see
  Reproduction), NWD `tools/sh2/disasm.py` at `876cd71` (read-only).

#### Checkpoint `task2-bison-cell-default.mc0`

Built on the default image from the EXP-0046 default-image Training roster
(`local/evidence/EXP-0046/default-p1/roster-training.mc0`, 2002267 bytes,
`cc81d68e…784a`), with EXP-0046's steps:

```sh
pads.py local/evidence/EXP-0047/task2-checkpoint ck "load roster-training" \
  "idle 2" "cell 0a" "idle 30" "read 0604F626 1" "save task2-bison-cell-default" snap
```

The fighter byte read `0a`. `ck-01.png` shows the Training roster with
P1 on M. Bison.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `checkpoints/task2-bison-cell-default.mc0` (same bytes in `task2-checkpoint/`) | 2031760 | `337d9876b147c47c02671f8bef58d2ea52680ba7ba52df9278caae73913a1843` |
| `task2-checkpoint/checkpoint.log` | 790 | `81c15ba62b381f5a137bc528134b35a16056eed5fa3edba46c527c81fbb7e1af` |
| `task2-checkpoint/ck-01.png` | | `89bdda54cc9646db6fc70e128da19df31f4888f88c6b82a0b309a8a64764ae52` |

### Step 1: who reads and writes `+0x0D2` (static and runtime)

Literal loads of `0x00D2` (`scan_e4.py --offset 0xD2`) give 4 hits in
`0.BIN`, 9 in `PLAYER.Z` (two writers, six readers, and data at
`0x06091136`) and **none in
`PL180.Z` or `PL0A0.Z`**. A runtime read watch on `0x0604F656` and
`0x0604FA56` found one more reader that the literal scan misses:
`0x06025BB4` builds `0xD2` as `0x60 + 0x72` (`mov #96`, `add #114`).

**Writer (Step 4).** `PLAYER.Z` `0x060763BA`–`0x060763C8`, in the slot
round-init routine (it begins about `0x0607616E`; it also sets life
`+0x5C = 0x90`):

```
060763BC mov.w #0x00A2,r0 ; 060763BE mov.b @(r0,r4),r3   ; ID (+0xA2)
060763C0 mov.l #0x06097248,r0 ; 060763C4 mov.b @(r0,r3),r2 ; table[ID]
060763C6 mov.w #0x00D2,r0 ; 060763C8 mov.b r2,@(r0,r4)    ; +0xD2 = table[ID]
```

It ran twice at round start in every run (P1, then P2), one frame before
the first reads: `18` `R2=01 R3=18`, `0A` `R2=00 R3=0A`. The table is
32 bytes in `PLAYER.Z` at `0x06097248` (file offset `0x21648`), not in
`0.BIN`:

```
ID   00-14: 00 ...   15 16 17 18 19 1A 1B 1C 1D 1E 1F
value       00 ...   01 01 00 01 01 01 01 01 00 00 01
```

The next bytes are a pointer (`06 07 68 D4`), so IDs `20` and `21` would
read `06` and `07`. A second writer, a small function at
`0x060764C8`–`0x060764D6`, does the same (`+0xD2 = 0x06097248[+0xA2]`).
No call to it was found (no `bsr`, no literal in `0.BIN`, `PLAYER.Z`, the
two overlays, or EXP-0046's `ram-18.bin`), and it did not run.

**Readers.** "Ran" = hit by the read watch in these runs. The PC is the
read itself for readers that ran, and the literal load (the read is the
next instruction) for the four that did not.

| PC | File | Ran | When `+0xD2` ≠ 0 |
| --- | --- | --- | --- |
| `0x06024E46` (P1), `0x06024E60` (P2) | 0.BIN | every frame | skips the side's call through `0x0604C3B0[*0x06063C8E+side]` (a per-side HUD state routine; state bumped by `0x06024E7C`) |
| `0x060256D0` (P1), `0x060256DE` (P2, `0x4D2`) | 0.BIN | once, round start | skips `bsr 0x0602661C` with `0x0604B894` / `0x0604B916`: the gauge frame is not drawn |
| `0x06025BB4` (P1, add-chained) | 0.BIN | every frame | skips the P1 gauge update `0x06025BC0`–`0x06025FD6` (bra to `0x06025FD6`) |
| `0x06025FDE` (P2, slot + `0x400`) | 0.BIN | every frame | skips the P2 gauge update (bra to `0x0602645A`) |
| `0x06079EEC` | PLAYER.Z | every frame, P1 | when `+0x258` = 0 and `+0xD2` = 0, calls `0x0607D120(slot, 15, 13)` and `0x060804EC`, then may set action `+4..+7 = 01 08 00 00` and jump to `0x06080FE8`. Not identified; it is not the custom combo (below) |
| `0x06080840` | PLAYER.Z | once, when the meter first reaches `0x90` | skips `jmp 0x060191AE(side, 42)`, probably the MAX cue (not heard; sound was muted) |
| `0x0607B488`, `0x0607B5D0` | PLAYER.Z | no | when `+0x45` ≠ 0 too, skips the `+0x148`/`+0xD0` tests: `0x0607B488` goes to its exit at `0x0607B4D8`, `0x0607B5D0` returns 0. Not traced |
| `0x0607F0E6`, `0x0607F452` | PLAYER.Z | no | sets the word at `+0x46` of the slot at `*r14` to `r13`/`r5`. Not traced |

No reader is in `PL180.Z`. The literal scan catches only literal loads;
the read watch catches only reads that start at `+0xD2` (a long read of
`+0xD0` was not looked for).

### Steps 2–3: matched runs (`0A` unless noted)

Each run: restore the checkpoint, `PRESSES` Start presses, confirm, NORMAL
MODE, live round + 30 frames; poke; 20 × (walk to within `0x50`, Z for 4,
40 idle); `+0xBF = 0x90`; Psycho Crusher input; 120 frames;
`+0xBF = 0x90`; custom combo Y+Z+C (MP+HP+HK) for 4 frames; 240 frames.
The meter word `+0xBE` is logged every 10 frames. Brightness is the mean
RGB of every sixth frame, 0–60 after the input. Training's dummy life does
not fall, so a hit is counted when P2's `+0x04`–`+0x07` change 6 frames
after the punch.

#### Pokes

| Run | Address | Old | New | Frame | Purpose |
| --- | --- | --- | --- | --- | --- |
| B `task2-B-0A-d2live` | `0x0604F656` (P1 `+0xD2`) | `00` | `01` | 1717 (live round, the brief's timing) | H1 |
| C `task2-C-0A-d2init` | `0x0604F656` via `onhit 060763CA` | `00` (just written by `0x060763C8`) | `01` | 1474 (round init, both writer hits) | H1, matched to `18`'s timing |
| E `task2-E-0A-039` | `0x0604F5BD` (`+0x039`) | `07` | `03` | 1728 (live) | Step 3 candidate |
| F `task2-F-0A-03A` | `0x0604F5BE` (`+0x03A`) | `00` | `80` | 1702 (live) | Step 3 candidate |
| G `task2-G-0A-077` | `0x0604F5FB` (`+0x077`) | `0b` | `02` | 1752 (live) | Step 3 candidate |
| H `task2-H-0A-07D` | `0x0604F601` (`+0x07D`) | `0c` | `20` | 1742 (live) | Step 3 candidate |
| all | `0x0604F643` (`+0xBF`) | `90` (`60` before the second) | `90` | before the super input and before the custom combo input | gives a full meter for the inputs |

The frame numbers differ between runs because each run's setup loop ends
on a polled state. The live-round slot `+0xD0`–`+0xD3` read `00 00 00 00`
for `0A` and `00 00 01 00` for `18`.

#### Results

| Run | Fighter, poke | Gauge (`-meter.png`) | `+0xBE` through the 20 hits | Psycho Crusher input | Custom combo input |
| --- | --- | --- | --- | --- | --- |
| A | `0A`, none (control) | shown, MAX 3 | `0x30` → `0x90` at t=960 | **super**: dark 26–24 on f12–42, meter `0x90` → `0x60` | **custom combo**: dark 31–30 on f6–30, meter drains `0x90` → `0` |
| B | `0A`, `+0xD2 = 01` at live | frame still drawn; the bar stays as at live (no MAX 3) | same as A | super, same | custom combo, same |
| C | `0A`, `+0xD2 = 01` at round init | **none, as `18`** | same as A | super, same | custom combo, same |
| D | `18`, none (reference) | none | `0x30` → `0x90` at t=1050 | **none**: brightness 94–96, meter stays `0x90` | **none**: brightness 94–96, meter stays `0x90` |
| E | `0A`, `+0x039 = 03` at live | bar as A (the frame was drawn before the poke, so the frame is untested) | as A | super | custom combo |
| F | `0A`, `+0x03A = 80` at live | bar as A (the frame was drawn before the poke, so the frame is untested) | as A | super | custom combo |
| G | `0A`, `+0x077 = 02` | – | – | – | – |
| H | `0A`, `+0x07D = 20` at live | bar as A (the frame was drawn before the poke, so the frame is untested) | as A | super | custom combo |

- G stopped at the poke frame on the SH-2 exception vector `0x06036EB4`
  (`R0=00000108`). `+0x077` is not a flag; a wrong value crashes the game.
- The 10-frame meter samples (`+0xBE`, frame by frame) are identical in
  A, B, C, E, F and H, and E, F and H have A's brightness lists.
- P2's action bytes changed after 7 of 20 punches in every `0A` run and 12
  of 20 for `18`. The meter rose in steps of 2 and 7 (a punch, and
  probably a hit).
- Meter writes (watch on `0x0604F642`–`0x0604F643`), the same PCs in `0A`
  and `18`: `0x060807F8` (`PLAYER.Z` meter add, `mov.w r3,@(r0,r14)`) and
  `0x0608082A` (clamp to `0x90`); Training's refill `0x06076550` (+1 a
  frame up to `0x30`, the Training meter setting at `0x060536B8`; that is the
  refill's base pointer, and the GAUGE setting is `0x060536C1`, see Part 5); at
  round setup `0x0601E91C` and `0x06021C54`. During the custom combo,
  `0x06076AA6` and `0x06076AB2` drain it. With `+0xD2 = 0` the HUD path
  also writes the word (`0x06025D00`, `0x06025F0A`). The super's spend is
  a call of the same add, `0x060807AC`, with a negative delta (shown on
  Cammy below). These runs did not log `R5`, so the `0A` spend was not
  told apart from the gain writes.
- Runs I and J repeat A and D with `--pc` logging. In `0A`, the super ran
  `PL0A0.Z` `0x060A3A68` (checks `+0xBE` ≥ `0x30`) and then `PLAYER.Z`
  `0x06080680` once. The custom combo ran `PL0A0.Z` `0x060A35A8`
  (`+0x28A` = 0, `+0xBE` ≥ `0x30`, tests `+0x45`, then `0x06080704`) and then
  `0x06080680`, twice each. In `18`, neither `0x06080680` nor
  `0x06080704` ran during either input.
- Runs are repeatable: the first runs (`task2-first/`, before the
  custom-combo input was fixed) gave the same `-live`, `-meter` and
  `-super-f12` screenshot hashes as A–D.

#### Why `18` has no super: the overlays

`PL180.Z` has no literal load of `0x00BE` or `0x00BF`, and no literal
`0x06080704` or `0x06080680`. `PL0A0.Z` has 7 and 1/4. Across every
`PLxx0.Z` on the default image (see Reproduction):

| Overlays | `0x06097248[ID]` | `+0xBE` literals | `0x06080704` / `0x06080680` literals |
| --- | --- | --- | --- |
| `PL000`–`PL140`, `PL170`, `PL1D0`, `PL1E0` (Cammy) | `00` | 5–11 | 1 / 3–6 (`PL0E0`: 0 / 4) |
| `PL150`, `PL160`, `PL180`, `PL190`, `PL1A0`, `PL1B0`, `PL1C0` (the SFII forms) | `01` | 0–1 | 0 / 0 |
| `PL1F0`, `PL200` (mirror-match resources) | `01`; `06` (past the table) | 6; 10 | 1 / 3; 1 / 5 |
| `PL210` (mirror-match resource) | `07` (past the table) | 0 | 0 / 0 |

So all seven SFII form overlays with `+0xD2 = 1` lack both `PLAYER.Z`
entries, and have at most one meter literal. Every Alpha overlay has
them. Cammy's `PL1E0.Z` has the Alpha pattern (meter literals at
`0x060A3204`, `0x060A34E0`, `0x060A353C`, `0x060A36C0`, `0x060A36D8`;
`+0xBF` at `0x060A38DE`). The single literals in `PL150.Z`, `PL160.Z`
(`+0xBF`) and `PL1B0.Z` were not read. `PL1F0` and `PL200` were not
traced.

### Fix round: `NO_METER` on Cammy (`1E`, runs K and L)

The controller asked for a `NO_METER` that removes the gauge, meter gain
and supers, proven on Cammy. Both runs start from the same checkpoint with
two Start presses (fighter byte `1e`; files `PL1E_CHA.BIN`, `PL1E0.Z`,
`PL1E0.SET`), then 20 punches, three moves and the custom combo. Before
each move and before the custom combo the probe pokes `+0xBF = 0x90`.
Both runs log reads and writes of the meter word (`--read
0604F642-0604F643`, writes per caller), and PCs `0x060A31EC`,
`0x060A34DC`, `0x060A3536`, `0x06080680`, `0x06080704` and `0x060807AC`.

Inputs (Cammy faces right; 4 frames each step, then 1 frame released, as
`--move` does). They were found in `task2-move-explore`; shorter 2-frame
versions and the first K/L runs' versions without a held last direction
gave a standing kick (`task2-first/*-badinput`).

| Move | `--move` value | Result in K |
| --- | --- | --- |
| Spiral Arrow | `spiral=down:4,down+toward:4,toward:4,toward+b:4` | action `01 00 07 01`/`02`, slides forward |
| Cannon Spike | `spike=toward:4,down:4,down+toward:4,down+toward+b:4` | action `07 02` → `07 04`, rising kick |
| Spin Drive Smasher (QCF × 2 + MK) | `sds=down:4,down+toward:4,toward:4,down:4,down+toward:4,toward+b:4` | super, action `08 02`/`08 03` |
| Custom combo | `--custom y+z+c` (the default) | activated |

**Pokes in L** (none in K apart from the `+0xBF = 0x90` before each input):

| Address | Old | New | When | Purpose |
| --- | --- | --- | --- | --- |
| `0x0604F656` (`+0xD2`) | `00` (just written by `0x060763C8`, `R3=1E`) | `01` | `--onhit 060763CA`, round init, both writer hits (frame 1623) | gauge off, as `18` |
| `0x0604F642` (`+0xBE`–`+0xBF`) | any | `0000` | `--onhit 06024E40`, once a frame (the 0.BIN per-frame HUD routine entry; the agent applied it at `0x06024E42`, 309 times in setup, 1680 in the hits) | meter held at 0 |

The hold is a RAM stand-in for "no meter gain". It is not a skipped
writer: gains and Training's refill still run, and are undone the next
frame. Within one frame the word can reach at most +7 (a hit) or +1 (the
refill), always below `0x30`. Every 10-frame sample in L read `0000` (258
samples), so each `0x90` poke was gone by the next sample.

**Results (K control, L no-meter):**

| | K: `1E`, no poke | L: `1E`, `+0xD2` and meter held at 0 |
| --- | --- | --- |
| Gauge (`-meter.png`) | shown, MAX 3 | **none** |
| `+0xBE` through 20 punches | `0x30` → `0x90` | `0000` throughout |
| Spiral Arrow | comes out (f06 `x 974 action 01000701`, f40 `x 997 0702`) | **identical** X and action on f06/20/40 |
| Cannon Spike | comes out (f06 `0702`, f20 `x 995 0704`) | **identical** |
| Spin Drive Smasher input | **super**: dark 26 on f6–30, meter `0x90` → `0x60`; `0x060A34DC` → `0x06080680` | **no super**: brightness 95–99, meter `0000`; `0x060A34DC` ran, `0x06080680` did not. The input came out as a Cannon Spike (action `07 02`/`07 04`) |
| Custom combo Y+Z+C | **activated**: dark 30–29 on f6–30, meter drained; `0x060A31EC` → `0x06080704` → `0x06080680` | **nothing**: brightness 97–99; `0x060A31EC` ran, `0x06080704` and `0x06080680` did not |

The punches changed P2's action bytes 17 of 20 times in both runs.
Rerunning K and L with a quieter log (`task2-first/*-noisy`) gave the
same screenshot hashes.

#### Meter hook points (from the K/L write and read logs)

- **Gain, one function for every source:** `PLAYER.Z` `0x060807AC`
  (`r4` = slot, `r5` = signed delta). It returns when slot `+0x74` ≠ 0 or the
  delta is 0. A positive delta is also skipped when `+0x29A` ≠ 0 or
  global `0x0604F3CB` ≠ 0, and quartered when `+0xD0` ≠ 0. It adds at `0x060807F8` and clamps to
  `0..0x90` (`0x06080806`, `0x0608082A`). Callers seen on Cammy:
  - `0x06085E2E` (PR `0x06085E32`): `PLAYER.Z`, on a hit, delta 4–7.
  - `PL1E0.Z` `0x060A2E4E` (PR `0x060A2E52`): attack start, delta 1–2.
  - `0x060A3D26`: Spiral Arrow, delta 6.
  - `0x060A39F4`: Cannon Spike, delta 9.
  - `0x060A4A42` (PR `0x060A4A46`): **the super's spend**, delta −`0x30`.

  `PL1E0.Z` holds 16 literals of `0x060807AC`, `PL0A0.Z` 14 and
  `PL180.Z` 3. `PLAYER.Z` has 4 literals and a `bsr` at `0x06080476`.
- **Training refill:** `PLAYER.Z` `0x06076540`–`0x060765B0` adds 1 a frame
  up to `0x30`, `0x60` or `0x90` (the Training setting at
  `0x060536B8`; correction: that is the refill's base pointer, and the
  GAUGE setting is `0x060536C1`, see Part 5). The stores are `0x06076550`, `0x06076580` and
  `0x060765B0`; caller PR `0x06076160`.
- **Round and match setup:** `0x0601E91C` (PR `0x0601E192`) and
  `0x06021C54` (PR `0x060218BE`). Not traced.
- **Custom combo drain:** `0x06076AA6`/`0x06076AB2` (caller `0x060768F0`).
- **Cammy's meter gates (`PL1E0.Z`, at `0x060A2C00`):**
  - `0x060A34DC`, a Spin Drive Smasher entry: reads `+0xBE` at
    `0x060A34EC` and needs ≥ `0x30`, then calls `0x06080680`.
  - `0x060A3536`: the same pattern, so probably her other super. Not
    exercised.
  - `0x060A31EC`, the custom combo: `+0x28A` = 0, reads `+0xBE` at
    `0x060A3208` (≥ `0x30`). When `+0x45` = 0 (P1 here) it calls
    `0x06080704` and then `0x06080680`; otherwise it calls `0x060803C0`.
  - `0x060A38E0` reads `+0xBF` when the custom combo starts (its length).
  - `0x060A36BE`/`0x060A36D6`: ≥ `0x30` predicates. Not exercised.
- **Shared start:** `PLAYER.Z` `0x06080680`. It ran for every super and
  custom combo seen (`0A` and `1E`), and returns 0 when slot `+0x80` ≠ 0.

### Conclusion: `NO_METER`

**`NO_METER` for CAM-015 is the combination proven in run L:**

1. slot `+0x0D2` ≠ 0, set at round init (gauge off), and
2. the meter word `+0xBE` kept below `0x30` (here: held at 0) (no meter
   gain, no super, no custom combo).

With both, Cammy has no gauge, no meter, no Spin Drive Smasher and no
custom combo, while Spiral Arrow and Cannon Spike are unchanged.
**`+0x0D2` alone is gauge-only:** it does not stop meter gain, supers or
custom combos (runs B and C on `0A`). The RAM hold in L is a test device.
In the build, part 2 should become a gate in the gain function
`0x060807AC` (skip positive deltas when `+0xD2` ≠ 0) plus the Training
refill `0x06076540`–`0x060765B0`, or a `+0xD2` test in `0x06080680`.
Neither is tested. With the meter always 0, every overlay's ≥ `0x30` gate
fails, as L shows.

**Slot `+0x0D2` itself:** it is set at round start
by `PLAYER.Z` `0x060763C8` from the 32-byte per-ID table
`0x06097248[+0xA2]` (`PLAYER.Z` file offset `0x21648`; `01` for `15 16 18
19 1A 1B 1C 1F`, `00` for `1E`). It removes the **super gauge**: the
gauge frame at round start (`0x060256D0`/`DE`), the per-frame gauge
update (`0x06025BB4` P1, `0x06025FDE` P2), the per-side HUD routine
(`0x06024E46`/`60`), and probably the MAX cue (`0x06080840`). Its other
readers are `0x06079EEC`, `0x0607B488`, `0x0607B5D0`, `0x0607F0E6` and
`0x0607F452` (all `PLAYER.Z`, effects not identified).

H1 is only partly true:

- **Gauge:** a matched poke (`+0xD2 = 01` right after the stock writer)
  gives `0A` exactly `18`'s HUD, with no gauge. A poke at the live round
  is too late: the frame is already drawn, and only the updates stop.
- **Meter gain:** `+0xD2` does not stop it, and **`18` gains meter too**:
  its `+0xBE` rose `0x30` → `0x90` through the hits with the same writers
  as `0A`. Training also refills to `0x30`. So the brief's "`+0xBF` stays
  `00`" cannot be met by any fighter in Training, `18` included.
- **Supers and custom combos:** `+0xD2` does not stop them (`0A` with the
  matched poke did both, and both used meter). `18` has neither because
  `PL180.Z` contains no meter-gated move code: it never checks `+0xBE` and
  never calls the `PLAYER.Z` super or custom-combo entries `0x06080680`
  and `0x06080704`.

**Hook points for CAM-015 (classic Cammy):**

- **Gauge:** the writer `PLAYER.Z` `0x060763C8`, or the table entry
  `0x06097248[ID]` if she gets her own ID. If she stays `1E` with a flag,
  the writer must test that flag.
- **Meter gain:** the entry of `0x060807AC` (one function for hits,
  attacks, specials and the spend), plus Training's refill
  `0x06076540`–`0x060765B0`. Round setup `0x0601E91C`/`0x06021C54` should
  be checked for a non-zero start value outside Training.
- **Supers and custom combo, if the meter is not zeroed:** the shared
  start `0x06080680` (and `0x06080704` for the custom combo), or
  `PL1E0.Z`'s gates `0x060A34DC`, `0x060A3536` and `0x060A31EC`.

All of these are `PLAYER.Z`/overlay code on the disc, not `0.BIN`.

### Open questions

- What the `PLAYER.Z` readers `0x06079EEC`, `0x0607B488`, `0x0607B5D0`,
  `0x0607F0E6` and `0x0607F452` gate.
- What the round and match setup writers `0x0601E91C` and `0x06021C54`
  write outside Training, and whether Arcade starts the meter above 0.
- Whether gating `0x060807AC` on `+0xD2` (the proposed build hook) has
  side effects on P2 or on the CPU.
- Why `PL1F0.Z` has `+0xD2 = 1` with Alpha-style meter code.
- `0x060191AE(side, 42)` as the MAX cue (sound was muted).
- Arcade, Versus, P2 side, 4 MiB and hardware were not run.

### Evidence (`local/evidence/EXP-0047/` unless the path says otherwise)

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `task2-A-0A/probe.log` | 11879 | `785ad7dc9ac7203b39f3dd27371dbbabb2b6073de4a9bff752692e7870ece063` |
| `task2-B-0A-d2live/probe.log` | 13516 | `c04290c9430c75ae04eaa50678d716b6f9d8891ec99f3d40d9716b15b7f150f7` |
| `task2-C-0A-d2init/probe.log` | 13664 | `73a53657477ae7ddebb4a4582d8290e35df855b4da64a4dfe6641e9974012abd` |
| `task2-D-18/probe.log` | 12086 | `edfb2a9d86fded2130c24af69f14874a0ee6723d319ac95e8bf274ef9606352b` |
| `task2-E-0A-039/probe.log` | 12950 | `fcf61e68261fd993925af610fc42a004ad8a2c6c7c99712e9bb2cc6a04359022` |
| `task2-F-0A-03A/probe.log` | 12950 | `c0e439de02f6866eae46cae2231ff8f7bc5a56ab5bdda2b235a141591796da44` |
| `task2-G-0A-077/probe.log` | 1603 | `459597d104c3ddd749b4d55d992cd6396ccd2b12266daf4610f4a96752865cff` |
| `task2-H-0A-07D/probe.log` | 12950 | `a203d962004a486ccb509588a7282a22e9f20490c955ef4c79a4a702d0cf2014` |
| `task2-I-0A-pcs/probe.log` | 13337 | `10c6bf2d29b4d0f6c2fab1f736a27c20cb13e614f75da9a8fb546ebc9f852b15` |
| `task2-J-18-pcs/probe.log` | 13138 | `94d106a61a78628171f21097a2c670596ed62fd9727304b4bbc22d092c4d1887` |
| `task2-cc-explore/probe.log` | 14782 | `e9d680cd156439cec79a5b778c3e2410951dcad24ec1daf0a1ef66cfbb029215` |
| `task2-K-1E/probe.log` | 30733 | `a31f43e74947c0e54ceebbd64ecec3d1417109281ebd41579903faec4bd8238b` |
| `task2-L-1E-nometer/probe.log` | 28578 | `b11b07fbfc67da876bb4b5d1f4ba5f3375e16b08cc1cd5076b27605f2fea0482` |
| `task2-move-explore/probe.log` | 12784 | `41a057e41cde70b8f5285580b5ca12982e6967c771ae1e438c2a14a9145ace4c` |
| `task2-shots.sha256` (every Task 2 screenshot) | 440149 | `bf8829b75e60d701fdafae5f4893e57b2c53fe7e50c92ea939550e17001ac979` |
| `task2-K-1E/1E-meter.png` (gauge) | | `0c8fa1026a8aa43b2e719011e4477c09fa55afc00b2fb2de8021d48c2bb7e395` |
| `task2-L-1E-nometer/1E-nometer-meter.png` (no gauge) | | `eb86354fe85b747899611496fad6dc1effc9357c2cb4fb21039261e4657ed6c9` |
| `task2-K-1E/1E-sds-f12.png` (super) | | `77ad754020218a251f24c5ca6dc928d2fde18e5f41dcc2490f1fbc9f075bca8e` |
| `task2-L-1E-nometer/1E-nometer-sds-f12.png` (no super) | | `5562c4eb719fe443c628a2fb84fe5d90761036f6b835929c79443d301a156b0d` |
| `task2-K-1E/1E-cc-f12.png` (custom combo) | | `db0b32fc646c6ad5cab955356a03376d4c0b65dddd65bb2bc54c5ed7d5538d79` |
| `task2-L-1E-nometer/1E-nometer-cc-f12.png` (none) | | `c4cf233d77a8783f425e060a369eae917841114fc3acd3e1de38d7f92400fd10` |
| `task2-K-1E/1E-spiral-f12.png` / `-spike-f12.png` | | `19d53122…a5dd` / `f8cb4686…8331` |
| `task2-L-1E-nometer/1E-nometer-spiral-f12.png` / `-spike-f12.png` | | `04ac1b40…999b` / `b5b0d1f9…0397` |
| `task2-A-0A/0A-meter.png` (gauge, MAX 3) | | `08b186794988d8dc27a8b5c9aaadd8351c5029785e01d5b8bb89d89fbc74a626` |
| `task2-B-0A-d2live/0A-d2live-meter.png` (frame, frozen bar) | | `d98941469e2b0c816e0db1c8edeb498ba6b104c08dd52f432d9337f5287a5cdd` |
| `task2-C-0A-d2init/0A-d2init-meter.png` (no gauge) | | `8a17f2e8c3e296115c6e6caf1f6b6ba8e5911d7d36b53f1f5ffb5fa6cafdac4a` |
| `task2-D-18/18-meter.png` (no gauge) | | `aca1198c35a823b11d25e3988084524a1f9c3a88784fb123ed37f81b72ee5f06` |
| `task2-C-0A-d2init/0A-d2init-super-f12.png` (super, no gauge) | | `d977349f15904095c6659920773e0c73462746d74da74fa891ebb8111691b045` |
| `task2-C-0A-d2init/0A-d2init-cc-f12.png` (custom combo, no gauge) | | `e5c69d2fadc4bd10311b08c787a60118eb0b5681ddd13067a6dcf766b8383249` |
| `task2-D-18/18-super-f12.png` | | `e364bcc6ad83a11fbb68385eb0e8b1d2d36a1da4c6b1e8eb7059f9aa46c72183` |

`task2-first/` keeps the first runs (the script before `--onhit`,
`--custom` and the P2-state hit count: `task2-0A-control`, `task2-0A-d2`,
`task2-0A-d2-init`, `task2-18-ref`; then A–D with the X+Y+A custom combo
input, which never activated). Their findings equal A–D. It also keeps
the first Cammy runs (`*-badinput`: special inputs that gave standing
kicks; `*-noisy`: the same as K/L but with one log line per on-hit write).

### Reproduction

```sh
E=$PWD/local/evidence/EXP-0047
DEF="$PWD/build/EXP-0045/image/Street Fighter Collection (USA) (Disc 2).cue"
# one run: RUN=$E/DIR; mkdir -p $RUN; cp $E/checkpoints/task2-bison-cell-default.mc0 $RUN/
#   bash research/experiments/EXP-0028/launch.sh $RUN "$DEF" & sleep 4
#   ./invenv.sh python -B research/experiments/EXP-0047/meter_probe.py $RUN LABEL \
#     task2-bison-cell-default PRESSES [ARGS] > $RUN/probe.log
#   kill "$(cat $RUN/mednafen.pid)" "$(cat $RUN/fifo-holder.pid)"
# DIR              LABEL      PRESSES ARGS
# task2-A-0A        0A         0
# task2-B-0A-d2live 0A-d2live  0  --poke 0604F656=01
# task2-C-0A-d2init 0A-d2init  0  --onhit 060763CA:0604F656=01
# task2-D-18        18         1
# task2-E-0A-039    0A-039     0  --poke 0604F5BD=03
# task2-F-0A-03A    0A-03A     0  --poke 0604F5BE=80
# task2-G-0A-077    0A-077     0  --poke 0604F5FB=02
# task2-H-0A-07D    0A-07D     0  --poke 0604F601=20
# task2-I-0A-pcs    0A-pcs     0  --pc 06080680 --pc 06080704 --pc 060A35A8 --pc 060A3408 \
#                                 --pc 060A341A --pc 060A342C --pc 060A3A68 --pc 060A3ACC
# task2-J-18-pcs    18-pcs     1  --pc 06080680 --pc 06080704
# task2-cc-explore  0Acc       0  --hits 0 --custom x+y+a --custom x+a+b --custom y+z+c \
#                                 --custom l --custom r --custom l+r
# task2-move-explore 1Emv      2  --hits 0 --move "sa1=down:4,down+toward:4,toward:4,toward+b:4" \
#     --move "sa2=down:2,down+toward:2,toward+b:4" --move "cs1=toward:4,down:4,down+toward:4,down+toward+b:4" \
#     --move "cs2=toward:2,down:2,down+toward+b:4" --custom y+z+c
# COMMON=(--move "spiral=down:4,down+toward:4,toward:4,toward+b:4"
#   --move "spike=toward:4,down:4,down+toward:4,down+toward+b:4"
#   --move "sds=down:4,down+toward:4,toward:4,down:4,down+toward:4,toward+b:4"
#   --pc 060A31EC --pc 060A34DC --pc 060A3536 --pc 06080680 --pc 06080704 --pc 060807AC
#   --read 0604F642-0604F643)
# task2-K-1E         1E         2  "${COMMON[@]}"
# task2-L-1E-nometer 1E-nometer 2  "${COMMON[@]}" --onhit 060763CA:0604F656=01 \
#                                  --onhit 06024E40:0604F642=0000

# static: +0xD2 literal loads (BASE set to each file's load address)
F=build/EXP-0045/image-files
for spec in "0.BIN 0x06008000" "PLAYER.Z 0x06075C00" "PL180.Z 0x060A2C00" "PL0A0.Z 0x060A2C00"; do
  set -- $spec   # bash
  python3 -I -c "
import importlib.util, sys
s = importlib.util.spec_from_file_location('s', 'research/experiments/EXP-0044/scan_e4.py')
m = importlib.util.module_from_spec(s); s.loader.exec_module(m); m.BASE = int('$2', 16)
sys.argv = ['scan_e4', '$F/$1', '--offset', '0xD2', '--context', '8']; m.main()"
done
python3 -I ../night_warriors_deluxe/tools/sh2/disasm.py $F/PLAYER.Z --base 0x06075C00 \
  --start 0x060763A0 --end 0x06076470
# overlay survey: the same BASE override (0x060A2C00) with m.scan(data, 0xBE) and
# m.scan(data, 0xBF) on each PLxx0.Z, plus counts of the 4-byte literals
# 06080704 and 06080680, and PLAYER.Z bytes 0x21648..0x21667 for the table.
```

## Part 3 — Cammy's fight palette and green candidates (CAM-014 Task 3)

Status: candidates ready. `GREEN` is G2, which Colin chose (2026-12-08).

### Question

Where does Cammy's (fighter `1E`) in-fight palette come from, and how does
the confirm button pick a colour variant? Which colour words give her a
green leotard (the SSFII look) without changing the skin, hair, gauntlets
and outline?

### Setup

- Image: the CAM-014 default image,
  `build/EXP-0045/image/Street Fighter Collection (USA) (Disc 2).cue`
  (Track 1 `b39f1bc2…4853`), cold boot, empty save, no cartridge.
  Extracted files: `build/EXP-0045/image-files/`.
- Emulator: Mednafen 1.32.1 agent build
  (`../cyberbots_saturn_en_translation/vendor/mednafen/build-agent/src/mednafen`,
  SHA-256 `2fc3d547…aeaaf`), started by EXP-0028 `launch.sh` (muted,
  `-sound.volume 0`, dummy video). Run directory:
  `local/evidence/EXP-0047/task3-run/`.
- New tools: [palette.py](palette.py) (RGB555 helpers, recolour, swatch PNGs,
  byte search) and [palette_live.py](palette_live.py) (the Training leg and
  the pokes). Tests: `tests/unit/test_exp0047_palette.py`.
- Reused tool, read-only import, unchanged: Night Warriors Deluxe
  `tools/memory/mcs_extract.py` at revision `df59cc9` (MIT; SHA-256
  `a8275bb7…7569`). It parses Mednafen save states. `palette_live.py`
  reads section `VDP2`, variable `CRAM` (4,096 bytes, `uint16` elements,
  stored little-endian on this host) and swaps the words to Saturn order.

#### Why colour RAM comes from save states

The agent build has no colour RAM space. `spaces` lists `physical`,
`workraml`, `workramh`, `scspram`, `scspmprog`, `scsptemp`, `scspmems`,
`dspprog`, `backup`, `vdp1vram`, `vdp1fb0`, `vdp1fb1` and `vdp2vram`. The
`physical` space reads 0x05F00000 (and 0x25F00000, 0x05E00000,
0x05C00000, even 0x06004000) as zeros in a live round, so it is not usable.

Validation of the save-state path, at one paused moment (`x-live.mc0`
loaded, halted): the agent's `workramh` (1 MiB) and `vdp2vram` (512 KiB)
reads equal the same regions extracted from that state file (both `True`).
The CRAM words were then checked against the screen: every changed pixel
between the stock control and each candidate screenshot is one of the five
poked colours, and the 8-bit pixel values equal the 5-bit levels shifted
left 3 (for example `FB0C` = (12, 24, 30) shows as (96, 192, 240)).
`CRAM_Mode` in the state is 1 (2,048 RGB555 colours).

Limitation: the CRAM region itself was not validated against a direct dump
of the same paused moment, because this build has no debugger space that
can read colour RAM. Only the parser was validated directly, on `workramh`
and `vdp2vram`. The CRAM words rest on indirect evidence: the screenshot
pixels match them, and the five live banks equal the `PL1E0.Z` set bytes
exactly (see FIGHT_PALETTE). This does not meet the AGENTS.md
save-state rule in full. A stock Mednafen debugger CRAM view, or an agent
build with a CRAM space, would close the gap.

### Checkpoint (default image)

```sh
R=$PWD/local/evidence/EXP-0047/task3-run
DEF="$PWD/build/EXP-0045/image/Street Fighter Collection (USA) (Disc 2).cue"
mkdir -p $R; bash research/experiments/EXP-0028/launch.sh $R "$DEF"; sleep 3
cp local/evidence/EXP-0046/default-p1/roster-training.mc0 $R/   # default-image Training roster
./invenv.sh python -B research/experiments/EXP-0028/pads.py $R ck "load roster-training" \
  "idle 2" "cell 0a" "idle 30" "read 0604F626 1" "save task3-bison-cell-default" snap \
  | tee $R/checkpoint.log
cp $R/task3-bison-cell-default.mc0 local/evidence/EXP-0047/checkpoints/
```

`read 0604F626` printed `0a` (M. Bison's cell). Two Start presses from this
state gave fighter `1e` in every leg below.

### Commands

```sh
L="./invenv.sh python -B research/experiments/EXP-0047/palette_live.py"
for b in x a b c y z; do $L live $R $b task3-bison-cell-default $b > $R/live-$b.log; done
$L live $R at6 task3-bison-cell-default a > $R/live-at6.log          # trace leg (final script)
bash -c 'P="./invenv.sh python -B research/experiments/EXP-0047/palette_live.py poke $R"
$P stock x-live
$P g1-kick x-live 8=BBD2 9=9B0E A=9A8A B=9206 C=8942
$P g2-classic x-live 8=AB08 9=A286 A=9A04 B=9182 C=8900
$P g3-forest x-live 8=A266 9=9A04 A=9183 B=8D21 C=84C0'           # logs: $R/poke-*.log
S="./invenv.sh python -B research/experiments/EXP-0047/palette.py swatch"
$S build/EXP-0047/task3-cram-stock.bin E00 16 local/evidence/EXP-0047/green-g2-classic-swatch.png \
  8=AB08 9=A286 A=9A04 B=9182 C=8900                                  # and likewise for the others
./invenv.sh python -B research/experiments/EXP-0047/palette.py find \
  build/EXP-0047/task3-cram-x.bin E02 30 build/EXP-0045/image-files/{0.BIN,PL1E_CHA.BIN,PL1E0.SET,PL1E0.Z,PL1E1.Z}
# -> 0.BIN, PL1E_CHA.BIN, PL1E0.SET: none; PL1E0.Z and PL1E1.Z: 0x5B2E 0x5CCE
kill "$(cat $R/mednafen.pid)" "$(cat $R/fifo-holder.pid)"
```

The `live` legs ran before the trace options were added (the first six
legs also tried a `physical` CRAM read, which returned zeros; their CRAM
files were then rewritten from the saved states). The `xt`, `at`, `at2`
to `at5` legs are the trace iterations; `at6` is the final script.

### Results

#### FIGHT_PALETTE

P1 Cammy's body palette is colour RAM bank `0x700` (CRAM bytes
`0xE00`–`0xE1F`, 16 colours), part of a 5-bank block `0xE00`–`0xE9F`
(colours `0x700`–`0x74F`). The source is `PL1E0.Z`, loaded at
`0x060A2C00`:

| Variant | `PL1E0.Z` offset | RAM | Size | Banks |
| --- | --- | --- | --- | --- |
| 0 (punch) | `0x5B2C` | `0x060A872C` | `0xA0` | blue body, effects, red body, effects, effects |
| 1 (kick) | `0x5C8C` | `0x060A888C` | `0xA0` | green body, effects, blue body, effects, effects |

In every leg all five live CRAM banks equal the selected set byte for byte
(set 0 for X, Y, Z; set 1 for A, B, C). Set 1 starts `0x160` bytes after
set 0. Banks 3 and 4 are identical in both sets. `PL1E1.Z` holds the same
`0x2C0` bytes at the same offsets. The default image's `PL1E0.Z` differs
from stock (`build/EXP-0041/files/PL1E0.Z`, 83,803 bytes,
SHA-256 `276e5a2ecb17671686f61266cf309f0207cf12d68e5236bc64e23eced378b474`) only at `0x531C`–`0x5363` (the win quotes), so these palettes
are stock data. The 15-word body bank (colours 1–15) is not in `0.BIN`,
`PL1E_CHA.BIN` or `PL1E0.SET`.

Body bank `0x700`, variant 0, with the parts seen on screen:

| Index | Word | RGB555 | Part |
| --- | --- | --- | --- |
| 0 | `B20C` | (12, 16, 12) | transparent |
| 1 | `8842` | (2, 2, 2) | outline |
| 2–7 | `D35E C2DE B25C A198 9110 808A` | | skin and boots ramp |
| 8–C | `FB0C E28C CA08 B184 A100` | (12,24,30) … (0,8,8) | leotard, beret, leg marks |
| D | `815E` | (30, 10, 0) | gauntlets |
| E–F | `DBDE 83DE` | | hair |

The game keeps a CRAM shadow at `0x06053C0C` (P1 bank `0x06054A0C`) and an
upload flag at `0x06053C06`. Other RAM copies of the bank:
`0x06063DA4` (the restore copy, written by `0x0602A4DE`, read by
`0x0602A51A`), `0x0609F2A4`, `0x06055A0C` and `0x06055E0C`.

The ID ≥ `0x18` table (`0x060437A0 + [0x0604F1AC + 2*ID]`, Cammy
`0x06043DA0`/`0x06043E00`) is **not** the fight palette. Its 96-byte blocks
are not in any live CRAM dump. The code at `0x0602ABD8` copies that block
(plus `0x60 * [slot+0xCC]`) to the shadow at bank `+0x40` during round
setup. That is the portrait path EXP-0025 found.

#### VARIANT

Slot byte `+0xCC` (P1 `0x0604F650`) holds the variant: 0 after an X, Y or
Z confirm, 1 after A, B or C (all six legs; three byte-identical
screenshots per group). Variant 0 is the blue leotard, variant 1 is the
stock green leotard (`a-live.png`). There are two variants, not six.

The overlay entry (`0x060A2C2E`–`0x060A2C58`), when `slot+0xC5` is set,
passes `0x060A872C` to the loader `0x0608168E`. It passes `0x060A888C`
and sets `+0xCC` to 1 when the opponent is the same fighter with variant
0 (the mirror rule). That loader was not called in a Training round. The
routine that copies the body banks at round start was not found: no CPU
write to `0x06054A1C` or `0x26054A1C` and no `0x06037E34` copy from the
sets was logged. The fight later reloads banks 3–4 from
`[0x0600C060] + 0x60` (`0x060284CE`, `0x0601F880`). `[0x0600C060]` is
`0x060A872C` for both variants.

#### Green candidates (RAM pokes)

Each poke restores `x-live.mc0` (variant 0, live Training round, P1
idle; session frame 2454 when saved) and writes the shadow words, then
sets the upload flag (old value `01`). Indices 8–C change. The outline
(1), skin and boots (2–7), gauntlets (D) and hair (E–F) stay stock. The
CRAM diff against the unpoked control is exactly colours `0x708`–`0x70C`
for every candidate, and the poke is still there 120 frames later.

| Address | Old | G1 kick | G2 classic | G3 forest | Purpose |
| --- | --- | --- | --- | --- | --- |
| `0x06054A1C` [8] | `FB0C` | `BBD2` | `AB08` | `A266` | leotard highlight |
| `0x06054A1E` [9] | `E28C` | `9B0E` | `A286` | `9A04` | leotard light |
| `0x06054A20` [A] | `CA08` | `9A8A` | `9A04` | `9183` | leotard mid |
| `0x06054A22` [B] | `B184` | `9206` | `9182` | `8D21` | leotard shade |
| `0x06054A24` [C] | `A100` | `8942` | `8900` | `84C0` | leotard dark |
| `0x06053C06` | `01` | `01` | `01` | `01` | upload flag |

- G1 kick: the body words of Cammy's own variant 1 (`PL1E0.Z` `0x5C9C`),
  bright lime. Variant 1 also changes index 7 (`808A`→`800A`) and D
  (`815E`→`80DE`); G1 keeps those stock.
- G2 classic: mid green, (8,24,10) (6,20,8) (4,16,6) (2,12,4) (0,8,2).
- G3 forest: dark green, (6,19,8) (4,16,6) (3,12,4) (1,9,3) (0,6,1).

G2 and G3 are new ramps chosen here. No palette data from another game
was used.

Evidence in `local/evidence/EXP-0047/`: `green-stock.png` (unpoked
control at the same moment), `green-g1-kick.png`, `green-g2-classic.png`,
`green-g3-forest.png`, their `-zoom.png` (3×) and `-swatch.png` (bank
`0x700`, white bar under changed colours, words in `-swatch.txt`), and
`green-sheet.png` (stock, G1, G2, G3 side by side).

GREEN: Colin chose G2 (2026-12-08).

### Limits

- CRAM is validated only indirectly: screenshot pixels and byte equality
  with `PL1E0.Z`. There was no direct dump of the same paused moment (see
  Setup).
- Indices 8–C also colour the beret and the leg markings, so the beret
  turns green with the leotard. A red SSFII beret needs a sprite change,
  not a palette change.
- The HUD face at the top of the screen uses bank `0x700` too and turns
  green.
- These are shadow pokes. A disc change would edit `PL1E0.Z` and
  `PL1E1.Z` at `0x5B3C` (set 0, indices 8–C) and maybe `0x5CDC`
  (set 1's copy of the blue body). Variant 1 is already green.
- Only P1, Training, the BIRTHDAY stage and idle frames were checked.
  P2, mirror matches, supers and hit effects were not.

### Hashes

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `build/EXP-0045/image-files/0.BIN` | 291368 | `6e7889b54688b5a19e47fe289c4c99f69fb19f6a677a15489522b613e77a6c95` |
| `build/EXP-0045/image-files/PLAYER.Z` | 169632 | `0c66d56cfb78f3ba7949cbbd14bfe68f8c3b5118727700fc5d2c3ce0ee88e197` |
| `build/EXP-0045/image-files/PL1E0.Z` | 83803 | `f8ce5abfb427e40cabacde861c6723b21a7524e07274d9957cb5e482b812203c` |
| `build/EXP-0045/image-files/PL1E1.Z` | 83803 | `8d0628024cdb529a0939b3f2541199e1c419403271414dfc78ed97b12ab49b1a` |
| `build/EXP-0045/image-files/PL1E_CHA.BIN` | 404000 | `26e375f4dab56c4601794c760a56f3671deb30bdde5f74afe4719db676a0c56f` |
| `build/EXP-0045/image-files/PL1E0.SET` | 92160 | `c822ef630c2f61f2956e3f442e6db13569e603a09c9922cd576060ae1a9064c4` |
| `local/evidence/EXP-0046/default-p1/roster-training.mc0` | 2002267 | `cc81d68efd515c28e32ae2082dec615f7a1f8edbe26b42ab047acf61636d784a` |
| `checkpoints/task3-bison-cell-default.mc0` | 2031760 | `696f5e1f0087ddd0c970b9a4994dbd8dbe2d3ea3622277e3d208d18594d84b4d` |
| `task3-run/checkpoint.log` | 790 | `5bd6619fb285590a83673e672bf23a30e0d947f8cae043bcd96b83b5bbda129f` |
| `task3-run/x-live.mc0` | 2400547 | `59f2f12df97ae8d5b3a48256c1004f085cb0126d914164039a6852f0d293fa98` |
| `task3-run/a-live.mc0` | 2400569 | `1c8bd3f6339d8f167c2fd1bb491a3287a825dd3b4ce0945a605abe1f7fdcd09b` |
| `task3-run/x-live.png` (= y, z) | 31834 | `deb25aa54d2870f5c90208d4773b1f4656522ed81031d5be065e1b49a88e910f` |
| `task3-run/a-live.png` (= b, c) | 31832 | `d0ebf990f8d3c4df858bbcbc7e291d0322feca9b64776049e7beda8f61aeba1a` |
| `task3-run/live-at6.log` | 1138 | `8a8d1ee10b3bd86404a705e08cb56a70968bcb8d42d4b0a4ffec9422b192d295` |
| `task3-run/poke-stock.log` | 448 | `71578cd858d6d3e2b582cca1b63fa2d8dafaf6e1c22db84b768b8166efcb7590` |
| `task3-run/poke-g1-kick.log` | 684 | `6bcb7d8d57f77ea2b2caea738d1018128a98b9aab947eabb84b694e959fb62db` |
| `task3-run/poke-g2-classic.log` | 708 | `aa10c234983f82e0af36469d04d3c30143fb168a3edab12778041023d802d46c` |
| `task3-run/poke-g3-forest.log` | 700 | `11c2c5a8c17edd6939f487e1e8ab887965544132df382b2df01daa307dd0c256` |
| `green-stock.png` | 31869 | `d9eb660b6738d4df04b61d4cc71c3f891db22faba4ea6d041f4dde05fc9bbd26` |
| `green-g1-kick.png` | 31878 | `f395659456e439c016b8d5c57557bf29e83b4c6f12d47b2c69a4cfd25322a4a7` |
| `green-g2-classic.png` | 31877 | `8efdca5204ad3422d38257894a16896b84adb5815287adbd8bfad4d28d6a5d3c` |
| `green-g3-forest.png` | 31887 | `f48277a5f22a1441696634c5509d55fb243e4c0d463929cb4976da2c4a442554` |
| `green-sheet.png` | 18663 | `7f263491f733704fb9fd147941f297ef7eb945b13ab26979ee46cc6bbe213d4b` |
| `build/EXP-0047/task3-cram-stock.bin` | 4096 | `4049d69dac164d78d482d6a63fa57367c2e41cbb8ea7451317c68023088f4188` |

Paths without a directory are under `local/evidence/EXP-0047/`. The other
live states, logs, swatches and zooms are in the same directories.

#### GREEN (Colin's choice, 2026-12-08)

Colin chose **G2 classic** (mid green; RGB555 levels (8,24,10) (6,20,8)
(4,16,6) (2,12,4) (0,8,2) on body indices 8–C; the words are in the G2
column of the poke table above). The beret stays on indices 8–C, so it is
green too. Colin asked for a red beret as a later task (CAM-016 in
`TASKS.md`).

## Part 4 — Design (CAM-014 Task 4)

Status: design ready (superseded: Colin settled both calls on 2026-12-08;
Versus is Part 4b). Originally, Versus (H1d) and the plan's "meter poked to
`0x90`" check needed Colin's call (see Consequences). Colin's calls (2026-12-08, Part 5): H1d is
dropped (Versus never loads `SELECT.Z`, so it could not act there), and
the `0x90` clause is replaced by "meter stays 0, no super, custom combo
or Alpha Counter". No image or disc byte is
changed. The emulator checks below use RAM pokes only where a design point
needed them; each is recorded under "Design-point checks".

### The design in one table

| Item | Ruling |
| --- | --- |
| Selection | `CARRY` is none, so Bison's grid bytes in Cammy's table `0x06082978` become `0A 18 1E 9E 0A 18`. `MARK` = `9E` (bit 7 set; no fighter ID or stock grid byte uses it). The chooser `0x06068F9A` returns `1E` for `9E` and writes the mark. |
| Mark byte | slot `+0x11F`: P1 `0x0604F6A3`, P2 `0x0604FAA3`. 1 = classic, 0 = anything else. |
| Mark set and clear | Every chooser call (each Start press and each cursor move on the roster, both handler copies) writes the mark of the side whose handler runs: 1 if the grid byte is `9E`, else 0. The same call gives `+0xA2`, so Alpha Cammy, any other fighter and the random cells leave 0. Mode entry zeroes both whole slots (`0x0601BB46` → `0x0601BF2E`). Every round init keeps the mark only if that side's `+0xA2` is `1E` (mark = mark AND (ID = `1E`), stored back), so any non-Cammy round on a side clears its mark. |
| `NO_METER` | The round init stores `+0xD2` = 2 (in place of the table's `00`) when `+0xA2` = `1E` and the mark is 1. Every `+0xD2` reader tests zero / non-zero, so 2 hides the gauge like 1. The gain function `0x060807AC` and the Training refill skip a slot whose `+0xD2` is 2, so `+0xBE` stays 0 (the round and match setup writers `0x0601E91C` and `0x06021C54` store `r13`, which is 0 from `0x0601E84A` / `0x06021C1A`; static). |
| `GREEN` | Same condition: the round init writes G2 (`AB08 A286 9A04 9182 8900`) to the side's save-buffer colours 8–C (P1 `0x0609F2B2`, P2 `+0x60`) just before the stock buffer-to-shadow copy `0x0607CFB4`, which copies them to the CRAM shadow and sets the upload flag. Every round repeats it. |
| Space | `SELECT.Z`: 30 bytes `0x06068FF0..0x0606900D` (22 unreachable `nop`s plus the 8-byte tail that moves into the hook). `PLAYER.Z` has no free bytes, so the Training refill `0x06076522..0x060765B1` (144 bytes) is rewritten with the same rule in 68 bytes; the 76 bytes it frees (`0x06076526..0x06076571`) hold the round-init code. `0.BIN`: 32 `FF` bytes `0x0600BBA0..0x0600BBBF` (EXP-0027 "unclaimed") hold the gain code. `SELECT.Z` ownership: H1b and H1c sit inside the cammy component's span (see Hooks), so they are applied there, after `build_unlock`. |
| Bytes | Rewritten (stock bytes replaced, counting unchanged ones inside a block): 251 (253 with the dropped H1d) — `SELECT.Z` 41 (43), `PLAYER.Z` 178, `0.BIN` 32. Bytes that differ from stock: 227 (229 with the dropped H1d) — `SELECT.Z` 34 (36), `PLAYER.Z` 161, `0.BIN` 32. |

### Hooks

SELECT.Z ownership (CAM-015): the stock bytes of H1b and H1c below are the
default image's (EXP-0029), not SRC-001's. The cammy component (EXP-0025 +
EXP-0029 `build_unlock`) already changes `SELECT.Z` `0x06068FCE..0x06069005`
(EXP-0027 README gives `0x06068FD2..9005`), and `build_combined.merge` raises
`Conflict` when a second component changes those bytes. So H1b and H1c
must be applied inside the cammy component, after `build_unlock`.

`design_hooks.py` assembles every hook with the Night Warriors Deluxe
assembler (`../night_warriors_deluxe/tools/sh2/asm.py`, revision
`876cd71`, MIT, read-only import, unchanged), checks the stock or free
bytes at each target and the stock pool literals the new code reads, and
prints the bytes and a disassembly. File offsets are from the load
addresses (`SELECT.Z` `0x06066000`, `PLAYER.Z` `0x06075C00`, `0.BIN`
`0x06008000`).

| Hook | File | Address (file offset) | Stock | New | Rewritten / differ | Code lives |
| --- | --- | --- | --- | --- | ---: | --- |
| H1a grid bytes | `SELECT.Z` | `060829C5` (`1C9C5`), `060829D9` (`1C9D9`), `060829ED` (`1C9ED`) | `0A`, `18`, `1E` | `9E`, `0A`, `18` | 3 / 3 | data |
| H1b chooser branches | `SELECT.Z` | `06068FE8` (`2FE8`) | `A00D 0009 A00B 6543` | `A002 0009 A000 6543` | 8 / 2 | in place |
| H1c chooser join | `SELECT.Z` | `06068FF0` (`2FF0`) | 11 × `0009`, `606C 005C 000B 6EF6` | listing below | 30 / 29 | in place (free `nop`s) |
| H1d Versus (optional; DROPPED, superseded: Part 4b / Colin 2026-12-08) | `SELECT.Z` | `06068FE4` (`2FE4`) | `8B02` | `0009` | 2 / 2 | in place |
| H2 round-init hook | `PLAYER.Z` | `060763B4` (`7B4`) | `D235 420B 64E3 64E3 904F 034C D033 633C 023C 904B 0424` | `9053 03EC D035 633C 023C D133 A0B1 6033 0009 0009 0009` | 22 / 22 | in place; branches to the cave at `06076526` |
| H3a gain entry | `PLAYER.Z` | `060807AC` (`ABAC`) | `2FE6 E074 6E43 00EC 2008 8B4E` | `2FE6 D001 402B 6E43 0600 BBA0` | 12 / 10 | in place; jumps to `0600BBA0` |
| H3b gain cave | `0.BIN` | `0600BBA0` (`3BA0`) | 32 × `FF` | `E074 01EC 2118 D204 8B04 705E 00EC 8802 8900 D202 422B 0009 0608 0856 0608 07B8` | 32 / 32 | free run |
| H4 refill + round-init cave | `PLAYER.Z` | `06076522` (`922`) | the three refill blocks | listing below | 144 / 129 | in place |

H1 (chooser; `r5` = table, `r6` = grid offset; both table branches now
meet here; the stock literal `0x06069018` = `0x06053974` gives the slot
the caller stores `+0xA2` into):

```text
06068FF0 606C extu.b r6,r0
06068FF2 005C mov.b  @(r0,r5),r0     ; grid byte (stock)
06068FF4 D108 mov.l  @(06069018),r1  ; 0x06053974
06068FF6 6112 mov.l  @r1,r1          ; current slot
06068FF8 889E cmp/eq #0x9E,r0
06068FFA 0229 movt   r2              ; mark = (byte == 9E)
06068FFC 8B00 bf     06069000
06068FFE E01E mov    #0x1E,r0        ; 9E -> 1E
06069000 9303 mov.w  @(0606900A),r3  ; 0x011F
06069002 313C add    r3,r1
06069004 2120 mov.b  r2,@r1          ; slot+0x11F = mark
06069006 000B rts
06069008 6EF6 mov.l  @r15+,r14       ; stock
0606900A 011F .word  0x011F
0606900C 0009 nop                    ; pad to the stock pool at 0606900E
```

H2 (in place; `r14` = slot) and the round-init cave in H4:

```text
060763B4 9053 mov.w  @(0607645E),r0  ; 0xA2 (stock pool)
060763B6 03EC mov.b  @(r0,r14),r3    ; ID
060763B8 D035 mov.l  @(06076490),r0  ; 0x06097248 (+0xD2 per ID)
060763BA 633C extu.b r3,r3
060763BC 023C mov.b  @(r0,r3),r2     ; stock +0xD2 value
060763BE D133 mov.l  @(0607648C),r1  ; 0x0607CFB4 (stock call)
060763C0 A0B1 bra    06076526
060763C2 6033 mov    r3,r0
060763C4..C9  nop x3 (not reached)

06076526 881E cmp/eq #0x1E,r0
06076528 0629 movt   r6              ; r6 = (ID == 1E)
0607652A 9019 mov.w  @(06076560),r0  ; 0x011F
0607652C 07EC mov.b  @(r0,r14),r7    ; mark
0607652E 2769 and    r6,r7
06076530 0E74 mov.b  r7,@(r0,r14)    ; mark = mark AND (ID == 1E)
06076532 2778 tst    r7,r7
06076534 890D bt     06076552        ; not classic: stock path
06076536 9064 mov.w  @(06076602),r0  ; 0xA1 (stock pool)
06076538 00EC mov.b  @(r0,r14),r0    ; side
0607653A D50A mov.l  @(06076564),r5  ; 0x0609F2B2 (P1 buffer colour 8)
0607653C 2008 tst    r0,r0
0607653E 8D01 bt/s   06076544
06076540 E202 mov    #2,r2           ; classic +0xD2
06076542 7560 add    #0x60,r5        ; P2 buffer
06076544 C708 mova   @(06076568),r0  ; GREEN
06076546 E705 mov    #5,r7
06076548 6605 mov.w  @r0+,r6         ; loop: 5 words
0607654A 4710 dt     r7
0607654C 2561 mov.w  r6,@r5
0607654E 8FFB bf/s   06076548
06076550 7502 add    #2,r5
06076552 2F26 mov.l  r2,@-r15
06076554 410B jsr    @r1             ; 0x0607CFB4 buffer -> shadow (stock)
06076556 64E3 mov    r14,r4
06076558 62F6 mov.l  @r15+,r2
0607655A 9002 mov.w  @(06076562),r0  ; 0xD2
0607655C AF35 bra    060763CA        ; stock continuation
0607655E 0E24 mov.b  r2,@(r0,r14)    ; +0xD2 (stock store)
06076560 011F 00D2 / 06076564 0609F2B2 / 06076568 AB08 A286 9A04 9182 8900
                                     ; ends at 06076571; the refill starts at 06076572
```

H4 entry and refill (the stock rule: setting 0, 1, 2 raise `+0xBE` by 1
a frame up to `0x30`, `0x60`, `0x90`, unless `+0x15D` ≠ 0, `+6` = 8 or
`+0x80` ≠ 0; plus the new `+0xD2` = 2 skip). `r5` (= `G`, read at
`0x060765D2`) is not touched; `r1`–`r3` are set before use after
`0x060765B2`:

```text
06076522 A026 bra    06076572
06076524 6403 mov    r0,r4           ; stock: r4 = setting
06076572 E102 mov    #2,r1
06076574 3416 cmp/hi r1,r4           ; setting > 2: no refill
06076576 891C bt     060765B2
06076578 903E mov.w  @(060765F8),r0  ; 0x15D
0607657A 00EC mov.b  @(r0,r14),r0
0607657C 2008 tst    r0,r0
0607657E 8B18 bf     060765B2
06076580 84E6 mov.b  @(6,r14),r0
06076582 600C extu.b r0,r0
06076584 8808 cmp/eq #8,r0
06076586 8914 bt     060765B2
06076588 9037 mov.w  @(060765FA),r0  ; 0x80
0607658A 01EC mov.b  @(r0,r14),r1
0607658C 2118 tst    r1,r1
0607658E 8B10 bf     060765B2
06076590 7052 add    #0x52,r0        ; 0xD2
06076592 00EC mov.b  @(r0,r14),r0
06076594 8802 cmp/eq #2,r0           ; classic: no refill
06076596 890C bt     060765B2
06076598 9030 mov.w  @(060765FC),r0  ; 0xBE
0607659A 03ED mov.w  @(r0,r14),r3
0607659C 6243 mov    r4,r2
0607659E 7201 add    #1,r2
060765A0 6123 mov    r2,r1
060765A2 4200 shll   r2
060765A4 321C add    r1,r2
060765A6 4208 shll2  r2
060765A8 4208 shll2  r2              ; cap = 0x30 * (setting + 1)
060765AA 3323 cmp/ge r2,r3
060765AC 8901 bt     060765B2
060765AE 7301 add    #1,r3
060765B0 0E35 mov.w  r3,@(r0,r14)    ; falls into 060765B2 (stock)
```

H3 (gain; `r4` = slot, the entry keeps the stock `r14` push and copy; the
cave keeps the stock `+0x74` exit and adds the `+0xD2` = 2 exit. The exit
`0x06080856` is the stock `rts; mov.l @r15+,r14`; `0x060807B8` reloads
`r0` first. `r1`/`r2` are scratch at entry; the stock exits leave `r0`
with unrelated values, so the function's `r0` is not a result):

```text
060807AC 2FE6 mov.l  r14,@-r15
060807AE D001 mov.l  @(060807B4),r0  ; 0x0600BBA0
060807B0 402B jmp    @r0
060807B2 6E43 mov    r4,r14
060807B4 0600BBA0

0600BBA0 E074 mov    #0x74,r0
0600BBA2 01EC mov.b  @(r0,r14),r1    ; +0x74 (stock test)
0600BBA4 2118 tst    r1,r1
0600BBA6 D204 mov.l  @(0600BBB8),r2  ; 0x06080856 exit
0600BBA8 8B04 bf     0600BBB4
0600BBAA 705E add    #0x5E,r0        ; 0xD2
0600BBAC 00EC mov.b  @(r0,r14),r0
0600BBAE 8802 cmp/eq #2,r0
0600BBB0 8900 bt     0600BBB4
0600BBB2 D202 mov.l  @(0600BBBC),r2  ; 0x060807B8 stock body
0600BBB4 422B jmp    @r2
0600BBB6 0009 nop
0600BBB8 06080856 060807B8
```

Static checks (`design_hooks.py`; its `scan:` lines are the branch and
literal scan of `0.BIN` and every `*.Z`, including `PLAYER.Z` and
`SELECT.Z`): no branch from outside lands in
`0x06076524..0x060765B1`, `0x060807AE..0x060807B7`,
`0x060763B6..0x060763C9`, `0x06068FF0..0x0606900D` (other than the two
chooser `bra`s, which H1b retargets) or `0x0600BBA0..0x0600BBBF`. The
literal-shaped words found are data: `PLAYER.Z` `0x06077136` (a table of
`0x0607xxxx` longs from `0x06077126`, decoded as a `bsr`), `OPENING.Z`
`+0xE238` and six words in `ST04.Z` (`+0xF2C`..`+0xF88`), which are loaded
when `SELECT.Z` and `PLAYER.Z` code is not at those addresses.

### The mark byte and its proof

- Static: the word `0x011F` is not a `mov.w` literal anywhere in `0.BIN`
  or any `*.Z`, and no long literal is either slot's `+0x11F`
  (`design_hooks.py`, `scan:` lines). A one-off Task 4 scan, not kept,
  found that only `+0x106`, `+0x109`, `+0x11E` and `+0x11F` of
  `+0x80..+0x11F` are never `mov.w` literals and that no long literal
  points at either slot's `+0x80..+0x11F`. `+0x11C` is a byte field (byte loads in
  `0.BIN`); `+0x104` is a long (it covers `+0x106`).
- Emulator (run `task4-mark`, default image, no cart, P1): a write watch
  on both slots' `+0x108..+0x10B` and `+0x11C..+0x11F` from Mode Select
  through ARCADE, the roster, Cammy (two presses), match 1 against `0C`
  (two rounds won on time), match 2 against `06` (two rounds lost),
  Continue, the roster, M. Bison form `18`, and the next live round.
  The only writes: the whole-slot clear `0x0601BF3C..48` (both slots, all
  eight bytes, `00`, frames 604–605 when ARCADE is entered) and byte
  stores of `00` to `+0x11C` by `0x0601D53C` (P1) and `0x0601E3EC` (both).
  `+0x11F` is written only by the mode-entry clear.
- Why not the tail: run `task4-arcade` watched `+0x340..+0x3FF` and run
  `task4-arcade2` logged the clears. `0x0601BF72` (from `0x0601BB58`)
  zeroes `+0x120..+0x3FF` of both slots after the select (main `1.2.1.0`
  and `1.2.1.1`, before a match's first round init), one frame before the
  round init of each later round (`1.2.2.0`), at the continue and at mode
  entry, so a mark there is gone before the round
  init reads it. `+0x378`/`+0x379` (P1) are also written in the fights
  (2,686 times each) by `0x0607DD0C`/`0x0607DD40`.
- The whole-slot clear `0x0601BF2E` ran when ARCADE was chosen (main
  `0.0.0.0` → `1.0.0.0`) and not at the continue (`1.1.0.0` ran only
  `0x0601BB58`). So the mark lasts from the pick through every round and
  match of that game, and the continue's select rewrites it at its first
  press or cursor move.
- The chooser's slot: both callers store `+0xA2` through `@0x06053974`
  (`r11` in `0x060682C6`, loaded at `0x060682E2`; `r13` in the Training
  copy, loaded at `0x0606B2F4`). The chooser log in `task4-arcade` shows
  `R13` = `0x0604F584` and `R11` = `0x06053974` at all 28 calls (first
  handler, Arcade). (Its
  `[06053974]` column was read when the events were drained, later than
  the hit, and is not the call-time value; the script now labels it
  `@drain`.)

Not covered by the proof: Versus, Training, Survival, Akuma, attract,
endings, a P2 human or challenger, other fighters' overlays (only Cammy,
`18`, `0C` and `06` ran), 4 MiB, hardware.

### Design-point checks (emulator)

Mednafen 1.32.1 agent build via EXP-0028 `launch.sh` (`-sound.volume 0`),
default image `build/EXP-0045/image/Street Fighter Collection (USA)
(Disc 2).cue`, no cart. Tool: `design_check.py` (new).

| Run | What | Result |
| --- | --- | --- |
| `task4-palette` `ctl` | Training, P1 Cammy (2 presses), no poke; PCs of the round init and palette path, writes to P1 colour 8 in the shadow and buffer | Round init (frame 1693): overlay entry → shadow-to-buffer save (`0x06076372`) → `0x0607CFB4` buffer-to-shadow → `+0xD2` writer. Colour 8 written only by the fade (`0x06023704`/`0x06023798`), the restore copy `0x0602A53C` and the copy `0x06028554`. CRAM stays blue. |
| `task4-palette` `g2` | `ctl` plus pokes after the `+0xD2` writer (shadow + buffer + flag) | CRAM bank `0x700` words 8–C = G2 live and 300 frames later; no game write follows the poke; `g2-f300.png` green Cammy and green HUD face. |
| `task4-buffer` `buf` | `ctl` plus G2 into the buffer only, before `0x0607CFB4` (the H2 form; no shadow or flag poke) | The stock copy `0x06028554` writes `AB08` to the shadow; CRAM words 8–C = G2 live and at +300; `buf-live.png` and `buf-f300.png` are byte-identical to `g2-live.png` / `g2-f300.png`. |
| `task4-arcade` `mark` | Arcade route below, watch `+0x340..+0x3FF` | Tail writes only by the clears and `0x0607DD0C`/`DD40` (P1 `+0x378`/`+0x379`). |
| `task4-arcade2` `clear` | same route, PCs `0x0601BB58`, `0x0601BF2E`, `0x0601BF72` | Clear timing as above. |
| `task4-mark` `mark` | same route, `--mark` watch | `+0x11F` proof above. |

Arcade route (all three Arcade runs): from `EXP-0046/default-p1/modeselect.mc0`,
A (ARCADE), roster, cursor to the Bison cell, 2 Start presses (`1E`), X ×3;
match 1 against `0C`, match 2 against `06`; Continue (Start until the
roster), Bison cell 1 press (`18`), X ×3, next round live.

RAM pokes made in Task 4 (none change the image):

| Run | Address | Old | New | When | Purpose |
| --- | --- | --- | --- | --- | --- |
| `task4-palette` `g2` | `0x06054A1C` (P1 shadow colours 8–C) | `FB0C E28C CA08 B184 A100` | `AB08 A286 9A04 9182 8900` | onhit PC `0x060763CA`, frame 5285, both slot passes | GREEN after the `+0xD2` writer |
| `task4-palette` `g2` | `0x0609F2B2` (P1 buffer colours 8–C) | same | same | same | same |
| `task4-palette` `g2` | `0x06053C06` (upload flag) | not read (the copy sets it to `01` in the same pass) | `01` | same | same |
| `task4-buffer` `buf` | `0x0609F2B2` | `FB0C E28C CA08 B184 A100` (the save at `0x06028554`) | `AB08 A286 9A04 9182 8900` | onhit PC `0x060763B4` (action at `0x060763B6`), frame 1661, both slot passes | GREEN into the buffer before the copy |
| Arcade runs, rounds 1–2 | `0x0604F9E0` (P2 life) | `0090 0090` | `0001 0001` | 20 frames after each round goes live | end the round |
| Arcade runs, rounds 1–2 | `0x0604F3CD` (timer) | the running timer | `01` | same | time over |
| Arcade runs, rounds 3–4 | `0x0604F5E0` (P1 life) | `0090 0090` | `0001 0001` | same | lose the round |

The life and timer pokes only drive the route; the watched bytes are not
among them.

### Task 5: emulating the hooks with RAM pokes

Slot addresses: P1 `0x0604F584`, P2 `0x0604F984`. Per side: `+0xA2` ID
(`0604F626` / `0604FA26`), `+0xBE` meter word (`0604F642` / `0604FA42`),
`+0xD2` (`0604F656` / `0604FA56`), `+0x11F` mark (`0604F6A3` /
`0604FAA3`), buffer colour 8 (`0609F2B2` / `0609F312`).

**Form B — code pokes (preferred; runs the exact hook bytes).** Use the
`new` bytes `design_hooks.py` prints.

1. `0.BIN` (resident from boot): write H3b at `0x0600BBA0` once.
2. `SELECT.Z` (reloaded for every roster): when the roster is up and
   `0x06066000` reads `D03DD23E`, before the first press or cursor move on
   that screen, write H1a (three bytes), H1b at `0x06068FE8`, H1c at
   `0x06068FF0`, and (H1d at `0x06068FE4` for Versus: dropped, superseded by Part 4b / Colin
   2026-12-08). Re-apply at
   every roster. If a press or cursor move came first (its chooser call
   ran the stock code: no `0x06068FF0` hit for it), the mark for that pick
   is not written: leave the roster and enter it again (which reloads
   `SELECT.Z`) and poke before the first press.
3. `PLAYER.Z` (reloaded after the select): onhit at PC `0x0607616E`
   (round-init entry; runs before `0x060763B4` in the same pass) writes
   H2 at `0x060763B4`, H4 at `0x06076522` and H3a at `0x060807AC`. The
   writes are idempotent; keep the onhit for every pass.
4. Confirm that the new code runs: log PCs `0x06068FF0` (each roster
   press), `0x06076526` (each round init), `0x06076572` (Training refill)
   and `0x0600BBA0` (each gain call). The SH-2 cache could keep stale code
   for a line that ran before the poke; poking before the first press and
   at the round-init entry avoids that for the lines here, and the PC logs
   show it. After a non-`1E` round on the classic side, its mark must read
   `00` (the round-init clear).

**Form A — effect pokes (no code; what each hook does).**

1. Selection: two Start presses on the Bison cell (stock `1E`), then
   write `01` to the side's mark before the confirm (classic), or leave it
   `00` (Alpha Cammy).
2. Round init: onhit PC `0x060763B4` writes `AB08 A286 9A04 9182 8900` to
   the classic side's buffer colour 8; onhit PC `0x060763CA` writes `02` to
   that side's `+0xD2`. Both PCs pass once per slot per round, P1 first;
   write only the classic side's addresses.
3. Meter: hold the classic side's `+0xBE` at `0000` every frame from the
   round start (as run L in Part 2).

Form A cannot show the chooser (`9E` → `1E`, the mark clearing for plan
leg D), the round-init mark clear or the gates themselves. Form A palette and `+0xD2` pokes are the
two checked in this part (`buf`; Part 2 runs C and L).

Checks for Task 5 beyond the plan's legs: `+0xBE` stays 0 through hits,
specials and Training refill settings 0, 1 and 2 (the rewritten refill
also still refills Alpha Cammy and other fighters to `0x30`/`0x60`/`0x90`);
P2's buffer offset `+0x60`; 4 MiB; and the open leak paths below.

#### Paths by which a classic mark could reach a `1E` not picked as classic

The mark is written by the chooser (every roster press and cursor move,
the side's own pick), zeroed by the mode-entry clear (`0x0601BF2E`), and
cleared by the round init in any round where that side's `+0xA2` is not
`1E`. (Colin's ruling: Cammy as a CPU opponent is out of scope; no course
includes `1E`.)

| Path | Status | Closed by, or the Task 5 leg that rules it out |
| --- | --- | --- |
| Arcade continue: the same side picks again | Closed when the pick has a press or cursor move (chooser). Open only if the player confirms the continue roster with no press: then the mark is the last pick's. | Leg E+: lose with classic Cammy, continue, confirm with no press; record `+0xA2` and the mark (classic again is the same pick; a `1E` with mark 1 after an Alpha pick would be a leak). Then continue again with two presses (Alpha): blue, meter back. |
| A new game or another mode after a classic game | Closed by the mode-entry clear, seen for ARCADE only. Open for Training, Versus, Survival and Akuma entry. | Legs A, C: log PC `0x0601BF2E` and both marks at each mode entry after a classic game. |
| P2 challenger picks classic Cammy, loses, P2 goes back to CPU | Closed: the next CPU opponent is not `1E` (Colin's ruling), so its round init clears P2's mark; the next challenger pick goes through the chooser. | Leg G (new): P1 Arcade, P2 joins and picks classic Cammy, P2 loses; at the next CPU round init P2's `+0x11F` reads `00`. |
| Versus: classic Cammy (with H1d; superseded: H1d is dropped, Part 4b's V1-V3 closed this, see the C+ re-run), then the CAMMY list row on the same side in the same Versus session | Open (at the time): the row may set `1E` without a chooser call, and the round-init clear does not fire for a `1E` round. Without H1d it cannot happen in Versus (the stock table never gives `9E`, and every chooser call there writes 0). | Leg C+: Versus with H1d, P2 classic Cammy, rematch, P2 moves to the CAMMY row and confirms: P2 must be blue with a gauge and meter; log `0x06068FF0` hits on the way to the row and P2's mark. |
| Attract or demo fights after a classic game | Open: whether attract runs `0x0601BF2E` and whether any attract fight uses `1E` are unknown. A non-`1E` attract round clears that side's mark. | Leg F (new): after a classic Arcade game over, let the title attract run through its fights; log `0x0601BF2E`, `0x06076526` and both marks; any `1E` fighter must be blue. |
| Training dummy on P2 after a P2 classic pick | Closed: the dummy pick goes through the chooser on P2's slot (Training copy of the handler). | Leg A covers it if the dummy is picked; else no action. |

### Consequences for Colin

- **No Dhalsim rival:** the rival counter `+0xE4` rises only for a
  super-combo KO (D-060), and classic Cammy has no supers.
- **The wrap:** on the Bison cell the presses give `0A`, `18`, `1E`,
  classic, `0A`, `18`, then the sixth press wraps the count to grid 0
  (`0A`). After classic the cycle is `0A 18 0A …`, not `0A 18 1E`.
- **Modes:** Arcade and Training only. Survival and Akuma keep the stock
  table (the 2026-12-05 mode rule). Versus uses the stock table too, so
  classic Cammy is not in Versus unless H1d is added; with H1d, Versus's
  Bison cell also gives Alpha Cammy at press 2 (as Arcade does), besides
  the CAMMY list row. Plan leg C (Versus P2) needs H1d. (Superseded, Part
  4b / Colin 2026-12-08: the H1d claim is false because Versus never
  loads `SELECT.Z`; H1d is dropped and Versus uses V1-V3.)
- **The plan's leg A "even with `+0xBF` poked to `0x90`":** this design
  keeps the meter at 0; it does not gate the super and custom-combo starts.
  With the meter poked to `0x90`, supers would come out (Part 2 runs B and
  C). To keep that clause, add gates at `0x06080680` (super start, a
  `+0x80` test then `rts; mov #0,r0`) and `0x060806F0` (same form), about
  12 bytes in place and 24 bytes of cave each; the remaining free space is
  `0.BIN` `0x0600B9A4..B9C3` (32, inside EXP-0026's old claim) and the
  small runs EXP-0027 lists. Otherwise drop the clause. (Superseded, Part
  4b: V3 now uses `0x0600B9A4..B9C3`; no 32-byte `0.BIN` run is left, the
  largest leftovers are about 8 bytes, `0x0600BBF8` and the cave tails.
  The clause was dropped, Colin 2026-12-08.)
- **No roster cue:** portraits, name and the select screen stay Alpha
  Cammy's; only the fight is green. The HUD face uses the same bank and
  turns green; so does the beret (indices 8–C; red beret is CAM-016).
- **Kick variant:** a kick confirm gives variant 1 (lime). H2 writes G2
  over colours 8–C, so the body is G2 either way, but colours 7 and D keep
  variant 1's `800A` and `80DE` (variant 0: `808A`, `815E`).
- **Mirror matches:** the mirror rule gives the second Cammy variant 1.
  Classic against Alpha Cammy: G2 against lime. Classic against classic:
  both G2, differing only in colours 7 and D (static reading; no leg ran
  classic against classic, so this is untested).
- **Meter:** no gauge, no meter, no MAX cue, no supers, no custom combo;
  the Training refill skips her. Spiral Arrow and Cannon Spike are
  unchanged (Part 2 run L).
- **Same as Alpha Cammy:** ID `1E`, so her course, demos, quotes, ending
  and opponent loads are Alpha Cammy's.
- **Leak paths:** the round-init clear closes every path where a side
  plays a non-`1E` round. Still open, for Task 5: the Versus CAMMY row in
  the same Versus session (only with H1d; superseded: H1d is dropped,
  Part 4b), attract fights, a no-press
  confirm on the continue roster, and mode entry other than ARCADE (table
  above).

### Rejected options

| Option | Why rejected |
| --- | --- |
| `CARRY`: keep grid 3 at `1E` and read the press count at the round | No byte carries the count (Part 1). |
| A new fighter ID for classic Cammy | Excluded by the plan (no new ID). |
| Mark in the slot tail `+0x340..+0x3FF` | `0x0601BF72` zeroes `+0x120..+0x3FF` after the select and before every round (`task4-arcade2`). |
| Mark in a global `FF` byte of `0.BIN` (for example `0x0600B98C`) | Works, but both hooks then need the side index (more bytes), and nothing clears it at mode entry. |
| The chooser's slot from the caller's `r11`/`r13` | Each caller uses a different register; the stock literal `0x06069018` serves both. |
| GREEN by poking the shadow, the buffer and the upload flag after the `+0xD2` writer | Works (`g2`), but needs two destinations and the flag: about 20 bytes more than the buffer-only form, which gives the same pixels (`buf`). |
| GREEN by editing set 0 in `PL1E0.Z`/`PL1E1.Z` (Part 3's `0x5B3C`) | Alpha Cammy would turn green too. |
| GREEN through the loader `0x0608168E` | It runs only when `+0xC5` ≠ 0 (Part 3). |
| Meter: set `+0x74` (the gain function's first exit) | `+0x74` has other readers (`0x0607B450`, `0x06081840`, `0x06085228`, `0.BIN` `0x0600FCE2`, `0x0601F2B2`) of unknown purpose. |
| Meter: change the refill's pool word `0x060765FA` (`0x0080`) to `0x00D2` | Drops the `+0x80` rule and stops the refill for every `+0xD2` = 1 fighter, including `1F`, which has Alpha meter code. |
| Meter: a per-frame clamp in the gauge update | The gauge update is skipped when `+0xD2` ≠ 0, and a clamp elsewhere needs another hook; the two gates are exact. |
| Code space: grow `PLAYER.Z` | RAM after it (`0x0609F2A2`) is the palette save buffer. |
| Code space: grow `PL1E0.Z`/`PL1E1.Z` into their last-sector slack (165 bytes) | The EXP-0025 builder's `replace_file` refuses a length change; it would need a directory-size step. |
| Code space: the dead `+0xD2` writer `0x060764C8..D7` (16 bytes) | Too small, and a `0.BIN` data word (`0x06046240` = `0x060764D0`) points into it. |
| Code space: `DEMO_CAVE` / `DEMO_CAVE2` | 214/220 and 78/86 bytes used. |

### Commands

```sh
E=$PWD/local/evidence/EXP-0047
DEF="$PWD/build/EXP-0045/image/Street Fighter Collection (USA) (Disc 2).cue"
# one run: RUN=$E/DIR; mkdir -p $RUN; cp CHECKPOINT $RUN/
#   bash research/experiments/EXP-0028/launch.sh $RUN "$DEF" & sleep 5
#   ./invenv.sh python -B research/experiments/EXP-0047/design_check.py LEG $RUN LABEL STATE [FLAG] > $RUN/LABEL.log
#   kill "$(cat $RUN/mednafen.pid)" "$(cat $RUN/fifo-holder.pid)"
# DIR            CHECKPOINT                                  LEG      LABEL STATE               FLAG
# task4-palette  $E/checkpoints/bison-cell-default.mc0       palette  ctl   bison-cell-default
# task4-palette  (same run, after ctl)                       palette  g2    bison-cell-default  --green
# task4-buffer   $E/checkpoints/bison-cell-default.mc0       palette  buf   bison-cell-default  --buffer
# task4-arcade   local/evidence/EXP-0046/default-p1/modeselect.mc0  arcade  mark  modeselect
# task4-arcade2  (same modeselect.mc0)                       arcade   clear modeselect
# task4-mark     (same modeselect.mc0)                       arcade   mark  modeselect          --mark
./invenv.sh python -B research/experiments/EXP-0047/design_hooks.py   # hooks, bytes, checks
```

`task4-arcade` ran before the clear PCs were added to `design_check.py`
(its log has no `0601BB58`/`0601BF2E`/`0601BF72` lines).

### Evidence (`local/evidence/EXP-0047/`)

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `checkpoints/bison-cell-default.mc0` (= `task4-palette/`, `task4-buffer/` copies) | 2032166 | `3ae3f2afddca645c290c1348df471930a071debe2c2db17204866a70280a9aa3` |
| `local/evidence/EXP-0046/default-p1/modeselect.mc0` (= `task4-*/modeselect.mc0`) | 1573456 | `bb2f4473d2c81d89955faaef2770de158af42cbb4ea4e71da6a815758b84a23d` |
| `task4-palette/ctl.log` | 3312 | `8389a08339efe272ea286848c93d3a27cdb80611bb7c9d0e283aff8b4e3b3027` |
| `task4-palette/ctl-live.png` | 31868 | `5913faf816d520155dd73aee57fe5b604b93c0d73bcda880ca81073546bccadf` |
| `task4-palette/ctl-f300.png` | 31834 | `925f818242adf198427f0c03f08af33974d89f3414cf5d4587e6ccfe808f63ab` |
| `task4-palette/g2.log` | 4299 | `12c15f48e2226cdb52d370c19a65016997aaa4fd3f1b9fc9f5465adab52885f5` |
| `task4-palette/g2-live.png` (= `task4-buffer/buf-live.png`) | 31855 | `4db409d2fffcd88ae9508e1b43058955d3a187e95ce64605c7a218b537953da1` |
| `task4-palette/g2-f300.png` (= `task4-buffer/buf-f300.png`) | 31819 | `56c3fef064dc695d2bf597c090e82188f93b2d967e103e821a8e71d602ff4ac7` |
| `task4-buffer/buf.log` | 4197 | `84b9a40f7eced8a0db688b061e4f99419c1c2dc7b808840d834cd4eaf54c1654` |
| `task4-arcade/mark.log` | 60871 | `d7f7ce50726170cf98eccf1fed6dc2d07952cab0c3a54f413fa4985bbda218fb` |
| `task4-arcade2/clear.log` | 66910 | `ef53d35a0611f4ee457a4a4c8c2c0763ba90e338fe669bc258c74926caa42bb2` |
| `task4-mark/mark.log` | 25715 | `e67defde813a8ec70f2174265e2632aa77e395235c108324170f2462e6bf6efe` |

Inputs: `build/EXP-0045/image-files/0.BIN` and `PLAYER.Z` as in the Part 3
hash table, and `SELECT.Z` (152232 bytes, SHA-256
`32733960c0472c4b7383d5fa7f1db5abfbb0080855d88da1e4124f165b1242f6`);
`design_hooks.py` checks all three.

## Part 4b — Versus: the CAMMY row (Task 4b)

Status: design ready and poke-proved in Mednafen (default image, no cart).
No image or disc byte is changed. Every change below is a RAM poke in the
emulator, recorded under "Pokes".

Colin's decision (2026-12-08): the Versus Bison cell gives no Cammy (H1d is
dropped). Classic Cammy in Versus comes from a Start press on the CAMMY
list row: no press gives Alpha Cammy, one press gives classic Cammy.

### Result in one table

| Item | Ruling |
| --- | --- |
| Versus selection | A separate list in `0.BIN` ("PLAYER SELECT"), not the `SELECT.Z` roster. `SELECT.Z` is not resident in Versus, and the chooser `0x06068F9A` never ran (run `task4b-probe`). |
| Start presses | The list already has its own press forms: table `0x06047B44` (19 rows of 4 entries, row = list row, entry = press count). The Ryu row bytes are `00 1B 17 FF`; counts 0–3 give `00`, `1B`, `17`, then `00` again (`FF` resets the count). The CAMMY row (`0x12`) is stock `9E 9E FF FF`, so a press there does nothing. |
| V1 (data) | CAMMY row `0x06047B8C`: `9E 9E FF FF` → `1E 5E FF FF`. No press: `1E`. One press: `5E` (`CLASSIC`). Two presses: `FF`, which gives count 0 and `1E` again. Further presses toggle. |
| V1b (data) | The same row in the alternate table: `0x06047BD8` `9E 9E FF FF` → `1E 5E FF FF`. Stock play never reaches it (a side that uses the alternate table cannot put its cursor on the CAMMY row; see below), so V1b only keeps the two tables consistent. |
| V2 (in place) | `0x060155D2..0x060155F1` (32 bytes), the join of the form function `0x060154C6`. It jumps to V3, then runs the stock tail (press sound or `rts`) in fewer bytes. |
| V3 (cave) | `0.BIN` `0x0600B9A4..0x0600B9C3` (32 `FF` bytes, all used). `5E` → `1E` in `+0xA2`, and the side's mark `+0x11F` = (stored byte = `5E`). |
| Mark set and clear | V3 runs every frame for each side that is choosing (about two hits a frame on the list). Any other row, a cursor move (it clears the count) or a second press writes mark 0. Confirm freezes `+0xA2` and the mark. Versus entry runs the whole-slot clear `0x0601BF2E`. The Task 4 round init clears the mark in any non-`1E` round. |
| Task 4 hooks | Unchanged. H2, H4, H3a and H3b turn the mark into G2 green, `+0xD2` = 2, no gauge and no meter. H1a–H1d (`SELECT.Z`) play no part in Versus. |
| Bytes | 72 rewritten, 64 differ from stock: V1 4 (2), V1b 4 (2), V2 32 (28), V3 32 (32). All in `0.BIN`. |

### How Versus selection works

Static (`0.BIN`, base `0x06008000`) and run `task4b-probe`:

- Setup `0x06014C84` (on Versus entry and after every match) stores the
  list flags `0x060635A5` = `F0` (EXP-0029), which adds row `0x12`. Each
  side has a 16-byte record: P1 `0x060635A6`, P2 `0x060635B6`. Byte 1 is
  the cursor row, byte 2 a confirm request, byte 4 confirmed, and byte
  `0x0E` the press count.
- The list handler `0x060150B0` runs both sides every frame. For a side
  that has not confirmed, `0x060151FE` stores row → slot `+0xA2`
  (`0x0601520E`) and calls the form function `0x060154C6` (`0x0601521A`).
- `0x060154C6` reads the side's new-press word (`@(8,pad)`, pad record
  P1 `0x06053924`, P2 `0x06053930`). Start (`0x0800`) adds 1 to the
  count, and 3 wraps to 0 (`0x06015520..0x06015532`). It then reads
  table entry `[row·4 + count]` (`0x06015544`; no press `0x06015592`):
  - `FF`: count 0 and entry 0 (bit 7 cleared);
  - bit 7 set: the low 7 bits, count 0, and no press sound;
  - otherwise the entry, kept as it is.
  Five stores of `+0xA2` meet at `0x060155D2`. If a press chose a form
  or `FF`, the tail jumps to `0x060191AE` with `r5` = 2 (sound).
- A second table `0x06047B90` is used when byte `0x06046310[side]` is not
  0 (`0x06015504..0x06015512`). The bytes are `0x2A` (P1) and `0x2B` (P2)
  of the saved option block `0x060462E6`. No store with an absolute
  literal reaches them; the only `0.BIN` literal `0x06046310` is the
  reader's. `OPTION.Z` loads the block base `0x060462E6` and shows the two
  bytes with the strings `HUMAN` (0) and `COM` (1) (`OPTION.Z` `+0x888`,
  `+0x896`; tables `0x06067110`, `0x06067118`). `BACKUP.Z` copies them
  (`+0x12BE`, `+0x145E`). So the writer is very likely the option menu
  (an indexed store; the exact instruction was not found) or the backup
  load, and the byte is 1 for a side set to COM. They read `00 00` in
  every run.
- The setup ORs those bytes into the list flags (bits 0 and 1;
  `0x06014D7C`, `0x06014D96`) and moves a flagged side's cursor off row
  `0x12`. The list handler then caps a flagged side's cursor at row
  `0x11` (`0x060150F4..0x06015144`: `mov #17,r5` instead of 18). So a
  side that reads the alternate table can never choose the CAMMY row.
- Cursor moves (`0x06016348`: Up `0x1000`, Down `0x2000`) clear the count
  (`0x06016414`, `0x06016474`). The confirm buttons (mask `0x0770`: A, B,
  C, X, Y, Z) set record byte 2.
- The list draws row `0x12` as fighter `1E` (`0x0601518A`) and shows a form
  label only for `+0xA2` in `0x12..0x1D` (`0x0601525C`). So there is no
  list cue for classic Cammy, as on the roster.
- Probe observations: Versus entry ran `0x0601BF2E` (whole-slot clear,
  frames 428–429), then `0x06014C84` and `0x06014E28`. Mode bytes
  `0x0604F3B3..B8` = `01 00 00 00 00 00`, flags `F0`, and `SELECT.Z` was not
  at `0x06066000`. Four P1 presses on Ryu gave `1B 17 00 1B` with counts
  `1 2 0 1`. Three P1 presses and one P2 press on CAMMY gave `1E` each time,
  and the count stayed 0. The chooser `0x06068F9A` had no hit in the run.
  After a match, `0x0601BB58`/`0x0601BF72` and then `0x06014C84` ran, and
  the list came back.
- List memory: after a match the list keeps each side's row **and count**
  (runs `task4b-proof` and `task4b-control`: P2's Ryu form `1B`, count 1,
  is still selected on return). So a classic pick is still selected when
  the list comes back. The mark follows it, because V3 rewrites the mark
  on every list frame.

### Hook design

`versus_hooks.py` checks the default `0.BIN` (SHA-256 `6e7889b5…6c95`),
the stock bytes, the free run and the pool literal `0x0601560C` =
`0x060191AE`. It assembles V2 and V3 with the Night Warriors Deluxe
assembler (`../night_warriors_deluxe/tools/sh2/asm.py`, revision `876cd71`,
MIT, read-only, unchanged). It also scans `0.BIN` and every `*.Z` for
branches and literal-shaped words into the rewritten ranges and both
CAMMY rows, and exits non-zero on any hit outside an allowlist. The only
hits, and the allowlist, are two literal-pool longs, `0x0600BE0C` and `0x0600BE18`, at `0.BIN`
`0x0600BD88`/`0x0600BD8C` (Gen Music code), which decode as `bsr`. They
are not branches. No branch from outside enters `0x060155D4..0x060155F1`.
The stock entries to the join are four `bra 0x060155D2` and the fall-through
from `0x060155D0`.

V1 `0x06047B8C` (file `0x3FB8C`): `9E9EFFFF` → `1E5EFFFF`.

V1b `0x06047BD8` (file `0x3FBD8`): `9E9EFFFF` → `1E5EFFFF`.

V2 `0x060155D2` (file `0xD5D2`), stock
`677C 2778 8908 900B E502 6CF6 04EC 6DF6 644C D309 432B 6EF6 6CF6 6DF6 000B 6EF6`:

```text
060155D2 D301 mov.l  @(060155D8),r3  ; 0x0600B9A4 (V3)
060155D4 432B jmp    @r3
060155D6 E051 mov    #0x51,r0        ; V3 doubles it to 0xA2 (no PC-relative load in a delay slot)
060155D8 0600B9A4
060155DC 04EC mov.b  @(r0,r14),r4    ; side (r0 = 0xA1 from V3)
060155DE 6CF6 mov.l  @r15+,r12       ; stock pops
060155E0 6DF6 mov.l  @r15+,r13
060155E2 2778 tst    r7,r7           ; press sound requested?
060155E4 8D03 bt/s   060155EE
060155E6 6EF6 mov.l  @r15+,r14       ; both paths
060155E8 D308 mov.l  @(0601560C),r3  ; 0x060191AE (stock pool)
060155EA 432B jmp    @r3             ; stock tail call
060155EC E502 mov    #2,r5
060155EE 000B rts
060155F0 0009 nop
```

V3 `0x0600B9A4` (file `0x39A4`), 32 × `FF`:

```text
0600B9A4 4000 shll   r0              ; 0xA2
0600B9A6 01EC mov.b  @(r0,r14),r1    ; byte the form function stored
0600B9A8 E25E mov    #0x5E,r2
0600B9AA 3120 cmp/eq r2,r1
0600B9AC 0229 movt   r2              ; mark = (byte == 5E)
0600B9AE 8B00 bf     0600B9B2
0600B9B0 E11E mov    #0x1E,r1        ; 5E -> 1E
0600B9B2 0E14 mov.b  r1,@(r0,r14)    ; +0xA2
0600B9B4 707D add    #0x7D,r0        ; 0x11F
0600B9B6 0E24 mov.b  r2,@(r0,r14)    ; +0x11F = mark
0600B9B8 D101 mov.l  @(0600B9C0),r1  ; 0x060155DC
0600B9BA 412B jmp    @r1
0600B9BC 7082 add    #-0x7E,r0       ; 0xA1
0600B9BE 0009 nop                    ; pad
0600B9C0 060155DC
```

`r1`, `r2` and `r0` are scratch at the join. `r4` and `r5` are set before
the tail call, as stock does. The function saves no PR, so the jumps keep
the caller's return. `CLASSIC` = `5E` has bit 7 clear (a plain entry: the
press sound plays and the count stays 1). It is above every fighter ID
(`00..21`).

Space: the 32 `FF` bytes `0x0600B9A4..B9C3` follow the CAM-008 guard
`0x0600B990..B9A3`. They lie inside EXP-0027's EXP-0026 range
`0x0600B990..B9C3`, so the builder's claim table must give them to this
hook. They are the run that Part 4 kept for the optional super gates, and
V3 uses all of it.

### Pokes (all runs `task4b-proof`, poked leg; none in the control)

Written once at Mode Select (main `0.1.0.0`, frame 249 in the final
run), before VERSUS is chosen, so no cache line holds the old code. V3
hits are logged from the first list frame on.

| Address | Old | New | Frame | Purpose |
| --- | --- | --- | --- | --- |
| `0x06047B8C` | `9E9EFFFF` | `1E5EFFFF` | 249 | V1 CAMMY row |
| `0x06047BD8` | `9E9EFFFF` | `1E5EFFFF` | 240 (run `task4b-alt` only) | V1b CAMMY row, alternate table |
| `0x06046311` | `00` | `01` | 240 (`task4b-alt`), 245 (`task4b-alt-control`) | P2 on the alternate table (option byte `0x2B` = COM) |
| `0x060635B7` | `00` | `12` | 1399 (`task4b-alt`), 1404 (`task4b-alt-control`) | force P2's list row to CAMMY (a state stock play never reaches) |
| `0x060155D2` | `677C27788908900BE5026CF604EC6DF6644CD309432B6EF66CF66DF6000B6EF6` | `D301432BE0510600B9A404EC6CF66DF627788D036EF6D308432BE502000B0009` | 249 | V2 join |
| `0x0600B9A4` | 32 × `FF` | `400001ECE25E312002298B00E11E0E14707D0E24D101412B70820009060155DC` | 249 | V3 cave |
| `0x0600BBA0` | 32 × `FF` | `design_hooks.py` H3b | 249 | gain cave (Task 4) |
| `0x060763B4`, `0x06076522`, `0x060807AC` | stock `PLAYER.Z` | `design_hooks.py` H2, H4, H3a | onhit PC `0x0607616E`, every round-init pass | round init, refill, gain entry (Task 4) |

Route pokes (both legs, so the matches end): P2 life `0x0604F9E0`
`0090 0090` → `0001 0001`, and the timer `0x0604F3CD` → `01`. They are made
20 frames after each round goes live, twice a match.

### Proof legs

Mednafen 1.32.1 agent build (SHA-256 `2fc3d547…aeaaf`), started by EXP-0028
`launch.sh` (`-sound.volume 0`, SDL dummy). Default image Track 1
`b39f1bc2…4853`, no cart. Each leg starts from
`local/evidence/EXP-0046/default-p1/modeselect.mc0` and enters VERSUS.
Fighters are confirmed with X (punch, palette variant 0). In the mirror
match the second Cammy gets variant 1 (lime), as Part 4 says. Script:
`versus_leg.py … proof [--control]`. The two legs were run one at a time
with the same inputs.

| Step | Poked (`task4b-proof`) | Control (`task4b-control`) |
| --- | --- | --- |
| M1 list: P1 CAMMY + 1 press | `1E`, mark 1, count 1 | `1E`, mark 0, count 0 |
| P1 Up, Down (back on CAMMY, no press) | `1E`, mark 0, count 0 | same |
| P2 CAMMY + 1 press | `1E`, mark 1, count 1 | `1E`, mark 0, count 0 |
| `+0xA2` sampled every frame for 30 frames | only `1E` (`5E` never seen) | only `1E` |
| M1 live: P1 | `1E`, mark 0, `+0xD2` 0, buffer `FB0C E28C CA08 B184 A100` (blue), gauge shown | same |
| M1 live: P2 | `1E`, mark 1, `+0xD2` 2, buffer `AB08 A286 9A04 9182 8900` (G2), no gauge | `1E`, mark 0, `+0xD2` 0, buffer `BBD2 9B0E 9A8A 9206 8942` (variant 1), gauge |
| M1 six exchanges, meter `+0xBE` | P1 `0B…37`; P2 `0000` throughout | P1 `0B…37`; P2 `0B…2E` |
| M2: P1 CAMMY, 3 presses | mark `1 0 1` (classic, Alpha, classic) | mark `0 0 0` |
| M2: P2 Ryu, 1 press | `1B` (stock form) | `1B` |
| M2 live: P1 | mark 1, `+0xD2` 2, G2, no gauge | mark 0, `+0xD2` 0, blue |
| M3 list on return, no input | P1 CAMMY, count 1, mark 1 (still classic); P2 `1B`, count 1 | P1 CAMMY, count 0, mark 0; P2 `1B`, count 1 |
| M3: P1 Up, Down, no press | `1E`, mark 0, count 0 | same |
| M3 live: P1 | mark 0, `+0xD2` 0, blue; meter `09…2F` | same |
| New code ran | V3 hits track the join hits (about 2 a list frame; e.g. 325 and 320 in M1 select, the gap is event-drain timing); H2 cave 2 per round init; H3b on gains | (no new code) |
| CPU writes to `0x0600B9A4..B9C3` | none (write watch) | none |

Alternate-table legs (`versus_leg.py … alt [--control]`, review fix
round 1). V1–V3, V1b and the Task 4 pokes in `task4b-alt`; none in
`task4b-alt-control`. Both poke `0x06046311` = `01` at Mode Select.

| Step | Poked (`task4b-alt`) | Control (`task4b-alt-control`) |
| --- | --- | --- |
| On the list | `0x06046310` = `00 01`, flags `F2`; the alternate-table branch `0x0601550C` ran about once a list frame | same |
| P1 Ryu, 1 press | `1B` (main table) | same |
| P2 pad, 22 Up then 22 Down | rows `11 10 … 0 11 …`: every row `00..11`, never `12` | same |
| P2 Ryu, 1 press | `00`, count 0 (alternate row 0 is `80 80`) | same |
| P2 row forced to `12` by poke, no press | `1E`, mark 0 | same |
| then 1 press | `1E`, mark 1, count 1 (V1b) | `1E`, mark 0, count 0 |
| Confirm, stage, round | round live; then the machine resets in both legs about 290 frames later (BIOS-range PC `0x000002B0` writes the cave range; main state 0, slots cleared) | same reset |

So V1b gives classic Cammy on the list, but a flagged (COM) side on the
CAMMY row is not a stock state, and the stock game resets with it, with or
without the hooks. The live-round checks of these legs fail for that reason
and are not counted. The behavioural proof on the alternate table stops at
the list. The list screenshot in `task4b-alt` is an earlier frame
(EXP-0027): its hash equals `probe-list.png`.

All `CHECK` lines pass in both final `proof` logs. Screenshots:
`poked-m1-live.png` (blue P1 with LEVEL gauge, green P2 without one),
`poked-m2-live.png` (green P1, no gauge), `control-m1-live.png` (blue and
lime, both gauges).

The brief's third leg, "picks the CAMMY row with one press, returns, and
picks it with no press, giving Alpha with mark 0", passes when the
no-press pick is a fresh pick: the cursor leaves the row and comes back,
or the side was on another row. If the side confirms the remembered
cursor at once, without moving it, classic is still selected (M3 on
return). Stock forms behave the same way (P2's `1B`). See "For Colin".

### Paths by which a mark could reach an Alpha pick (Versus)

| Path | Status |
| --- | --- |
| Mark from an Arcade/Training game entering Versus | Closed: Versus entry ran `0x0601BF2E` (probe), and V3 rewrites both marks on the first list frame. |
| A pick on the list after a classic pick, same session | Closed: V3 writes the mark every choosing frame from the shown pick. |
| A side that never reaches a choosing frame | None found: confirm needs a list frame, and the join ran in every list frame. |
| Round init in Versus | It keeps the mark only for `1E` (Task 4 H2), as in Arcade. |
| Alternate table `0x06047B90` (when `0x06046310[side]` ≠ 0) | Closed in the runs seen: a flagged (COM) side's cursor never reached the CAMMY row. `0x060150F4..0x06015144` caps the row at `0x11` from the list flags `0x060635A5` (via `jsr 0x0603347C` on `+0xA1`); that `0x06046310[side]` feeds the flags' side bit is inferred (logs: flags `F2` with `0x06046310` = `00 01`), not traced. V1b patches the row anyway (`0x06047BD8` → `1E 5E FF FF`). Forced there by poke, one press gives mark 1, and the stock game resets in the round with or without hooks. |

### For Colin

1. **Return after a match:** the list remembers the last pick, including
   classic, as it does for every stock form. Keep that (recommended:
   stock-consistent, no more bytes), or reset Cammy's count on return.
   The reset needs a hook in the list setup path, which also resets every
   form. It needs a cave, and no free `0.BIN` run is left near this size
   (a compact in-place rewrite of `0x060154C6`, 300 bytes with two
   near-duplicate paths, could free 60+ bytes).
2. **Space:** V3 takes the last 32-byte run that Part 4 named for the
   optional super gates (`0x0600B9A4..B9C3`). If those gates are wanted,
   one of them needs other space (see 1 for the in-place option).
3. **Alternate table:** V1b patches `0x06047BD8` too (controller ruling).
   In the runs seen, a side set to COM in the options never reached the
   CAMMY row (the link from `0x06046310` to the cap is inferred, not traced).
4. No list cue for classic Cammy (no name change). The press plays the
   stock form sound (the plain-entry path calls `0x060191AE`). It was not
   checked by ear (sound muted, not captured).

### Rejected hypotheses

Moved to `research_log.md` (2026-12-09, "CAM-014 Task 4b"). In short: the Versus CAMMY row does not go through the `SELECT.Z` chooser, so H1d cannot act in Versus; a PC-relative load in a `jmp` delay slot failed in V2; the list setup does not reset the press count after a match.

### Open questions

Resolved:

- **Who reads `0x06047B44`** (Part 1 said only that the `SELECT.Z` roster
  does not): the Versus list, at `0x06015544` (press) and `0x06015592`
  (no press). D-062's Start-press reading is right for Versus.
- **What sets `0x06046310[side]`**: they are option bytes `0x2A`/`0x2B`
  of `0x060462E6`, shown by `OPTION.Z` as `HUMAN`/`COM` and copied by
  `BACKUP.Z` (static; no runtime watch of the menu was run). A COM side
  was not seen to reach the CAMMY row; the cap reads the list flags
  `0x060635A5`, and which code sets their side bit was not traced.

Open:

- For the builder: a 4 MiB run with a write watch on `0x0600B9A4..B9C3`
  (the V3 cave). The no-cart legs saw no CPU writes there before the
  reset; the 4 MiB path was not run.
- Which option menu row shows bytes `0x2A`/`0x2B`, and what a COM side
  does in Versus (not run through the menu).
- Does the chooser ever run with `0x0604F3B3` set (an Arcade challenger)?
  This decides whether dropping H1d changes anything outside Versus.
- 4 MiB, P2 as the only classic side in M2/M3 (only P1 was tested
  there), a cancel after a confirm (not tried), and hardware.

### Commands

```sh
E=$PWD/local/evidence/EXP-0047
DEF="$PWD/build/EXP-0045/image/Street Fighter Collection (USA) (Disc 2).cue"
MS=local/evidence/EXP-0046/default-p1/modeselect.mc0
./invenv.sh python -B research/experiments/EXP-0047/versus_hooks.py   # V1-V3 bytes, checks, scan
./invenv.sh pytest -q tests/unit/test_exp0047_versus_hooks.py
# one run: RUN=$E/DIR; mkdir -p $RUN; cp $MS $RUN/
#   bash research/experiments/EXP-0028/launch.sh $RUN "$DEF"; sleep 5
#   ./invenv.sh python -B research/experiments/EXP-0047/versus_leg.py $RUN LABEL LEG $RUN/modeselect.mc0 [--control] > $RUN/LABEL.log
#   kill "$(cat $RUN/mednafen.pid)" "$(cat $RUN/fifo-holder.pid)"
# DIR             LABEL    LEG    FLAG
# task4b-probe    probe    probe
# task4b-proof    poked    proof
# task4b-control  control  proof  --control
# task4b-alt      alt      alt
# task4b-alt-control altc  alt    --control
cp $E/task4b-probe/probe-versus-list.mc0 $E/checkpoints/task4b-versus-list-default.mc0
```

The legs were run one at a time. After the final runs, only docstrings and
line wrapping in `versus_leg.py` changed. The versions used are
`versus_leg.py` `71a695f3…` (final `4311031e…`) and `versus_hooks.py`
`0f56cb2f…`. Review fix round 1: `task4b-alt` ran `versus_leg.py` before
its last edit (check wording made control-aware and four main-state
samples added); `task4b-alt-control` ran the final `0edb0a11…`.
`versus_hooks.py` is now `07eb1853…` (V1b, allowlist); its V1–V3 bytes
are unchanged.

### Evidence (`local/evidence/EXP-0047/`)

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `checkpoints/task4b-versus-list-default.mc0` (= `task4b-probe/probe-versus-list.mc0`; P1 and P2 on Ryu, list up) | 1773624 | `c17823264cece7a3a86a7efdf91c788d286d7587fd34389b24afdb84d0058a8e` |
| `local/evidence/EXP-0046/default-p1/modeselect.mc0` (start of every leg) | 1573456 | `bb2f4473d2c81d89955faaef2770de158af42cbb4ea4e71da6a815758b84a23d` |
| `task4b-probe/probe.log` | 5724 | `cebe170b40ad873b6d9cc82a396c5fe2408df529a459940ef82733bb5f47eb42` |
| `task4b-probe/probe-list.png` (= `poked-m1-list.png`, `control-m1-list.png`) | 16623 | `9ee50f9248cf0fe81deaf2e6f2542d882819904545873e91294b5072ac66cf39` |
| `task4b-proof/poked.log` | 13567 | `0c0109f054dca3573f3887bcf7a1151411b16088382794a422665296e2c0adc8` |
| `task4b-proof/poked-m1-live.png` | 17320 | `a6086195c34c8b57f88ac2eab788fb5763fb19f528a388adef553015172c0d8d` |
| `task4b-proof/poked-m1-fight.png` | 17642 | `9cc0566afa031ba86637cc8cc0fe6aa6547375373318c6ef0c5a00dec04901df` |
| `task4b-proof/poked-m2-list.png` (= `control-m2-list.png`) | 16618 | `c45ed66a1264381ffdecde2790acd995450c2e41d2f67721bcafce83b8a5e293` |
| `task4b-proof/poked-m2-live.png` | 31933 | `26b1dda00a933f2c79e6bde74fabe4300bfd4c6dc3c166a6413615e1cb655f23` |
| `task4b-proof/poked-m3-return.png` (= `-m3-list.png`, and the control's) | 16690 | `11d8b95276136af83ca35d3195261c10a683d76f810a5c8e0168f1d1b67e0202` |
| `task4b-proof/poked-m3-live.png` | 24127 | `d4dfd6adfc45db472222603ef51803671364f7587c5aa4fd66adf3b5c7585748` |
| `task4b-proof/poked-m3-fight.png` | 24731 | `61ecfd0339a4cc4769103790326c47878b015d2e96793abe1d10aa6fab9656be` |
| `task4b-alt/alt.log` | 7157 | `9d07036a4915b80c9f64660b5c07adfb9591261244cf86fd446d9ac4c7341c8c` |
| `task4b-alt-control/altc.log` | 5559 | `2a47fd356b6eeacb6c926b461d7673418e8b9f9b79725bcc63c11637d1b7ffc3` |
| `task4b-alt-try1/alt.log` (row walk failed: the cap) | 4378 | `dd11ef9d0e20339d207dc5db99cf1a4a5d5bc0fec034db1d6b176ea244d88edb` |
| `task4b-control/control.log` | 11104 | `a96048f0fe20686424cda986c0d7f9bb624d25aa7980a7fa806bf364415a1455` |
| `task4b-control/control-m1-live.png` | 17367 | `a7a63956d7ecc8f7fb37bf813cfb27c69f2afff68c13fc842b9476c19da7059f` |
| `task4b-control/control-m1-fight.png` | 17786 | `20e87d6cc4a0de0677a92342df809ca18cb4f156808c6db733af9f0eb71e8308` |
| `task4b-control/control-m2-live.png` | 31874 | `a6cf3c88782a38e5deaa6079eeda853930943763a3ad4af2bbd61e10957c8226` |
| `task4b-control/control-m3-live.png` | 24224 | `157a6882a763cb60e12cd3dde99ec7ab7d703fc6814d42403070e4d36b176a54` |
| `task4b-control/control-m3-fight.png` | 24780 | `6a50b280248cd6ec056d7219a290108870e05ee7e677f5499c0d952b83269c35` |

Kept for the rejected hypotheses and driver faults: `task4b-proof-try1`
(delay-slot load), `task4b-proof-try2` and `task4b-control-try2` (no
hits), `task4b-proof-try3` and `task4b-control-try3`/`-try5` (outside
SIGTERM), and `task4b-proof-try4`/`task4b-control-try4` (kick confirms).

Inputs: `build/EXP-0045/image-files/0.BIN` (291368 bytes,
`6e7889b54688b5a19e47fe289c4c99f69fb19f6a677a15489522b613e77a6c95`) and
`PLAYER.Z` (169632 bytes, `0c66d56c…e197`). `design_hooks.py` is unchanged
at `a437b5c`. Screenshots from a halted run can show an earlier frame
(EXP-0027), so the results rest on RAM reads. The screenshots agree with
them.

## Part 5 — Poke proof (CAM-014 Task 5)

Status: done in Mednafen. The first C+ leg failed (the Versus list never
wrote the mark); its re-run with Task 4b's Versus hook V1–V3 passed
(review fix round 1, below). No image or disc byte was changed: every hook
ran as a RAM poke. The default image's Track 1 still hashes `b39f1bc2…4853`
after the runs.

### Rulings applied (Colin, 2026-12-08)

- Palette G2 (`AB08 A286 9A04 9182 8900`), final.
- Part 4's leg A clause "`+0xBF` poked to `0x90`" is replaced: `+0xBE`
  must stay `0000` in every leg (sampled every 10 frames), the gauge must
  not show, and the super (Spin Drive Smasher, Part 2's input) and custom
  combo (Y+Z+C) must do nothing, while Spiral Arrow and Cannon Spike still
  come out. No super-start gates are added.
- Added: classic Cammy's Alpha Counter must fail where the matched Alpha
  Cammy's fires.
- H1d is dropped. Bison's Versus row must give no Cammy (stock `0A 18 0A
  18`). Classic Cammy in Versus comes from a Start press on the CAMMY
  list row (Task 4b, [Part 4b](#part-4b--versus-the-cammy-row-task-4b)). Leg C sets P2's mark in RAM;
  the C+ re-run pokes Task 4b's V1–V3 with H1–H4 (controller ruling,
  review fix round 1).

### Setup

- Default image `build/EXP-0045/image/Street Fighter Collection (USA)
  (Disc 2).cue` (Track 1 `b39f1bc24e7e6e1d454262f8e3db38de38fac9477cae4bf4e58e074d43304853`,
  Track 2 `77f50b84…5ae2`, cue `a5f0d6fd…1345`). Every run is a cold boot
  except leg F, which restores a state from the main run.
- Mednafen 1.32.1 agent build (`2fc3d547…aaf`) through EXP-0028
  `launch.sh` (`33a9db71…6a81`; `-sound.volume 0`), NWD `agent.py` at
  `876cd71` (read-only). Carts: none, except leg B (`Cart: 4MiB Extended
  RAM` in its `mednafen.log`).
- New tool `classic_poke.py` (this directory) with synthetic tests
  `tests/unit/test_exp0047_classic_poke.py` (11 tests: poke grouping, the
  V1–V3 poke list, the stock/new/other state of a target, the meter
  summary, the store-target decoder, the refill cap per gauge level, the
  Alpha Counter test). It imports `design_hooks.py` (`fad0581b…bb2c`) for
  the bytes, and for the `versus` chain Task 4b's `versus_hooks.py`
  (committed in `b0440ef`, read-only here).
- Boot is frame-locked: no input before frame 1200, Start on the first
  title frame seen at a 5-frame poll (frame 1785 in every run), so a
  poked run and its control press the same frames until the first
  divergence (the E+ continue roster, which waits for `SELECT.Z`).

### Form used, per hook

| Hook | Form | How it was poked |
| --- | --- | --- |
| H3b gain cave (`0.BIN` `0600BBA0`) | B | once, at the title (or after a restore) |
| H1a grid bytes, H1b, H1c (`SELECT.Z`) | B | at every roster, after the `SELECT.Z` signature `D03DD23E` and all target bytes read stock, before the first press (9 rosters in the main run, 2 in each Training run, 2 in the challenger run) |
| H2, H4, H3a (`PLAYER.Z`) | B | agent `onhit` at PC `0x0607616E` (round-init entry), every pass, three writes a pass (first runs: 96 writes in the main run, 24 in the challenger run); each live round checked the three targets read `new` |
| H1d | not used | dropped by Colin |
| V1, V1b, V2, V3 (Task 4b, `0.BIN` `06047B8C`, `06047BD8`, `060155D2`, `0600B9A4`) | B | `versus` chain only (C+ re-run): once at the title with H3b, after each target read stock (`9E9EFFFF`, `9E9EFFFF`, the 32 stock join bytes, 32 × `FF`) |
| Versus selection (leg C) | A | P2 mark `0x0604FAA3` `00` → `01` on the Versus list before the confirm (main run frame 31072). Form B cannot run: the Versus list is `0.BIN` code and `SELECT.Z` is not loaded in Versus. |

Route pokes (not design hooks), all logged as `route poke`: P1 or P2
life word to 1 and the timer `0x0604F3CD` to 1 to end rounds; P1's meter
to 0 before each refill level. In the first runs the Training gauge byte
was also poked (`0x060536B8`; wrong byte, see "Training refill" below);
the re-runs set the gauge in the Training menu. Every poke line in the
logs gives the address, old and new bytes, frame and purpose.

### Legs

Controls are the same chain with `--control`: no pokes, and two Start
presses (Alpha Cammy) where the poked run presses three. Leg order in the
main run (one power-on): E (Arcade) → A, D, A2 (Training) → C, C+
(Versus) → T2 (Training) → S (Survival) → T3 (Training) → K (Akuma); so
Training, Versus, Survival and Akuma are each entered after a classic
game. This table gives the first runs (`task5-*`, `classic_poke.py` of `4dce208`); the review fix re-runs
(`task5r-*`) follow under "Re-runs", and the C+ re-run is its own row.

| Leg | Setup | Expected | Observed (poked; control) | Result | Evidence |
| --- | --- | --- | --- | --- | --- |
| A | Training P1, no cart, 3 presses on Bison | `1E`, mark 1, `+0xD2` 2; G2; no gauge; `+0xBE` 0 always; SDS and custom combo do nothing; Spiral Arrow and Cannon Spike as Alpha | mark 01, `+0xD2` 02, G2 at CRAM `0xE10` (= shadow); no gauge; 475 samples all `0000` through 20 hits, the four moves and the refill window; Spiral Arrow and Cannon Spike: same X and action words at f06/f20/f40 as the control; SDS and custom combo: no flash (brightness 95–98 against the control's 26–33) and no spend (control `0090` → `0060` → `0059`). The refill part of this row is void: the poke at `0x060536B8` did not change the GAUGE setting, so every window ran at LEVEL1 (stock stores only at `0x06076550`, the `0x30` block); see "Re-runs" | pass (refill: see re-runs) | `task5-main/main.log`, `main-A-*.png`; `task5-main-ctl/ctl.log` |
| B | A with 4 MiB | as A | identical to A: every check passed, same move words and brightness, `0000` in 475 samples (run with an earlier `classic_poke.py`; re-run below) | pass | `task5-B/B.log`, `B-A-hits.png`; `task5-B-ctl/Bctl-A-hits.png` |
| D | after A: pause, CHARACTER CHANGE, 2 presses | Alpha Cammy: blue, gauge, meter back | mark 00, `+0xD2` 00, colours 8–C not G2 (blue), gauge shown; meter `0030` → `006E` over 10 hits; refill at LEVEL1 only (the H4 store `0x060765B0` capped at `0x30`), LEVEL2/3 in the re-runs | pass | `main-D-*.png`; `task5-B/B.log` (4 MiB) |
| A2 | after D, CHARACTER CHANGE, 3 presses | classic again | mark 01, `+0xD2` 02, G2, `0000` | pass | `main-A2-*.png` |
| C | Versus: both sides on the CAMMY row, P2 mark set (Form A), mirror | only P2 green and meterless; P1 Alpha with meter | P2: mark 01, `+0xD2` 02, G2 at `0xD70`, no gauge, `0000` in every sample (214 + 177), both rounds; P1: blue (variant 1), meter `0035`/`0045` | pass (selection by Form A) | `main-C-*.png`; `ctl-C-*.png` |
| Alpha Counter | in leg C: P2 builds meter (10 Cannon Spikes), blocks P1's standing Z, then back, down-back, down + C (2 frames each), at 1 and 9 frames after the press | classic: no counter, `+0xBE` 0; control: counter fires | classic: 0 of 2, meter `0000`, P1 life unchanged; control (P2 meter `008C`): fired on the first try, meter `008C` → `0044` (−`0x48`), P1 life `004C` → `003C`, "ALPHA COUNTER" on screen | pass | `main-C-counter1-f*.png`; `ctl-C-counter1-f04.png` |
| C+ | same Versus session: P2 presses Start 4 times on the Bison row, then both take the CAMMY row | Bison row stock, no `1E`; P2 Alpha Cammy blue with a gauge | Bison row `0A 18 0A 18 0A` (pass). P2 on the CAMMY row came out classic again: mark 01, `+0xD2` 02, G2, no gauge, meter `0000` (control: blue, meter `0038`) | **fail** (see below) | `main-Cplus-*.png`; `ctl-Cplus-*.png` |
| C+ (re-run with the Versus hook) | `versus` chain, H1–H4 plus V1–V3 poked: Versus, P2 4 presses on the Bison row; both sides on the CAMMY row, P2 one press; two rounds; back on the list P2 moves off the CAMMY row and back, no press; a live round | Bison row stock; first pick classic; second pick Alpha: mark 00, blue, gauge | Bison `0A 18 0A 18 0A`. One press: `1E`, mark 01 (V3 at `0x0600B9B6` writes the mark every list frame); both rounds P2 mark 01, `+0xD2` 02, G2 at `0xD70`, `0000` in 247 samples. On return the list kept P2's count 1 and mark 01; off the row and back gave mark 00. Live: P2 mark 00, `+0xD2` 00, shadow `0xD70` `FB0C E28C CA08 B184 A100` (blue), CRAM equals the shadow, meter `0000` → `002D` over 5 hits. Control: the same inputs give Alpha throughout (mark 00, blue, `0014` then `002D`) | pass | `task5r-versus/vr.log`, `vr-Cr*-*.png`; `task5r-versus-ctl/vrctl.log` |
| E | Arcade P1, classic; fight 1 won (2 rounds), fight 2 lost (2 rounds), continue | green, no gauge, `0000` every round, fight and the continue; course, demos and loads as Alpha's | every round mark 01, `+0xD2` 02, G2, `0000` (221, 272, 165 samples); opponents `0C` then `06` in both runs; file loads equal (`PL1E_CHA.BIN`, `PL1E0.Z`, `CDMWUS1E.PAK`, `CLDEMOW.Z`, `NEXTUS06.PAK`, the continue's `CDMLUS06.PAK`, …); the round and match setup writers `0x0601E91C`/`0x0601E950` stored `0000` | pass | `main-E-*.png`; `ctl-E-*.png` |
| E+ | continue roster confirmed with no press | record pick and mark | the continue roster restarts the press count: the pick is `0A` (Bison), with the old mark `01`; the first `0A` round init cleared it (`0x06076530` writes `00`, PR `0x060763B4`); Bison stock (no G2) | pass (no leak) | `main-Eplus-roster.png`, `main.log` |
| F | from E's first classic round (state copied): lose 2 rounds, no continue, title and attract 20,000 frames | marks at the first attract round init | at game over the marks were P1 `01`, P2 `00`; the slot clear `0x0601BF2E` at the game-over screen (main `1.7.1.0`, frame 3209 of the run) zeroed both; 96 clears in total (192 mark writes), all `00`. No attract round init (`0x0607616E`) ran in 20,000 frames, in either run: the attract shown after the title is an art roll of about 16,600 frames, so no attract fight was watched. | pass by invariant (below) | `task5-attract/F.log`; `task5-attract-ctl/Fctl.log` |
| G | Arcade: P1 Alpha Cammy; P2 joins, 3 presses (classic), mirror, P2 loses both rounds | only P2 green and meterless; next CPU round P2 mark 0 | P2 presses `0A 18 1E` (`9E` → `1E`), mark 01; both mirror rounds P2 G2, `+0xD2` 02, `0000` (247 samples); P1 blue, meter `002D`; next fight's round init (P2 = CPU `0C`) cleared P2's mark (`0x06076530`), live round P2 mark 00 | pass | `task5-challenger/chal.log`, `chal-G-*.png`; control `chalctl.log` |
| Mode entry | Training (×3), Versus, Survival, Akuma, each after a classic game | both marks 00 at entry | 00 every time; the clear came earlier, at the Training Quit or the Arcade game over (`0x0601BF2E`); Survival and Akuma reached a live round (Ryu against Ken / Shin Akuma), marks 00 | pass | `main.log` (`mode entry` lines) |

Every leg's control passed all its checks (`ctl` 0 failures, `Bctl` 0,
`chalctl` 0, `Fctl` 0). The poked main run's only failures are the three
C+ checks. In the re-runs every poked run and every control had 0
failures.

Leg F is closed by an invariant, not by a watched attract fight: the
game-over clear `0x0601BF2E` zeroes both marks; the round-init cave (H2/H4)
can only clear a mark (it writes `mark AND (ID == 1E)`); and only the
`SELECT.Z` chooser (`0x06069004`, H1c; on a roster press or cursor move)
or V3 (`0x0600B9B6`, on the Versus list) sets one. Attract has neither a
roster nor the Versus list, so any attract round starts with both marks
`00`. In the logged runs the only other writes to a mark were at power-on
before the title (`0x06039FA0` and a few others, word stores across
`+0x11C`), followed by the boot slot clear; in leg F's 20,000 attract
frames only the slot clear (`0x0601BF44`/`0x0601BF48`) wrote a mark.

### C+: the mark survives a Versus rematch

The Versus list never writes `+0x11F`, and the round init keeps the mark
in a `1E` round. So once P2's mark was set for leg C, P2's next pick of
the CAMMY row in the same Versus session was classic again. The leg sets
the mark by Form A, so this is not a fault of the Part 4 hooks (without
H1d nothing sets the mark in Versus, and the Versus entry, the Training
Quit and the Arcade game over all clear it). It is a requirement on the
CAMMY-row design: its hook must write the side's mark (1 or 0) on every
Versus list confirm, or the round init must not trust the mark in Versus.
What would change: the Versus hook, not H1–H4. Resolved by V3: see the
"C+ (re-run with the Versus hook)" row above.

### Alpha Counter

Input (found on the stock run `task5-acexplore`, P2 Alpha Cammy with a
full gauge): while blocking, back, down-back, down + kick. Forward,
down-forward, down; down, down-forward, forward; and down, down-back,
back did not fire. It fired at gaps of 1 and 9 frames after the
attacker's press ended, not at 5. In the control it spent `0x48` through
the gain function's add `0x060807F8`, called from `PLAYER.Z` with PR
`0x0608047A` (the `bsr` at `0x06080476`). Neither `0x06080680` nor
`0x06080704` ran in either run. Classic Cammy's counter fails because her
meter is `0000`; the test that refuses it was not traced. The two runs
reach the attempt at different screen positions (their earlier hits
differ), so the comparison is the same input at the same gap, not a
frame-identical state.

The first runs counted a counter as fired on a drop in P1's life alone.
The re-run (`task5r-main{,-ctl}`) also requires P2's meter to drop over
the attempt, and logs P2's life and action words at the attempt and after.
A first re-run attempt (`task5r0-*`, discarded) showed the life word is
signed: the control's counter fired ("ALPHA COUNTER" on
`task5r0-main-ctl/ctl-C-counter1-f08.png`, P2 meter `0090` →
`0048`) and KO'd P1, life `0005` → `FFFF`, which an unsigned compare
missed. The test now compares signed words, and all six re-runs were
repeated with that revision.

### Other observations

- Versus has no `SELECT.Z`: `0x06066000` reads `4F22E063`/`2FE6E308`
  there and `OPENING.Z` sits at `0x06068000`; after a match the game
  returns to the list. The Versus flag `0x0604F3B3` is `01`.
- The first runs poked `0x060536B8` as the Training gauge setting. That
  was the wrong byte: the GAUGE setting the refill reads is `0x060536C1`
  (see "Training refill" below). Those runs showed only the LEVEL1 cap:
  every stock refill store was `0x06076550` (the `0x30` block) and the
  poked D-fight's H4 store `0x060765B0` capped at `0x30`. Writing `00` to
  `0x060536B8` (it read `01` in the live round) stopped the refill; that
  reader was not traced.
- The CPU's meter differed between poked and control Arcade runs (P2
  `000A` against `0000` in fight 1). Only P1's inputs are matched; the
  CPU's behaviour is not.
- `classic_poke.py` changed during the first runs: legs B and its
  control ran with an earlier revision. The review fix re-ran them with
  the revision committed in this fix (`task5r-B`, `task5r-B-ctl`).

### Training refill (review fix round 1)

The review found that the first runs never set the gauge level. The
refill routine (`PLAYER.Z` from `0x060764D8`) loads base `0x060536B8`
at `0x060764F8` and reads the setting at base + 9 (`0x060536C1`), or
base + `0x0C` when base + 4 is set (base + 4 read `00` in the menu
dumps). `0x06076522` then moves the setting to r4: 0 runs the `0x30`
block (store `0x06076550`), 1 the `0x60` block (`0x06076580`), 2 the
`0x90` block (`0x060765B0`). H4 replaces the three blocks with one whose
cap is `0x30 × (setting + 1)` and whose store is `0x060765B0`.

The Training menu's GAUGE row is cursor row 6 (`0x060536BA`); right and
left step `0x060536C1` through 0, 1, 2 (LEVEL1–3); `g-row5.png` shows
the row (`task5-gauge`, stock, `gauge.py`). A first stock check from a saved menu state (`gauge2.py`,
`g2.log`) refilled P1 to `0x60`, `0x90` and `0x30`.

`classic_poke.py` now sets each level in the menu (pause, MENU, down to
GAUGE, right or left, up to NORMAL MODE, A) in the order LEVEL2, LEVEL3,
LEVEL1, sets P1's meter to 0 by a route poke, and samples P1's meter every
30 frames for 240 frames, with R0 and R14 logged at `0x06076522`. Each
NORMAL MODE restart runs the round init again (two passes), so the poked
runs re-write H2/H4/H3a by `onhit` (6 writes per window); the H4 store
`0x060765B0` in each poked Alpha window shows H4 was in place.

| Run | P1 | LEVEL2 | LEVEL3 | LEVEL1 | Stores (P1 meter) |
| --- | --- | --- | --- | --- | --- |
| `task5r-B-ctl` A, D (stock, 4 MiB) | Alpha | `1e 3c 5a 60 …` → `0060` | `… 78 90` → `0090` | `1e 30` → `0030` | `0x06076580` n=192 `1..60`; `0x060765B0` n=288 `1..90`; `0x06076550` n=96 `1..30` |
| `task5r-B` D (H4, 4 MiB) | Alpha | `0060` | `0090` | `0030` | all at `0x060765B0`: n=192 `1..60`, 288 `1..90`, 96 `1..30` |
| `task5r-B` A (H4, 4 MiB) | classic | `0000` | `0000` | `0000` | none from the refill |
| `task5r-main-ctl` A, D (stock, no cart) | Alpha | `0060` | `0090` | `0030` | as `task5r-B-ctl` |
| `task5r-main` D (H4, no cart) | Alpha | `0060` | `0090` | `0030` | as `task5r-B` D |
| `task5r-main` A (H4, no cart) | classic | `0000` | `0000` | `0000` | none from the refill |

Store counts are watch events, two per word store (`0x30` stores → n=96).

R0 at `0x06076522` read 1, 2 and 0 in the three windows, once a frame,
always with R14 = P1: the refill ran only for P1 (the Training dummy P2
was not refilled). Part 4's check "the rewritten refill still refills
Alpha Cammy … to `0x30`/`0x60`/`0x90`" is met for Alpha Cammy on P1; other
fighters were not run.

### Re-runs (review fix round 1)

All six ran from a cold boot with this fix's `classic_poke.py`
(`774365bb…c06f`); boot was frame-locked as before (Start at frame 1785).

| Run | Chain | Result | Notes |
| --- | --- | --- | --- |
| `task5r-main` / `task5r-main-ctl` | main, no cart | 0 failures (146 checks) / 0 failures (111 checks) | Legs E, E+, A, D, A2, C, T2, S, T3, K as in the first runs, except: leg A's and D's refill as in "Training refill" above; leg C quits after the Alpha Counter check (no C+); E-fight3 is labelled with no classic side in both runs (E+ picked `0A`). Alpha Counter: classic 0 of 2, P2 meter `0000`, P1 life `0001` unchanged (P2's Cannon Spikes and hits had landed); control fired on the second try (gap 9): P2 meter `007A` → `0032`, P1 life `005A` → `004C`, P2 action `01000704`. 9 rosters; 120 `onhit` writes (40 round-init passes: the six refill windows add 36 writes to the first run's 96, and leg C's rounds and C+, gone, took 12). Every mode entry after a classic game had both marks `00`. |
| `task5r-B` / `task5r-B-ctl` | training, 4 MiB | 0 failures / 0 failures | Leg A as the first B: classic `0000` in all 415 fight samples and 319 refill samples; move X and action words identical to the first B; the control's brightness within 2 of the first B-ctl. Refill as in "Training refill" above. `Cart: 4MiB Extended RAM` in both `mednafen.log` files |
| `task5r-versus` / `task5r-versus-ctl` | versus, no cart | 0 failures / 0 failures | The "C+ (re-run with the Versus hook)" row above |

### Commands

```sh
E=$PWD/local/evidence/EXP-0047
DEF="$PWD/build/EXP-0045/image/Street Fighter Collection (USA) (Disc 2).cue"
# one run: RUN=$E/DIR; mkdir -p $RUN
#   [GOLD_CART=extram4] bash research/experiments/EXP-0028/launch.sh $RUN "$DEF"; sleep 2
#   ./invenv.sh python -B research/experiments/EXP-0047/classic_poke.py $RUN LABEL CHAIN [ARGS] > $RUN/LABEL.log
#   kill "$(cat $RUN/mednafen.pid)" "$(cat $RUN/fifo-holder.pid)"
# DIR                  LABEL   CHAIN       ARGS
# task5-main           main    main
# task5-main-ctl       ctl     main        --control
# task5-B              B       training    (GOLD_CART=extram4)
# task5-B-ctl          Bctl    training    --control (GOLD_CART=extram4)
# task5-challenger     chal    challenger
# task5-challenger-ctl chalctl challenger  --control
# task5-attract        F       attract     --from $E/task5-attract/from-main-E-fight1-live.mc0
# task5-attract-ctl    Fctl    attract     --control --from $E/task5-attract-ctl/from-ctl-E-fight1-live.mc0
# (the two from-*.mc0 files are copies of task5-main{,-ctl}/*-E-fight1-live.mc0)
# Review fix round 1 (classic_poke.py as committed with this fix):
# task5r-main          main    main
# task5r-main-ctl      ctl     main        --control
# task5r-B             B       training    (GOLD_CART=extram4)
# task5r-B-ctl         Bctl    training    --control (GOLD_CART=extram4)
# task5r-versus        vr      versus
# task5r-versus-ctl    vrctl   versus      --control
./invenv.sh pytest -q tests/unit/test_exp0047_classic_poke.py
```

The first runs (`task5-*`) used `classic_poke.py` as committed in
`4dce208` (legs B and B-ctl an earlier revision). The `task5r-*` runs
used this fix's revision. Its main chain no longer runs the first C+ (leg
C now quits after the Alpha Counter check); the `versus` chain replaces it.
`task5-gauge` holds the menu exploration (`gauge.py`, `gauge2.py`, kept
beside their logs).

Exploration runs (scripts in the session scratch space, not kept):
`task5-explore` (mode rows, menus, P2 grid), `task5-vexplore` (Versus
flag and residency), `task5-acexplore` (`ac4.log`: the Alpha Counter
input search), `task5-vdbg{,-ctl}` (legs C and C+ from a mode-select
state).

### Evidence (`local/evidence/EXP-0047/`)

`task5-hashes.sha256` (55,162 bytes,
`7f4d2b010cec6f2453b0967cfdab859c4e3e4d7e6a6c202454e216a28472ed12`)
lists the SHA-256 of all 570 logs, screenshots, states and meter tables
of the Task 5 runs. Key files:

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `task5-main/main.log` | 101454 | `29faf59326c092127b5d4bf5442c26d84ff1810815500f780f67a92168a383fe` |
| `task5-main-ctl/ctl.log` | 78366 | `18253f737668d7b10a271676e93447e87650829ea06fdfa3fb534690cea082c5` |
| `task5-B/B.log` | 28429 | `9ac052140611d473892e269d08c8c569eb2ef3f3094ab49ec559679e9dfc8d5e` |
| `task5-B-ctl/Bctl.log` | 24137 | `9ee19a81ef1445948c8b0de87f4ca58efb32e174ddf970366662b3fb591c7845` |
| `task5-challenger/chal.log` | 29333 | `5e3de78a0621fd2409b653ce88d49d866900f996767250d9c267fe32995c4eff` |
| `task5-challenger-ctl/chalctl.log` | 23207 | `69489ed1130cbb335d120101c2ef8757b141a684adbc0ed2a35cb21193cfa846` |
| `task5-attract/F.log` | 32904 | `35ee626288c34a28a38cdde303fcaa9dd5e3f0a6022eecaa997be0e2dbfa08d2` |
| `task5-attract-ctl/Fctl.log` | 32320 | `c879180971c8b33b2253776dd6fc5856c51615072c03a27924747c309d238121` |
| `task5-attract/from-main-E-fight1-live.mc0` | 2243699 | `6203233bc14dafe15771e9632bf720e1b6eb5516e8c46c2a97bb300e92ebf569` |
| `task5-attract-ctl/from-ctl-E-fight1-live.mc0` | 2247972 | `fe1eb96d1254b68905611d2c0722983bab58de2ae6139a9e9894d49340b32085` |
| `task5-B/B-A-hits.png` (classic, 4 MiB) | 27486 | `eeca66959ea0f7ca56d067f1129b877d88b4b70b4218b040a94dd80e84c24950` |
| `task5-B-ctl/Bctl-A-hits.png` (Alpha, 4 MiB) | 27377 | `7523a6877471d60aba02f8218b185955fc926cb08e54930c979ea60241ae3e2c` |
| `task5-main/main-E-fight1-round1.png` | 27577 | `9e0bde09b16cfd4ef32511552c372967def43f0d6eabadb3193771ee4d986731` |
| `task5-main-ctl/ctl-E-fight1-round1.png` | 27614 | `d3e018738d43cb571cabb67c66625ce7822dd7cdc498e95730c1980d26e834ef` |
| `task5-main/main-C-counter1-f04.png` | 17894 | `12abbd48ab4ae84dfec6831abd6cfc80e49fa5844ddc4f34fe800f8e8dc073de` |
| `task5-main-ctl/ctl-C-counter1-f04.png` | 17916 | `31e54671b71e7079ed59532e3baced19e730016f25a12b59db2c58f96a681be4` |
| `task5-main/main-Cplus-live.png` | 31970 | `e85fc8366e367a7b54f470b8ea23abb10fec2c2c867d3f7c778989bfce950401` |
| `task5-challenger/chal-G-mirror-live.png` | 27138 | `6a348eae7b56861c2ec80056d8a03efb273796ed9dfa0541edc692763b8cb1cb` |
| `task5-vexplore/vx.log` | 14695 | `945a487e44f424ded1709ffa692d792384c876f03ef618237202ef0436efaa15` |
| `task5-acexplore/ac4.log` | 4106 | `9e74a1dcf52131ac3c1112ed9a319501737b23dda78e3b83abb87b088a89c838` |
| `task5-vdbg/vd.log` | 15422 | `44997819cb9418ebe9c896679fab22161629f8b4da824ad31515bb6774bea344` |
| `task5-vdbg-ctl/vd.log` | 13648 | `a74f8be86607900c0a7bb34a573ed1147cc48725975f14888e6e547f0f792fb1` |
| `task5-tdd/red.txt` (no module yet) | 311 | `48385e5a283d69be6083768fd9487d9fd846e96ee48fefa478da301a58381967` |
| `task5-tdd/green.txt` | 98 | `9310d484212a1fe2c33b4b8accdf50a2639f09ba039354f8448f8aa8d173e1ff` |
| `task5-tdd/red-store.txt` (decoder removed) | 461 | `80bc2e769d3318c66f3263113341e794e25240098e8b6e54811b17060448d481` |
| `task5-tdd/green-store.txt` | 98 | `d69b6f69e04bc0a56bc320b823fe9ffa437ecb7e0a2d05a2ace978766d34d550` |

Review fix round 1: `task5r-hashes.sha256` (78,332 bytes,
`a7afd441e04376b8c58460f6ec6ddb32253038dd9146311e03781cc64c6f2351`)
lists the SHA-256 of all 798 logs, screenshots, states, meter tables and
scripts of `task5r-*`, `task5r0-*` (the discarded attempt) and
`task5-gauge`. Key files:

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `task5r-main/main.log` | 101650 | `66571dfee239dd3aa6af77ca0b15667f686f94060d23d32b3a9c8f8fce592aed` |
| `task5r-main-ctl/ctl.log` | 78095 | `eae13bb069ec028e5a7907b1b9f1b11167760f394042393c7b41b01dac476252` |
| `task5r-B/B.log` | 34986 | `1304b6753cfdfc11e93fa00ad21966de7ae159117dbabe70157e31c92f143c98` |
| `task5r-B-ctl/Bctl.log` | 28947 | `4ec84e1cc1dc998c80e7ea529c832611b90fd4f7e05fb0acb39f735dd01b6e54` |
| `task5r-versus/vr.log` | 227646 | `be424e0206ad41955e1228856514892538782499fa918b6c6dc053ec2e6429b7` |
| `task5r-versus-ctl/vrctl.log` | 24565 | `b3edeaaf728e92e01a67dee98b0a474bf8ada2de6d91e922c2f6729ccc7c9eb3` |
| `task5r-versus/vr-Cr-live.png` (P2 classic) | 17092 | `4a21587e27843743a4d4b341365b92eb8bf246ae37fddfb2934dc6a44133d1df` |
| `task5r-versus/vr-Cr2-live.png` (P2 Alpha after classic) | 31963 | `5521688374f81f9eec41a615cb43bf1489ba71d1d959023923541b336766fa71` |
| `task5r-versus-ctl/vrctl-Cr2-live.png` | 31966 | `6d6f259bc440ead1da880398e1b5a11659da7e778272c7dfe0f02acc9bcb4789` |
| `task5r-main-ctl/ctl-C-counter2-f08.png` | 17917 | `75ad45d3a39ec12680e68aec5d771b3ac439b635a58902f96cbcb3247e2de107` |
| `task5r-main/main-C-counter2-f08.png` | 18750 | `77f4c75acb75102b5a3545f7cfcdfae3a72b0889a7c3835223590618b63b9685` |
| `task5r0-main-ctl/ctl-C-counter1-f08.png` | 18026 | `98aeb949210e0c6bb43e65f846fc5709809ab650f0276a5beae2db1222336387` |
| `task5r0-main-ctl/ctl.log` | 56535 | `23412c5768950137aaa130b38f6c52d588481fed529d0037d8bbc14e498983e5` |
| `task5-gauge/g.log` | 15259 | `c3ceaf819d3493e15db6db37db2f761b266dd9f1ce62fd3e7ab3053afd2218e5` |
| `task5-gauge/g2.log` | 728 | `6b1b0ad9414a282ebee7ddaf2c15b300e1bfc6f86dc941c62489e48c8bc8572b` |
| `task5-gauge/g-row5.png` | 24806 | `979d6bd1f47523b34c7106dbf7eb83424ccf1035fdf23e3a2f892914fbfa3546` |
| `task5-gauge/gauge.py` | 841 | `e251eaa6e1ec8cfde01b13cab068669e813dc538d58007f51bad7a1d523168a0` |
| `task5-gauge/gauge2.py` | 1827 | `f39469afa1bee3d86b80db31445a5221caf4457197140b56f9b63e7b1b6d9fc9` |
| `task5-tdd/red-signed-life.txt` | 209 | `91ded4cd497d851262904b78bb338c1ed9f153e929dfe2c10095f181fd4dd004` |
| `task5-tdd/green-signed-life.txt` | 19 | `734f5dc5230c178f374d101445378ee78110db1c63aceb3784bd356a136ce854` |

## EXP-0047 conclusion

Scope: Mednafen only (no physical Saturn), the default image, no cart
and the 4 MiB Expansion RAM cart (Training legs only; other carts not
run). Classic Cammy was played by P1 in Training and Arcade and by P2 in
the Arcade challenger and Versus; P1 classic in Versus was also live in
Part 4b's M2 (mark 1, `+0xD2` 2, G2, no gauge). The
Versus route is Part 4b's hook (V1, V1b, V2, V3: a Start press on the
CAMMY list row; Bison's Versus cell gives no Cammy and H1d is dropped),
proved by Task 4b's legs and by Part 5's C+ re-run with Part 4's hooks. No
image or disc byte changed; the design ran as RAM pokes.

Confirmed:

- The Bison cell's Start-press count picks one of six `SELECT.Z` grids
  and does not reach the fight (Part 1). Classic Cammy is `1E` plus a
  per-side mark `+0x11F`.
- `+0xD2` non-zero removes the gauge only (Part 2: "+0x0D2 alone is
  gauge-only"); meter gain and supers stop because of H3/H4 and the zero
  meter. The design's value 2 behaves like 1 in every reader.
- G2 is written to the side's save-buffer colours 8–C at each round init
  and reaches CRAM (Parts 3–5).
- The Part 4 hooks H1a–H1c, H2, H3a, H3b and H4, run as Form B code
  pokes, give classic Cammy on the third press of the Bison cell in
  Arcade and Training, on P1 and on P2 (challenger): green, no gauge,
  `+0xBE` `0000` in every 10-frame sample, no super, custom combo or Alpha
  Counter, Spiral Arrow and Cannon Spike unchanged. The Arcade course
  matched Alpha Cammy's for the two opponents fought (`0C`, `06`) and the
  file loads. Two presses still give Alpha Cammy, blue with a working
  meter, in the same session. Only the Training chain ran with 4 MiB (leg B: legs A and D and the
  refill); the other legs ran with no cart only.
- The rewritten Training refill (H4) refills Alpha Cammy (P1) to `0x60`
  at GAUGE LEVEL2, `0x90` at LEVEL3 and `0x30` at LEVEL1, as stock does,
  with the level set in the Training menu; classic Cammy stays `0000` at
  all three. No cart and 4 MiB.
- With Task 4b's V1–V3 poked beside H1–H4, one Start press on the Versus
  CAMMY row gives P2 classic Cammy for a full match, and the next pick of
  that row with no press in the same session gives Alpha Cammy (mark 00,
  blue, meter). Bison's Versus row stays stock.
- Leak paths closed in the emulator: the Arcade continue (no press gives
  `0A` and the round init clears the mark), every mode entry after a
  classic game (the Quit and game-over slot clears), the challenger who
  loses (the next CPU round init clears the mark). Attract is closed by
  invariant, not by observation: the game-over clear, the round-init
  clear-only rule, and only the chooser or V3 set a mark; no attract
  fight was observed in 20,000 frames.

Not proved, for CAM-015 and Colin:

- Versus beyond the C+ re-run: a P2 pick with two
  or three presses, and the Alpha Counter with the V1–V3 route (leg C set
  the mark in RAM). Task 4b's own proof covers some of these
  ([Part 4b](#part-4b--versus-the-cammy-row-task-4b)).
- A 4 MiB run with a write watch on the two `0.BIN` caves,
  `0x0600B9A4..B9C3` (V3) and `0x0600BBA0..BBBF` (H3b).
- H4's refill for fighters other than Cammy, and for P2: the refill
  routine ran only for P1 in Training (R14 = P1 at `0x06076522` in every
  sample), and only Alpha Cammy was tested.
- The build itself (CAM-015): the same bytes written into `SELECT.Z`,
  `PLAYER.Z` and `0.BIN` in the image, then these legs re-run on the
  built image, including a cache check (Form B poked before the code ran).
- A classic vs classic mirror match and the challenger-wins case (no leg
  ran either).
- Survival and Akuma keep the stock table (no classic Cammy there).
- What refuses classic Cammy's Alpha Counter (only her zero meter was
  shown). Colin decided the counter must fail for classic Cammy, and it
  does because her meter is 0. If it must also fail with meter, it needs
  its own gate near `0x06080476`.
- 1 MiB and other carts; a physical Saturn run (Colin's).
- For Colin (CAM-015): the fallback "super-start gates (about 72 bytes)"
  no longer has a 32-byte `0.BIN` run, because V3 took it. H3b also skips
  the meter spend, so if classic Cammy ever had meter, her counters would
  not drain it.
