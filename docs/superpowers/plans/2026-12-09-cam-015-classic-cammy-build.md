# CAM-015 Classic Cammy Build Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** The builder's default image carries classic Cammy as EXP-0047
designed and proved her by RAM pokes. The release image does not change.

**Architecture:** The EXP-0047 hook bytes become one pure hook list
(`(title, file, address, stock, new)`), with the stock bytes as constants
so the builder needs no extracted image. A new module applies the list
and reports the `0.BIN` blocks it owns. The whole classic patch goes
inside the `cammy` component of `build_combined`, after `build_unlock`,
so the SELECT.Z bytes it shares with EXP-0025/EXP-0029 never reach
`merge` as a second owner. With `--cammy-demo final`, the component
claims only the 20 bytes of the CAM-008 guard at `0x0600B990`, so the
V3 cave can own `0x0600B9A4..0x0600B9C3`. A new option `--classic-cammy
{on,off}` defaults to `on` with `--cammy-demo final` and `off` with
`skip`. `release.sh` stays as it is.

**Tech Stack:** Python 3 through `./invenv.sh`; pytest; ruff; the NWD
assembler (`../night_warriors_deluxe/tools/sh2`, read-only), which
`build_combined` already loads for `--cammy-demo final`; Mednafen 1.32.1
agent build through EXP-0028 `launch.sh`; EXP-0047 `classic_poke.py`
and `watch_leg.py`.

**Spec:** The CAM-015 row in [TASKS.md](../../../TASKS.md), and
EXP-0047 Parts 4, 4b and 5 ([README](../../../research/experiments/EXP-0047/README.md)).
Colin's design answers (2026-12-08) are recorded in EXP-0047 Part 5
"Rulings applied".

## Known facts (from EXP-0047; leads, not conclusions)

- `design_hooks.hooks()` gives 9 hooks (H1a ×3 grid bytes, H1b, H1c, H2,
  H4, H3a, H3b): 251 bytes rewritten, 227 differ. `versus_hooks.py`
  gives V1, V1b, V2, V3: 72 rewritten, 64 differ, all in `0.BIN`. Both
  modules load the NWD assembler; `design_hooks` loads it at import.
- `design_hooks.hooks()` reads the stock bytes from
  `build/EXP-0045/image-files` and checks the files by SHA-256. The H4
  stock (144 bytes at `PLAYER.Z` `0x06076522`) exists only in that file;
  every other stock value is already a constant.
- No component patches `PLAYER.Z` today, and it is not in
  `build_combined.WANTED`.
- The cammy component claims `(clear.DEMO_GUARD, 52)` =
  `0x0600B990..0x0600B9C3` in every mode. With `--cammy-demo final`,
  `build_demo.patch_program` writes `build_demo.GUARD_CODE` there and pads
  the rest with `FF`. With `skip`, the EXP-0026 guard fills all 52 bytes,
  so V3 has no room.
- `0x0600BBA0..0x0600BBBF` (H3b) lies between the Rose hook (ends
  `0x0600BBA0`) and the animation probe (`0x0600BBC0`) and is unclaimed.
- `tests/unit/test_int001_merge.py` `spans()` lists the claimed `0.BIN`
  blocks and `OUTSIDE_SITES` the single sites.
- Part 5's legs ran on `build/EXP-0045/image` with pokes; their controls
  ran the same chain with `--control` (no pokes, Alpha presses).

## Global Constraints

- Open EXP-0048 (the next free number) and set CAM-015 `IN_PROGRESS`
  when Task 1 starts. Keep at most one experiment `IN_PROGRESS`.
- Work on `main` and push each task (Colin's standing rule for this
  project).
- Hook bytes are EXP-0047's, unchanged: 323 bytes rewritten, 291 differ,
  in `0.BIN`, `SELECT.Z` and `PLAYER.Z`. No other byte of the default
  image changes, except the re-claim, which changes ownership and no byte.
- Release image (`release.sh build`, `--cammy-demo skip`): Track 1
  `7671b4fd31eaa1adafb1c1b6d1570b0786e308607ca698a8bdc28255ae2c8136`,
  unchanged.
- `--classic-cammy off` (with the default `--cammy-demo final`) must
  reproduce the EXP-0045 default image: Track 1
  `b39f1bc24e7e6e1d454262f8e3db38de38fac9477cae4bf4e58e074d43304853`.
- `--layout prototype` must still exit 1 and write nothing.
- `--classic-cammy on` with `--cammy-demo skip` must exit non-zero with a
  message and write nothing.
- Every unattended Mednafen run passes `-sound.volume 0` (`launch.sh`
  does). Make checkpoints on the new image; restore no EXP-0045 state into
  it.
- Evidence goes in `local/evidence/EXP-0048/`, images in
  `build/EXP-0048/`. Record the binary change table. Record rejected
  hypotheses in `research_log.md`.
- Tests use synthetic bytes, never the disc. New tests that need the
  NWD assembler skip when it is missing, as `test_exp0042_hooks.py` does.
- Leave EXP-0047's scripts' behaviour unchanged. A new keyword argument
  is allowed only if its default reproduces the old behaviour and the
  EXP-0047 tests stay green.
- Physical-Saturn sign-off is Colin's. HTML visualizations stay local.

## Decisions fixed by this plan

- Classic Cammy ships in the default image only. Putting her in a
  release is a later release task, for Colin to request.
- `--classic-cammy on` requires `--cammy-demo final`, because only that
  mode leaves `0x0600B9A4..0x0600B9C3` free for V3.
- `--unlock earned` with classic Cammy is allowed (the hook sites do not
  overlap `build_unlock`'s `0x06068FCE`) but not tested.
- The Part 5 "cache check (Form B poked before the code ran)" applies
  to pokes. On a built image the code comes off the disc, so it becomes a
  load check: at each point where Part 5 poked, the RAM at every hook
  reads `new`.
- Matched controls run on the `--classic-cammy off` image (= EXP-0045's)
  with `--control`.

## Review Focus

- **Alpha Cammy and every other fighter on the built image:** two Bison
  presses, Versus with no press, and other picks behave as on the control
  image (legs D, C+, G and the control comparison in Task 4).
- **The Training refill for fighters other than Cammy and for P2:** H4
  rewrote the shared refill, but CAM-014 checked only Alpha Cammy on P1.
  Each gauge level gives the stock cap on both sides (Task 4, leg R).
- **Classic against classic in Versus:** both sides press once on the
  CAMMY row. Both are green, have no gauge and keep meter `0000` (Task 4,
  leg M).
- **Build options that must not change:** `--classic-cammy off`, the
  release and the prototype layout (Task 3). Classic with `skip` is
  refused (Task 2 test).
- **Runtime writes over the new `0.BIN` code with 4 MiB:** none after
  boot (Task 4, leg W).

---

### Task 1: Image-free hook list and the patch module (TDD)

**Files:**
- Modify: `research/experiments/EXP-0047/design_hooks.py` (add
  `REFILL_STOCK`, `code_hooks()`; `hooks()` becomes `load` + `code_hooks()`)
- Modify: `research/experiments/EXP-0047/versus_hooks.py` (add `all_hooks()`)
- Create: `research/experiments/EXP-0048/__init__.py` (empty),
  `research/experiments/EXP-0048/classic.py`
- Test: `tests/unit/test_cam015_classic.py`

**Interfaces:**
- `Hook = tuple[str, str, int, bytes, bytes]`: `(title, file, address,
  stock, new)`, file in `{"0.BIN", "SELECT.Z", "PLAYER.Z"}`, the shape
  `design_hooks.hooks()` already returns.
- Produces in `design_hooks.py`: `REFILL_STOCK: bytes` (the 144 stock
  bytes at `0x06076522`, as hex), and `code_hooks() -> list[Hook]`, the
  same list as `hooks()` with no file read. `hooks(files)` keeps its
  signature and result. It checks the files with `load`, then returns
  `code_hooks()` after asserting that each `stock` equals the file's bytes.
- Produces in `versus_hooks.py`: `all_hooks() -> list[Hook]` with V1,
  V1b, V2 and V3 in that order, file `"0.BIN"`, and the stock bytes
  `CAMMY_ROW_STOCK`, `CAMMY_ROW_STOCK`, `JOIN_STOCK` and `b"\xff" *
  len(cave_code())`.
- Produces in `EXP-0048/classic.py`:
  - `BASES = {"0.BIN": 0x06008000, "SELECT.Z": 0x06066000, "PLAYER.Z": 0x06075C00}`
  - `apply(files: dict[str, bytes], hooks: list[Hook]) -> dict[str, bytes]`
    returns a new dict holding only the files it changed. It raises
    `ValueError` naming the hook title and address when the bytes at a
    site are not `stock`, or when the site is outside the file. Files the
    hooks do not name are not returned. The input is not mutated.
  - `program_blocks(hooks: list[Hook]) -> list[tuple[int, int]]` returns
    `(address, len(new))` for each `0.BIN` hook, in list order.
  - `classic_hooks() -> list[Hook]` returns
    `design_hooks.code_hooks() + versus_hooks.all_hooks()`. It imports both
    lazily, so `apply` and `program_blocks` work without NWD.

- [ ] **Step 1: Record the golden bytes before any refactor.** With the
      modules as committed at `e4992f8`, run a one-off script (scratch, not
      committed) that prints, for `design_hooks.hooks()` +
      `versus_hooks` V1–V3, each `(title, file, address, len(new))`, the
      SHA-256 of all `new` bytes concatenated in that order, the SHA-256
      of all `stock` bytes concatenated, and the H4 stock as hex. Save the
      output to `local/evidence/EXP-0048/task1-golden.txt`. Expected:
      13 hooks, 323 bytes rewritten, 291 differ. Also save the output of
      `design_hooks.py` and `versus_hooks.py` (no arguments) to
      `task1-design-before.txt` and `task1-versus-before.txt` there.
- [ ] **Step 2: Write the failing tests** in `tests/unit/test_cam015_classic.py`:

```python
def test_apply_writes_each_hook():          # synthetic 0.BIN/SELECT.Z/PLAYER.Z, two hooks
    out = classic.apply(files, hooks)
    assert out["SELECT.Z"][off : off + 2] == new
    assert set(out) == {"SELECT.Z", "0.BIN"}   # PLAYER.Z untouched, not returned

def test_apply_refuses_changed_stock_bytes():
    with pytest.raises(ValueError, match="H1b chooser branches"):
        classic.apply(files_with_one_stock_byte_changed, hooks)

def test_apply_refuses_site_outside_file():
    with pytest.raises(ValueError, match="outside"):
        classic.apply(short_files, hooks)

def test_apply_leaves_every_other_byte():
    # every byte outside the hook ranges equals the input; input not mutated

def test_program_blocks_lists_only_program_hooks():
    assert classic.program_blocks(hooks) == [(0x0600BBA0, 32), (0x0600B9A4, 32)]

@needs_nwd
def test_classic_hooks_match_the_golden():
    hooks = classic.classic_hooks()
    assert len(hooks) == 13
    assert sum(len(h[4]) for h in hooks) == 323
    assert sum(a != b for h in hooks for a, b in zip(h[3], h[4])) == 291
    assert sha256(b"".join(h[4] for h in hooks)) == NEW_GOLDEN    # from Step 1
    assert sha256(b"".join(h[3] for h in hooks)) == STOCK_GOLDEN  # from Step 1

@needs_nwd
def test_program_blocks_of_the_real_list():
    assert classic.program_blocks(classic.classic_hooks()) == [
        (0x0600BBA0, 32), (0x06047B8C, 4), (0x06047BD8, 4),
        (0x060155D2, 32), (0x0600B9A4, 32)]
```

      `needs_nwd` skips when `../night_warriors_deluxe/tools/sh2/asm.py` is
      missing (the `NWD_ASM` pattern of `tests/unit/test_exp0042_hooks.py`).
      The hook order is `design_hooks.hooks()`'s (H1a ×3, H1b, H1c, H2, H4,
      H3a, H3b), then V1, V1b, V2 and V3.
- [ ] **Step 3: Run and check they fail:**
      `./invenv.sh pytest -q tests/unit/test_cam015_classic.py`.
      Expected: fail on import of `EXP-0048.classic`.
- [ ] **Step 4: Implement** `REFILL_STOCK`, `code_hooks()` and `hooks()`
      in `design_hooks.py`, `all_hooks()` in `versus_hooks.py`, then
      `classic.py`.
- [ ] **Step 5: Run the suite and lint:**
      `./invenv.sh pytest -q --ignore=tests/unit/test_exp0033_level.py`
      (expected: the previous 459 passed, 1 skipped, plus the new tests),
      `./invenv.sh python research/experiments/EXP-0047/design_hooks.py`
      and `versus_hooks.py`, whose output must equal Step 1's
      (`diff` against `task1-design-before.txt` and
      `task1-versus-before.txt`), and `ruff check` and `ruff format
      --check` on the changed files.
- [ ] **Step 6: Commit and push.** Message: `CAM-015 Task 1: image-free classic hook list (EXP-0048)`.

### Task 2: The builder option, the re-claim and the merge tests (TDD)

**Files:**
- Modify: `research/experiments/EXP-0027/build_combined.py`
- Modify: `tests/unit/test_int001_merge.py`
- Test: `tests/unit/test_cam015_classic.py` (add)

**Interfaces:**
- Consumes: `classic.apply`, `classic.program_blocks`,
  `classic.classic_hooks` (Task 1).
- Produces in `build_combined.py`:
  - `CLASSIC_CAMMY = ("on", "off")`
  - `resolve_classic(demo: str, classic: str | None) -> bool`. `None`
    gives `demo == "final"`. `"on"` with `demo != "final"` raises
    `ValueError("classic Cammy needs --cammy-demo final")`. An unknown
    value raises `ValueError`.
  - `cammy(..., classic: bool = False)`. When `classic` is true, it
    applies `classic.apply({PROGRAM, SELECT.Z, "PLAYER.Z"}, hooks)` to the
    component's patched files last, after the unlock and music patches.
    It adds `program_blocks(hooks)` to the blocks. With `demo == "final"`,
    the guard block is `(clear.DEMO_GUARD, len(build_demo.GUARD_CODE))`
    whether or not `classic` is set. Since `GUARD_CODE` is padded with
    `FF` that stock already holds, `--classic-cammy off` output is still
    byte-identical.
  - `build_components(..., classic_cammy: bool = False)` passes it on.
  - `"PLAYER.Z"` added to `WANTED`.
  - `main`: `--classic-cammy {on,off}`, default `None`, resolved with
    `resolve_classic`. A `ValueError` becomes `parser.error`, which exits
    with status 2 before any output is written. The module docstring
    gains one paragraph for the option.

- [ ] **Step 1: Write the failing tests:**

```python
def test_classic_defaults_follow_the_demo_rule():
    assert build.resolve_classic("final", None) is True
    assert build.resolve_classic("skip", None) is False
    assert build.resolve_classic("final", "off") is False


def test_classic_with_the_skip_rule_is_refused():
    with pytest.raises(ValueError, match="cammy-demo final"):
        build.resolve_classic("skip", "on")
```

      In `test_int001_merge.py`, give `spans()` a `classic: bool = False`
      parameter. With `True`, `"cammy demo"` is `(0x0600B990, 20)` and the
      spans gain `("cammy classic versus", 0x0600B9A4, 32)` and
      `("cammy classic gain", 0x0600BBA0, 32)`. Add `CLASSIC_SITES =
      ((0x06047B8C, 4), (0x06047BD8, 4), (0x060155D2, 32))` to the sites
      the single-site test checks. Add:

```python
def test_classic_layout_is_disjoint_and_inside_the_free_run() -> None:
    assert overlaps("combined", classic=True) == []
    blocks = spans("combined", classic=True)
    assert blocks[0][1] >= 0x0600B98C
    assert blocks[-1][1] + blocks[-1][2] <= 0x0600C000


@needs_nwd
def test_demo_guard_is_twenty_bytes():
    assert len(build_demo.GUARD_CODE) == 20
```

- [ ] **Step 2: Run and check the new tests fail:**
      `./invenv.sh pytest -q tests/unit/test_cam015_classic.py tests/unit/test_int001_merge.py`.
      Expected: `resolve_classic` missing; `spans()` has no `classic`.
- [ ] **Step 3: Implement** the builder changes listed in Interfaces.
- [ ] **Step 4: Run the suite and lint** (as in Task 1 Step 5).
      Expected: all pass.
- [ ] **Step 5: Commit and push.** Message: `CAM-015 Task 2: --classic-cammy builder option (EXP-0048)`.

### Task 3: Build and static gate

**Files:**
- Create: `research/experiments/EXP-0048/README.md` (experiment template)
- Create: `research/experiments/EXP-0048/static_gate.py`
- Test: `tests/unit/test_cam015_static_gate.py`

**Interfaces:**
- `static_gate.py OLD-FILES NEW-FILES`, where both are directories made
  by `tools.disc.iso9660 --extract`. It exits 0 only if (a) the only files
  that differ are `0.BIN`, `SELECT.Z` and `PLAYER.Z`; (b) every differing
  byte lies inside a hook of `classic_hooks()` and equals that hook's
  `new` byte; (c) every hook's bytes in NEW equal `new` in full, which
  covers bytes that keep their stock value; and (d) the count of
  differing bytes is 291. It prints one line per hook (title, address,
  bytes, differing).
- Its pure core is `check(old: dict[str, bytes], new: dict[str, bytes],
  hooks: list[Hook]) -> list[str]`, which returns the problems (an empty
  list is a pass). Test it with synthetic files: a clean patch, a stray
  byte, a hook byte left stock, and an extra changed file.

- [ ] **Step 1: TDD `check`** (tests first, see them fail, implement,
      green), then the CLI wrapper.
- [ ] **Step 2: Build four images** with EXP-0045's `B` function
      (README Reproduction), with `$out = build/EXP-0048` and logs in
      `local/evidence/EXP-0048/`:
      `B image`; `B no-classic --classic-cammy off`;
      `B release --cammy-demo skip`;
      `B prototype --cammy-demo skip --layout prototype`;
      `B refused --cammy-demo skip --classic-cammy on`.
      Expected: `image` new, and its build log lists the `cammy` blocks
      `0x0600b990 20`, `0x0600b9a4 32` and `0x0600bba0 32`, and `patched
      PLAYER.Z`. `no-classic` Track 1 `b39f1bc2…4853`. `release` Track 1
      `7671b4fd…8136`. `prototype` exits 1 with the EXP-0045 Conflict
      message and writes no output. `refused` exits 2 and writes no
      output. Record each Track 1, Track 2 and CUE hash.
- [ ] **Step 3: Extract** `build/EXP-0048/image` to
      `build/EXP-0048/image-files` (`tools.disc.iso9660 --extract`).
      Run `static_gate.py build/EXP-0045/image-files
      build/EXP-0048/image-files`. Expected: exit 0, 291 differing bytes.
      Check Track 1 against EXP-0045's: only the sectors of the three
      files differ, and each changed sector's EDC/ECC is valid
      (`tools.disc.sector.is_valid`).
- [ ] **Step 4: Rescan.** Run `design_hooks.scan` and
      `versus_hooks.scan_blobs` on the new files (from a short scratch
      call, because each script's `main` checks the EXP-0045 digests).
      Expected: the only hits that the EXP-0045 files do not give are
      branches and literals whose source lies inside a hook's own range
      (for example H2's branch to the cave, V2's cave literal, H3a's cave
      literal). List each in the README.
- [ ] **Step 5: Write** the README's identity, inputs, the binary change
      table (one row per hook: file, address, file offset, bytes, differ,
      purpose, with the stock and new hex in a collapsed list or a linked
      log), and the build results. Set CAM-015 `IN_PROGRESS` in TASKS.md.
      Commit and push. Message: `CAM-015 Task 3: build and static gate (EXP-0048)`.

### Task 4: Emulator gate on the built image (Mednafen, no cart and 4 MiB)

**Files:**
- Create: `research/experiments/EXP-0048/built_legs.py`
- Modify (only if needed, defaults unchanged): `research/experiments/EXP-0047/classic_poke.py`
- Test: `tests/unit/test_cam015_built_legs.py`

**Interfaces:**
- `built_legs.py RUN-DIR LABEL CHAIN [--control] [--from STATE]` with the
  chains of `classic_poke.py` (`main`, `training`, `versus`, `attract`,
  `challenger`) plus `refill` (leg R) and `mirror` (leg M). Without
  `--control`, the chain runs with no pokes and classic presses (three on
  the Bison cell; one on the Versus CAMMY row). At each point where
  `classic_poke` would poke, it logs a `load` CHECK: every hook target
  reads `new`. A target that reads `stock` or another value fails the
  check. With `--control`, the run makes the same inputs as
  `classic_poke --control` and checks that every hook target reads
  `stock`.
- The pure helper `load_state(read, hooks) -> list[str]` reuses
  `classic_poke.states`. Unit-test it with a fake reader: all new gives a
  pass, one stock byte gives a fail, other bytes give a fail.

- [ ] **Step 1: TDD `load_state`**, then write `built_legs.py`. It reuses
      `classic_poke`'s `Session` and chains. Where a chain has its pokes
      inline, add a keyword parameter, defaulting to the present
      behaviour, that skips them.
- [ ] **Step 2: Legs.** Run each on the built image (`build/EXP-0048/image`).
      Then run each with `--control` on the `no-classic` image with the
      same cart. Do this with no cart and with `GOLD_CART=extram4`.
      - `main`: legs E, E+, A, D, A2, C+, Alpha Counter, T2, S, T3, K, as
        Part 5. In leg C the P2 classic pick is now a real press (V1–V3),
        not a mark poke. Expected: every Part 5 check passes. In the
        control, the same checks pass as Alpha (mark 00, blue, gauge,
        meter rises).
      - `training`: legs A and D with the gauge at LEVEL1, 2 and 3 (menu
        byte `0x060536C1`; caps `0x30`, `0x60`, `0x90`). Expected: classic
        meter `0000`; Alpha refills to each cap.
      - `versus` (C+): as Part 5's re-run row.
      - `attract` (F) from this run's own `E-fight1-live`: marks 00 at
        game over, and nothing but the slot clear writes a mark.
      - `challenger` (G): as Part 5.
      - **New `refill` (leg R):** Training, P1 Ryu (`00`) against the
        default dummy. At each gauge level, set both sides' meters to 0
        by route poke and wait 240 frames. Expected: both sides reach the
        stock cap for that level, and match the control image frame by
        frame for each side.
      - **New `mirror` (leg M):** Versus, both sides on the CAMMY row,
        one press each, a two-round match. Expected: both sides have mark
        01, `+0xD2` 02, G2 in their own colour 8–C range (P1 `0x0609F2B2`,
        P2 `+0x60`), no gauge, and meter `0000` in every sample. The
        control makes the same inputs and gives two Alpha Cammys.
- [ ] **Step 3: Write watch (leg W, 4 MiB only).** Run
      `watch_leg.py` from a Training roster checkpoint made on the built
      image with 4 MiB, with three presses, watching
      `0600B98C-0600BFFF`. Then use a short scratch extension of the same
      agent calls to watch that range through one Versus match from Mode
      Select. Expected: no write in the range after the checkpoint.
      Record any writer (PC, PR, frame), and stop: report it to Colin
      before Task 5.
- [ ] **Step 4: Record** each leg's command, cart, log, check counts,
      screenshots and SHA-256 hashes (an `EXP-0048/task4-hashes.sha256`
      list under `local/evidence/`) in the README, with a results table
      in Part 5's shape. Any failed check stops the task. Record it in
      the README and in `research_log.md`, and report it to Colin.
- [ ] **Step 5: Commit and push.** Message: `CAM-015 Task 4: emulator gate on the built image (EXP-0048)`.

### Task 5: Ledger and closeout

- [ ] Fill in the README's conclusion: what was proved on the built image,
      with which carts, and what was not. Not covered: other cartridges, a
      challenger who wins the mirror, the Alpha Counter's own refusal
      check (untraced; counters fail because the meter is 0), and the
      physical Saturn.
- [ ] Add a D-number to `docs/discoveries.md`: the default image carries
      classic Cammy, with the Track 1 hash. Update `docs/known_unknowns.md`:
      close the 4 MiB cave-write item, and the H4 "other fighters and P2"
      and classic-mirror items if legs R and M passed.
- [ ] TASKS.md: mark CAM-015 DONE once the acceptance holds. Update the
      Cammy feature row and the default-image hash wherever the current
      state names it. Note that CAM-016 (red beret) is now unblocked. Keep
      the open mirror-colour note for Colin.
- [ ] Run the suite and ruff. Commit and push. Message: `CAM-015 Task 5: closeout (EXP-0048)`.

## Acceptance (CAM-015)

- Default image: exactly the 291 differing hook bytes (323 rewritten)
  change against EXP-0045's default, in `0.BIN`, `SELECT.Z` and
  `PLAYER.Z`. `--classic-cammy off` reproduces `b39f1bc2…4853`, the
  release reproduces `7671b4fd…8136`, the prototype layout exits 1, and
  `skip` with classic is refused.
- In Mednafen, with no cart and with 4 MiB, on the built image with no
  pokes, every Part 5 leg and the C+ leg pass against matched controls on
  the `off` image. Legs R and M also pass.
- With 4 MiB, nothing writes `0x0600B98C..0x0600BFFF` after boot in leg W.
- Physical-Saturn sign-off is Colin's.
