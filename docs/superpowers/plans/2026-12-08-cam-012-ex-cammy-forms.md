# CAM-012 EX Cammy: How Stock Alternate Forms Work (Survey Plan)

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans
> to run this plan task by task. Steps use checkbox (`- [ ]`) syntax. This
> is a reverse-engineering plan: each task tests one hypothesis and stops
> on its decision rule. It changes no image byte.

**Goal:** Find out how a stock alternate form is built. Is it a new
fighter ID that reuses the base fighter's data, or new code? Then put
the EX Cammy design choices to Colin with evidence behind each one.

**Why it matters:** EX Cammy could be a palette and data swap that costs
almost nothing, or a new moveset that needs code and cave space (both
caves are nearly full, CAM-010). The per-ID tables have 32 entries, ending
at `1F`, and Cammy is already `1E`. So whether she needs her own ID, or a
Start press on her existing one, decides how much room is left.

**Architecture:** Survey only. Task 1 maps every selectable form on the
stock image by pressing Start on each roster cell. Task 2 traces what
loads for stock M. Bison (`0A`) against his alternate (`18`) from one
matched checkpoint. Task 3 reads the code to find where the two diverge:
ID-indexed tables and branches on the ID. Task 4 writes the decision
sheet. New tools go in `research/experiments/EXP-0046/`.

**Tech Stack:** Python 3 through `./invenv.sh`. Mednafen 1.32.1 agent
build `2fc3d547…aeaf` through `research/experiments/EXP-0025/launch.sh`.
EXP-0028 `pads.py` steps (`roster`, `cell ID`, `hold start N`, `read`,
`events`). EXP-0029 `select_gate.py` is the pattern for roster legs; do
not change it. Night Warriors Deluxe disassembler
`../night_warriors_deluxe/tools/sh2/disasm.py` at `876cd71` (read-only).
EXP-0044 `xref.py` and `scan_e4.py --offset`.

**Spec:** the EX Cammy row of `TASKS.md` ("Candidates for a later plan"),
and Colin's lead recorded in commit `d447245`.

## Known facts (leads, not conclusions)

- Colin (2026-12-08, not checked here): every SFII character in the game
  has a classic form except Akuma, who appeared only in Super Turbo.
- EXP-0022: on Ryu's cell, the first Start press shows a plain-gi
  alternate and the second a dark-gi alternate. Two presses on Bison
  returned to his first look in that profile.
- EXP-0029: on the Bison cell, zero, one and two Start presses give
  `0A 18 1E` on the default image and `0A 18 0A` on stock. So `18` is
  Bison's alternate, and the second press wraps back to the base. The P1
  fighter byte is `0x0604F626`.
- EXP-0042: the per-ID tables the demo uses have 32 entries; `1E` and
  `1F` repeat an earlier ID in some of them. Stock fighters are
  `00`–`11`. EXP-0029 also saw ID `14` as a stock challenger.
- EXP-0041/0042: `0x06016BF0` is the pack loader (R4 is the name), and
  `PLxxN.SET` and `STAGExx.PAK` loads name the fighter and the stage.

## Global Constraints

- Open EXP-0046 for this work. Set CAM-012 `IN_PROGRESS` only when Task 1
  starts. Keep at most one experiment `IN_PROGRESS`.
- Tasks 1–3 use the **stock** image (SRC-001 Track 1 `75207b44…60f9`,
  `0.BIN` `01f65b36…537d`), cold-booted, with an empty save. Task 1
  repeats on the default image only to show that Cammy's `1E` press is
  the only difference.
- Every unattended Mednafen run passes `-sound.volume 0` (`launch.sh`
  does). Use no cart unless a step says otherwise. Checkpoints are
  build-specific.
- Evidence goes in `local/evidence/EXP-0046/`, generated files in
  `build/EXP-0046/`. Record each rejected hypothesis in `research_log.md`.
- No binary change. Moves, supers and custom combos are Colin's design
  choices. This plan only gathers the evidence for them.

## Decisions fixed by this plan

- "Form" means a different value in the P1 fighter byte `0x0604F626` after
  a Start press. A palette change that leaves the byte the same is
  recorded, but it is not a form.
- One variable per comparison. Task 2 compares `0A` and `18` with the same
  opponent, stage, mode (Training), cart and checkpoint; only the Start
  press differs.
- Published move lists and FAQs are leads only.

## Review Focus

- **Start presses that wrap or depend on the mode:** count presses up to
  4 on every cell. Record the full cycle, not only the first new byte.
  Compare Arcade with Training (EXP-0029 found Survival and Akuma keep
  the stock table).
- **Forms that need an unlock, a code or a save:** cold boot with an
  empty save. Name any form the walk does not reach as "not reached",
  not as "absent".
- **P2 side:** repeat the Bison cell on P2 (`2start`). If P2's byte
  differs from P1's, the table is per side.
- **Same byte, different look:** a cell where the screenshot changes but
  the byte does not. Keep the screenshot for each press.
- **The ID space:** list every ID that appears, and which of `12`–`1F` are
  free. That decides whether EX Cammy can have her own ID.

---

### Task 1: Form map (stock image, Arcade and Training)

**Hypothesis:** each SFII character's cell gives a new fighter byte in
`12`–`1D` after one or more Start presses, and the press count wraps.

**Files:**
- Create: `research/experiments/EXP-0046/form_map.py`
- Create: `research/experiments/EXP-0046/README.md` (from the experiment template)
- Test: `tests/unit/test_exp0046_form_map.py`

**Interfaces:**
- Produces: `cycle(bytes_seen: list[int]) -> list[int]`, which returns the
  distinct IDs in press order up to the first repeat of the base. Also
  `form_table(rows: dict[int, list[int]]) -> dict[int, list[int]]`, which
  maps each base ID to its alternates. Output on stdout is one line per
  cell: `cell BASE presses B0 B1 B2 B3 B4 forms A1 A2 …`.

- [ ] **Step 1: Write the failing tests**

```python
def test_cycle_stops_at_wrap():
    assert cycle([0x0A, 0x18, 0x0A, 0x18, 0x0A]) == [0x0A, 0x18]


def test_cycle_three_forms():
    assert cycle([0x00, 0x12, 0x13, 0x00, 0x12]) == [0x00, 0x12, 0x13]


def test_cycle_no_form():
    assert cycle([0x06, 0x06, 0x06, 0x06, 0x06]) == [0x06]


def test_form_table_drops_bases_without_forms():
    assert form_table({0x0A: [0x0A, 0x18], 0x06: [0x06]}) == {0x0A: [0x18]}
```

- [ ] **Step 2: Run them and check that they fail**

Run: `./invenv.sh pytest -q tests/unit/test_exp0046_form_map.py`
Expected: FAIL (module not found).

- [ ] **Step 3: Implement `cycle`, `form_table` and the emulator leg in `form_map.py`**

The CLI is `form_map.py RUN-DIR --mode arcade|training [--side 1|2]`.
Follow EXP-0029 `select_gate.py`: save `modeselect.mc0`, restore it per
cell, move with `cell ID`, press Start (6 frames, then 45 idle) up to 4
times, read `0x0604F626` (P2 `0x0604FA26`) after each press, and save
`cell-XX-pN.png`.

- [ ] **Step 4: Run the tests and check that they pass**

Run: `./invenv.sh pytest -q tests/unit/test_exp0046_form_map.py` and
`./invenv.sh ruff check research/experiments/EXP-0046/`
Expected: 4 passed; ruff clean.

- [ ] **Step 5: Run it on the stock image, no cart**

Run `form_map.py` for Arcade P1, Training P1, and Arcade P2 for the Bison
cell only.
Expected: Bison gives `0A 18`. Each SFII character has at least one
alternate if Colin's lead holds. Record the full table, the free IDs in
`12`–`1F`, and the screenshot hashes.

- [ ] **Step 6: Run the Bison cell on the default image**

Expected: `0A 18 1E` (EXP-0029), and no other cell differs from stock.

- **Decision:** if the table ties `18` to Bison and the walk reaches
  every SFII form, go to Task 2. If some form is not reached from a cold
  boot, record how far it got, and still run Task 2 on Bison.

- [ ] **Step 7: Commit** the tool, the test, the README section and the
      ledger lines.

### Task 2: What loads for `0A` against `18` (stock, Training)

**Hypothesis:** `18` loads the same fighter packs as `0A` and differs
only in data, so its pack and SET names match `0A`'s, or differ by
suffix only.

- [ ] Make one Training checkpoint on the stock image with the cursor on
      the Bison cell and Ryu as the opponent (EXP-0029 Training leg).
- [ ] Run A: zero Start presses (`0A`). Run B: one Start press (`18`).
      Both from that checkpoint, with `pads.py` `events` logging the
      loaders (`0x06016BF0`, `0x060169FE`) through to a live round, and a
      Work-RAM dump at the live round (`build/EXP-0046/ram-0A.bin`,
      `ram-18.bin`).
- [ ] Diff the loaded file lists. Diff the two RAM dumps over the
      battle-code range and the P1 slot (`0x0604F584`, `0x400` bytes).
- [ ] In each run, enter the same two inputs EXP-0044 uses: the Psycho
      Shot special and the Psycho Crusher super (`e4_trace.py` timings).
      Keep screenshots of frames 0–60 of each, and record whether the
      input gives the same move, a different move or nothing on `18`.
- **Decision:** same packs and battle code, and the slots differ only in
      ID-indexed bytes: "mostly data", go to Task 3. A different overlay
      or battle-code bytes: "new code", and Task 3 finds where.

### Task 3: Where `18` diverges in code (static, stock `0.BIN` and the Task 2 dumps)

**Hypothesis:** the game resolves a form through ID-indexed tables, with
few or no `cmp/eq #0x18` branches.

- [ ] List the 32-entry ID-indexed tables already known (EXP-0042 lists
      six), then scan `0.BIN` and the battle code for word or long tables
      whose entries `0A` and `18` differ. Extend EXP-0044 `scan_e4.py
      --offset` into `EXP-0046/scan_id.py`, with a synthetic unit test
      for the table detector.
- [ ] Find the immediate compares against `0x18`, `0x12`–`0x1D` and the
      fighter byte (`mov #imm` and `cmp/eq #imm` near reads of slot
      `+0xA2`).
- [ ] For each hit, give the PC, the table or branch, and the value for
      `0A`, `18` and `1E`.
- **Decision:** the list of tables an EX Cammy ID would need entries in,
      and the branches she would need, with a byte count. If a table has
      no spare entry (`1F` is the last), record that.

### Task 4: EX Cammy decision sheet for Colin

- [ ] Write in the EXP-0046 README, with evidence for each point:
      - how a form is built (data or code, from Tasks 2–3);
      - the free IDs, and the cost of a new ID compared with a Start-press
        form of `1E`;
      - which of Cammy's existing animations and packs an EX form could
        reuse, and what would be new;
      - the open choices that belong to Colin: Super SFII or Super Turbo
        as the base; which supers and custom combos; her own ID or a
        Start press.
- [ ] Stop and ask Colin to choose before any build task is planned.

### Task 5: Ledger and closeout

- [ ] Fill in EXP-0046 with the commands, hashes, tables and the
      conclusion. Record confirmed results in `docs/discoveries.md` (new
      D-number) and open ones in `docs/known_unknowns.md`.
- [ ] Mark CAM-012 done in `TASKS.md` once the acceptance below holds, and
      update the EX Cammy candidate row.
- [ ] Run `./invenv.sh pytest -q` and ruff on the changed Python. Commit and
      push.

## Acceptance (CAM-012)

- A form table from a cold-booted stock image (Arcade and Training, P1;
  the Bison cell also on P2): the IDs after 0–4 Start presses on every
  cell, the free IDs in `12`–`1F`, and screenshots.
- A matched `0A` against `18` trace: the loaded files, the slot and
  battle-code differences, and one special and one super compared.
- A list of the tables and branches where `18` diverges from `0A`, each
  with its PC.
- A decision sheet that puts Colin's EX Cammy choices to him, each tied to
  the evidence. No image byte changed.
