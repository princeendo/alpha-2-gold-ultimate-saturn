# EXP-0044 — What raises the rival counter `+0xE4`

Task: CAM-011
Status: DONE
Confidence: SUPPORTED (static read and Mednafen write watchpoints on the stock image; unpoked Cammy runs on the default image, no cart and 4 MiB, P1; emulator only)

## Observation and hypothesis

CAM-009 (EXP-0043) reached Cammy's Dhalsim scene only with the human counter
`+0xE4` poked to 5. The stock rival check `0x0602431C` (EXP-0041) needs the
rival's bit clear in `G+0x50`, human `+0xE4` ≥ 5, `G+0x1C` = 0 and human
`+0xD3` = 0. The counter stayed `00` in every unpoked run, and every harness
win was on time.

Hypothesis (plan Task 1): the writers of slot `+0xE4` can be found by
reading how the rival check accesses it, then scanning `0.BIN` for the same
access. Then (Task 2) a matched control on the stock image: time over does
not write it, and some other finish does.

Colin's lead (2026-12-08, recorded as a lead, then tested): the mid-boss
needs five matches won without losing a round and at least five super
combo wins.

## Controlled change and prediction

No disc byte changed. The variable in the emulator runs is the finish of
each round, from one stock checkpoint: time over, normal KO, special-move
KO, super-combo KO, or a lost round. Harness pokes, as in the earlier
gates: the CPU's life words (`0x0604F9E0`) set to 1 so the first hit KOs,
the round timer (`0x0604F3CD`) set to 1 for time over, P1's life words
(`0x0604F5E0`) set to 1 for a lost round, and P1's super meter
(`+0xBF`, `0x0604F643`) set to `0x90` (level 3, MAX on the HUD) for a super
finish. No run poked `+0xE4`, `+0xD3`, `+0xE9`, or any `G` field that the
rival check or the increment reads. The round timer `0x0604F3CD` is
`G+0x49`, which neither reads. (The first version of this sentence said "or
any `G` field". The 2026-12-08 gate review corrected it.)

## Inputs, tool versions, and configuration

| Input | Bytes | SHA-256 |
| --- | ---: | --- |
| Stock Track 1 (`local/disc_images/saturn_gold_us/`) | 472,573,248 | `75207b448782106373899c626596620fc899d0a0b68de93a053d7fb3211f60f9` |
| Stock Track 2 | 8,662,416 | `77f50b8433e190e1e597fa0fad99cfa15d66c67c56f1a63b161438447bcb5ae2` |
| CUE (stock and default image) | 250 | `a5f0d6fd78dd1b3ea0c6089fe3620082785e496014bf8a1bf489c79919671345` |
| Stock `0.BIN` (`build/EXP-0041/files/`, from the SRC-001 disc; file hash as in EXP-0005) | 291,368 | `01f65b36014d66db8e5eed2186ef0a98f8ec908dfe6eb7524b29acb0bf64537d` |
| Default image Track 1 (`build/EXP-0043/image/`, `--cammy-demo final`) | 481,327,392 | `effdbe1fe68fe8543d8533ae7906b43feab495a75d9c2e5e35b5b8c7d9db907f` |
| Default image `0.BIN` (`build/EXP-0043/image-files/`) | 291,368 | `71484d5188c2966d9a0171860ba46466e9333579993719fdff610cc0fb0af983` |
| Stock checkpoint: EXP-0039 `bison-none/fight1-active.mc0` (stock Bison vs Ken, round 1 live, no cart) | 2,316,726 | `86381c66d2e10d489a777ae06546702636f9c0f7dcd5a6cbb2fe02f0b7bd760d` |
| Default checkpoint, no cart: EXP-0043 `cammy-none-clear/fight1-active.mc0` (Cammy vs Birdie) | 2,340,953 | `58dc9d709f1cb9fc4ce49d178409921fadfb8d6389be6374ee86673f6b8beeb3` |
| Default checkpoint, 4 MiB: `cammy-4m-select-1/fight1-active.mc0` (made here) | 2,344,194 | `458ace90b1d4ccda6e23a97ec36db799de08f3c2d7e6c31c809267c8db9f698e` |
| Work-RAM dump at the stock checkpoint (`build/EXP-0044/ram-stock-fight1.bin`) | 1,048,576 | `a68b02665d0113d8475bb1d17b12cc104ad8803d7bf10611d187bbe1f34a58bf` |

- Mednafen 1.32.1 agent build `2fc3d547354b4506c59da282d0aeedda63ac02b515d9c5150648ed738b0aeaaf`,
  started by the EXP-0025 `launch.sh` (SDL dummy video and audio,
  `-sound.volume 0`, isolated profile from `local/mednafen/gold-us`,
  `GOLD_CART` `none` or `extram4`). The 4 MiB runs' `mednafen.log` reads
  `Cart: 4MiB Extended RAM`.
- Night Warriors Deluxe SH-2 disassembler `tools/sh2/disasm.py` at
  `876cd71192cd0c6e6df979bf402169d14db3471d` (read-only, unchanged;
  file SHA-256 `79fa74ad…71fc`), as in EXP-0041/0042.
- The stock checkpoint is reused from EXP-0039 (made by the same build from
  the stock disc), in place of the plan's new one: it is the first fight
  with round 1 live, which is what Task 2 asks for. Default-image
  checkpoints were not restored into the stock image.

New tools here:

- [scan_e4.py](scan_e4.py) lists every PC-relative load of literal `0x00E4`
  (the rival check's access) and of the absolute counter addresses, with the
  next instructions, marking stores through `@(r0,Rn)`. `--offset` scans
  another field.
- [xref.py](xref.py) lists long literals, their loads, and `bsr`/`bra` to
  code addresses.
- [e4_trace.py](e4_trace.py) restores a checkpoint, logs write watchpoints
  on both counters and PC hits on the writers, and finishes each round as
  told (`timeover`, `ko`, `special`, `super`, `lose`, comma lists per round).
  Its docstring lists every option.
- [select_route.sh](select_route.sh) repeats the EXP-0043 Cammy selection
  until Dhalsim is 4th or later on the course.

## Task 1: static writers

The rival check reads the counter as `mov.w @(0x06024426),r0` (literal
`0x00E4`, loaded at `0x0602436C`) and `mov.b @(r0,r14),r3` at
`0x0602436E`, where `r14` is the human slot. `scan_e4.py` found ten uses of
the pattern in stock `0.BIN` and no absolute-address literal. It only matches
a literal `0x00E4`. The gate review found stores that reach `+0xE4` through
`add #imm` chains on `r0` (listed after the table).

| PC | Access | Reading |
| --- | --- | --- |
| `0x0600FD64`…`0x0600FDBA` (6) | word bit-field ANDs at `+0xE4` | Function `0x0600FD30` on `r4` = `0x060539C0`, not a slot |
| `0x06023052` | read, index into a pointer table | Function `0x06023038` |
| `0x060230FC` | `mov.b r4,@(r0,r14)`: `+0xE4` = `rand & 3` | Function `0x06023082` when `r14+0x0C` ≠ 0. Dynamically `r14` = `G` (`0x0604F384`), so it writes `G+0xE4`, not a slot |
| `0x0602436C` | read | The rival check |
| `0x06028C50` | `mov.b @(r0,r4),r1; add #1,r1; mov.b r1,@(r0,r4)` | **The increment** |

The literal scan missed these stores. The gate review (2026-12-08) found
them by tracking `r0` through `add #imm` chains, and the offsets were
checked again with the disassembler:

- `0x0601E3F8` in `0x0601E3CC`. Starting from `r0 = 0xA1`, the chain passes
  `0xD3`, `0xE7` and `0xE4`, then `0xE5`, `0xE6` and on to `0xE9`. It stores
  `r5 = 0` (`mov #0,r5` at `0x0601E3DA`) at each of these offsets. It is
  called twice, by `bsr` at `0x0601E288` and `0x0601E292`, with
  `r4 = @r15` and `@(4,r15)`, which `0x0601E204`–`0x0601E21A` set to
  `0x0604F584` and `0x0604F584 + 0x400`. So it **clears `+0xE4`, `+0xD3`
  and `+0xE9` on both human slots**. When it runs (run start, match start,
  or a continue) was not traced.
- `0x0601D2F2` in `0x0601D2BA` (reached by `bra` at `0x0601D2A4`,
  `r14` = the slot in `r5`). The chain `0xA4 → … → 0xD3 → 0xE7 → 0xE4`
  stores `r13 = 0`. **A second clear of `+0xE4`.** Its trigger was not
  traced.
- `G+0xE4` stores (the offset is checked; that the base is `G` comes from
  the reviewer's trace): `0x06022F84` and `0x06022F8C` in `0x06022EF8`,
  `0x060230EE`, and `0x0601E1F2`.

No `add`-chained store increments `+0xE4`. `0x06028C50` remains the only
increment found.

The increment function `0x06028C10(slot)`:

1. returns at once if slot `+0x15F` = `0x0B`;
2. computes a return value from `0x0604CEE0[+0x24D / 2]`, or
   `0x0604CEE4[+0xCD >> 4]` when `+0x24D` = 6 (the round's victory mark;
   the caller stores it at slot `+0xB4` and passes it to `0x0602F3CC`);
3. returns if `G+0x1B` = 3 (two humans);
4. `+0xE4` += 1, and `+0xE5` += 1 when `+0x24D` = 6.

Its only caller is `0x0601FD48` (literal `0x0601FE5C`, load at
`0x0601FD5C`), reached at each round result from `0x0601FA38` with
`r4` = `G`. It calls the increment, with the slot from `*0x06053964`, only
when `G+0x64` ≠ 0. `G+0x64` is a countdown that `0x0601FE30` decrements.
Two functions set it to `0x90`: `0x06028AE8` and `0x06028B86`, each only
when `G+0xA8` = 0 (once per round). Neither is called from `0.BIN`. In the
work-RAM dump the battle code calls `0x06028AE8` from `0x06085CB4`,
`0x06085CEC` and `0x06085D1C`, and `0x06028B86` from `0x06076814`.

The KO block that contains the `0x06028AE8` calls starts at `0x06085C4C`.
It runs once the defender's life word goes negative. It writes a finish type
to both slots' `+0x15F`:

- `0x10` if the attacker's `+0x49` is set;
- otherwise attack record `+0x15` if `0x060A18B6` = 0;
- otherwise `0x0B` or `0x07`.

It arms the timer in two cases:

- attacker `+0x49` set (then `+0x24D` = 6);
- attack record `+0x08` & `0x40`, `G+0x4E` = 0 and record `+0x16` ≠ 0
  (then `G+0x6B` = level − 1).

**Static decision:** one increment writer (two more stores clear the counter
to 0; see above), with a readable gate: a KO by
an attack whose record has the level byte `+0x16` (a super combo), or by an
attacker with `+0x49` set, arms `G+0x64`. The round result then raises the
winner's `+0xE4` by 1, unless the finish type is `0x0B`. The plan's
Task 2 order (KO, super, perfect, 2–0) was kept, with a special-move KO
added because the static read names it.

## Task 2: dynamic writer, stock image, stock Bison

Run directory `local/evidence/EXP-0044/stock-bison/`, one emulator session,
each run restoring `fight1-active.mc0` (Bison vs Ken, `ids (0A, 01)`).

| Run (log) | Finish | `+0xE4` after | Writes to the counter | Notes |
| --- | --- | --- | --- | --- |
| `timeover` | Time over, both rounds | `00`, rival check reads `00` | None logged; the follow-up rerun with a live watch also logged none | `0x0601FD48` was hit and no `inc-func` or `inc-store` hit followed. This log comes from a script version before `G+0x64` was printed; the first version of this row claimed `G+0x64` = 0, which the log does not show. `0x060230FC` wrote `G+0xE4`. `+0xE6` rose to `02`: both rounds were perfect |
| `ko`, `ko2` | Standing HP KO (life 1), both rounds | `00` | None logged; the follow-up rerun with a live watch also logged none | No arming hit. `ko2.log` shows `G+0x64` = `00` at both round results. `ko.log` predates that field. Round 1 was a perfect KO, the match was won 2–0: **perfect and 2–0 do not write it** |
| `special`, `special2` | Psycho Shot (charge back, forward + HP) KO | `00` | None | KO block: attacker is the projectile (`att+08` = `02`), record `+0x16` = `00`, `+0x08` & `0x40` = 0, finish `+0x15F` = `02`. No arming |
| `super` | Psycho Crusher super (charge, F, B, F + HP), both rounds | `01`, then `02`; rival check reads `02` | `0x06028C50` | KO block: record `+0x16` = `05`, `+0x08` = `C8`; `0x06028AE8` armed `G+0x64` = `90`; `0x06028C10(0x0604F584)` ran at the round result |
| `super-watch2` | Super, round 1 (`nopc 06028C50`) | `01` | `data … PC=06028C50 … R0=000000E4 R1=00000001 … R4=0604F584 R5=00000016` | Logged write watchpoint on `0604F664-0604F66B`: writer PC, value 1, P1 slot, victory mark `0x16` |

Harness notes: on the agent build a write watchpoint did not log when the
storing instruction also had a logged PC breakpoint (`super`,
`super-watch`), so `super-watch2` drops that PC. Single-byte watch ranges
did log on the timer byte (`0604F3CD`), so the range size was not the cause.
No committed log shows that timer-byte test, and `e4_trace.py` once said
the opposite. Which watch range the early runs (`timeover` to `super`)
used is not recorded. The gate review lists this as open.
The `ko` input walks toward the CPU and presses Z every 12 frames.
`probes/` holds the screenshots of the Psycho Shot, the meter at `0x90`
(MAX, level 3) and the super flash.

## Task 3: the rule

| Run | Finishes | Observed |
| --- | --- | --- |
| `super` | super, super | `+0xE4` 00 → 01 → 02: +1 per super-finished round, same writer each time |
| `super-lose-super`, `super-lose-super2` | super, lose, super | `01`, stays `01` after the lost round, `02` after round 3; rival check reads `E4=02`, `D3=FF`, `G+1C=00`. The lost round sets P1 `+0xD3` = `FF`; it is still `FF` at the next rival check |
| `lose-d3` | lose (watch `0604F654-0604F657`) | `data … PC=0601FB2C … R0=000000D3 … R7=0604F584`: the round-result code writes `+0xD3` = `FF` for the losing human |

Rule: **`+0xE4` rises by 1 at the round result when P1 won the round by a
KO from a super combo (or, by the static read, by an attacker with
`+0x49` set) and the finish type is not `0x0B`. A lost round does not reset
it, but sets `+0xD3` = `FF`, which blocks the rival check for the rest of the
run.** Time over, normal KOs, special-move KOs, perfect rounds and 2–0
matches do not raise it. Static code clears it to 0 at `0x0601E3F8` (both
slots, together with `+0xD3` and `+0xE9`) and at `0x0601D2F2`. When those
run was not traced, so "resets when …" is open. The rival check
`0x0602431C` also returns when `G+0x1B` = 3 (`0x06024332`, two humans).
It also needs the human's `+0xE9` = 0 (`0x06024346`–`0x0602434C`), which
the opening section left out. `+0xE6` counts perfect rounds (a lead from these
logs, not part of the acceptance). This agrees with Colin's lead on the
super count and on "no lost round". The rival check reads no match number,
so "five matches" is not a separate test in the code. Five counted rounds
need at least three matches; the earliest rival check that can pass is
before the fourth fight.

What a continue does was not rerun here: EXP-0043 run C showed that after a
continue `G+0x1C` = 1 and `+0xD3` = 1, which also block the check.

## Task 4: Cammy, default image, no poke of the counter

The counter, its increment function and caller, the arming code and the
`+0xD3` writer are byte-identical in the default image's `0.BIN`. The only
rival-check difference is CAM-009's scene literal at `0x06024440`
(`060234DE` → `0600B990`).

Routes. EXP-0043's no-cart Cammy checkpoint has the course
`06 11 01 0F 08 0E 03 0A`: Dhalsim is 4th, so three matches (six rounds)
come before his slot. EXP-0043's 4 MiB checkpoint (`gate-b`) has him 2nd,
too early for five counted rounds. `select_route.sh … extram4` made a new
4 MiB selection; its first attempt gave the same route
`06 11 01 0F 08 0E 03 0A` (`cammy-4m-select-1/select.log`).

Cammy's super is down, down-toward, toward twice + HK (3 frames a step).
It comes out with the meter at `0x90` and drops it to `0x60`
(`probes/qcf2c-1.png`: screen flash, level 1 used).

| Run (dir/log) | Cart | Finishes (harness) | Observed | Result |
| --- | --- | --- | --- | --- |
| `cammy-none/super-run` | none | super, CPU life 1 | `+0xE4` 02 after Birdie (`06`), 03 after Gen (`11`; round 2 KO had `0x060A18B6` = 01, finish `0B`, not counted), 05 after Ken's (`01`) round 2. `D3` = 00 throughout, her life 144. Saved `pre-rival.mc0` | — |
| `cammy-none/rival` (`demo_trace.py … rival pre-rival 12000`, no poke) | none | — | `rival-check` (`PR 0601EA14`) → `G+84=01 G+8B=1D G+A9=01`, `E4=05 D3=00 G+1C=00`; `STAGE0F.PAK`, `BDMUS1E.PAK`, `PL0F0.SET`; five draws at `060713D4`…`06071424`, speakers `00 00 01 01 00`, flags `02 02 02 02 03`, `demo-end`. Draws equal EXP-0043 `gate-a/rival.log` under `x()`; 176 box sprites (`colr 67D0`); shots show Cammy upper left, Dhalsim lower right (`rival-m03`) | **PASS** |
| `cammy-none/control` then `control-trace` (`demo_trace.py … control control-pre 4000 win`) | none | super ×4, then time over ×2 (fight 3) | `+0xE4` = 03 at the stop (Gen round 2 again not counted), `D3` = 00, Dhalsim's bit clear. Before fight 4 the rival check chose nothing (`G+84`/`G+8B` stayed `00`), no `BDMUS` load, `STAGE0F.PAK`, `PL0F0.SET`: Dhalsim fought as a course opponent with no scene, then `NEXTUS08` | **PASS** (no scene short of the rule) |
| `cammy-4m/super-run` | 4 MiB | super, CPU life 1 | Both Gen KOs and one Ken KO were finish `0B` (`0x060A18B6` = 01); `+0xE4` = 04 at the check before Dhalsim; no rival, Dhalsim fought in his course slot; 05 only during that fight | Natural negative |
| `cammy-4m/bitset-trace` | 4 MiB | from `after-dhalsim-e4-5` | `E4=05 D3=00 G+1C=00`, Dhalsim already beaten: the rival check chose nothing, next opponent `08`. (`G+0x50` was not printed at the check; the bit is inferred from the win) | Natural negative |
| `cammy-4m-b/super-run` | 4 MiB | super, 45-frame delay | Gen counted, but Ken round 1 was `0B`; `+0xE4` = 04 before Dhalsim | Natural negative |
| `cammy-4m-c/super-run` | 4 MiB | super, CPU life `0x14` (20), meter refilled before each attempt | At frame 4273 (lines 62–63) Gen's ID changed from `0x11` to `0x13`. The harness treated this as a new round and set CPU life from 13 back to 20 and the meter to `0x90` again, a poke this row did not mention at first. Every KO clean (`0x060A18B6` = 00 at each KO). `0x060854C0` (`0x060A18B6` += 1) hit four times in Gen's round 2 without a KO; `super-run-flag-5408.png` shows Gen upright facing the super, consistent with a block. `+0xE4` 02, 04, then 05 after Ken's round 1; `D3` = 00. Saved `pre-rival.mc0` | — |
| `cammy-4m-c/rival` (`demo_trace.py … rival pre-rival 14000 win`, no poke) | 4 MiB | Ken round 2 on time | `rival-check` → `G+84=01 G+8B=1D G+A9=01`, `E4=05 D3=00 G+1C=00`; `BDMUS1E.PAK`; five draws equal to the no-cart run and to EXP-0043 `gate-b/rival.log` under `x()`; 176 box sprites. `cmp.py` against the no-cart shots: human region and upper box 0 differing pixels in all five; opponent/lower regions 0–794 (stage animation, as in EXP-0043 A/B) | **PASS** |

All rival traces stop 120 frames after `demo-end`, at the pre-round with
ids `(1E, 0F)`. The live Dhalsim fight after the scene was covered by
EXP-0043 A and B and is not repeated here.

Why some super KOs did not count (hypothesis, not established): `0x060854D6`
routes certain hits to `0x06085492`, which sets the defender's `+0x61` =
`FF` and does `0x060A18B6` += 1. When that flag is set at a KO, the KO block
calls `0x06085530` and writes finish `0x0B`. `0x06028C10` returns before
the increment for `0x0B`. With CPU life 1, a blocked super's chip damage
KOs; with life 20 the same blocked hits did not KO and the clean super
counted. So a chip KO through the guard is probably not a super finish.

## Conclusion and uncertainty

The increment of `+0xE4` in stock play is `0x06028C50` (`+0xE4` += 1) in
`0x06028C10`. It is called by the round-result function `0x0601FD48` for
the round's winner (`*0x06053964`). Its condition is `G+0x64` ≠ 0, a
0x90-frame timer that the KO block arms through `0x06028AE8` when the KO is
a super combo. The function skips finish type `0x0B` and two-human games.
Time over does not write it; a super-combo KO does (matched stock control,
logged watchpoint). The rival check therefore needs five counted
super-finished rounds, no lost round (`+0xD3`, set to `FF` by `0x0601FB2C`),
no continue (`G+0x1C`, `+0xD3`), the human's `+0xE9` = 0, not two humans
(`G+0x1B` ≠ 3) and the rival not yet beaten. Two stores (`0x0601E3F8`,
`0x0601D2F2`) clear the counter. Their triggers were not traced. With
Dhalsim 4th on the course, Cammy runs that never poked the counter or the
rival check's inputs reached the CAM-009 Dhalsim scene with no cart and with
4 MiB. CPU life, the meter and the timer were poked.

Not covered: P2 as the human; 1 MiB and other cartridges; the second arming
path `0x06028B86` (called from `0x06076814`, not reached in these runs) and
the attacker `+0x49` path (no run set it); whether a chip KO is what sets
`0x060A18B6`; routes with Dhalsim 2nd or 3rd, where the scene cannot occur
because five counted rounds need three matches; the meaning of `+0xE5` (super
finishes with `+0x24D` = 6) and `+0xE6` (rose with each perfect round in
these logs); audio; a physical Saturn. Harness pokes: CPU life (1 or 20),
round timer (`G+0x49`), P1 life and P1's meter. No counter, `+0xD3`, `+0xE9`,
or `G` field that the rival check or the increment reads was poked. Colin's physical sign-off has not been done.

## Failure cases

1. **The design-review failure case.** As in EXP-0036/0041/0043, the only
   committed design review that names one is INT-001's: `--layout
   prototype` must exit 1 and write nothing. Rerun on 2026-12-08: `exit 1
   output absent`, `Conflict: 0.BIN: rose and animation both claim
   0x0600ba00..0x0600ba37, 0x0600ba40..0x0600bab3`
   (`design-review/build-prototype.log`).
2. **CAM-011's own failure case**, the one the rule predicts: a run that
   stops short of five counted super finishes, or loses a round, gets no
   Dhalsim scene. Covered by `cammy-none/control` (`+0xE4` = 03, no scene,
   Dhalsim fought in his course slot), `cammy-4m` and `cammy-4m-b`
   (`+0xE4` = 04, the same), `cammy-4m/bitset-trace` (`+0xE4` = 05 after
   Dhalsim was beaten, no scene) and stock `super-lose-super2` (`D3` = `FF`
   at the rival check after a lost round).

## Gate review (2026-12-08)

Two read-only reviews of `9f59812` tested this record against the CAM-011
acceptance gate (plan, "Acceptance (CAM-011)"). One tried to disprove
memory and resource ownership from the disassembly, the scan, the image
hashes and the pokes. The other tried to disprove the user-visible result
from the matched replays, the Cammy runs, the presentation timing and the
audio. Neither ran an emulator. The session that ran the reviews checked
their main citations again (the disassembly at `0x0601E3CC`, `0x0601D2BA`
and `0x0602431C`, the watch-hit counts, the cart lines, the scene timing).
There is no linker map. No image byte changed, so ownership means the
addresses and who writes them.

**Supported.**

- Address arithmetic. `G` = `0x0604F384`, P1 slot `0x0604F584`, stride
  `0x400`. The counters are at `0x0604F668` and `0x0604FA68`, and P1
  `+0xD3` is at `0x0604F657`. The rival check reads `G+0x50` (long),
  `+0xE4` (signed byte, `cmp/ge` 5), `G+0x1C` and `+0xD3`. The increment
  uses a byte load, `add #1` and a byte store, so the widths agree.
- The increment and its condition. `super-watch2.log` logs
  `PC=06028C50 R0=E4 R1=1 R4=0604F584`. The caller `0x0601FD48` tests
  `G+0x64`, and the two arming functions store `0x90` there
  (`0x06028B74`, `0x06028BF0`). Every super KO in `super.log` shows the P1
  attacker with record `+0x16` = `05` and `+0x08` = `C8`.
- The matched stock control, by value. The checkpoint (`86381c66…`), the
  cart (none) and the fighters (`ids (10,1)`) are the same in every run.
  Time over, normal KO, special KO, perfect round and 2–0 all end with
  `+0xE4` = `00`. Super KOs end with `01`, then `02`.
- Cammy with no cart and 4 MiB. The logs read `Cart: None` and
  `Cart: 4MiB Extended RAM`. `E4=05` appears at `cammy-none/super-run.log:141`
  and `cammy-4m-c/super-run.log:135`. Neither run has a `poke` line. In both,
  the rival check sets `G+84=01 G+8B=1D`, `BDMUS1E.PAK` loads, the five
  draws equal EXP-0043 A and B under `x()`, and the VDP1 dumps show 176
  `colr 67D0` sprites.
- Presentation timing. `demo-setup` to `demo-end` is 1214 frames in
  EXP-0043 A and in both runs here. `rival-check` to `demo-setup` is 847
  frames here and 859 in A, and A loaded a different stage
  (`STAGE0E.PAK`) where these runs load `STAGE0F.PAK`. That stage
  difference also explains the 2637–5913 differing pixels against
  `gate-a` (the reviewer's `cmp.py` rerun).
- No image change. The commit touches only docs, EXP-0044 scripts and one
  test. The default image hashes equal EXP-0043's (`effdbe1f…907f`,
  `0.BIN` `71484d51…f983`). In the round-result, arming, increment and
  clear ranges, stock and default `0.BIN` differ only at
  `0x06024441`–`43` (the CAM-009 literal). The cave budgets are unchanged.
- The hashes of all 30 evidence files in the table matched.
- Not applicable or not claimed. The gate does not ask for audio, and no
  image byte changed (`BDMUS1E` loaded but was not captured). P2 is listed
  as not covered. No physical Saturn result is claimed.

**Corrected in this record.**

- "One slot writer" was wrong. Two `add`-chained stores clear `+0xE4`
  (`0x0601E3F8`, `0x0601D2F2`; see Task 1). The increment is still the
  only one found.
- "No run poked … any `G` field": the timer `0x0604F3CD` is `G+0x49`.
- `timeover`: "`G+0x64` = 0" is not in its log. `ko`: the arming evidence
  is in `ko2.log`, not `ko.log`.
- The rule left out `+0xE9` = 0 and `G+0x1B` ≠ 3.
- The rival-check read is at `0x0602436E`, not `0x0602436C`.
- `cammy-4m-c` had an undocumented re-poke of CPU life and meter when Gen's
  ID changed (`0x11` → `0x13`).
- `e4_trace.py` called the `special` finish the Psycho Crusher. It is the
  Psycho Shot.
- The stock `0.BIN` hash comes from EXP-0005. SRC-001 catalogs the disc
  tracks.
- Evidence files that were cited without a hash are now in the table.

**Open.**

- Whether the watchpoint worked in the negative controls. `timeover`,
  `ko`, `ko2`, `special`, `special2` and `super` have 0 watch hits.
  `+0xE6` lies inside the watched long `0604F664-0604F66B` and changed in
  those runs, yet no hit logged. The same `+0xE6` write (`PC=0607B0DE`)
  does log in `lose-d3.log` and `super-lose-super2.log`. So the values
  support "time over does not raise it", but "no writes" was not shown.
  **Closed by the [follow-up](#gate-review-follow-up-2026-12-08)** for
  time over and normal KO. The special-move KO was not rerun.
- What triggers the two clears.
- The Dhalsim fight after an unpoked scene. Both rival traces stop at mode
  `(1,2,2,0)`, ids `(1E,0F)`, before the round goes live. Plan Task 4
  expected the fight. The gate requires only the scene, and EXP-0043 A
  and B covered the fight with the counter poked. **Closed by the
  [fight check](#follow-up-the-fight-after-the-scene-2026-12-08)**, no
  cart and 4 MiB.
- A rival that replaces a course opponent. On these routes `NEXTUS0F.PAK`
  loads before the rival check, so Dhalsim was already the next opponent.
- The 4 MiB short-of-five control. It differs from the passing run in CPU
  life and meter refill, and `cammy-4m-b` also in delay. The no-cart
  control is a one-variable match. `bitset-trace`'s "no scene" rests on
  Dhalsim's bit, which was inferred from the win, not read at the check.
- Overlay coverage. Only the stock Bison fight's battle code was scanned.
  The three `0x00E4` words in that dump (`0x06091296`, `0x0609C8D8`,
  `0x0609EE10`) were not read.
- Script history. `control.log` prints `saved control-pre` three times,
  which the committed script cannot do. The `cammy-4m` state is
  `after-dhalsim-e4-5.mc0`, not the `pre-rival` its command names. The
  `demo_trace` logs do not print the P2 counter.

## Gate review follow-up (2026-12-08)

This follow-up closes the first open item above for time over and the
normal KO. Colin asked for the rerun. One stock session (no cart; the log
reads `Cart: None`) ran three runs, each restoring the same EXP-0039
checkpoint (`86381c66…`, copied to `followup-stock/`). All three used the
final `e4_trace.py` and the same instrumentation: the default watch
`0604F664-0604F66B` and `0604FA64-0604FA6B`, and `nopc 06028C50`, as in
`super-watch2`, so that an increment can only appear as a data hit. The
acceptance rule was set before the runs: each run must log a `+0xE6`
data hit (positive control for the watch) and must show no store with
`R0=E4`.

| Run | Finish | Watch hits (`data`) | `+0xE4` store (`R0=E4`) | `+0xE4` at the end | Result |
| --- | --- | --- | --- | --- | --- |
| `timeover` | Time over, both rounds (perfect) | `+0xE6` at `PC=0607B818` twice (`R1` = 1, 2); `+0xE0` long stores at match end (`0602121A`, `06021222`, `06021298`) | None | `00` (rival check reads `00`) | **PASS**: watch live, no write |
| `ko2` | Standing HP KO, rounds 1–2 | `+0xE6` at `PC=0607B0DE` (`R1` = 1, round 1 perfect); the same `+0xE0` stores (as `late hit`) | None; KO block `rec+16=00`, `G+0x64` = `00` at both round results, no arming hit | `00` | **PASS**: watch live, no write |
| `super` (positive control for the counter) | Psycho Crusher super, rounds 1–2 | `PC=06028C50 R0=E4 R1=1 R4=0604F584`, then `R1=2`; the same `+0xE0` stores | Two, one per super-finished round; `timer-set-a` armed `G+0x64` = `90` each time, record `+0x16` = `05` | `02` | **PASS**: the same watch catches the increment |

The three end-of-match hits are `mov.l` stores to slot `+0xE0`–`+0xE3`.
`0x0602121A` and `0x06021222` store at `@(r0,Rn)` with `r0` = `0xB0 + 48`.
`0x06021298` stores at `@r1` with `r1` = slot + `0xE0`. None reaches
`+0xE4`. Two `+0xE6` writers in the battle code were seen: `0x0607B818`
(time-over rounds) and `0x0607B0DE` (KO rounds).

The watch on the aligned long is therefore live on the agent build. It
logged `+0xE6` in both negative runs, and it logged the increment in the
super run. Time over and a normal KO write nothing to `+0xE4`. The early
runs' missing hits remain unexplained: their watch range was not recorded.
The special-move KO (`special2`) was not rerun. Its result rests on the
counter value and the KO block (`rec+16=00`, no arming hit).

```sh
ev=$PWD/local/evidence/EXP-0044/followup-stock
mkdir -p $ev; cp local/evidence/EXP-0039/bison-none/fight1-active.mc0 $ev/
bash research/experiments/EXP-0025/launch.sh $ev "$stock"   # $stock as below
t="./invenv.sh python -B research/experiments/EXP-0044/e4_trace.py"
$t $ev timeover fight1-active 8000 timeover nopc 06028C50 > $ev/timeover.log 2>&1
$t $ev ko2 fight1-active 12000 ko rounds 2 nopc 06028C50 > $ev/ko2.log 2>&1
$t $ev super fight1-active 12000 super rounds 2 nopc 06028C50 > $ev/super.log 2>&1
kill "$(cat $ev/mednafen.pid)" "$(cat $ev/fifo-holder.pid)"
grep -h '^data' $ev/*.log | grep -o 'PC=[0-9A-F]*' | sort | uniq -c
```

## Follow-up: the fight after the scene (2026-12-08)

This closes the plan's Task 4 expectation "then the fight". `demo_trace.py`
stops 120 frames after `demo-end`, before the next round goes live. So these
runs use `e4_trace.py` with a new `liveshot` option, which saves a
screenshot as each round goes live. The EXP-0041 tool was left unchanged.
Each run restores the Task 4 `pre-rival.mc0` (hashes as in the evidence
table) and finishes every round on time (`timeover`: CPU life and timer
poked at each new round). Neither the counter nor any field the rival
check reads is poked.

| Run (`local/evidence/EXP-0044/`) | Cart (log) | Rival check | Live rounds against Dhalsim | After | Result |
| --- | --- | --- | --- | --- | --- |
| `fight-none/fight` | `Cart: None` | `rival-check` (`PR 0601EA14`) with `E4=05 D3=00 G+1C=00`, then `G+8B=1D` | ids `(1E,0F)`, mode `(1,2,2,1)`, rounds `00` and `01` (`fight-live-1E0F-r00/r01.png`): CAMMY and DHALSIM on the HUD, his stage | Won 2–0 on time; `G+0x50` `00020042` → `00028042` (Dhalsim's bit), next opponent `08`; no exception | **PASS** |
| `fight-4m/fight` | `Cart: 4MiB Extended RAM` | Ken round 2 first (won on time), then the same check, `G+8B=1D` | ids `(1E,0F)`, rounds `00` and `01`, the same screens | The same: Dhalsim's bit set, next opponent `08`; no exception | **PASS** |
| `fight-none/course` (stage control, from `control-pre`) | `Cart: None` | `E4=03`: no rival chosen, `G+8B` stays `00` | ids `(1E,0F)` as a course fight with no scene | Won 2–0; next opponent `08` | Control |

The woman in a sari between the fighters appears in the course fight with
no scene as well, so she is part of Dhalsim's stage. The scene and
course-fight shots show the same layout. They differ by 2,801–5,715 pixels
in the stage and score area, which is animation phase, not a measured
match.

**Course rows (static, found while reviewing this result).** Each
fighter's 16 course rows (`0x0604A3EF + 0x80 * ID`, 8 opponents each,
EXP-0024) were checked against its rival (`0x0604B5B0[ID]`) in stock and
default `0.BIN`. No stock fighter `00`–`11` has its rival in any of its 16
rows. Cammy's rows are unchanged stock bytes: Bison-derived, with `03 0A`
last. Her rival `0F` is in 10 of the 16 rows:

- at fight 1–3 in rows `00`, `38` and `50`, where she meets him before
  five counted rounds are possible, and his beaten bit then blocks the
  rival;
- at fight 4 in rows `18` and `20`, the case tested here;
- at fight 5–6 in rows `08`, `28`, `40`, `58` and `68`, untested.

So the scene's natural path is narrower than stock, and the case where the
rival replaces a course opponent is untested. Colin (2026-12-08) proposed
removing Dhalsim from her course rows, unless stock fighters share the
pathway. They do not.

```sh
ev=$PWD/local/evidence/EXP-0044
cue="$PWD/build/EXP-0043/image/Street Fighter Collection (USA) (Disc 2).cue"
t="./invenv.sh python -B research/experiments/EXP-0044/e4_trace.py"
mkdir -p $ev/fight-none; cp $ev/cammy-none/pre-rival.mc0 $ev/cammy-none/control-pre.mc0 $ev/fight-none/
bash research/experiments/EXP-0025/launch.sh $ev/fight-none "$cue"
$t $ev/fight-none fight pre-rival 20000 timeover through rounds 2 liveshot > $ev/fight-none/fight.log 2>&1
$t $ev/fight-none course control-pre 12000 timeover through rounds 2 liveshot > $ev/fight-none/course.log 2>&1
mkdir -p $ev/fight-4m; cp $ev/cammy-4m-c/pre-rival.mc0 $ev/fight-4m/
GOLD_CART=extram4 bash research/experiments/EXP-0025/launch.sh $ev/fight-4m "$cue"
$t $ev/fight-4m fight pre-rival 22000 timeover through rounds 3 liveshot > $ev/fight-4m/fight.log 2>&1
kill "$(cat $ev/<run>/mednafen.pid)" "$(cat $ev/<run>/fifo-holder.pid)"   # each session
```

## Commands

From the repository root in Bash. Each run directory starts with a copy of
its checkpoint.

```sh
exp=research/experiments/EXP-0044
ev=$PWD/local/evidence/EXP-0044
stock="$PWD/local/disc_images/saturn_gold_us/Street Fighter Collection (USA) (Disc 2).cue"
cue="$PWD/build/EXP-0043/image/Street Fighter Collection (USA) (Disc 2).cue"
t="./invenv.sh python -B $exp/e4_trace.py"
d="./invenv.sh python -B research/experiments/EXP-0041/demo_trace.py"
# Task 1
python3 -I $exp/scan_e4.py build/EXP-0041/files/0.BIN --context 8 > build/EXP-0044/scan_e4.txt
python3 -I $exp/xref.py build/EXP-0041/files/0.BIN 06028B86 06028AE8 0601FD48 06053964
python3 -I ../night_warriors_deluxe/tools/sh2/disasm.py build/EXP-0041/files/0.BIN \
  --base 0x06008000 --start 0x06028B60 --end 0x06028D10
# Tasks 2-3, stock image, no cart
mkdir -p $ev/stock-bison; cp local/evidence/EXP-0039/bison-none/fight1-active.mc0 $ev/stock-bison/
bash research/experiments/EXP-0025/launch.sh $ev/stock-bison "$stock"; sleep 5
$t $ev/stock-bison timeover fight1-active 8000 timeover > $ev/stock-bison/timeover.log
$t $ev/stock-bison ko2 fight1-active 12000 ko rounds 2 > $ev/stock-bison/ko2.log
$t $ev/stock-bison special2 fight1-active 6000 special rounds 1 > $ev/stock-bison/special2.log
$t $ev/stock-bison super fight1-active 12000 super > $ev/stock-bison/super.log
$t $ev/stock-bison super-watch2 fight1-active 6000 super rounds 1 nopc 06028C50 > $ev/stock-bison/super-watch2.log
$t $ev/stock-bison super-lose-super2 fight1-active 15000 super,lose,super nopc 06028C50 > $ev/stock-bison/super-lose-super2.log
$t $ev/stock-bison lose-d3 fight1-active 6000 lose rounds 1 watch 0604F654-0604F657 > $ev/stock-bison/lose-d3.log
# Task 4, default image
mkdir -p $ev/cammy-none; cp local/evidence/EXP-0043/cammy-none-clear/fight1-active.mc0 $ev/cammy-none/
bash research/experiments/EXP-0025/launch.sh $ev/cammy-none "$cue"; sleep 5
$t $ev/cammy-none super-run fight1-active 40000 super through saveat 5 pre-rival nopc 06028C50 > $ev/cammy-none/super-run.log
$d $ev/cammy-none rival pre-rival 12000 > $ev/cammy-none/rival.log
$t $ev/cammy-none control fight1-active 40000 super,super,super,super,timeover,timeover \
  through rounds 6 endsave control-pre nopc 06028C50 > $ev/cammy-none/control.log
$d $ev/cammy-none control control-pre 4000 win > $ev/cammy-none/control-trace.log
bash $exp/select_route.sh $ev/cammy-4m-select extram4 8 > $ev/cammy-4m-select.log
mkdir -p $ev/cammy-4m-c; cp $ev/cammy-4m-select-1/fight1-active.mc0 $ev/cammy-4m-c/
GOLD_CART=extram4 bash research/experiments/EXP-0025/launch.sh $ev/cammy-4m-c "$cue"; sleep 5
$t $ev/cammy-4m-c super-run fight1-active 40000 super through saveat 5 pre-rival nopc 06028C50 \
  cpulife 14 refill > $ev/cammy-4m-c/super-run.log
$d $ev/cammy-4m-c rival pre-rival 14000 win > $ev/cammy-4m-c/rival.log
# (cammy-4m and cammy-4m-b: the same super-run line without cpulife/refill,
# and with "delay 45"; cammy-4m/bitset-trace: $d … bitset after-dhalsim-e4-5 4000 win)
kill "$(cat $ev/<run>/mednafen.pid)" "$(cat $ev/<run>/fifo-holder.pid)"   # each run
# Checks
x() { grep -v '^data' "$1" | grep ' draw ' | sed -E 's/.*draw //; s/ PR [0-9A-F]+//; s/^R4 [0-9A-F]+ R5 [0-9A-F]+ //'; }
diff <(x local/evidence/EXP-0043/gate-a/rival.log) <(x $ev/cammy-none/rival.log)
diff <(x $ev/cammy-none/rival.log) <(x $ev/cammy-4m-c/rival.log)
diff <(x local/evidence/EXP-0043/gate-b/rival.log) <(x $ev/cammy-4m-c/rival.log)
./invenv.sh python -B research/experiments/EXP-0042/vdp1_list.py $ev/cammy-4m-c/rival-m01-vdp1vram.bin | grep 'colr 67D0 size'
./invenv.sh python -B research/experiments/EXP-0042/cmp.py $ev/cammy-none $ev/cammy-4m-c rival rival > $ev/cmp-none-vs-4m-rival.log
```

The runs above were made while `e4_trace.py` gained options; the final
version accepts every line as written. The design-review command is
EXP-0041's with `out=build/EXP-0044/prototype` and the log in
`design-review/`.

## Evidence (`local/evidence/EXP-0044/`)

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `stock-bison/timeover.log` | 3097 | `4b7e4cc6898b8e58cf368c4d3827ea34d13d219e8ced8a46cda885b7d5cf9619` |
| `stock-bison/ko.log` | 3214 | `459dc3b8b2f5657f3316eea71ec4b0f6bdbaeeae4b6e4a45059b905cf4a412a8` |
| `stock-bison/ko2.log` | 1332 | `0fc6857131e753a4873205204447f2b9108345c7cb5900a555595b0221fecf3e` |
| `stock-bison/special.log` | 1342 | `f812594100af3c45ea4db4c974984cb344eb4d892b5556cf6f95951a00539e4e` |
| `stock-bison/special2.log` | 1016 | `66ad941be97c1b5b3508d5ff691c938ccc9efc7634e652b2208f649ebeea0064` |
| `stock-bison/super.log` | 5414 | `4db8d0abeec2810f1ebb7b985cac0771e23cfb3122d865ff91aa6edc6de1f88d` |
| `stock-bison/super-watch2.log` | 1621 | `b09f4236c0952506d2edfdad7690266e524184e1d80a78f23d43deb3ffe836e6` |
| `stock-bison/super-lose-super2.log` | 10195 | `864c3f1dbbd20fd33eedf35b22a012e2f6a99a7a8975569c24f8ac957ec4efa3` |
| `stock-bison/lose-d3.log` | 2062 | `d0eebde010f5e4f07f793e4460a3a45a8069cd6f57d8fbe8467327dc7ef24cbe` |
| `cammy-none/super-run.log` | 17960 | `f8a5043c1fa0cb7e67a361fa3658ae81e74ea6a750817fa33077df6a2de62489` |
| `cammy-none/rival.log` | 4162 | `be0699656885f793dd44deb1fa210beda156ed6d35de274623f02f74cc08384f` |
| `cammy-none/control.log` | 20915 | `e56a92bbac50250e0bef2e365399dc18f38fd0d075c279e61b2f177303c5c552` |
| `cammy-none/control-trace.log` | 2310 | `739d07cf047f38c76ff9f67d4fbf062dfdcd7d1e157b9fb43e13c3634e3e707b` |
| `cammy-none/pre-rival.mc0` | 2517560 | `c716ad9a0dba63b5d925b4edd8f104684ed6e10d0dcf62cb482cddc58671313e` |
| `cammy-none/control-pre.mc0` | 2325447 | `e409fa37370ca9c1180fe9a7d14c8575675615c3a2f0b1d88e3815db5c8f9002` |
| `cammy-none/rival-m01.png` | 22612 | `5cf0a643300de662060e76a126d48cf72b8f9d7994395a18a5ddb1ad3f0b9ec3` |
| `cammy-none/rival-m03.png` | 23038 | `547f434ae6e0e9ce643702db855ffdfa12e322fcb6ed92611b0c91333f96b883` |
| `cammy-4m/super-run.log` | 30027 | `97aecd27e35dab1f2f607e878d2e017296f4ac5628459867edad3dd4185af86d` |
| `cammy-4m/bitset-trace.log` | 2589 | `66173aed377c5183425b1890e3c6d74d23e1f05ecae905759edc60d40d84443f` |
| `cammy-4m-b/super-run.log` | 29833 | `58f70473b6417a78456f0a95a28784b0f7ee8a06d23d3850d9723c5bb751e346` |
| `cammy-4m-c/super-run.log` | 20834 | `24a87e4eae1c56ecb7d1e21e1f9436cd944aa12148c1c206c78ff2db89a419c4` |
| `cammy-4m-c/rival.log` | 4468 | `5f7e114c4021eafebbedc67cb3a787db2079b00854f15ac1a6f37673fbe92eb5` |
| `cammy-4m-c/pre-rival.mc0` | 2530813 | `cfab19d61c7459722216864278367540f6ec0aaa6d9c399bcc729b09f3a5c17a` |
| `cammy-4m-c/rival-m01.png` | 22625 | `5e1fab7a262d33898298b6d9b750c9a06aca26fa0ca576b4c89a0ebe9d311d79` |
| `cammy-4m-c/rival-m03.png` | 23154 | `ed7f3aa48a5dd669ce763fb0fbeb1abb1775d7d710d8f17fa7bee7c38336691b` |
| `cammy-4m-c/super-run-flag-5408.png` | 27170 | `d40a9e787a8b4554d68eb5bf3b8d7733fb2035cb3688548ea559fc82b6d996f5` |
| `cammy-4m-select-1/select.log` | 146 | `02900c72cf04f81ae9c3e1579d10afe585a0fbe59763bfdb787c6ce9c6a1e5e5` |
| `cammy-4m-select.log` | 279 | `d27b66506d19fb5c5d910c41e648706121efe7ce1da28aec57ec2b6197ddf6e7` |
| `cmp-none-vs-4m-rival.log` | 229 | `9c5a1ab646c4634d2c63f9b2d66af595e8a778f802e13c26cfda5c1e1a8b8f7d` |
| `design-review/build-prototype.log` | 11330 | `3d04937e72219928f0280ef1df04574dfc97a48d0359782f680e836e1b933ead` |
| `stock-bison/super-lose-super.log` | 8391 | `b0fc7de7184144f70a2b84f74b370840c5e4ba4a87a72320831bf938577d7101` |
| `stock-bison/super-watch.log` | 1426 | `f9f4060568d9da8b0e6daf59e889ca14bdb0632686fca27e3dc39f03a084ee04` |
| `cammy-none/rival-m02.png` | 22701 | `7964871450e2ee34f45dc904bd7bbcc729f2a2fa17944c907c5437c6cbaddb5d` |
| `cammy-none/rival-m04.png` | 23129 | `b1b2a986db0f2d13753b88b20a0ad40a56de03d41bccd090fd91d1fd47da7108` |
| `cammy-none/rival-m05.png` | 23751 | `6b971a8cb5cdad559a9a226c4b0edcb76fe22a103c6f2c7b256ffbaf75330a4f` |
| `cammy-4m-c/rival-m02.png` | 22795 | `e29cde1e8f774bdd6e0d2c40d05b640aa7b84c71f5db86921a77483ba58b2277` |
| `cammy-4m-c/rival-m04.png` | 23227 | `a0dc6f4584242ad734120d5c0aa8937024c5568683fb44e9cd97301a2e5ac498` |
| `cammy-4m-c/rival-m05.png` | 23884 | `351f1dde9f51c6cfa5afab6e04074cf9ed8743c1cf93f56889276ec340c6240f` |
| `cammy-4m-c/super-run-flag-5416.png` | 26624 | `d4323c6cea465401b110ef569dcbc06f18b0bdd0b0826dbbfcea0886fd625472` |
| `cammy-4m-c/super-run-flag-5436.png` | 27055 | `017592ca70e0ff2245bbeeea9a66cbf35a39faf137e22db15bb637f0ec22b4c6` |
| `cammy-4m-c/super-run-flag-5442.png` | 27157 | `377804e7caaf04b2925aaf192a126e66a256fbf888941fc7e22f716b9b1b122b` |
| `stock-bison/probes/probe-meter-3shots.png` | 29119 | `080e683c6a5772ef965eeee50dbf084a498a4d313d7a95430f4944cb1d10db6a` |
| `stock-bison/probes/probe-meter-8c.png` | 30837 | `5fb76d8d8974d57d4ae6a6223c29e0a511a7fb45cb71e5aef4b823afefb98812` |
| `stock-bison/probes/probe-pc-0.png` | 31186 | `a6557b86c0baff899e459bc386817dd22158cb48e813d8fa7822d51fcd2df37e` |
| `stock-bison/probes/probe-pc-1.png` | 30884 | `c86dd9dc55d16a25da63f82e0867fd33575ffefc69b14e177b5c25023658df46` |
| `stock-bison/probes/probe-pc-2.png` | 31349 | `525e33f71b13eec67c47209abd2c725094ae1f9de4fd8e5b63e669a6bec6a482` |
| `stock-bison/probes/probe-pc-3.png` | 31150 | `7dca9df3c387cb706f86c84e36285ee02047f7eee08fca05a72feefc18b17ddf` |
| `stock-bison/probes/probe-super-0.png` | 30910 | `08dfd9eb1e31527a374291fd750b07d05fe8933ab83c529e0da09b64487d7bed` |
| `stock-bison/probes/probe-super-1.png` | 31287 | `5caf72bea383f27cec7b42fd0de3d14d94f6b72add66c3d6c4d4a7f8b879e648` |
| `stock-bison/probes/probe-super-2.png` | 30791 | `6132e853c22f7fdf0e647909303fbbf6bb3c26ac105519f065b9d9ab6d723930` |
| `stock-bison/probes/probe-super-step10.png` | 31287 | `5caf72bea383f27cec7b42fd0de3d14d94f6b72add66c3d6c4d4a7f8b879e648` |
| `stock-bison/probes/probe-super-step6.png` | 31287 | `5caf72bea383f27cec7b42fd0de3d14d94f6b72add66c3d6c4d4a7f8b879e648` |
| `stock-bison/probes/super-s10-0.png` | 32003 | `ed9497851fd71df9aa5a43a35cb655949d278efcb1b3117b2ebd8313897518c3` |
| `stock-bison/probes/super-s10-1.png` | 31970 | `263577a52be77caf180a524f56dc1f9c647825ce8674fb5cf1743ef23b43a9ef` |
| `stock-bison/probes/super-s10-2.png` | 31234 | `3c906c791b357f69ce66ad134371e9d46e99274a4ca5e9d4c14cacd1c54366fc` |
| `stock-bison/probes/super-s6-0.png` | 23002 | `55caf24b05efb4c78d751c4dd3c2a37afb8f8e10d03e204599b40aeac2b6bb38` |
| `stock-bison/probes/super-s6-1.png` | 22959 | `6c58b316fcd8b00e5941f4efe46fcb98d7c0a09dfbcde1241111b4357302cc64` |
| `stock-bison/probes/super-s6-2.png` | 22916 | `5d66c486c9a32b15683376b41d41ee65fe3e1ed48c2f105212fde4b55d9fe819` |
| `followup-stock/fight1-active.mc0` | 2316726 | `86381c66d2e10d489a777ae06546702636f9c0f7dcd5a6cbb2fe02f0b7bd760d` |
| `followup-stock/timeover.log` | 7327 | `cbb13e10331150113e8dcb2c4173f6626f602183b01e4cac811040a4d21e2f47` |
| `followup-stock/ko2.log` | 3375 | `3d6d2e3331f7af474dc9205222da6d0a9720f1a0689c6c83ae0fd9fdaddfb2c6` |
| `followup-stock/super.log` | 4689 | `90762c7526aa37d3405f66543a7910e939c4b9bf93f466ffe3c5e998d2da5995` |
| `followup-stock/mednafen.log` | 20676 | `c2b3effc29cc7d5bd0deb5676f1cc31c872195a08652c901181a76d100906091` |
| `fight-none/pre-rival.mc0` | 2517560 | `c716ad9a0dba63b5d925b4edd8f104684ed6e10d0dcf62cb482cddc58671313e` |
| `fight-none/control-pre.mc0` | 2325447 | `e409fa37370ca9c1180fe9a7d14c8575675615c3a2f0b1d88e3815db5c8f9002` |
| `fight-none/fight.log` | 8588 | `d48aae510fb493311233db183b9131cb75f64fbb2e7f50d5374c591e6009b79d` |
| `fight-none/course.log` | 6312 | `b4211c09c87c8c88e739f846892cb1a6c4b76474e820248b8ab557383770a7a2` |
| `fight-none/fight-live-1E0F-r00.png` | 25167 | `82f424bf46f26fcb8898ef1567717632c13cde94168b6548b33b49807fc14381` |
| `fight-none/fight-live-1E0F-r01.png` | 25222 | `891f3bc2b23e10bc4d1fc4513ed2560be27d41ea1b59d665ca53baa3efe98f49` |
| `fight-none/course-live-1E0F-r00.png` | 25151 | `7190268bce0044f95a43622c18c2074558967604f88ab2ca57992687b031d02e` |
| `fight-none/course-live-1E0F-r01.png` | 25153 | `5ed37785a2b70db66e1dc9d735050e8d5f479b6e077b4a1d08381f8ff9eb66ad` |
| `fight-none/mednafen.log` | 3681 | `1e475042e0eb0ef3c26ef7afc411c9a1f2e5a3644473c78ac6f52e82e013dc07` |
| `fight-4m/pre-rival.mc0` | 2530813 | `cfab19d61c7459722216864278367540f6ec0aaa6d9c399bcc729b09f3a5c17a` |
| `fight-4m/fight.log` | 10539 | `94e7e9382401ac8469e3a53e7b6690252161659ac27665f41959ee5b00f2b5e6` |
| `fight-4m/fight-live-1E01-r01.png` | 31914 | `0063fc96bdb60e729f90fd218fd0191620c201b1d9288ca2f31f1383f9d3e8b2` |
| `fight-4m/fight-live-1E0F-r00.png` | 25238 | `abe9cf5cc13a1408872794f18d0f3adb339224a70431fe9702a7391e596ba27a` |
| `fight-4m/fight-live-1E0F-r01.png` | 25233 | `802a85ab9fcfc088318636dd30d09edfdce1b379fc4607afe3f1773d9b872f87` |
| `fight-4m/mednafen.log` | 3678 | `862d11a047f7fcf6b830318a9f475403c39a4fd4dd79ed83ae2fa7ba94d0e0a8` |

The 2026-12-08 checkpoints and logs are local only (ignored by Git).
