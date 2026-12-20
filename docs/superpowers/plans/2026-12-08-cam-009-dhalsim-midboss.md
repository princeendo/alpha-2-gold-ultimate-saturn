# CAM-009 Dhalsim Mid-Boss Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** When a Cammy Arcade run meets the stock mid-boss (rival) conditions,
she sees the supplied five-record Dhalsim exchange and fights Dhalsim; a run
that misses them plays as today.

**Architecture:** CAM-008 already sends fighter `1E` through the stock demo
with six lookups. CAM-009 does four things:
- It rebases Cammy's `BDMUS1E.PAK` from Rose's pack (`09`) to Birdie's (`08`).
  Birdie's final opponent is Bison and his rival is Dhalsim. His pack
  already holds Bison's, Dhalsim's and Shin Akuma's portrait cells,
  colours and layout records.
- It adds the Dhalsim dialogue to Cammy's layout block.
- It lets the stock rival check run for `1E`, through a narrower challenger
  guard, and makes it pick Dhalsim.
- It extends `cammy_scene` so that her rival call takes her Dhalsim records.

The Shin Akuma check stays skipped for Cammy (CAM-010; superseded by EXP-0066, D-081, which lets her reach it). The release
(`--cammy-demo skip`) image does not change.

**Tech Stack:** Python 3 through `./invenv.sh`. SH-2 code uses the Night
Warriors Deluxe assembler (`../night_warriors_deluxe/tools/sh2/asm.py` at
`876cd71`, read-only), as in EXP-0042. Mednafen 1.32.1 agent build via
`research/experiments/EXP-0025/launch.sh`. Pytest and ruff.

**Spec:**
- The CAM-009 row in [TASKS.md](../../../TASKS.md).
- The [Dhalsim exchange](../../cammy_arcade_scripts.md#mid-boss-dhalsim-cam-009)
  and the decisions above it.
- The rival format in [EXP-0041](../../../research/experiments/EXP-0041/README.md)
  (D-057).
- CAM-008's design in [EXP-0042](../../../research/experiments/EXP-0042/README.md)
  (D-058).

## Global Constraints

- Acceptance (TASKS.md CAM-009): the conditions are the stock ones; a run that misses them gets no Dhalsim; win, loss and continue on that fight; no cart and 4 MiB; a stock fighter's rival fight unchanged.
- Wording is kept. Lines may be rewrapped to at most 32 characters, 3 lines a record. The Dhalsim exchange is five records (Colin's 2026-12-07 decision allows more than four).
- Every unattended Mednafen run passes `-sound.volume 0` (`launch.sh` does).
- Python runs through `./invenv.sh`. Checks: `./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 pytest -q`, `./invenv.sh ruff check <changed files>`, `./invenv.sh ruff format --check <changed files>`. Repo-wide ruff has 14 older errors outside this work.
- Ordinary tests must not need proprietary inputs or an emulator. Checks against the stock disc belong in `stock_inputs` and the builders, and raise `ValueError`.
- Images, packs, checkpoints, captures and RAM dumps stay out of Git: generated files in `build/EXP-0043/`, evidence in `local/evidence/EXP-0043/`.
- `../night_warriors_deluxe` is read-only.
- Only EXP-0043 may be `IN_PROGRESS`.
- Every byte replacement checks the original bytes first (`arcade.replace`, same length; pad code with `FF`).
- `--cammy-demo skip` must still give Track 1 `7671b4fd31eaa1adafb1c1b6d1570b0786e308607ca698a8bdc28255ae2c8136`.
- Commit each task on `main` and push with an ordinary `git push`. Physical sign-off is Colin's: record emulator results only.

## Decisions fixed by this plan

The CAM-009 code goes into the EXP-0042 build modules
(`research/experiments/EXP-0042/*.py`), which build Cammy's pre-fight demo.
The research record, gate scripts and evidence go to EXP-0043. EXP-0042's
README gets a note that its Rose-based pack is reproduced at commit `b597067`.

| Name | Value | Why |
| --- | --- | --- |
| `BIRDIE` | `0x08` | Stock tables: `0x0604B5B0[08]` = `0F` (Dhalsim), `0x0604B472[08]` = `08`. His chunk-3 block 1 equals `BDMUS0A.PAK` block 0 (Bison) and block 2 equals `BDMUS0F.PAK` block 0 (Dhalsim), checked 2026-12-08 on `build/EXP-0042/default-files`. |
| Birdie's pack | `BDMUS08.PAK`, `0x9800` bytes; chunks `(0, 0x1820) (0x2000, 0x4000) (0x6000, 0x900) (0x7000, 0x20C0)`; transfer list = `CAMMY_XFER_LIST` | His chunk 2 fills `0x4000`. |
| Birdie's records | layout `0x0604B6B0[08]` = `0x06071D90`; frames `0x0604ECC0[08]` = `0000 0050 0078 00C4`; box `0x0604EDF4[08]` = `0x00F0` | k = 0 own (30 cells, `0x01..0x1E`), 1 Bison (29, `0x1F..0x3B`), 2 Dhalsim (30, `0x3C..0x59`), 3 Shin Akuma (30, `0x5A..0x77`), box cells `0x78..0x7C`. |
| `FIRST_CELL` | `1` (was 96) | Cammy's 30 cropped cells replace Birdie's own 30 cells: chunk-2 offset `0x80 * n`, so `0x80..0x0F80`. No other Birdie record uses cells `0x01..0x1E`. |
| `SCENE_INDEX` | `0x08` (new constant; `FINAL_INDEX` = `0x09` stays for `standin.py`'s history) | `guard_code` returns it for `1E`. The final writes `+0x8B` = `08`; the rival check writes `08 + 21` = `0x1D` (rival range `0x15..0x29`). |
| Rival entry | `0x0604B5CE` (`0x0604B5B0 + 0x1E`): `09` → `0F` | Read only by the rival check (literal `0x06024438`). |
| Rival scene literal | `0x06024440`: `060234DE` → `0x0600B990` (`DEMO_GUARD_CODE`, the demo guard `guard_code` writes; not `GUARD`, which is the old challenger guard at `0x0600BF10`) | Its only user is the rival check's `jsr` at `0x06024392`, with `r4` = human ID. The guard returns `SCENE_INDEX` for `1E` and jumps to the stock routine for every other ID. |
| `cammy_scene` | For `1E` with PR = `RIVAL_RETURN` (`0x060247AC`): `RECORD_PTR` ← rival records, `SPEAKER_PTR` ← rival speakers, `jmp FINAL_RESUME` (`0x0602480A`). PR = `FINAL_RETURN` stays as now. Any other PR or ID: jump to `BASE_MAP` with `r4` and PR unchanged | Both setup branches meet at `0x06024808` (`mov.l r1,@r11`), then continue at `0x0602480A`. |
| `DHALSIM_SPEAKERS` | `00 00 01 01 00 FF` | Cammy, Cammy, Dhalsim, Dhalsim, Cammy. |
| Challenger guard | New routine `challenger_guard`. Literal `0x0601EABC` (`RIVAL_LITERAL`): `0600BF10` → its address. EXP-0026's guard bytes at `0x0600BF10` stay in place but nothing reaches them | It is entered by the `jsr` at `0x0601EA10`, with `r3` = Shin Akuma check `0x060243A6`, `r4` = `r14` = `0x0604F384` and PR = `0x0601EA14`. Rule: m = max(P1 ID byte `r14+0x2A2`, P2 ID byte `r14+0x6A2`). If m ≥ `0x1F`, return (skip both). If m = `0x1E`, tail-jump to the rival check `0x0602431C` with `r4` = `r14` (skip Shin Akuma; superseded by EXP-0066, D-081, where `--cammy-shin on` drops this test). Otherwise call the Shin Akuma check with `r4` = `r14`, then tail-jump to the rival check with `r4` = `r14` (stock order). |
| Caves | Routines go in `DEMO_CAVE` (`0x0600BE34..0x0600BF10`) and `DEMO_CAVE2` (`0x0600BCAA..0x0600BD00`) | Each routine and its literals stay in one cave. The implementer picks the split; tests assert both bounds. |
| Skip build | Unchanged: EXP-0026's guards and no pack | The release image has no `BDMUS1E.PAK`, so Cammy's challenger checks must stay skipped there. |
| No stand-in run | The gate (Task 4) runs on the built image | The data path is CAM-008's, now proven, and building is cheap. A gate failure is a plan defect for the fix loop. |

Supplied wording, rewrapped (`DHALSIM_TURNS` in `demo_data.py`, speaker then lines):

```python
DHALSIM_TURNS = (
    (0, ("Target in range...", "Master of Yoga: Dhalsim...")),
    (0, ("Standing by to measure his", "fighting data...  Commencing...")),
    (1, ("Is she an assassin of Shadaloo?", "Her aura is disturbing...")),
    (1, ("Her eyes...  They are not human.", "They are just like... a machine.")),
    (
        0,
        (
            "Your words...  Useless!",
            "And now I will extract your",
            "fighting data from you!",
        ),
    ),
)
```

## Review Focus

1. **Release image:** `--cammy-demo skip` must stay byte-identical. That build has no Cammy pack, so a rival check reaching `1E` there would load a missing pack. Task 3 test: the skip `0.BIN` equals EXP-0026's `patch_program` output.
2. **Shin Akuma conditions met by Cammy:** she must still skip the Shin Akuma check (CAM-010 is blocked; superseded by EXP-0066, D-081). Task 2 test: with P1 = `1E`, the guard never calls `r3`.
3. **Stock fighters, and Cammy as the CPU or as P2:** stock IDs must keep both checks in stock order, and a `1E` in either slot takes the rival-only path (superseded by EXP-0066, D-081: with `--cammy-shin on`, `1E` runs both checks; this is the `--cammy-shin off` form). Task 2 tests cover P1 `1E`, P2 `1E`, both stock, and `1F`.
4. **Stock rival scene:** for every ID but `1E`, the rival check's scene lookup and the setup's rival call must reach `BASE_MAP` unchanged. Task 2 test: guard and `cammy_scene` with ID `08` and PR = `RIVAL_RETURN`. Task 4 run D compares stock Bison's rival draws with EXP-0041.
5. **Cammy's Bison final after the rebase:** the same five draws, with Bison's portrait and both boxes. Task 4 run A traces the final too.

---

### Task 1: Birdie-based pack and the Dhalsim dialogue

**Files:**
- Modify: `research/experiments/EXP-0042/demo_data.py` (add `DHALSIM_TURNS`; `DemoAddresses` gains `rival_records: int`, `rival_speakers: int`)
- Modify: `research/experiments/EXP-0042/demo_pack.py` (Birdie replaces Rose as the source)
- Modify: `research/experiments/EXP-0042/render_crop.py` (render a layout record from a pack)
- Test: `tests/unit/test_exp0042_pack.py`, `tests/unit/test_exp0042_data.py`

**Interfaces:**
- Produces: `layout_block(address, own, bison, rival, shin, box, turns=dd.TURNS, rival_turns=dd.DHALSIM_TURNS) -> tuple[bytes, dd.DemoAddresses]`. The final dialogue follows the frame halfwords and the rival dialogue follows it. `DemoAddresses.records/speakers` are the final's, and `rival_records/rival_speakers` the rival's.
- Produces: `build_demo_pack(birdie: bytes, cammy_cells: bytes, palette96: bytes, block: bytes) -> bytes`, `0x9800` bytes:
  - chunk 1: Birdie's;
  - chunk 2: Birdie's `0x4000` with the cells at `0x80..0x0F80` replaced;
  - chunk 3: Cammy's human block, then Birdie's bytes `0x240..0x900`;
  - chunk 4: `block`, padded to `0x20C0`.
- Produces: `stock_inputs(files)` returns the same keys, read from Birdie's pack and records.

- [ ] **Step 1: Write the failing tests.**
  - `test_dhalsim_turns_fit`: every line is ≤ 32 characters; speakers are `00 00 01 01 00`; the lines of each run of same-speaker turns, joined with single spaces, equal that supplied message with runs of spaces collapsed (turns 1-2, 3-4 and 5).
  - `test_layout_block_rival_dialogue`: from synthetic records, the rival record array has 5 entries; the bytes at `rival_speakers` are `00 00 01 01 00 FF`; the final dialogue is unchanged from CAM-008; and `rival_records` comes after the final strings, 4-aligned.
  - `test_build_demo_pack_birdie`: from a synthetic `0x9800`-byte Birdie pack:
    - the pack length is `0x9800`;
    - chunk 2 `[0x80:0xF80]` holds the cells;
    - chunk 2 `[0:0x80]` and `[0xF80:0x4000]` equal Birdie's;
    - chunk 3 `[0x240:0x900]` equals Birdie's;
    - a Birdie pack of the wrong length raises `ValueError`.
  - Update `stock_inputs`' synthetic fixture to Birdie's values from the decisions table, and add one test per check: a wrong value raises `ValueError`.
- [ ] **Step 2: Run them.** Run `./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 pytest -q tests/unit/test_exp0042_pack.py tests/unit/test_exp0042_data.py`. Expected: the new tests FAIL.
- [ ] **Step 3: Implement the changes.**
  - Replace the `ROSE_*` constants with `BIRDIE_*` ones holding the decisions-table values.
  - Set `FIRST_CELL = 1`.
  - `stock_inputs` checks, each raising `ValueError`:
    - Birdie's chunk list, layout pointer, frames and box;
    - `0x0604B5B0[08]` = `0F` and `0x0604B472[08]` = `08`;
    - chunk-3 block 1 equals `BDMUS0A.PAK` block 0, and block 2 equals `BDMUS0F.PAK` block 0;
    - his k = 0 record is 30 cells, all within `0x01..0x1E`, and no other record or the box uses a cell in that range.
  - Keep the docstrings true: the pack comes from Birdie, and why.
- [ ] **Step 4: Run the tests.** Same command; expected PASS. Then run the whole suite; expected: no failures.
- [ ] **Step 5: Real-input check and render.**
  - Run `stock_inputs` once against `build/EXP-0042/default-files`. Expected: no `ValueError`.
  - Extend `render_crop.py` to render a pack's layout record (cells from chunk 2, colours from the chunk-3 block for that k).
  - Write `build/EXP-0043/birdie-k1.png`, `birdie-k2.png`, `birdie-k3.png` and `cammy-k0.png` (Cammy's own record from the built block, rendered with her block-0 colours).
  - Expected: k1 shows Bison, k2 Dhalsim and k3 Shin Akuma, and `cammy-k0.png` shows the same face as EXP-0042's `crop-c2r0.png`. Look at each PNG and note what it shows in the EXP-0043 README (Part 1: Static build), with SHA-256s and the reproduction command.
- [ ] **Step 6: Commit.** Create `research/experiments/EXP-0043/README.md` from the experiment template, status `IN_PROGRESS`, hypothesis and Part 1. Commit with the tests and push.

### Task 2: `0.BIN` changes — rival entry, scene lookup, `cammy_scene`, challenger guard

**Files:**
- Modify: `research/experiments/EXP-0042/constants.py` (`SCENE_INDEX`, `RIVAL_ENTRY = 0x0604B5CE`, `RIVAL_SCENE_LITERAL = 0x06024440`, `RIVAL_LITERAL = 0x0601EABC`, `RIVAL_CHECK = 0x0602431C`, `SHIN_CHECK = 0x060243A6`)
- Modify: `research/experiments/EXP-0042/build_demo.py`
- Test: `tests/unit/test_exp0042_hooks.py` (uses `tests/unit/sh2_cpu.py`)

**Interfaces:**
- Consumes: `DemoAddresses.rival_records`, `.rival_speakers` (Task 1).
- Produces: `assemble_cave(demo) -> tuple[bytes, int, bytes, int]` (both caves now used); `cave_assembler(demo)` (or one per cave) whose `labels` include `challenger_guard`; `patch_program(program, demo) -> bytes` with the changes below.

- [ ] **Step 1: Write the failing tests** (each runs the assembled code in `sh2_cpu.Cpu`, with stubs at external addresses):
  - `test_cammy_scene_rival`: ID `1E`, PR = `0x060247AC`. It exits at `0x0602480A`, with `[RECORD_PTR]` = `rival_records` and `[SPEAKER_PTR]` = `rival_speakers`.
  - `test_cammy_scene_final_unchanged`: ID `1E`, PR = `0x060247F4`. It exits at `0x0602480A` with the final's pointers.
  - `test_cammy_scene_stock_rival`: ID `08`, PR = `0x060247AC`. It exits at `0x060234DE` with `r4` = `08` and PR unchanged.
  - `test_guard_rival_lookup`: through the demo guard at `0x0600B990` with `r4` = `1E`, it returns `r0` = `08`; with `r4` = `08`, it exits at `0x060234DE`.
  - `test_challenger_guard`: one case per row, recording calls to `r3` and the exit PC and `r4` (the `--cammy-shin off` form; superseded by EXP-0066, D-081, where with `on` the `1E` rows call the Shin Akuma check too):
    | P1 | P2 | Shin Akuma called | Exit |
    | --- | --- | --- | --- |
    | `00` | `0A` | yes, `r4` = `0x0604F384` | `0x0602431C`, `r4` = `0x0604F384`, PR = `0x0601EA14` |
    | `1E` | `0A` | no | `0x0602431C`, same |
    | `0A` | `1E` | no | `0x0602431C`, same |
    | `1F` | `00` | no | returns to `0x0601EA14` |
    | `1E` | `1F` | no | returns to `0x0601EA14` |
  - `test_patch_program_midboss`: on a synthetic program built as the existing hooks tests build theirs:
    - byte `0x0604B5CE` = `0F`;
    - literal `0x06024440` = `0x0600B990`;
    - literal `0x0601EABC` = `labels["challenger_guard"]`;
    - the CAM-008 hooks and literals are unchanged;
    - a wrong original byte at any of the three raises.
- [ ] **Step 2: Run them.** Run `./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 pytest -q tests/unit/test_exp0042_hooks.py`. Expected: the new tests FAIL.
- [ ] **Step 3: Implement the changes.**
  - `guard_code` returns `SCENE_INDEX`.
  - Add the `cammy_scene` rival branch and `challenger_guard` as the decisions table specifies, with the three replacements in `patch_program`.
  - Keep the module docstring's lookup list true: it now covers the rival entry, the rival scene literal and the challenger guard.
  - No PC-relative load or branch in a delay slot.
- [ ] **Step 4: Run the tests.** Same command; expected PASS. Then run the whole suite; expected: no failures.
- [ ] **Step 5: Commit** and push.

### Task 3: Builder, image hashes and the merge span

**Files:**
- Modify: `tests/unit/test_int001_merge.py` (the claimed spans now include the `DEMO_CAVE2` code and the challenger guard)
- Modify: `research/experiments/EXP-0027/build_combined.py` only if the help text for `--cammy-demo final` needs to mention the mid-boss
- Modify: `research/experiments/EXP-0043/README.md` (Part 2: Built image)

- [ ] **Step 1: Update the merge test.** Pin the default build's claimed `0.BIN` spans to `assemble_cave`'s two lengths (as `DEMO_CAVE_LENGTH` is now). Add a skip-path assertion: the skip `0.BIN` equals `clear.patch_program(program)`. Run the test; expected PASS.
- [ ] **Step 2: Build both images** with the commands in EXP-0042 README Part 3, writing the logs to `local/evidence/EXP-0043/build-default.log` and `local/evidence/EXP-0036/build-release.log`. Expected:
  - the release Track 1 is `7671b4fd…c8136`;
  - the default build succeeds with no merge conflict, and its Track 1 hash is new (record it);
  - `PL1E0.Z` and `PL1E1.Z` are unchanged from the release files.
- [ ] **Step 3: Extract the default image's files** to `build/EXP-0043/image-files`. Check that `BDMUS1E.PAK` is `0x9800` bytes and that its chunk 2 `[0x80:0xF80]` holds Cammy's cells. Run `records.py` on it, so that the rival records print too (extend it if needed), and save the output to `local/evidence/EXP-0043/records.log`.
- [ ] **Step 4: Record and commit.** Record the hashes and commands in README Part 2, then commit and push.

### Task 4: Emulator acceptance gate

**Files:**
- Create: `research/experiments/EXP-0043/midboss.sh` (driver, modelled on EXP-0042 `gate.sh`)
- Modify: `research/experiments/EXP-0043/README.md` (Part 3: Acceptance gate, with commands and the evidence table)

The rival check needs the human's `+0xE4` ≥ 5 (`0x0604F668` for P1). What `+0xE4` counts is unknown (EXP-0041). The gate meets that condition by poking `4F668 05` at a pre-fight checkpoint, as EXP-0041's `rival` run did. The check itself stays stock. The rival bit must also be clear: pick the first `clear-vsXX` checkpoint whose opponent is not `0F` and comes before Dhalsim in the route. Run them in parallel where they do not share a run directory. Every Mednafen run goes through `launch.sh`.

- [ ] **Step 1: A, no cart, Cammy.**
  1. Make the checkpoints as `gate.sh` does.
  2. Trace `demo_trace.py <run> rival <checkpoint> 12000 win poke 4F668 05`. Expected:
     - `rival-check` is hit and leaves opponent `0F` and `+0x8B` = `1D`;
     - `pack` R4 = `BDMUS1E.PAK`;
     - five draws with speakers `00 00 01 01 00` and every line equal to `DHALSIM_TURNS`;
     - Cammy's portrait on `00` turns and Dhalsim's lower right on `01` turns, with both box frames (176 sprites, colour `0x67D0`, as `vdp1_list.py` shows);
     - live against `0F`, and no exception.
  3. Continue in the same session with `observe.py … win` (no load) through the rest of the route to `clear-vs0a.mc0`. Record the route after the rival fight.
  4. Trace the final from the pre-final checkpoint. Expected: the five CAM-008 Bison draws, Bison's portrait and both boxes.
  5. Clear to the title.
- [ ] **Step 2: B, 4 MiB.** Steps 1.1, 1.2 and 1.4 with `GOLD_CART=extram4`. Expected: the same draws as A. Compare the shots with `cmp.py`.
- [ ] **Step 3: C, loss and continue on Dhalsim, no cart.**
  1. From A's rival-fight checkpoint, lose to game over, continue and reselect, with the same keys as `gate.sh cont`.
  2. Trace the next pre-fight. Expected: what stock does. Control: the same steps for stock Bison with the same poke, from his `clear-vs09` (opponent `03` after the check).
  3. Record whether the rival demo replays for each. Pass if Cammy matches the Bison control.
- [ ] **Step 4: D, no poke.**
  1. Run `bash research/experiments/EXP-0027/cammy_checks.sh "$cue" local/evidence/EXP-0043 none cammy`. Expected:
     - the title after the credits;
     - the stock route, with no `0F` inserted;
     - `BDMUS1E.PAK` loaded once, before the final;
     - the rival check runs before each fight. A `0x0602431C` hit count in a trace is enough; otherwise the route is the evidence.
  2. Run `cammy_checks.sh … none bison`, then trace Bison's rival from `clear-vs09` with `poke 4F668 05`. Expected: the draws (speaker, record, text) equal EXP-0041's `bison-shin/rival.log` under the `x()` filter in EXP-0042 Part 3.
- [ ] **Step 5: Record and commit.** Write Part 3 with a table: run, expected, observed, PASS/FAIL. List hashes for every log and PNG used, and state what is not covered: P2 as the human, 1 MiB and other cartridges, Shin Akuma, natural `+0xE4`, audio and a physical Saturn. Commit `midboss.sh` and the README, then push.

### Task 5: Ledger and closeout

**Files:** `TASKS.md`, `docs/discoveries.md` (new D-059), `docs/known_unknowns.md`, `research_log.md`, `docs/cammy_arcade_scripts.md` (mid-boss: "In the image" note and the rewrapped records), `research/experiments/EXP-0042/README.md` (pointer to EXP-0043 and the `b597067` reproduction note), `research/experiments/EXP-0043/README.md` (status `DONE`, conclusion).

- [ ] **Step 1: Mark CAM-009.** Mark it `DONE` only if every Task 4 item passed. Otherwise leave it `IN_PROGRESS` and record the failure.
- [ ] **Step 2: Update CAM-010's row.** It still needs a Shin Akuma branch, the k = 3 record (Birdie's Shin Akuma record is now in Cammy's block) and the EXP-0026 exception. (Superseded by EXP-0066, D-081: no new branch was needed.)
- [ ] **Step 3: Write the records.**
  - D-059: what is confirmed, and its scope (emulator, P1, no cart and 4 MiB).
  - known_unknowns: `+0xE4`'s meaning, P2 at runtime, and other cartridges.
  - research_log: a dated entry.
- [ ] **Step 4: Run the checks and commit.** Run the full pytest suite and ruff on the changed files. Commit and push.
