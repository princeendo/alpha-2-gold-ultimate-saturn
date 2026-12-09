# CAM-014 Classic Cammy: Find and Prove the Three Mechanisms (Plan)

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans
> to run this plan task by task. Steps use checkbox (`- [ ]`) syntax. This
> is a reverse-engineering plan. Each task tests one hypothesis and ends on
> its decision rule. It changes no image byte: every proof is a RAM poke
> in a running emulator. The build is a separate plan (CAM-015), written
> from this plan's findings and Colin's colour approval.

**Goal:** Find the three things a classic Cammy needs, and prove each with
RAM pokes on the default image:

1. a fourth Start-press step on the M. Bison cell;
2. the switch that gives stock forms no super meter;
3. a green Cammy palette.

**Colin's choices (2026-12-08, EXP-0046):**
- **Base:** Super Street Fighter II.
- **Supers:** none, and no super meter at all.
- **Selection:** on the Bison cell, 0 presses give `0A`, 1 gives `18`,
  2 give Alpha Cammy `1E`, and 3 give classic Cammy.
- **What she is:** Cammy who cannot build meter, in her SSFII green, not
  blue. Her moves, sprites, demos, course and rival stay as they are.

**Architecture:** classic Cammy stays fighter `1E` and carries a per-side
"classic" mark. With no new ID, every per-ID table, demo, course row and
rival entry built in CAM-005 to CAM-013 still applies (CAM-012 found no
free ID up to `21`). Three tasks find the mechanisms:

- **Task 1:** how a Start-press count becomes a fighter ID, and whether
  the count reaches the fight.
- **Task 2:** what turns the meter off for stock form `18`.
- **Task 3:** where Cammy's fight palette comes from, and a green
  version for Colin.

Task 4 rules on the design. Task 5 poke-proves classic Cammy end to end.
New tools go in `research/experiments/EXP-0047/`.

**Tech Stack:** Python 3 through `./invenv.sh`. Mednafen 1.32.1 agent build
through `research/experiments/EXP-0028/launch.sh` (`-sound.volume 0`, port-2
bindings). EXP-0028 `pads.py` steps, EXP-0046 `form_trace.py` (Training
leg, move timings, slot reads), EXP-0029 `select_gate.py` (unchanged).
Night Warriors Deluxe disassembler `../night_warriors_deluxe/tools/sh2/disasm.py`
(read-only). `SELECT.Z` loads raw at `0x06066000`; `0.BIN` at
`0x06008000`.

**Spec:** Colin's four answers above (recorded in
`research/experiments/EXP-0046/README.md`, "Colin's choices") and the
EX Cammy row of `TASKS.md`.

## Known facts (leads, not conclusions)

- **Roster grids.** The `SELECT.Z` chooser `0x06068F9A` returns
  `grid[state+0x64]·20 + row[state+0x61]·5 + column[state+0x60]`, a byte
  from one of two tables of six 20-byte grids:
  - the stock table `0x06082900` (literal `0x06069030`);
  - Cammy's table `0x06082978` (literal `0x06069038`), used in Arcade and
    Training with the unlock (EXP-0025, EXP-0029).
- **The Bison cell is grid byte 17.** On stock, grids 0–5 hold
  `0A 18 0A 18 0A 18`. In Cammy's table they hold `0A 18 1E 0A 18 1E`.
  Both tables are the same in the default image.
- **Grid 5** holds `14` on the Akuma cell and `1D` on cell `0D`. So the
  "gated" `02 → 14` and `0D → 1D` in EXP-0046 and D-062 probably just need
  five presses; the EXP-0046 survey pressed only four times. Not yet
  checked at runtime.
- **Slot differences.** The P1 slot bytes of `0A` and `18` at a live round
  (EXP-0046, `build/EXP-0046/ram-*.bin`) differ at:
  - `+0x0D2` (`00`/`01`), `+0x039` (`07`/`03`), `+0x03A` (`00`/`80`),
    `+0x077`, `+0x07D`, `+0x110` (`0A`/`18`);
  - pointers into the overlay.
- **Meter.** `18` showed no gauge, and gave no super even with the meter
  byte `+0xBF` poked to `0x90`. So something other than the meter value
  blocks it.
- **Palettes.** IDs ≥ `0x18` take a palette from `0.BIN`
  (`0x060437A0 + 0x0604F1AC[ID]`). Cammy's entry is `0x0600`, giving
  `0x06043DA0`, and a second colour variant follows at `0x06043E00`
  (EXP-0025, victory screen). Her in-fight palette source is unknown.
- **Rival trigger.** The rival counter `+0xE4` counts rounds won by a
  super-combo KO (D-060). Classic Cammy has no supers, so she can never
  meet Dhalsim. This is a consequence of Colin's choice, and Task 4
  records it for him.

## Global Constraints

- Open EXP-0047 for this work. Set CAM-014 `IN_PROGRESS` when Task 1
  starts. Keep at most one experiment `IN_PROGRESS`.
- Tasks 1–3 use the **default image** (`build/EXP-0045/image`, Track 1
  `b39f1bc2…4853`), cold-booted, with an empty save and no cart. Task 1's
  press-count check also runs on the stock image (Track 1
  `75207b44…60f9`).
- Every unattended Mednafen run passes `-sound.volume 0`.
- Evidence goes in `local/evidence/EXP-0047/`, generated files in
  `build/EXP-0047/`. Record each rejected hypothesis in `research_log.md`.
- **No image byte changes.** Pokes go only to emulator RAM, and each one
  is recorded with its address, old and new bytes, frame and purpose.
- Colours are Colin's call. Task 3 offers candidates; Colin approves one
  from screenshots before CAM-015.

## Decisions fixed by this plan

- **No new fighter ID.** Classic Cammy is `1E` plus a mark (CAM-012: every
  ID up to `21` is in use, and a new ID means extending every per-ID
  table). If Task 4 finds the mark impossible, stop and ask Colin.
- **The fourth step uses the six existing grids.** Bison's grid bytes
  become `0A 18 1E C 0A 18`, where C is classic Cammy. After the sixth
  press the count wraps to grid 0, which breaks the 4-cycle once (the
  stock 3-cycles do the same).
- **One variable per comparison.** Matched checkpoint, opponent (the
  Training dummy, Ken `01`), stage and cart. Only the poke under test
  differs.

## Review Focus

1. **P2:** the mark must be per side. Task 1 records which select-state
   bytes are per side; Task 5 includes a P2 leg in Versus.
2. **Mirror match:** classic Cammy against Alpha Cammy. Both sides are
   `1E`, and the stock mirror remap (`0x0600DE22`) treats `1E` like any
   ID. Task 5 includes this leg.
3. **The mark must not leak:** Alpha Cammy picked after classic Cammy, in
   a later round, a rematch or a continue, must get her meter and blue
   palette back. Task 5 includes a reselect leg.
4. **Custom combos:** they spend meter. With no meter, Cammy should have
   no custom combo. Task 5 tries the custom-combo input with `+0xBF`
   poked.
5. **4 MiB:** the animation-frame path uses the cart. Task 5 repeats the
   main leg with `GOLD_CART=extram4`.

---

### Task 1: The press count and the fourth step (EXP-0047 Part 1)

**Files:**
- Create: `research/experiments/EXP-0047/press_map.py`, `research/experiments/EXP-0047/README.md`
- Test: `tests/unit/test_exp0047_press_map.py`

**Interfaces:**
- Produces: `grids(select: bytes, table: int) -> list[bytes]` (six 20-byte
  grids), `cell_cycle(select: bytes, table: int, cell: int) -> list[int]`;
  the README facts `COUNT` (select-state address of the press count),
  `WRAP` (the count after which it returns to 0), and `CARRY` (the
  address, if any, where the count or the grid number survives into the
  fight).

- [ ] **Step 1:** Write `test_cell_cycle_bison_cammy_table`. On a synthetic
  `SELECT.Z` image (zeros, base `0x06066000`, with byte 17 of six grids at
  `0x06082978` set to `0A 18 1E 0A 18 1E`), assert
  `cell_cycle(data, 0x06082978, 17) == [0x0A, 0x18, 0x1E, 0x0A, 0x18, 0x1E]`.
  Also write `test_grids_are_six_by_twenty`.
- [ ] **Step 2:** Run them and see them fail (no module).
- [ ] **Step 3:** Implement `press_map.py`. With `--select FILE`, it prints
  both tables as grids and the cycle of every cell. Run it on the stock
  and the default `SELECT.Z`.
- [ ] **Step 4:** Run the tests. Expected: they pass.
- [ ] **Step 5:** Find the press counter: what increments `state+0x64` and
  where it wraps. Disassemble the readers and writers of `+0x64` in
  `SELECT.Z`, then confirm with a write watch on the Training roster
  (EXP-0046 `t2-checkpoint`, rebuilt on the default image). Press Start
  seven times on the Bison cell and log the count and the fighter byte
  after each press.
  - Expected: the count runs `0…5`, then 0.
  - Expected fighter bytes: `0A 18 1E 0A 18 1E 0A`.
- [ ] **Step 6:** Press Start five times on the Akuma cell and on cell `0D`
  (stock image). Expected: `14` and `1D`. If so, correct EXP-0046 and
  D-062 ("gated" → "a fifth press").
- [ ] **Step 7:** Find where the selection ends up after the confirm press.
  Watch writes to P1 `+0xA1`, `+0xA2` and `0x06068414`, and log every
  write to the select state (`r4` of the chooser) until the round goes
  live.
  - Decision: `CARRY` is the first slot or global byte that still holds
    the grid number (or press count) at the live round.
  - If there is none, `CARRY` is "none", and the mark must be made at
    selection time (Task 4).
- [ ] **Step 8:** Write EXP-0047 Part 1 (commands, hashes, the grids, the
  counter, `CARRY`). Commit
  `CAM-014 Task 1: press count and the Bison cell's grids (EXP-0047)`.

### Task 2: What turns the meter off for `18` (EXP-0047 Part 2)

**Files:**
- Create: `research/experiments/EXP-0047/meter_probe.py` (an EXP-0046
  `form_trace.py` leg plus `--poke ADDR=HEX` at the live round)
- Modify: `research/experiments/EXP-0047/README.md`

**Interfaces:**
- Consumes: EXP-0046 `bison-cell.mc0`, rebuilt on the default image as
  `bison-cell-default.mc0`.
- Produces: the README fact `NO_METER`: the slot byte and value (or code
  path) that removes the gauge, meter gain and supers. It also lists every
  reader of that byte, with its PC.

- [ ] **Step 1:** Hypothesis H1: slot `+0x0D2 = 01` is the classic flag.
  Read every reader of `+0x0D2` in `0.BIN`, `PLAYER.Z` and `PL180.Z`
  (EXP-0044 `scan_e4.py --offset 0x00D2`). Record each PC and what it
  gates.
- [ ] **Step 2:** Run the poke test:
  - Run `0A`, Training, with `+0x0D2` poked to `01` at the live round.
    Hit the dummy 20 times with heavy punches; then poke `+0xBF = 0x90`
    and enter the super input.
  - Matched control: the same run with no `+0x0D2` poke.
  - Log `+0xBF` every 10 frames, and screenshot the gauge.
  - H1 holds if the poked run shows:
    - no gauge;
    - `+0xBF` staying `00` through the hits;
    - no super after the meter poke.
- [ ] **Step 3:** If H1 fails, test the next candidate from the slot
  differences in the same way (`+0x039`, then `+0x03A`, then `+0x077`,
  then `+0x07D`), one byte per run. Record each rejection in
  `research_log.md`. If none of them holds, find what writes `+0xBF` in
  `18`'s fight and trace back from there.
- [ ] **Step 4:** Find what sets `NO_METER` for `18` at the start of the
  round (a write watch from confirm to live) and what that writer reads,
  for example the ID range or a per-ID table. That writer is where
  CAM-015 sets it for classic Cammy.
- [ ] **Step 5:** Write EXP-0047 Part 2. Commit
  `CAM-014 Task 2: the forms' no-meter switch (EXP-0047)`.

### Task 3: Cammy's fight palette and a green candidate (EXP-0047 Part 3)

**Files:**
- Create: `research/experiments/EXP-0047/palette.py`: read a palette
  block, write a recoloured copy, render swatches to PNG
- Test: `tests/unit/test_exp0047_palette.py`
- Modify: `research/experiments/EXP-0047/README.md`

**Interfaces:**
- Produces:
  - `rgb555(word: int) -> tuple[int, int, int]`;
  - `word555(rgb: tuple[int, int, int]) -> int` (Saturn colour: bit 15
    set, 5 bits each, B high);
  - `recolour(block: bytes, mapping: dict[int, int]) -> bytes` (index →
    new word);
  - the README facts `FIGHT_PALETTE` (the source address or file offset
    and size of Cammy's in-fight palette), `VARIANT` (how the colour
    button picks a variant), and `GREEN` (Colin's chosen words, filled in
    after approval).

- [ ] **Step 1:** Write the tests:
  - `test_rgb555_round_trip` over all 32 levels of each channel;
  - `test_recolour_changes_only_mapped_indices`;
  - `test_word555_sets_bit_15`.
- [ ] **Step 2:** Run them and see them fail. Implement them, then run
  them again. Expected: they pass.
- [ ] **Step 3:** Find the palette source:
  - In a live Cammy Training round, dump colour RAM (`agent.read` of the
    VDP2 CRAM space).
  - Find her bank, then search `0.BIN`, `PL1E_CHA.BIN`, `PL1E0.SET` and
    `PL1E0.Z` for its bytes.
  - Repeat the selection with each colour button: the six punch and kick
    confirms.
  - Record `FIGHT_PALETTE` and `VARIANT`. Note whether the source is
    `0x06043DA0`/`0x06043E00`, which the ID ≥ `0x18` path reads.
- [ ] **Step 4:** Make two or three green candidates:
  - Her leotard and gauntlet indices (the blue entries) become green.
    The beret, skin, hair and outline stay unchanged.
  - Poke each one into CRAM in a live round, and save the screenshots and
    swatch PNGs to `local/evidence/EXP-0047/green-*.png`.
  - SSFII artwork is a lead only. Do not copy palette data from another
    game's files.
- [ ] **Step 5:** Write EXP-0047 Part 3, with the candidates. Commit
  `CAM-014 Task 3: Cammy's fight palette and green candidates (EXP-0047)`.
  Show the screenshots to Colin and ask him to choose one. Record the
  chosen words as `GREEN`.

### Task 4: Design ruling (EXP-0047 Part 4)

- [ ] Write the classic-Cammy design from Tasks 1–3 into EXP-0047 Part 4.
  Each item names its address and the bytes or code it needs:
  - **Selection:**
    - If `CARRY` exists, grid 3's Bison byte stays `1E`, and classic Cammy
      is `1E` with `CARRY` equal to 3.
    - If not, grid 3's Bison byte becomes a marker value that a
      chooser-side hook turns into `1E` plus a per-side mark byte. Name a
      free select-state or global byte, shown free by a write watch over
      a full Arcade run.
    - Grids 4 and 5 become `0A 18`.
  - **Meter:** set `NO_METER` where Task 2 found the stock writer, when
    the mark is set.
  - **Palette:** load `GREEN` where Task 3 found `FIGHT_PALETTE`, when the
    mark is set.
  - **Space:** name the free bytes for each hook (`SELECT.Z` and `0.BIN`
    caves; `DEMO_CAVE` 214/220 and `DEMO_CAVE2` 78/86 are nearly full).
    Count the bytes.
  - **Consequences for Colin:**
    - no Dhalsim rival, because `+0xE4` needs super KOs (D-060);
    - the wrap after the sixth press;
    - anything else Tasks 1–3 found.
- [ ] If any item has no workable answer, stop and ask Colin before Task 5.

### Task 5: Poke proof, end to end (EXP-0047 Part 5)

**Files:**
- Create: `research/experiments/EXP-0047/classic_poke.py`. It runs the
  Task 4 design as RAM pokes: selection, meter and palette at the points
  Task 4 names.

- [ ] Run these legs on the default image, each with a matched unpoked
  control:
  - **A:** Training, P1, no cart. Three presses give classic Cammy: green,
    no gauge, `+0xBF` stays `00` through 20 hits. Spiral Arrow and Cannon
    Spike still come out. The super input and the custom-combo input do
    nothing, even with `+0xBF` poked to `0x90`.
  - **B:** A with 4 MiB.
  - **C:** Versus: P2 classic Cammy against P1 Alpha Cammy (mirror match).
    Only P2 is green and without meter.
  - **D:** after A, back to the roster: two presses give Alpha Cammy with
    the blue palette and the meter back.
  - **E:** Arcade, P1, first fight. Classic Cammy is green with no gauge,
    and her course, demos and opponent loads equal Alpha Cammy's.
- [ ] Record the pokes, logs, screenshots and hashes. Write EXP-0047's
  conclusion. Commit
  `CAM-014 Task 5: classic Cammy poke proof (EXP-0047)`.

### Task 6: Closeout

- [ ] Add a D-number for the confirmed mechanisms, open questions to
  `docs/known_unknowns.md`, and an entry to `research_log.md`. Mark
  CAM-014 done in `TASKS.md` and add a CAM-015 (build) row that points at
  Part 4.
- [ ] Run `./invenv.sh pytest -q --ignore=tests/unit/test_exp0033_level.py`
  and ruff on the changed Python. Commit and push.

## Acceptance (CAM-014)

- **Press count:** its address, wrap and carry, with the stock five-press
  `14` and `1D` checked at runtime.
- **No-meter switch:** the byte or path, with its readers and its stock
  writer, proved by a matched poke on `0A`.
- **Palette:** Cammy's fight palette source and variant rule, plus green
  candidates, one of them approved by Colin.
- **Design:** addresses, bytes, space and the consequences for Colin.
- **Poke proof:** legs A–E pass against matched controls.
- **No image byte changed.** Emulator only; physical Saturn is Colin's.
