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
finish. No run poked `+0xE4`, `+0xD3` or any `G` field.

## Inputs, tool versions, and configuration

| Input | Bytes | SHA-256 |
| --- | ---: | --- |
| Stock Track 1 (`local/disc_images/saturn_gold_us/`) | 472,573,248 | `75207b448782106373899c626596620fc899d0a0b68de93a053d7fb3211f60f9` |
| Stock Track 2 | 8,662,416 | `77f50b8433e190e1e597fa0fad99cfa15d66c67c56f1a63b161438447bcb5ae2` |
| CUE (stock and default image) | 250 | `a5f0d6fd78dd1b3ea0c6089fe3620082785e496014bf8a1bf489c79919671345` |
| Stock `0.BIN` (`build/EXP-0041/files/`, SRC-001) | 291,368 | `01f65b36014d66db8e5eed2186ef0a98f8ec908dfe6eb7524b29acb0bf64537d` |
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
`0x00E4`) and `mov.b @(r0,r14),r3` at `0x0602436C`, where `r14` is the
human slot. `scan_e4.py` found ten uses of the pattern in stock `0.BIN`
and no absolute-address literal:

| PC | Access | Reading |
| --- | --- | --- |
| `0x0600FD64`…`0x0600FDBA` (6) | word bit-field ANDs at `+0xE4` | Function `0x0600FD30` on `r4` = `0x060539C0`, not a slot |
| `0x06023052` | read, index into a pointer table | Function `0x06023038` |
| `0x060230FC` | `mov.b r4,@(r0,r14)`: `+0xE4` = `rand & 3` | Function `0x06023082` when `r14+0x0C` ≠ 0. Dynamically `r14` = `G` (`0x0604F384`), so it writes `G+0xE4`, not a slot |
| `0x0602436C` | read | The rival check |
| `0x06028C50` | `mov.b @(r0,r4),r1; add #1,r1; mov.b r1,@(r0,r4)` | **The increment** |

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

**Static decision:** one increment writer with a readable gate: a KO by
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
| `timeover` | Time over, both rounds | `00`, rival check reads `00` | None | `0x0601FD48` hit with `G+0x64` = 0; `0x060230FC` wrote `G+0xE4`. `+0xE6` rose to `02`: both rounds were perfect |
| `ko`, `ko2` | Standing HP KO (life 1), both rounds | `00` | None | Neither arming function ran. Round 1 was a perfect KO, the match was won 2–0: **perfect and 2–0 do not write it** |
| `special`, `special2` | Psycho Shot (charge back, forward + HP) KO | `00` | None | KO block: attacker is the projectile (`att+08` = `02`), record `+0x16` = `00`, `+0x08` & `0x40` = 0, finish `+0x15F` = `02`. No arming |
| `super` | Psycho Crusher super (charge, F, B, F + HP), both rounds | `01`, then `02`; rival check reads `02` | `0x06028C50` | KO block: record `+0x16` = `05`, `+0x08` = `C8`; `0x06028AE8` armed `G+0x64` = `90`; `0x06028C10(0x0604F584)` ran at the round result |
| `super-watch2` | Super, round 1 (`nopc 06028C50`) | `01` | `data … PC=06028C50 … R0=000000E4 R1=00000001 … R4=0604F584 R5=00000016` | Logged write watchpoint on `0604F664-0604F66B`: writer PC, value 1, P1 slot, victory mark `0x16` |

Harness notes: on the agent build a write watchpoint did not log when the
storing instruction also had a logged PC breakpoint (`super`,
`super-watch`), so `super-watch2` drops that PC. Single-byte watch ranges
did log on the timer byte (`0604F3CD`), so the range size was not the cause.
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
matches do not raise it. `+0xE6` counts perfect rounds (a lead from these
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
| `cammy-4m-c/super-run` | 4 MiB | super, CPU life `0x14` (20), meter refilled before each attempt | Every KO clean (`0x060A18B6` = 00 at each KO). `0x060854C0` (`0x060A18B6` += 1) hit four times in Gen's round 2 without a KO; `super-run-flag-5408.png` shows Gen upright facing the super, consistent with a block. `+0xE4` 02, 04, then 05 after Ken's round 1; `D3` = 00. Saved `pre-rival.mc0` | — |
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

The writer of `+0xE4` in stock play is `0x06028C50` (`+0xE4` += 1) in
`0x06028C10`. It is called by the round-result function `0x0601FD48` for
the round's winner (`*0x06053964`). Its condition is `G+0x64` ≠ 0, a
0x90-frame timer that the KO block arms through `0x06028AE8` when the KO is
a super combo. The function skips finish type `0x0B` and two-human games.
Time over does not write it; a super-combo KO does (matched stock control,
logged watchpoint). The rival check therefore needs five counted
super-finished rounds, no lost round (`+0xD3`, set to `FF` by `0x0601FB2C`),
no continue (`G+0x1C`, `+0xD3`) and the rival not yet beaten. With
Dhalsim 4th on the course, an unpoked Cammy run reached the CAM-009 Dhalsim
scene with no cart and with 4 MiB.

Not covered: P2 as the human; 1 MiB and other cartridges; the second arming
path `0x06028B86` (called from `0x06076814`, not reached in these runs) and
the attacker `+0x49` path (no run set it); whether a chip KO is what sets
`0x060A18B6`; routes with Dhalsim 2nd or 3rd, where the scene cannot occur
because five counted rounds need three matches; the meaning of `+0xE5` (super
finishes with `+0x24D` = 6) and `+0xE6` (rose with each perfect round in
these logs); audio; a physical Saturn. Harness pokes: CPU life (1 or 20),
round timer, P1 life and P1's meter; no counter, `+0xD3` or `G` field was
poked. Colin's physical sign-off has not been done.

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

The 2026-12-08 checkpoints and logs are local only (ignored by Git).
