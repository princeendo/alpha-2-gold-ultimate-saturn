# CAM-017 Classic Cammy Beret Sprite Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Classic Cammy wears the SSF2 red beret (R2, shaded) and the exact SSF2 suit greens (SUIT), drawn by a beret-only overlay part in colour bank `510`, while Alpha Cammy and every other fighter stay byte-for-byte as before.

**Architecture:** For every stock part that holds beret pixels, a classic object draws one extra VDP1 part right after it: the same command (position, size, flips) with its source pointing to an overlay cell and its colour word pointing to bank `510`. The overlay cell is built at run time from the already-decoded stock cell, ANDed with a 32-byte beret bitmask per cell (pixels keep their 8–C shade index; bank `510` maps 8–C to R2). Masks and hook code live in one new disc file loaded into RAM; `0.BIN` and `PLAYER.Z` get only small branch and loader hooks. Masks come offline from EXP-0049's beret census.

**Tech Stack:** Python 3 via `./invenv.sh`, pytest, Night Warriors Deluxe SH-2 assembler (`../night_warriors_deluxe/tools/sh2`, read-only), Mednafen 1.32.1 agent build via EXP-0028 `launch.sh`, EXP-0027 `build_combined.py`.

**Spec:** the CAM-017 row of [TASKS.md](../../../TASKS.md), the [EXP-0049 decision sheet](../../../research/experiments/EXP-0049/README.md#decision-sheet-for-colin-cam-017-waits-on-this) (Colin's choices), and [EXP-0050](../../../research/experiments/EXP-0050/README.md) (bank `510`).

## Global Constraints

- Option order (Colin, 2026-12-09): second-sprite (this plan); if Task 1's gate fails, stop and fall back to copy-to-D. Never repaint the stock cells.
- Beret ramp R2 on bank `510` indices 8–C: `801F 801A 8015 8010 800A` (`mockup.R2`).
- Suit SUIT on body indices 8–C, replacing CAM-015's G2: `C735 B2B1 A22C 9188 8108` (`mockup.SUIT`).
- Bank: `510` (Colin, 2026-12-09). Shadow `0x06053C0C + 2*0x510`.
- Classic objects only: `+0xA2 = 1E` and mark `+0x11F = 1` (CAM-015). Alpha Cammy (`+0x11F = 0`) is unchanged.
- Both cart settings (none, 4 MiB) must draw the same frames.
- Every unattended Mednafen run passes `-sound.volume 0` (EXP-0028 `launch.sh` does).
- Keep images, states, dumps, captures and generated patches out of Git; tests use synthetic data only.
- NWD and translation repos stay read-only; record any reused tool's source and revision.
- HUD face stays out of scope (open, Colin's call).

## Review Focus

1. The beret census is a heuristic (about 1 in 5 frames wrong by eye): red on hair or leotard, or green patches left on the beret. Expect Colin to judge a contact sheet of all 325 frames before the build. Task 2 renders it.
2. Flipped parts (bit 14 H, bit 15 V): the overlay must mirror exactly like its stock part. Task 4's poke test and Task 6's crouch-c / stand-c shots cover flipped poses.
3. Peak VDP1 load: a classic mirror match during a super, with two classic objects adding overlays. Expect no dropped parts. Task 6 measures the command count against Task 1's capacity.
4. Scene changes and round transitions recopy the whole shadow (`0601B528`). Expect the beret to stay R2 in round 2 and after a continue. Task 3's hook writes the copy's source; Task 6 checks round 2.
5. Speed: expect no slowdown. Task 6 compares frame counts over a fixed input run against the CAM-015 build.

---

### Task 1: Draw-path and memory facts, and the go/no-go gate

Research task (EXP-0051). Its constants feed Tasks 3–5, so it fixes them in one module.

**Files:**
- Create: `research/experiments/EXP-0051/README.md` (experiment template)
- Create: `research/experiments/EXP-0051/facts.py` (named constants, no logic)
- Create: `research/experiments/EXP-0051/poke_overlay.py` (RAM-poke proof)
- Test: `tests/unit/test_exp0051_facts.py`

**Interfaces:**
- Produces in `facts.py`:
  - `EMIT_PC` (the instruction after one fighter part's VDP1 command is complete) and the registers holding the command pointer, the cell number and the object pointer there;
  - `CELL_VRAM(slot)` rule or table: where a decoded stock cell sits in VDP1 VRAM;
  - `OVERLAY_VRAM` / `OVERLAY_BYTES`: a free VDP1 VRAM span of at least `MAX_BERET_CELLS * 128` bytes, both sides, both carts;
  - `CMD_CAPACITY` and `PEAK_COMMANDS`;
  - `BLOB_RAM` / `BLOB_BYTES`: RAM home for the blob (code plus masks), with its loader route (`LOAD_PC` and file-name convention);
  - `COPY_SOURCE`: where the scene-change copy at `0601B528` reads bank `510`;
  - `CAVES`: `0.BIN` / `PLAYER.Z` byte ranges for the branch hooks.

- [ ] **Step 1: Trace one classic frame.** Run `research/experiments/EXP-0049/watch.py` (`pc` and `write` kinds) from `local/evidence/EXP-0049/parts-none/P-idle.mc0` on `build/EXP-0048/image`, through the draw loop `0x06011B9E`–`0x060120A4`. Record which branch emits one command per cell, the command layout written at `r12` (CTRL, PMOD `r10`, COLR from `@(32,r15)`, SRCA from table `0x0606325C`, SIZE `0x0210`, XY), and `EMIT_PC`.
- [ ] **Step 2: Map VDP1 VRAM and the command table.** Dump `vdp1vram` in idle and in the busiest saved states (EXP-0048 `mirror-*`, a super from EXP-0044 `super-run`). Find the fighter cell slots, an unused span for `OVERLAY_VRAM`, `CMD_CAPACITY` and `PEAK_COMMANDS`. `MAX_BERET_CELLS` is the largest beret-cell count of any frame, from `repaint_cost.census_rows`.
- [ ] **Step 3: Find the blob's RAM home and loader.** Candidates are the unverified slot from EXP-0049 (455,920 bytes, low RAM) and space after `PL1E0.Z` (`0x060A2C00`). Accept a range only if a full arcade run on both carts leaves it untouched: use `watch.py write` over the range, via `watch_banks.py`'s arcade route. Find how `PL1E0.Z` is loaded (`0x06016BF0` pack loader, R4 = name) and pick the loader hook.
- [ ] **Step 4: Find `COPY_SOURCE`.** Break on `0x0601B528` and read the source register. Check that CAM-015's G2 write (`BUFFER8 = 0x0609F2B2`) lies in it. If it does, bank `510`'s source is `COPY_SOURCE + 2*0x510`.
- [ ] **Step 5: Poke proof.** `poke_overlay.py RUN STATE`: in a paused classic idle frame, write R2 into bank `510` (shadow and `COPY_SOURCE`). For one beret part, copy the decoded cell into `OVERLAY_VRAM` ANDed with its mask (from Task 2's census, computed inline here), and append a copy of its command with SRCA set to the overlay and COLR set to bank `510`. Step one frame and screenshot. Expected: that part's beret pixels are red and nothing else changed (pixel diff against the unpoked frame stays inside the beret).
- [ ] **Step 6: Write `facts.py` and its test.** `test_exp0051_facts.py` asserts the facts are self-consistent: `OVERLAY_BYTES >= MAX_BERET_CELLS * 128`, `PEAK_COMMANDS + 2 * MAX_BERET_CELLS <= CMD_CAPACITY`, the blob range does not overlap `OVERLAY_VRAM` or any `CAVES`, and `COPY_SOURCE` is word-aligned.
- [ ] **Step 7: Gate.** Go only if Steps 2–5 all hold. If any fails, record why in EXP-0051, set CAM-017 to the copy-to-D fallback in TASKS.md, and stop the plan here.
- [ ] **Step 8: Commit** the README, `facts.py`, `poke_overlay.py` and the test, plus TASKS and research log updates.

### Task 2: Beret masks and the review contact sheet

**Files:**
- Create: `research/experiments/EXP-0051/beret_masks.py`
- Test: `tests/unit/test_exp0051_beret_masks.py`

**Interfaces:**
- Consumes: `repaint_cost.census_rows(z, tiles, frames) -> list[dict]` (EXP-0049).
- Produces:
  - `masks(rows) -> dict[int, bytes]`: cell to a 32-byte bitmap, bit `i` = pixel `i` (row-major, MSB first) is beret in some frame and never "other" 8–C in any frame;
  - `pack(masks, ncells) -> bytes`: `ncells` big-endian u16 entries (`0xFFFF` = no mask, else mask number), then the masks in mask-number order;
  - `conflicts(rows) -> int`;
  - CLI `beret_masks.py FILES-DIR OUT-DIR` writes `masks.bin` and `contact-R2.png` (all 325 frames rendered with SUIT and the overlay in R2, via EXP-0049 `contact.py`).

- [ ] **Step 1: Write failing tests.**

```python
def test_mask_keeps_beret_pixels_and_drops_conflicts():
    rows = [
        {"frame": 0, "beret": {7: {0, 1, 255}}, "other": {}},
        {"frame": 1, "beret": {}, "other": {7: {1}}},
    ]
    m = bm.masks(rows)[7]
    assert len(m) == 32 and m[0] == 0b1000_0000 and m[31] == 0b0000_0001


def test_pack_indexes_cells_and_appends_masks():
    data = bm.pack({2: bytes([0xFF]) + bytes(31)}, ncells=4)
    assert data[:8] == bytes.fromhex("FFFF FFFF 0000 FFFF".replace(" ", ""))
    assert data[8:40] == bytes([0xFF]) + bytes(31)


def test_conflicts_counts_cells_with_beret_and_other_on_one_pixel():
    rows = [
        {"frame": 0, "beret": {3: {5}}, "other": {}},
        {"frame": 1, "beret": {}, "other": {3: {5}}},
    ]
    assert bm.conflicts(rows) == 1
```

- [ ] **Step 2: Run them.** `./invenv.sh pytest -q tests/unit/test_exp0051_beret_masks.py`. Expected: FAIL (module missing).
- [ ] **Step 3: Implement** `masks`, `pack`, `conflicts` and the CLI in `beret_masks.py`.
- [ ] **Step 4: Run tests.** Expected: PASS. Then run the CLI on `build/EXP-0048/image-files` into `build/EXP-0051/masks`. Expected: 471 masks or fewer, `conflicts` 12 (EXP-0049), and `masks.bin` of `2*5920 + 32*masks` bytes.
- [ ] **Step 5: Colin reviews `contact-R2.png`.** Record his verdict and any frames to fix by hand (a `FIXES` dict of cell to pixels added or removed, applied in `masks`, with a test). Not a blocker for Tasks 3–4.
- [ ] **Step 6: Commit** the code, test and README section (mask count, size, contact-sheet hash).

### Task 3: Bank `510` and the exact suit

**Files:**
- Modify: `research/experiments/EXP-0047/design_hooks.py` (`GREEN` → SUIT values; round-init hook also writes R2 to bank `510`)
- Modify: `tests/unit/test_exp0047_design_hooks.py`, `tests/unit/test_cam015_classic.py` (new golden digests)
- Test: the same files

**Interfaces:**
- Consumes: `facts.COPY_SOURCE`.
- Produces: `design_hooks.BERET = (0x801F, 0x801A, 0x8015, 0x8010, 0x800A)` and `design_hooks.SUIT`, both written by the classic round-init hook. For bank `510`: shadow and `COPY_SOURCE` words 8–C.

- [ ] **Step 1: Write failing tests.** `test_round_init_writes_suit_and_beret`: assemble `round_init_hook`, run it in the NWD SH-2 interpreter if one exists, otherwise disassemble it, and assert its literal pool holds `C735 B2B1 A22C 9188 8108` and `801F 801A 8015 8010 800A`, and that the bank `510` destination literal equals `facts.COPY_SOURCE + 0xA20 + 16`. Update the golden digests last, after review.
- [ ] **Step 2: Run them.** Expected: FAIL.
- [ ] **Step 3: Implement.** Extend `round_init_hook`; check that the cave still fits (`ROUND_INIT_HOOK` 22 bytes plus the freed refill bytes). If it doesn't fit, move the copy into the Task 4 blob and call it from the hook.
- [ ] **Step 4: Run** `./invenv.sh pytest -q tests/unit/test_exp0047_design_hooks.py tests/unit/test_cam015_classic.py`. Expected: PASS with the new goldens.
- [ ] **Step 5: Commit.**

### Task 4: The overlay hook blob

**Files:**
- Create: `research/experiments/EXP-0051/beret_hooks.py`
- Test: `tests/unit/test_exp0051_beret_hooks.py`

**Interfaces:**
- Consumes: `facts.*` (Task 1), `beret_masks.pack` output (Task 2), `classic.Hook` = `(title, file, address, stock, new)` (EXP-0048).
- Produces:
  - `blob(masks_bin: bytes) -> bytes`: code at `BLOB_RAM`, then the mask table;
  - `hooks() -> list[Hook]`: the `EMIT_PC` branch in `0.BIN` and the loader hook;
  - `BLOB_NAME = "CAMBRT.BIN"`.

- [ ] **Step 1: Write failing tests.**
  - `test_blob_fits_and_starts_with_code`: `len(blob(masks)) <= facts.BLOB_BYTES`.
  - `test_hooks_check_stock_bytes`: every hook's `stock` equals the bytes at its address in a synthetic copy built from the recorded stock hex, and lies inside `facts.CAVES` or at `EMIT_PC`.
  - `test_overlay_routine_listing`: disassembly of the routine shows the skip when mark `+0x11F != 1`, the skip when the mask entry is `0xFFFF`, a 32-byte command copy, the SRCA and COLR rewrites, and a 128-byte cell AND loop.
- [ ] **Step 2: Run them.** Expected: FAIL.
- [ ] **Step 3: Implement** the routine, per part at `EMIT_PC`:
  - Return unless the object is classic.
  - Look up the cell's mask; return if it is `0xFFFF`.
  - Expand the 32-byte bitmask to nibbles, AND with the decoded cell at `CELL_VRAM`, and write the result to the next `OVERLAY_VRAM` slot (reset per frame).
  - Copy the 32-byte command to the next command slot, set SRCA to the overlay slot / 8 and COLR to bank `510` in the same colour mode as the stock COLR (`(stock & 0xF000) | 0x0510`, confirmed in Task 1 Step 5).
  - Advance `r12` and the command count the way the stock loop does.
  Assemble it with the NWD assembler, using the patterns in `design_hooks.ext` and `listing`.
- [ ] **Step 4: Run tests.** Expected: PASS.
- [ ] **Step 5: RAM proof without a build.** Load `CAMBRT.BIN` bytes into `BLOB_RAM` and the hooks into RAM by poke (`poke_overlay.py --blob`) in `P-idle`, `P-crouch-c` and `P-stand-x`, then screenshot. Expected: red beret matching `mock-exact-suit-R2.png` in pose and shading; the pixel diff against the unpoked frame stays inside the census beret.
- [ ] **Step 6: Commit.**

### Task 5: Build integration

**Files:**
- Modify: `research/experiments/EXP-0048/classic.py` (`classic_hooks()` adds `beret_hooks.hooks()`; new `classic_files(files) -> list[tuple[str, bytes, str]]` returning `CAMBRT.BIN`)
- Modify: `research/experiments/EXP-0027/build_combined.py:356` (pass `classic_files` to `append_files`)
- Modify: `research/experiments/EXP-0048/static_gate.py` (allow the new hooks and the appended file)
- Test: `tests/unit/test_cam015_classic.py`

**Interfaces:**
- Consumes: `beret_hooks.blob`, `beret_hooks.hooks`, `beret_masks.pack`.
- Produces: the default image with `CAMBRT.BIN`; `--classic-cammy off` unchanged (equal to EXP-0045).

- [ ] **Step 1: Failing test** `test_classic_files_appends_one_beret_blob`: `classic_files` returns exactly `[("CAMBRT.BIN", blob, ...)]`, and `apply` with all hooks still checks stock bytes.
- [ ] **Step 2: Run.** Expected: FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Build.** Use EXP-0048's `B image` and `B no-classic --classic-cammy off` into `build/EXP-0051/`, then extract and run `static_gate.py`. Expected:
  - exit 0;
  - `no-classic` Track 1 = `b39f1bc24e7e6e1d454262f8e3db38de38fac9477cae4bf4e58e074d43304853`;
  - the gate passes;
  - sectors valid (`tools.disc.sector.is_valid`).
- [ ] **Step 5: Commit.**

### Task 6: Emulator acceptance

**Files:**
- Create: `research/experiments/EXP-0051/legs.txt` and README results
- Reuse: EXP-0048 `run_leg.sh` / `built_legs.py`, EXP-0050 `watch_banks.py`

- [ ] **Step 1: Poses, both carts.** Training classic idle, crouch, crouch-c, stand-c, stand-x, jump and spiral. Expected:
  - the beret is red with R2 shading and the suit uses SUIT;
  - the diff against the CAM-015 build stays inside the beret plus suit pixels;
  - Alpha Cammy (kick) is pixel-identical to the CAM-015 build, as are Ryu and Bison.
- [ ] **Step 2: CAM-015 legs.** Rerun EXP-0048 `legs.txt` on the new image. Expected: the same pass counts as EXP-0048 (main 156/156 and 135/135, versus 40/40 and 37/37, mirror 34/34 and 30/30; refill matches its control).
- [ ] **Step 3: Long runs.** Arcade no-continue run on both carts, plus a classic mirror match with supers. Expected:
  - the beret stays red in round 2 and after scene changes;
  - no part is missing (`PEAK_COMMANDS` plus overlays within `CMD_CAPACITY`);
  - bank `510` shows only on Cammy (`watch_banks.py` is not usable here; compare screenshots against the CAM-015 build outside her sprite).
- [ ] **Step 4: Speed.** Run the same scripted 600-frame fight on the CAM-015 build and the new build, and compare `frame` and the game's own timer. Expected: equal.
- [ ] **Step 5: Ledgers.** Update the EXP-0051 README, discoveries (new D-entry), known_unknowns, TASKS (CAM-017 DONE pending Colin's physical Saturn check) and the research log. Commit and push.
