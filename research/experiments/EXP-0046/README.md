# EXP-0046 — How stock alternate forms work (EX Cammy survey)

Task: CAM-012
Status: DONE
Confidence: CONFIRMED (emulator and static; scope in the conclusion)

Plan: [CAM-012](../../../docs/superpowers/plans/2026-12-08-cam-012-ex-cammy-forms.md).
No image byte is changed in this experiment.

## Observation and hypothesis

Colin's lead (2026-12-08): every SFII character in the game has a classic
form except Akuma. EXP-0029 saw `0A 18` on the M. Bison cell. Before EX
Cammy is designed, we need to know whether a form is a new fighter ID that
reuses the base fighter's data, or new code, and which IDs are free.

## Inputs, tool versions, and configuration

- Stock image: SRC-001 Track 1
  `75207b448782106373899c626596620fc899d0a0b68de93a053d7fb3211f60f9`, stock
  `0.BIN` and files extracted in `build/EXP-0041/files/` (`0.BIN`
  `01f65b36…537d`).
- Default image (Task 1 comparison only): EXP-0045 `build/EXP-0045/image`,
  Track 1 `b39f1bc2…4853`.
- Mednafen 1.32.1 agent build (`2fc3d547…`) through EXP-0028 `launch.sh`
  (EXP-0025's command line plus port-2 bindings; `-sound.volume 0`), no
  cart (`Cart: None` in each `mednafen.log`), cold boot, empty save.
- New tools: `form_map.py` (Task 1; imports EXP-0029 `select_gate.py`
  unchanged for the boot, mode entry and checks), `form_trace.py`
  (Task 2; EXP-0028 `pads.py` and the EXP-0044 `e4_trace.py` move timings).
  Tests: `tests/unit/test_exp0046_form_map.py` (4 synthetic tests, written
  first and seen to fail).
- `scan_id.py` (Task 3; static, Python 3 standard library, imports EXP-0044
  `scan_e4.py` unchanged). Disassembly: NWD `tools/sh2/disasm.py`
  (read-only). Tests: `tests/unit/test_exp0046_scan_id.py` (12 synthetic
  tests, seen to fail first).

## Task 1: the form map (stock, Arcade and Training, P1; Bison cell on P2)

Each distinct cell of a 48-move roster walk was restored from the saved
roster, and Start was pressed four times on it (6 frames, then 45 idle),
reading the fighter byte (`0x0604F626`, P2 `0x0604FA26`) after each press.

| Cell (fighter) | Bytes after 0–4 presses | Forms |
| --- | --- | --- |
| `00` Ryu | `00 1B 17 00 1B` | `1B`, `17` |
| `01` Ken | `01 1A 01 1A 01` | `1A` |
| `04` Chun-Li | `04 12 1C 04 12` | `12`, `1C` |
| `0A` M. Bison | `0A 18 0A 18 0A` | `18` |
| `0B` Sagat | `0B 19 0B 19 0B` | `19` |
| `0F` Dhalsim | `0F 16 0F 16 0F` | `16` |
| `10` Zangief | `10 15 10 15 10` | `15` |
| `02` Akuma, `03`, `05` Adon, `06`, `07`, `08`, `09`, `0C`, `0D`, `0E`, `11` | unchanged | none |

- Arcade and Training give the same table.
- On P2 (Arcade), the Bison cell gives `0A 18 0A 18 0A`, the same as P1.
  So the table is not per side. In Training, P2's Start does not join.
- Every cycle wraps after its last form. Ryu and Chun-Li have two forms.
- Colin's lead holds on the stock roster: all seven SFII fighters have a
  form, and Akuma (`02`) has none within four presses. (Correction,
  EXP-0047: the count runs to 5, and a fifth press gives Shin Akuma `14`
  on his cell and `1D` on cell `0D`.)
- The default image differs only on the Bison cell (`0A 18 1E 0A 18`,
  Cammy's `1E`), as in EXP-0029.
- Each form changes the roster portrait or the small sprite. `1B`, `18`
  and `1C` show SFII-style sprites; `17` is a dark-gi Ryu; `12` is
  Chun-Li in a blue qipao. The cells with no form only animate between
  presses: every screenshot differs, because the roster is animated, but
  no fighter changes. Screenshots are hashed in `shots.sha256`.
- Two walk positions on the last row (moves 27 and 31) read differently
  between runs, but the cells and table did not change. This is probably
  a random-select position; it was not investigated.

**IDs `12`–`1F`:** `12 15 16 17 18 19 1A 1B 1C` are roster forms. `13` was
seen as Gen's second style mid-fight (EXP-0045), `14` is the stock Shin
Akuma challenger, and `1E` is Cammy. `1D` and `1F` are not seen as forms.
(Correction, EXP-0047: a fifth Start press gives `14` on the Akuma cell and
`1D` on cell `0D`. This survey pressed four times.)
The disc still has `PL1D0.Z` and `PL1F0.Z` (Task 3). "Not seen" is not
"free". Task 3 settles which IDs have table entries.

## Task 2: what loads for `0A` against `18` (stock, Training, matched)

There was one checkpoint: the Training roster with P1's cursor on the
Bison cell (`t2-checkpoint/bison-cell.mc0`). Run A pressed Start 0 times
(`0A`); run B pressed it once (`18`). Both confirmed as EXP-0029's Training
leg does, chose NORMAL MODE, and waited for P1 control (`1.2.2.1`). The
dummy is Ken (`01`) in both.

**Files loaded (pack loader `0x06016BF0`/`0x060169FE`).** They are
identical except one:

- `0A`: `… PL0A_CHA.BIN PL01_CHA.BIN PL0A0.Z PL011.Z PLAYER.Z STAGE01.PAK ST01.Z PL0A0.SET PL010.SET`
- `18`: `… PL0A_CHA.BIN PL01_CHA.BIN PL180.Z PL011.Z PLAYER.Z STAGE01.PAK ST01.Z PL0A0.SET PL010.SET`

So `18` uses Bison's character graphics (`PL0A_CHA.BIN`) and set
(`PL0A0.SET`), and its own `PL180.Z` in place of `PL0A0.Z`.

**RAM (work RAM H, 1 MiB, at the live round).** Each fighter's `.Z` file
is in RAM verbatim at `0x060A2C00`: `PL0A0.Z` (75,847 bytes) in A and
`PL180.Z` (62,287 bytes) in B. Both begin with SH-2 code (`2FE6 6E43 …`,
`mov.l r14,@-r15`). This region (`0x060A2C05`–`0x060B5446`) holds 67,509 of
the 70,185 differing bytes. The P1 slot differs in 30 bytes:
- the ID at `+0xA2` and a second copy at `+0x110` (`0A`/`18`);
- pointer-like words at `+0x01A`, `+0x06E`, `+0x08A`, `+0x08E` and
  `+0x132`…`+0x143`, which point into the overlay;
- a few state bytes.

The shared battle code `PLAYER.Z` (169,632 bytes) is verbatim at
`0x06075C00` in both dumps, so the battle code itself does not differ.
Two ~5 KB runs at `0x060562E0` and `0x06057741`, 66 bytes at `0x0606396A`,
and about 990 bytes in smaller runs (for example `0x0600C006`, 109 bytes;
`0x0605E2F5`; `0x0606325C`; `0x060FEB00`–`0x060FED3B`) also differ. None
of them was identified.

**Inputs (same timings, facing the dummy).**

| Input | `0A` | `18` |
| --- | --- | --- |
| Charge away 70, toward + HP (Psycho Shot) | Psycho Shot fireball (`0A-special-f20.png`) | **A different move**: a rush across the screen (`18-special-f20.png`; slot X `+0x10` goes `0x01A8` → `0x025C`) |
| Meter `0x90`, away 70, toward 6, away 6, toward + HP (Psycho Crusher super) | **Super**: the gauge shows MAX 3 (`0A-super-f00.png`) and the screen darkens (mean brightness 88 → 22–23 on frames 12–42) | **No super**: no gauge (`18-super-f00.png`) and no darkening (89–91). X stays `0x022A`; what move, if any, came out was not identified |

The super inputs did not start from matched positions: `0A` began at X
`0x01AD`, `18` at `0x022A`, where its rush had ended. Only `18` was tried
for a super; other forms may differ. Brightness is the mean of all RGB
bytes of every sixth frame (reproduction below).

**Decision (plan Task 2):** a form is **new code** in its own fighter
overlay (`PLxx0.Z`, here `PL180.Z`). It is loaded in place of the base
fighter's. It shares the base fighter's graphics and set files, and the
same input gives a different move, with no super on this input. Task 3
finds which tables map `18` to Bison's graphics, and whether code branches
on the ID.

## Task 3: where `18` diverges (static, stock `0.BIN`)

`scan_id.py` extends EXP-0044 `scan_e4.py` (it imports its literal decoder,
unchanged). It lists candidate ID-indexed tables (long literals into
`0.BIN` followed by an indexed read) and immediate compares with `12`–`1F`
after a read of the fighter byte. Its heuristics are in the docstring, and
`tests/unit/test_exp0046_scan_id.py` has 12 synthetic tests. The output is
`scan_id.txt`, and two runs give the same bytes. Each reader below was
disassembled to check that its index is the fighter byte `+0xA2`, or comes
straight from it. The rows marked (checked) were read again from `0.BIN`
for this record.

**Tables where `18` has its own entry (the form's own resources):**

| Table | Entries | Readers | `0A` / `18` / `1E` / `1F` | Holds |
| --- | --- | --- | --- | --- |
| `0x06044770` (P1), `0x060447F8` (P2) | u32 × 34 | `0600DEC8`, `0600DF44` | `PL0A0.Z` / **`PL180.Z`** / `PL1E0.Z` / `PL1F0.Z` (checked) | the fighter overlay, `PLxx0.Z` / `PLxx1.Z` |
| `0x06046064`, `0x060458D8` | u32 × 30 | `0600E2E2` | `BDMUS0A` / **`BDMUS18`** (checked) | pre-fight demo pack and its transfer list |
| `0x06046D70`, `0x06046DE8` | u32 × 30 | `06014346`, `0601470C` | own record for `18` | per-ID records |
| `0x060477FC`, `0x06047878` | u32 × 31 | `060156C8` | own record for `18` | 12-byte select-screen records |
| `0x0604F1AC` | u16 × 32 | `0602ABEC`, `0602AA0A` | – / **`0240`** / `0600` / `0000` | palette offset into `0x060437A0`, used only when the ID ≥ `0x18` (`0x0602A9FC`, `0x0602AA80`, `0x0602ABD2`) |

**Tables where `18` repeats `0A` (shared with the base):** the CHA
graphics name and size (`0x06044648`, `0x06044880`: `PL0A_CHA.BIN` for
both, checked); the win and loss packs and their transfer lists
(`0x06045F20`, `0x06045F98`, `0x06045438`, `0x060454B0`, `0x06045EA8`,
`0x06045E30`); the stage `0x0604B452`; the tables `0x0604B434`,
`0x0604B492`, `0x0604C844`, `0x0604C8C4`, `0x0604DA20`, `0x06046E64` and
`0x06047A94`; and the earlier known tables (`0x0604B472`, `0x0604EDF4`,
`0x0604ECC0`, the rival table `0x0604B5B0` and the course rows). The SET
file `PL0A0.SET` is shared too (Task 2).

**Form → base map `0x06046FB4`** (u8, index `ID & 0x1F`, read at
`060140B4`, written back to `+0xA2`; checked):
`12→04 13→11 14→02 15→10 16→0F 17→00 18→0A 19→0B 1A→01 1B→00 1C→04
1D→0D 1E→00 1F→00`. A second base map `0x060494A9` (`0A`/`0A`/`1E`/`1F`)
is read for a mirror-match check (`06019224`, `060174BC`).

**Form table `0x06047B44`** (19 rows of 4 bytes, one per
roster cell `00`–`12`, read at `06015544`; checked; this survey took it for
the Start-press table, but that is superseded for the roster by D-063/EXP-0047: the roster reads the `SELECT.Z` grids; what reads `0x06047B44` is unknown (resolved: the Versus list, see D-064)): `00 1B 17`, `01 1A`,
`02 14`, `04 12 1C`, `0A 18`, `0B 19`, `0D 1D`, `0F 16`, `10 15`. A row
whose bytes have bit 7 set (`83 83`, `85 85`, …) is a cell with no form;
the Cammy cell `12` is `9E 9E`. An alternative table `0x06047B90`, chosen
by a per-side byte at `0x06046310` whose writer was not found, keeps only
`02 14` and `04 12`. The cold-boot survey saw neither `02 → 14` (Akuma →
Shin Akuma) nor `0D → 1D` in four presses. EXP-0047 found that a fifth
press selects them: the roster's Start-press count indexes six grids in
`SELECT.Z`, and only the sixth has `14` and `1D`.

**Branches on the ID:**

- On the select screen, `0x0601525C`/`0x06015262` (checked; also
  `0x060153F2`) treat only `0x12 ≤ ID ≤ 0x1D` as a form. For those IDs
  they take a halfword from `0x06047B3E` indexed by the press count, and
  for others one from `0x06047B3A` indexed by `+0xA1`. This is the only
  range check found. Whether other code rejects `1E` as a form is not
  known.
- The palette comes from `0.BIN` for IDs ≥ `0x18` (above). Forms `12` and
  `15`–`17` do not use this path.
- `cmp/eq #0x1D` on `+0xA2` at `0x0601FC4E` and `0x0601FCDC` bumps per-ID
  counters, next to the `0x13` and `0x0D` compares. Not traced.
- There is one `cmp/eq #0x18` in code, at `0x06032494` (the ID is `0A` or
  `18`; then `+0x118` and `+0x114` are tested). Not traced.
- Mirror-match remaps (`0x0600D9AA`–`DACA`, `0x0600DE22`–`DF3C`): `13→11`,
  and in a mirror `10→1F`, `11→20`, `15→21`. So `1F`–`21` are mirror-match
  resources: `PL1F0.Z`, `PL200.Z`, `PL210.Z`, `PP10/11/15_CHA.BIN`.
- Cammy: `0x0601F8D4`/`DE` use index `0x14` when either fighter is `1E`,
  and `0x0601518A` turns cell `0x12` into `1E` (the EXP-0029 change).
- Character groups: `{02,14,17}` at `0x06028440`, `{0F,16}` at
  `0x060282D0`/`E4`, `{11,13}` at `0x06021C94`.

**Space:** no ID in `12`–`1D` is unused. `12` and `15`–`1C` are roster
forms, `13` is Gen's second style, `14` is Shin Akuma, and `1D` (`PL1D0.Z`,
base `0D`) is the fifth-press form of cell `0D` (EXP-0047). `1E` is Cammy,
outside the select screen's form range. `1F`–`21` are mirror-match
resources. The 30-entry tables have no entry for `1E`. The 31-entry tables
have one for `1E` (`0x060477FC[1E]` = `0x06047664`) but none for `1F`. The
34-entry resource tables end at `21`, and the base map wraps at `0x20`
(`ID & 0x1F`). `1D` is "in use" only by its table row, its overlay
`PL1D0.Z`, its base-map entry and the two compares above. This survey
did not reach it; a fifth Start press on cell `0D` selects it (EXP-0047).

**Decision (plan Task 3):** an EX Cammy ID needs entries in at least these
tables: overlay names (2), CHA (2, could repeat `1E`'s), demo pack and
list (2), per-ID records (2), select records (2), palette (1), base map
(1), form table (1 row; on the roster the form is a `SELECT.Z` grid byte
instead, EXP-0047), plus the shared tables (about 15 found, which could
repeat `1E`'s). The list may be incomplete: the first scan cut some tables
short (fixed after the final review; the rerun added one candidate,
`0x0604EA0C`, whose index is a byte of a stack record `& 0x1F`, not traced
to the fighter byte). No table has a spare entry past `21`. A new form ID
also has to pass the select screen's `12`–`1D` check, or that check has to
change.

## Task 4: decision sheet for Colin

**How a stock form is built** (Tasks 2–3). It is a separate fighter ID in
`12`–`1D`, with its **own SH-2 move overlay** (`PLxx0.Z`/`PLxx1.Z`, P1 and
P2; `PL180.Z` is 62,287 bytes). It also has its own pre-fight demo pack,
select and per-ID records, and (for IDs ≥ `0x18`) a palette taken from
`0.BIN`. It shares the
base fighter's sprites (`CHA`), `SET`, win and loss packs, stage, course
and rival. The same stick input does a different move (Bison's charge
input gives `18` a rush instead of a fireball), and on the super input
`18` showed no super (no gauge, no darkening). Only `18` was traced. So a form is new **code** on top of
**shared art**, not a data swap.

**What EX Cammy could reuse.** Her sprites `PL1E_CHA.BIN` (404,000
bytes), her `PL1E0.SET`/`PL1E1.SET`, win and loss packs, stage, course
rows and rival entry.

**What would be new.** The move overlay: an SFII-style moveset is new SH-2
code, built the way `PL180.Z` is for Bison. Her current overlay
`PL1E0.Z` is 83,803 bytes, so expect tens of KB. This is by far the
largest cost, and it lives on the disc, not in the nearly full `0.BIN`
caves. She also needs a palette (`1E` already has `0x0604F1AC` = `0600`),
a demo pack or a fallback, and table entries.

**Choices that are Colin's:**

1. **Base game:** Super SFII (Cammy's debut) or Super Turbo. This decides
   which moveset the new overlay copies.
2. **Supers and custom combos:** Bison's form `18` had no super on the
   input tested, and no gauge. The other forms were not tried. Should EX Cammy follow that (classic,
   no supers), or keep one?
3. **Her own ID or a Start press on `1E`:**
   - A Start press on her cell needs a form ID. Every ID in `12`–`1D` is
     taken, and the select screen treats only `12`–`1D` as forms. So this
     means either reusing `1D` (the fifth-press form of `0D`, EXP-0047: its base-map
     entry `0D`, its overlay entries, its two `cmp/eq #0x1D` branches and
     its `0x0604F1AC` entry `0000` would all change), or widening the
     select-screen check and the per-ID tables.
   - Her own ID past `21` (`20` and `21` are mirror-match entries) needs
     every per-ID table extended past its end, and the `ID & 0x1F` base
     map changed.
   - Both are code and table work in `0.BIN`, and the caves are nearly
     full (`DEMO_CAVE` 214/220, `DEMO_CAVE2` 78/86).
4. **A cheaper look-only option:** a palette swap of `1E` with her current
   moves. By this plan's definition that is not a form (the fighter byte
   does not change), but it needs no new overlay.

No build task is planned until Colin chooses.

### Colin's choices (2026-12-08)

1. **Base game:** Super Street Fighter II.
2. **Supers:** none, and no super meter at all, as with Bison's `18`.
3. **Selection:** one more Start press on the M. Bison cell. No press gives
   M. Bison (`0A`), one gives classic M. Bison (`18`), two give Alpha Cammy
   (`1E`, as now), and three give classic Cammy.
4. **What classic Cammy is:** essentially Cammy who cannot build super
   meter, with her own colours (green is her SSFII default, not blue). No
   new moveset is asked for.

So the build reuses Cammy's moves and art. It changes her palette, removes
or disables her meter, and adds a fourth step to the Bison cell's Start
cycle. That is much smaller than the new-overlay cost above. Facts for the
plan:
- Stock row `0x0A` of `0x06047B44` is `0A 18 FF FF`, the same in the
  default image, so the default image's `1E` step comes from EXP-0029's
  code, not this row. (EXP-0047: the roster does not read this table at
  all. The `1E` step is byte 17 of grids 2 and 5 of Cammy's `SELECT.Z`
  table `0x06082978`, which EXP-0029's chooser change selects.)
- The select screen treats `1E` as a base fighter.
- Whether classic Cammy needs her own ID, or can be `1E` with a flag, is
  the first design question. Every ID up to `21` is in use.

## Conclusion

A stock alternate form is its own fighter ID in `12`–`1D`, chosen by Start
presses. This survey named the 19-row table at `0x06047B44` as the source;
that is superseded for the roster by D-063/EXP-0047: the roster reads the `SELECT.Z` grids; what reads `0x06047B44` is unknown (resolved: the Versus list, see D-064). It runs its own SH-2 move
overlay (`PLxx0.Z`/`PLxx1.Z`) on the base fighter's sprites and set, with
its own demo pack and records, and (for IDs ≥ `0x18`) a `0.BIN` palette.
The same input gives a different move, and `18` showed no super on the
super input. Every ID up to `21` has a use (`1D` is the fifth-press form of
`0D`, EXP-0047), so EX Cammy needs new move code and either a new ID
(tables extended) or a reused form slot. Scope: the stock image in
Mednafen 1.32.1 with no cart, P1 (Bison's cell also P2), cold boot; one
form (`18`) traced at runtime; the tables are from `0.BIN` only. Not
covered: the writer of
`0x06046310`, the battle-overlay tables at `0x0609EFEC`, whether other
forms keep a super, 4 MiB and hardware. No image byte was changed.

## Evidence (`local/evidence/EXP-0046/` unless the path says otherwise)

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `shots.sha256` | 59438 | `03f4fce3bed91c8249100b24cf74d4c1f13cfc94854cc48d775d849e07486cec` |
| `stock-p1/form_map.log` | 4743 | `425a622633fde08721e432c469da63574cdf2e5d16bff787743f459856dd6562` |
| `stock-p2/form_map.log` | 757 | `e435650eb728bf19ada5018c6d04b37a1c734e99bc7d78661f30f01567216f87` |
| `default-p1/form_map.log` | 4761 | `6d46f87046cf82cd9ccabe67a14658b9b8995d3bf828811f327c3f5a37d34686` |
| `stock-p1-first/form_map.log` | 3447 | `fff432f02fc169b615a1d66bd7665765e882b0fbd47bc6a0bef3c8ff5b3c9347` |
| `default-p1-first/form_map.log` | 3465 | `a7152f8f24a9337b1e7c4e5c3305277a0149df9a0a1f91ea544653e93f80419d` |
| `probe-p2/probe-01.png` | 35774 | `01718400bcd95dae1dc9ff3c2e03e8c380131580ecc41b94b8f405eb6c753400` |
| `probe-p2/probe-02.png` | 36647 | `5e6843ab173cbb5b19ca3d34fccc2eea75ab70e97276a21baf85d79fc8ab2647` |
| `probe-p2/probe-03.png` | 35286 | `384ef33545d3ce8c51868bbc1069e271aeddbe60dbbcb02dbfeaddfb011f3687` |
| `t2-checkpoint/checkpoint.log` | 785 | `9c79cf9c93500f24f1c550b47da89b812d2826bfb5a116a1548883e6f2a3d7a0` |
| `t2-checkpoint/bison-cell.mc0` | 2030163 | `7593ebd72f71a86c9652ff164de8c2d00c98e81f8eada897603893f18ab3e510` |
| `stock-p1/roster-arcade.mc0` | 2005208 | `b4a6cff0142096e717064e80f4a54266261eb7723e3070402af7e365477de68d` |
| `stock-p1/roster-training.mc0` | 2001286 | `d2b9a26a2d56ab5c1a6036f7d7f11f47fce6349f957be25affb543b4f28e983f` |
| `t2-0A/trace.log` | 1699 | `0b25ccd1854c9621da8912fc95c36a99c1c51cd9091c01d5ef67ae1870604b7b` |
| `t2-18/trace.log` | 1699 | `1b6f700414a3bd735d948c874d5cadc4070b7234727e3156d7990a25c0c9a9d8` |
| `t2-0A-intro/trace.log` | 1699 | `f585048bcdf63f94310738c8ccf30a3dd4f4ba42b167ad608da55c46807eb058` |
| `t2-18-intro/trace.log` | 1699 | `98bb97283c43eeaf6267d541a35b0fc4857bc225e0f79b43c93ce22da7d28154` |
| `scan_id.txt` | 54866 | `786b4e693c55e676d5bd34796789f177811d25a66eff4c780993557bcef1e6bf` |
| `scan_id-v1.txt` (before the truncation fix) | 54423 | `423814abac7049bbfca65da36e81441470d210048e08f72bf9a0af29421ccbf2` |
| `build/EXP-0046/ram-0A.bin` | 1048576 | `b1313e2bea72ddf63c276e80b08668fa3d2a9b7f72fc8ace6d8b5e8217eccb8a` |
| `build/EXP-0046/ram-18.bin` | 1048576 | `dbd8efba89b355c41909c78a98ec34defa84f12a7edc2d4bb71899d4272462ea` |
| `build/EXP-0041/files/PL0A0.Z` | 75847 | `b7435b396844021f1b54ee31a588957a16a94154d70458b6a7c6e89ebbc617b6` |
| `build/EXP-0041/files/PL180.Z` | 62287 | `1a457eb32f9df69f8937e4ec5099feb0adc6f25643895234da8b70b474da2dbe` |
| `build/EXP-0041/files/PL0A_CHA.BIN` | 310166 | `61eea1b8da13880a70e869efe2174bcc66714d718e309f12bb5158ba6a5dd7bd` |
| `build/EXP-0041/files/PL0A0.SET` | 104448 | `4c108b52201b4c264bddbf124bfe33a2f9fd97111f0a5bd2bd6f75a0ed777864` |
| `stock-p1-first/roster-training.mc0` | 2001268 | `2a43198736f2aa8c58c007547d609e56f11e0189464071a26ddb68ffc9d39363` |

`stock-p1-first`, `default-p1-first`, `t2-0A-intro`, `t2-18-intro` and
`stock-p2/first/` are the first runs, kept as records. The P1 tables
equal the reruns. The intro traces entered the moves during the FIGHT!
intro, so nothing happened. The first P2 legs walked the wrong path, then
crashed on a shadowed name and on an existing screenshot.

## Reproduction

```sh
ev=$PWD/local/evidence/EXP-0046
stock="$PWD/local/disc_images/saturn_gold_us/Street Fighter Collection (USA) (Disc 2).cue"
def="$PWD/build/EXP-0045/image/Street Fighter Collection (USA) (Disc 2).cue"
f="./invenv.sh python -B research/experiments/EXP-0046/form_map.py"
t="./invenv.sh python -B research/experiments/EXP-0046/form_trace.py"
# each run: mkdir -p RUN; bash research/experiments/EXP-0028/launch.sh RUN CUE; sleep 2; ...;
# kill "$(cat RUN/mednafen.pid)" "$(cat RUN/fifo-holder.pid)"
$f $ev/stock-p1 --mode arcade --mode training > $ev/stock-p1/form_map.log     # stock CUE
$f $ev/stock-p2 --mode arcade --side 2 > $ev/stock-p2/form_map.log            # stock CUE
$f $ev/default-p1 --mode arcade --mode training > $ev/default-p1/form_map.log # default CUE
cp $ev/stock-p1-first/roster-training.mc0 $ev/t2-checkpoint/                   # stock CUE
./invenv.sh python -B research/experiments/EXP-0028/pads.py $ev/t2-checkpoint ck "load roster-training" \
  "idle 2" "cell 0a" "idle 30" "read 0604F626 1" "save bison-cell" snap > $ev/t2-checkpoint/checkpoint.log
cp $ev/t2-checkpoint/bison-cell.mc0 $ev/t2-0A/; cp $ev/t2-checkpoint/bison-cell.mc0 $ev/t2-18/
$t $ev/t2-0A 0A bison-cell 0 > $ev/t2-0A/trace.log                             # stock CUE
$t $ev/t2-18 18 bison-cell 1 > $ev/t2-18/trace.log                             # stock CUE
python3 -I research/experiments/EXP-0046/scan_id.py build/EXP-0041/files/0.BIN > $ev/scan_id.txt
# brightness of every sixth frame (Task 2 table)
./invenv.sh python -B -c "
import sys; sys.path.insert(0, 'research/experiments/EXP-0041'); import text_extent as t
for l in ('0A', '18'):
    for mv in ('special', 'super'):
        out = []
        for f in range(0, 61, 6):
            rows = t.read_png(f'$ev/t2-{l}/{l}-{mv}-f{f:02d}.png')[-1]
            out.append(sum(map(sum, rows)) // sum(map(len, rows)))
        print(l, mv, out)"
```
