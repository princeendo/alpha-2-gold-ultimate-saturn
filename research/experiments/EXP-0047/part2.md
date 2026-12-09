# EXP-0047 Part 2 — What turns the meter off for `18` (CAM-014 Task 2)

Task: CAM-014 Task 2
Status: DONE with open questions
Confidence: CONFIRMED for the gauge switch and for the combined
`NO_METER` on Cammy (emulator, matched pokes, static); SUPPORTED for "no
super is overlay code" in `18` (static survey plus runtime PC logs on
`0A` and `18` only)

No image or disc byte is changed. Every change below is a RAM poke in the
emulator.

## Observation and hypothesis

EXP-0046 saw classic M. Bison (`18`) with no gauge and no Psycho Crusher.
The P1 slot differed from `0A` in `+0x0D2` (`00`/`01`), `+0x039`,
`+0x03A`, `+0x077`, `+0x07D` and pointer words (EXP-0046 `ram-0A.bin`,
`ram-18.bin`). H1: slot `+0x0D2 = 01` is the classic flag that removes the
gauge, meter gain and supers.

## Controlled change and prediction

Run `0A` in Training with `+0x0D2` poked to `01`, against the same run
with no poke. If H1 holds, the poked run shows no gauge, `+0xBF` staying
`00` through 20 heavy punches, and no super after `+0xBF = 0x90`.

## Inputs, tool versions, and configuration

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

### Checkpoint `task2-bison-cell-default.mc0`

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

## Step 1: who reads and writes `+0x0D2` (static and runtime)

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

## Steps 2–3: matched runs (`0A` unless noted)

Each run: restore the checkpoint, `PRESSES` Start presses, confirm, NORMAL
MODE, live round + 30 frames; poke; 20 × (walk to within `0x50`, Z for 4,
40 idle); `+0xBF = 0x90`; Psycho Crusher input; 120 frames;
`+0xBF = 0x90`; custom combo Y+Z+C (MP+HP+HK) for 4 frames; 240 frames.
The meter word `+0xBE` is logged every 10 frames. Brightness is the mean
RGB of every sixth frame, 0–60 after the input. Training's dummy life does
not fall, so a hit is counted when P2's `+0x04`–`+0x07` change 6 frames
after the punch.

### Pokes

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

### Results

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
  frame up to `0x30`, the Training meter setting at `0x060536B8`); at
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

### Why `18` has no super: the overlays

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

## Fix round: `NO_METER` on Cammy (`1E`, runs K and L)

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

### Meter hook points (from the K/L write and read logs)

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
  `0x060536B8`). The stores are `0x06076550`, `0x06076580` and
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

## Conclusion: `NO_METER`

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

## For research_log

- **H1 (`+0x0D2 = 01` removes gauge, meter gain and supers): partly
  rejected.** It removes the gauge only (runs B and C against A). Meter
  gain and the `0A` super and custom combo continue.
- **"`18` gains no meter": rejected.** Stock `18`'s `+0xBE` rises
  `0x30` → `0x90` in Training, the same as `0A` (run D). Only the display
  is missing.
- **`+0x039 = 03`, `+0x03A = 80`, `+0x07D = 20` (the `18` values) on
  `0A`, poked at the live round: no effect on meter gain, the super or the
  custom combo, and the gauge bar kept updating (E, F, H).** The gauge
  frame is drawn once at round start (`0x060256D0`), before a live poke,
  so whether these bytes could hide it was not tested. They look like
  per-move state: P2 (Ken in both runs) also differs at `+0x077` and
  `+0x07D` between the EXP-0046 dumps.
- **`+0x077 = 02` on `0A`: rejected, crashes** (SH-2 exception
  `0x06036EB4` at the poke frame, run G).
- **Custom combo input X+Y+A and X+A+B: no activation** on `0A` with a
  full meter; Y+Z+C activated it (`task2-cc-explore`). L, R and L+R did
  nothing. So X+Y+A is not a custom combo input here.
- **`0x06079EEC` (`+0xD2` reader) is the custom-combo gate: rejected**:
  the custom combo works on `0A` with `+0xD2 = 01`.
- **Cammy inputs with 2-frame steps, or with the kick pressed together
  with the last direction right after a neutral frame: no special** (a
  standing kick). Holding the last direction 4 frames first works
  (`task2-move-explore`; first K/L runs).

## Open questions

- What the `PLAYER.Z` readers `0x06079EEC`, `0x0607B488`, `0x0607B5D0`,
  `0x0607F0E6` and `0x0607F452` gate.
- What the round and match setup writers `0x0601E91C` and `0x06021C54`
  write outside Training, and whether Arcade starts the meter above 0.
- Whether gating `0x060807AC` on `+0xD2` (the proposed build hook) has
  side effects on P2 or on the CPU.
- Why `PL1F0.Z` has `+0xD2 = 1` with Alpha-style meter code.
- `0x060191AE(side, 42)` as the MAX cue (sound was muted).
- Arcade, Versus, P2 side, 4 MiB and hardware were not run.

## Evidence (`local/evidence/EXP-0047/` unless the path says otherwise)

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

## Reproduction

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
