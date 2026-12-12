# CAM-013 Keep Dhalsim off Cammy's Course Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans
> to run this plan task by task. Steps use checkbox (`- [ ]`) syntax. Task 1
> is a reverse-engineering check with a decision rule. Tasks 2–4 change
> the builder and gate the image.

**Goal:** Cammy's Arcade courses no longer contain her rival, Dhalsim.
He then appears only as the inserted rival fight, as every stock
fighter's rival does.

**Why it matters:** EXP-0044 found that no stock fighter `00`–`11` has its
rival in any of its 16 course rows. Cammy's rows still have their stock
bytes, and they hold Dhalsim (`0F`, her rival since CAM-009) in 10 of 16.
In rows `00`, `38` and `50` she meets him as an ordinary opponent before
five counted rounds are possible, and his beaten bit then blocks the
scene. Colin asked on 2026-12-08 for this path to be removed, since no
stock fighter has it.

**Architecture:** One data change in the Cammy demo component. In each of
her 16 course rows, replace `0F` with `09` (Rose). It goes in
`build_demo.patch_program` (EXP-0042) next to the rival entry it depends
on, so `--cammy-demo final` gets it and `--cammy-demo skip` (the release)
does not. No code, cave or literal changes.

**Tech Stack:** Python 3 through `./invenv.sh`; pytest; the EXP-0027
builder (`build_combined.py`) and its INT-001 merge; Mednafen 1.32.1 agent
build `2fc3d547…aeaf` via `research/experiments/EXP-0025/launch.sh`;
EXP-0044 `e4_trace.py` (`super`, `saveat`, `through`, `liveshot`);
EXP-0041 `demo_trace.py`; EXP-0043 `cammy_checks.sh` and `midboss.sh`;
EXP-0029 `select_gate.py`.

**Spec:** Colin's request (2026-12-08), and the EXP-0044 section "Course
rows" ([README](../../../research/experiments/EXP-0044/README.md#follow-up-the-fight-after-the-scene-2026-12-08)).

## Known facts (leads, not conclusions)

- Course rows: `0x0604A3EF + 0x80 * ID + offset`, 16 rows of 8 opponent
  IDs, with offsets `00`–`78` in steps of 8 (EXP-0024). Cammy's rows are
  at `0x0604B2EF`–`0x0604B36E`. Their first six entries equal Bison's,
  followed by `03 0A` (Charlie, then Bison for the final).
- `0F` is at row offset `00`[1], `08`[5], `18`[3], `20`[3], `28`[5],
  `38`[1], `40`[4], `50`[0], `58`[5] and `68`[4]. That is 10 bytes, and the
  other six rows have none.
- `09` (Rose) is in none of her 16 rows. It is her stock rival entry
  (`0x0604B5B0[1E]` = `09` in stock; `RIVAL_ENTRY_STOCK` in EXP-0042
  `constants.py`), so the stock rows were built without her rival, as
  every stock fighter's are. CAM-009 moved her rival to `0F` without
  updating the rows. Replacing `0F` with `09` restores the stock rule. The
  only other ID absent from all her rows is `00` (Ryu, Bison's final).
- Stock insertion (EXP-0043): in D.2 (`bison-rival`), with `+0xE4` poked
  to 5 at Bison's course fight against `09`, the rival check before the
  next fight chose Charlie (`03`). That trace stops after the scene. In C
  (`gate-c-bison`), after a loss to that Charlie fight and a continue, the
  next opponent was his course's next entry (`00`, the final). So the
  rival looks like an extra fight, not a replacement. The case where the
  rival fight is won was not traced, and none of this has been observed
  for Cammy.
- The selector `0x060232C0` copies the row to `0x0604F476`. The
  progression handler `0x06023408` can skip opponents named in the
  defeated-fighter mask (EXP-0024).
- `tests/unit/test_int001_merge.py` lists the demo patch's single-byte
  sites in `DEMO_SITES`. New claimed bytes must be added there.

## Global Constraints

- Open EXP-0045 (the next free number) for this work, and set CAM-013
  `IN_PROGRESS` only when Task 1 starts. Keep at most one experiment
  `IN_PROGRESS`. CAM-012 (planned as EXP-0046) is a separate task.
- The image change is Colin's request (2026-12-08). It changes only the 10
  course bytes listed above, and only with `--cammy-demo final`.
- The release image (`--cammy-demo skip`, Track 1 `7671b4fd…c8136`) must
  not change. `--layout prototype` must still exit 1 and write nothing.
- Every unattended Mednafen run passes `-sound.volume 0` (`launch.sh`
  does). Make new checkpoints on the new image; do not restore EXP-0043
  or EXP-0044 default-image checkpoints into it.
- Evidence goes in `local/evidence/EXP-NNNN/`, generated images in
  `build/EXP-NNNN/`. Record each binary change (address, old and new
  bytes, purpose, result). Record rejected hypotheses in `research_log.md`.
- Tests use synthetic bytes, never the disc.

## Decisions fixed by this plan

- The replacement is `09` (Rose) in every row, for the reasons above.
  Colin may choose `00` (Ryu) or a per-row rule at review. If he does,
  only Task 2's constant and its tests change.
- The rows keep their order and length. `03 0A` stays last.
- The change is part of the Cammy demo component (`--cammy-demo final`),
  because the course rule follows the rival entry that component writes.

## Review Focus

- **The rival is inserted on a route where he is not the next course
  opponent:** after the scene, the rival fight, and then the displaced
  course opponent next. This case is untested today (Task 4 A).
- **A run that never gets five counted rounds:** Dhalsim must not appear at
  all, from the first fight to the final (Task 4 B).
- **A loss to the inserted rival, then a continue:** the course resumes
  with the displaced opponent, and Dhalsim never comes back (Task 4 C).
- **Release and stock fighters:** the release Track 1 hash and every stock
  fighter's rows are byte-identical (Task 3).
- **A row that already holds `09`, or a changed stock byte:** the patch
  must refuse rather than write a duplicate (Task 2 tests).

---

### Task 1: Confirm the insertion rule (static, no image change)

**Hypothesis:** the rival fight is inserted before the next course entry
without consuming it, and nothing else reads Cammy's course rows.

- [ ] Disassemble the progression handler `0x06023408` and the selector
      `0x060232C0` around the rival path (`0x0601EA14` calls the rival
      check). Record whether choosing the rival advances the course index
      `0x0604F3E5`, or the slot pointer into `0x0604F476`.
- [ ] Use `xref.py` (EXP-0044) to list every literal and computed reader
      of `0x0604A3EF`. Confirm the only path to Cammy's rows is the
      selector's index calculation.
- [ ] Check the EXP-0043 `bison-rival` logs: the course entry after the
      rival fight is the one that was next before it.
- **Decision:** if insertion does not consume a course slot, go to Task 2.
      If it replaces the next entry, record it. The change still holds,
      but Task 4 A must expect the displaced entry to be skipped, and
      Colin should hear of it before Task 2.

### Task 2: The course patch in the builder (TDD)

**Files:**
- Modify: `research/experiments/EXP-0042/constants.py` (add constants)
- Create: `research/experiments/EXP-0042/course.py` (no assembler import,
  so the tests do not need the NWD repo, which `build_demo` loads at
  import)
- Modify: `research/experiments/EXP-0042/build_demo.py` (`patch_program`)
- Modify: `tests/unit/test_int001_merge.py` (`DEMO_SITES`)
- Test: `tests/unit/test_cam013_course.py`

**Interfaces:**
- Produces, in `constants.py`: `COURSES = 0x0604A3EF`, `COURSE_ROW = 8`,
  `COURSE_ROWS = 16`, `CAMMY_COURSES = COURSES + 0x80 * CAMMY`,
  `COURSE_SUBSTITUTE = 0x09`.
- Produces, in `course.py` (addresses as bus addresses; `program` is
  `0.BIN` loaded at `PROGRAM_BASE`):
  `course_rows(program: bytes, fighter: int) -> list[bytes]` (16 rows of
  8) and
  `course_patch(program: bytes) -> list[tuple[int, int, int]]`, which
  gives the `(address, old, new)` of each byte to change. Each `old` is
  `DHALSIM` and each `new` is `COURSE_SUBSTITUTE`. It raises `ValueError`
  if a row that holds `DHALSIM` already holds `COURSE_SUBSTITUTE`.
- `patch_program` applies each tuple with
  `arcade.replace(patched, base, address, bytes([old]), bytes([new]))`
  after the rival entry.

- [ ] **Step 1: Write the failing tests** (synthetic program: a
      `bytearray` of `0xFF` at `PROGRAM_BASE`, long enough to cover
      `CAMMY_COURSES + 0x80`, with chosen rows written in).

```python
def test_patch_replaces_each_dhalsim_with_rose():
    # rows 0 and 3 hold 0F at positions 1 and 3; row 2 holds none
    assert course_patch(program) == [
        (c.CAMMY_COURSES + 0x00 + 1, 0x0F, 0x09),
        (c.CAMMY_COURSES + 0x18 + 3, 0x0F, 0x09),
    ]


def test_patch_refuses_row_with_rose_already():
    with pytest.raises(ValueError):
        course_patch(program_with_row_0F_and_09)


def test_rows_after_patch_hold_no_rival():
    patched = apply(program, course_patch(program))
    assert all(c.DHALSIM not in row for row in course_rows(patched, c.CAMMY))


def test_other_fighters_rows_untouched():
    patched = apply(program, course_patch(program))
    assert course_rows(patched, 0x0A) == course_rows(program, 0x0A)
```

- [ ] **Step 2: Run them and check that they fail:**
      `./invenv.sh pytest -q tests/unit/test_cam013_course.py`. Expected:
      fail on import.
- [ ] **Step 3: Add the constants and `course.py`; then the loop in
      `patch_program`.** Update the `patch_program` docstring.
- [ ] **Step 4: Add the 10 sites to `DEMO_SITES`** in
      `test_int001_merge.py`, as `(c.CAMMY_COURSES + offset, 1)` from the
      known-facts list.
- [ ] **Step 5: Run `./invenv.sh pytest -q` and `ruff check` / `ruff
      format --check` on the changed files.** Expected: all pass. The
      EXP-0042 tests guarded by the NWD disassembler still pass or skip as
      before.
- [ ] **Step 6: Commit.**

### Task 3: Build and static gate

- [ ] Rebuild the default image through the normal entry point, with no
      arguments, into `build/EXP-NNNN/image`. Record the Track 1 and
      `0.BIN` hashes.
- [ ] Compare it with the EXP-0043 default `0.BIN` (`71484d51…f983`):
      exactly 10 bytes differ, at the 10 addresses, each `0F` → `09`.
      The rest of the track is identical outside `0.BIN`'s sectors (EDC
      and ECC valid).
- [ ] Rerun the EXP-0044 course-row scan on the new `0.BIN`: for every ID
      `00`–`11` and `1E`, the rival is in 0 of 16 rows.
- [ ] Rebuild the release (`release.sh`, `--cammy-demo skip`): Track 1
      `7671b4fd…c8136`, unchanged. `--layout prototype` exits 1 and writes
      nothing.
- [ ] Record the binary change table (10 rows: address, `0F`, `09`,
      purpose) in the experiment README. Commit.

### Task 4: Emulator gate (new default image, P1, Mednafen)

Use one route for A–C. Pick row `00` or `38`, where Rose now takes
Dhalsim's old place at fight 2. She is then fought before the rival
check, and the scene inserts Dhalsim before fight 4. Copy EXP-0044
`select_route.sh` into this experiment, leaving EXP-0044's unchanged, and
make it repeat the selection until `arcade_run.py` prints one of those two
routes (`01 09 08 0E 04 0B 03 0A` or `0B 09 05 0C 11 10 03 0A`). Run each
case with no cart and with 4 MiB.

- [ ] **A. Natural insertion.** `e4_trace.py super through saveat 5
      pre-rival`, then `demo_trace.py rival pre-rival … win` for the scene
      (the five draws equal EXP-0044 `cammy-none/rival.log` under `x()`).
      Then `e4_trace.py … timeover through liveshot` past it. Expect:
      `G+8B=1D`, `BDMUS1E.PAK`, live `(1E,0F)`, won; then the course entry
      that was next before the scene goes live. Expect no further `0F`
      through the final.
- [ ] **B. Control short of five.** The same route with every round won on
      time (`timeover`), through to the final: no `rival-check` chooses
      anything, no `(1E,0F)` ids at any point, and the Bison final demo
      plays (as EXP-0043 D.1).
- [ ] **C. Loss and continue on the inserted fight.** From A's live
      `(1E,0F)` round, `lose`, continue and reselect Cammy (EXP-0043 C
      method). Expect `G+1C=01`, `D3` non-zero, no rival chosen after the
      continue, the displaced course entry next, and no `0F` after it.
- [ ] **D. Regression.** `select_gate.py --expect cammy` passes, with no
      cart and 4 MiB. A stock M. Bison rival run (EXP-0043 `midboss.sh
      rival` method) still inserts Charlie and resumes his course.
- [ ] Record each case's commands, hashes, logs and screenshots. Any
      failure stops the task. Record the failure and report it to Colin.

### Task 5: Ledger and closeout

- [ ] Fill in the experiment README: the conclusion, the binary change
      table and the failure cases (the design-review case and B).
- [ ] Add a D-number to `docs/discoveries.md`. Update the CAM-009 and
      CAM-011 open item ("a rival that replaces a course opponent") in
      `docs/known_unknowns.md`, and the TASKS rows.
- [ ] Mark CAM-013 done when the acceptance holds. Physical sign-off stays
      with Colin. Run the tests and ruff; commit and push.

## Acceptance (CAM-013)

- With `--cammy-demo final`, Cammy's 16 course rows hold no `0F`; the 10
  former `0F` bytes are `09`; no other byte of the default image changes.
  The release image hash is unchanged.
- Every fighter `00`–`11` and `1E` has its rival in 0 of 16 rows.
- In Mednafen, P1, with no cart and with 4 MiB:
  - five counted super finishes insert the Dhalsim scene and fight, and
    the course then resumes with its next entry;
  - a run without them never meets Dhalsim, through to the final;
  - a loss and continue on the inserted fight does not bring him back.
- The selection gate and a stock Bison rival run pass unchanged.
