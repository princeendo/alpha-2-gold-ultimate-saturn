## Part 4b — Classic Cammy from the Versus CAMMY row (CAM-014 Task 4b)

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

Mednafen 1.32.1 agent build (SHA-256 `2fc3d547…aeaf`), started by EXP-0028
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

### Rejected hypotheses (for research_log)

- **The Versus CAMMY row goes through the `SELECT.Z` chooser** (the brief's
  lead and Part 4's H1d premise). Rejected: `SELECT.Z` is not resident in
  Versus, and `0x06068F9A` had no hit in the probe. Versus uses the `0.BIN`
  list and table `0x06047B44`. H1d therefore cannot change Versus mode.
  Its `0x0604F3B3` test matters only if the chooser runs while that byte
  is set (not seen; open).
- **A PC-relative `mov.w` in the `jmp` delay slot of V2** (first V2,
  run `task4b-proof-try1`). Rejected by an SH-2 rule, not a Mednafen
  fault: a PC-relative load in a delay slot computes its address from the
  branch target (or the delay-slot address), not from the slot's own
  position as the assembler assumed (SH-1/SH-2 programming manual,
  delayed-branch rules; to verify against the manual). `+0xA2` stayed
  `5E` with mark 0, and the stores went to wrong offsets (the run then
  corrupted RAM). V2 now loads `0x51` with `mov #imm`, and V3 doubles it.
- **The list setup resets the press count after a match** (the template
  copy at `0x06014CEC`). Rejected: rows and counts survive the return
  (P2 `1B`, count 1).
- Driver faults (not image faults): `fight()` first held punch and walk
  together and landed no hits (`try2`). The meter then read 0 for both
  sides, so the leg was rewritten as walk-in exchanges. Kick (A) confirms
  gave P1 variant 1 (lime), which looks like G2 (`try4`), so confirms
  became X. Runs `try3` and `control-try5` were killed by an outside
  SIGTERM (another session's emulator cleanup) and repeated.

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
