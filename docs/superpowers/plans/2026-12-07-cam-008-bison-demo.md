# CAM-008 Bison Pre-Final Demo Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Before her Arcade final, Cammy sees the supplied five-turn M. Bison
exchange through the stock pre-fight demo path, replacing today's skip.

**Architecture:** A new pack, `BDMUS1E.PAK`, holds the stock font, Cammy's
portrait cells and colours, and the stock layout chunk. It also holds one
"demo data" blob at `0x06070000`, inside a `0x4000` portrait chunk. The blob
holds her portrait layout record, five dialogue records, a 5-entry record
array and the speaker string `01 00 01 00 01 FF`. Four small `0.BIN` hooks
make the stock demo use them for fighter `1E`:
- pack name and transfer list
- portrait layout pointer
- scene index (through the existing EXP-0026 demo guard)
- final-scene record and speaker pointers

Every other fighter, and every other scene, takes the stock path.
Cammy's overlays are not changed, so her Shin Akuma records keep the generic exchange.

**Tech Stack:** Python 3 through `./invenv.sh`. SH-2 code is assembled
with the Night Warriors Deluxe assembler (`../night_warriors_deluxe/tools/sh2/asm.py`,
revision `876cd71`, read-only), as EXP-0025 does. Mednafen 1.32.1 agent build via
`research/experiments/EXP-0025/launch.sh`. Pytest and ruff.

**Spec:** the CAM-008 row in [TASKS.md](../../../TASKS.md), the
[Bison exchange](../../cammy_arcade_scripts.md#final-m-bison-cam-008) and its
decisions, and the demo format in
[EXP-0041](../../../research/experiments/EXP-0041/README.md) (D-057).

## Global Constraints

- Acceptance (TASKS.md CAM-008): no cart and 4 MiB; with and without a continue as stock behaves; a stock fighter's final demo unchanged; Cammy's Shin Akuma records still read the generic exchange.
- Wording is kept. Lines may be rewrapped to at most 32 characters, 3 lines a record, one record per speaker turn (docs/cammy_arcade_scripts.md).
- Every unattended Mednafen run passes `-sound.volume 0`. `launch.sh` already does, with SDL dummy drivers.
- Use `./invenv.sh` for Python. Checks: `./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 pytest -q`, `./invenv.sh ruff check .`, `./invenv.sh ruff format --check .`.
- Ordinary tests must not need proprietary inputs or an emulator. Build-time self-checks against the disc belong in the builders.
- Keep images, packs, checkpoints, captures and RAM dumps out of Git. Put generated images in `build/` and evidence in `local/evidence/EXP-0042/`.
- `../night_warriors_deluxe` stays read-only. Record its revision (`876cd71`) and what was used.
- Only one reverse-engineering experiment, EXP-0042, may be `IN_PROGRESS`.
- Every byte replacement checks the original bytes first (`arcade.replace`, same length; pad code with `FF`).
- Commit each task and push with an ordinary `git push`. Physical sign-off is Colin's: record emulator results only.

## Decisions fixed by this plan

| Name | Value | Why |
| --- | --- | --- |
| `CAMMY` | `0x1E` | Fighter ID. |
| `DEMO_DATA` | `0x06070000` | Chunk-2 offset `0x3000` of a `0x4000` portrait chunk (RAM `0x0606D000`+). Task 1 checks that it holds up through a demo. |
| `CAMMY_XFER` | `0x06045678` | ID `0A`'s stock transfer list: `(0x1820, 0x25E77000)`, `(0x4000, 0x0606D000)`, `(0x900, 0x06073100)`, `(0x20C0, 0x06071000)` with bit 31 set on the last. |
| `CAMMY_PACK` | `"BDMUS1E.PAK"`, directory template `"BDMUS1D.PAK;1"` | Same identifier length. |
| `FINAL_INDEX` | `0x09` | Rose's final scene. Her stock final opponent is Bison: her pack's final-opponent colour block equals Bison's own portrait block (`7fade86f…`). |
| `SPEAKERS` | `01 00 01 00 01 FF` | Bison, Cammy, Bison, Cammy, Bison. |
| `DEMO_CAVE` | `0x0600BE34..0x0600BF10` | 220 `FF` bytes in the default image after the Gen Music code (`GUARD` starts at `0x0600BF10`). |
| Loader hook | `0x0600E2E2`: `906A D33C 05EC D03A 655C D23B 4508 2F52 055E 64F2 343C 6442` → `906A D33C 430B 05EC D23C 0009 0009 0009 0009 0009 0009 0009`. Literal `0x0600E3D8`: `06046064` → `PACK_LOOKUP` | The two table literals have one user each (`0x0600E2E4`, `0x0600E2E8`). The shared `0x06016BF0` literal is reloaded at `0x0600E2EA`. |
| Portrait hook | `0x06024582`: `4208 012E` → `400B 4208`. Literal `0x060245F4`: `0604B6B0` → `PORTRAIT_LOOKUP` | One user (`0x0602457C`). The setup saved PR on entry. |
| Scene hook | Literal `0x060248C8`: `060234DE` → `CAMMY_SCENE` | Used by the setup's rival call (returns to `0x060247AC`) and final call (returns to `0x060247F4`). |
| Demo guard | EXP-0026 `DEMO_GUARD_CODE` at `0x0600B990` → the new guard, padded with `FF` to the same length | Its literal `0x0601EC3C` already points there. |
| Builder option | `--cammy-demo {final,skip}`, default `final` | `skip` keeps the EXP-0026 skip and reproduces the v0.1.0 image `7671b4fd…`. |

Supplied wording, rewrapped (`TURNS`, speaker then lines):

```python
TURNS = (
    (1, ("Impressive!  Most impressive!!", "But it's just too annoying to", "see a mere copy of myself.")),
    (0, ("A copy?!  Am I...  A copy... of", "Master Bison...?!")),
    (1, ("That's right.  We have the same", "DNA.  You're only a copy of me.")),
    (0, ("!!",)),
    (1, ("But, you are a worthless defect!", "And now I will break you!")),
)
```

Demo data blob at `address` (all offsets from `address`, every string NUL-terminated and padded to 4):

| Offset | Content |
| --- | --- |
| `0x000` | record array, 5 × u32 → the records |
| `0x014` | speaker string, 6 bytes, padded with `00` to 8 |
| `0x01C` | blank string (4 zero bytes); unused line pointers point here |
| `0x020` | 5 records × 20 bytes: count byte, 7 zero bytes, three line pointers |
| `0x084` | strings in `TURNS` order |
| next 4-aligned | portrait layout record: header `count, 0x0006, placement pointer`, runs `(first cell, palette, count-1)`, `FFFF`, then placement (`x, y, count-1` for the first row, then `dx, 4, count-1` per row) |

## Review Focus

1. **P2 as the human.** All hook data is absolute or indexed by ID, so P1 and P2 take the same path. A hook unit test checks that no hook reads slot state. `arcade_run.py` cannot select from P2, so the emulator run is P1 only. Record P2 as not covered.
2. **Button colours.** All six `+0xCC` variants show Cammy's colours. A pack test checks that every `0x60` variant in her human block equals the 96-byte `0x06043DA0` palette.
3. **Stock fighters and the rival scene.** `CAMMY_SCENE` for any ID other than `1E`, or with the rival return address, tail-jumps to `0x060234DE` with r4 and PR unchanged (hook test). A stock Bison demo on the new image matches EXP-0041's `final.log` (Task 5).
4. **Retry at the final.** After a loss and continue at the final, Cammy's demo replays or not exactly as Rose's does on the same image (Task 5).
5. **The release stays reproducible.** `--cammy-demo skip` rebuilds the v0.1.0 image byte for byte (`release.sh build` reports `7671b4fd…`, Task 4).

---

### Task 1: Data-only stand-in demo (first controlled check)

Can the stock demo run for human `1E` once the four lookups are valid, show
Bison as the opponent, and read layout and dialogue from `DEMO_DATA`
through every message? Rose's pack stands in for Cammy's. Her portrait
chunk is only `0x3000` bytes, so `0x06070000`+ is outside it, and the
stand-in pokes the blob there. Every poke is data, not code.

**Files:**
- Create: `research/experiments/EXP-0042/__init__.py` (empty), `constants.py`, `demo_data.py`, `standin.py`, `README.md`
- Test: `tests/unit/test_exp0042_data.py`

**Interfaces:**
- Produces, in `constants.py`: every name in the decisions table, as module constants. `BASE_MAP = 0x060234DE`, `RECORD_PTR = 0x06063C7C`, `SPEAKER_PTR = 0x06063C80`, `FINAL_RETURN = 0x060247F4`, `RIVAL_RETURN = 0x060247AC`, `FINAL_RESUME = 0x0602480A`, `NAMES = 0x06046064`, `XFERS = 0x060458D8`, `LAYOUTS = 0x0604B6B0`, `SCENES = 0x0604B472`.
- Produces, in `demo_data.py`:
  - `TURNS` (as above) and `SPEAKERS: bytes`.
  - `@dataclass(frozen=True) class Layout: count: int; runs: tuple[tuple[int, int, int], ...]; first: tuple[int, int, int]; rows: tuple[tuple[int, int], ...]`, where `first` is (x, y, count-1) and `rows` are (dx, count-1).
  - `decode_layout(memory: bytes, base: int, address: int) -> Layout`.
  - `encode_layout(layout: Layout, address: int) -> bytes`.
  - `@dataclass(frozen=True) class DemoData: blob: bytes; records: int; speakers: int; layout: int`.
  - `demo_data(address: int, layout: Layout, turns=TURNS) -> DemoData`. It raises `ValueError` if a line has more than 32 characters, a turn has more than 3 lines, or the blob exceeds `0x1000` bytes.

- [ ] **Step 1: Write the failing tests** in `tests/unit/test_exp0042_data.py`:
  - `test_turns_keep_the_supplied_wording`: for each turn, `" ".join(lines).split()` equals the supplied text's `.split()`. Embed the five supplied turn texts from docs/cammy_arcade_scripts.md as a constant. Speakers equal `(1, 0, 1, 0, 1)`; every line ≤ 32 characters; every turn ≤ 3 lines.
  - `test_blob_layout`: with `d = demo_data(0x06070000, SAMPLE)`, where `SAMPLE` is a synthetic 2-row `Layout`:
    - `d.records == 0x06070000` and `d.speakers == 0x06070014`.
    - The blob at `0x14` is `01 00 01 00 01 FF 00 00` and at `0x1C` is four zero bytes.
    - The array words equal `0x06070020 + 20*k`.
    - Record count bytes are `3, 2, 2, 1, 2`.
    - Each line pointer resolves to the exact `TURNS` string, and unused pointers equal `0x0607001C`.
    - `d.layout % 4 == 0`.
  - `test_layout_round_trip`: `decode_layout(encode_layout(SAMPLE, a), a, a) == SAMPLE`, and the header's placement pointer is `a + 8 + 6*len(runs) + 2`.
  - `test_limits`: a 33-character line, or a 4-line turn, raises `ValueError`.
- [ ] **Step 2: Run** `./invenv.sh pytest -q tests/unit/test_exp0042_data.py`. Expected: FAIL (module missing).
- [ ] **Step 3: Implement** `constants.py` and `demo_data.py` per the interfaces and the blob table.
- [ ] **Step 4: Run** the test again. Expected: PASS.
- [ ] **Step 5: Write `standin.py FILES`.** `FILES` is the extracted default image. The script prints `demo_trace.py` arguments: `poke OFFSET HEX` pairs, with offsets from `0x06000000`.
  - `0x70000`: `demo_data(DEMO_DATA, rose)`, where `rose` is `decode_layout` of BDMUS09.PAK chunk 4 (base `0x06071000`) at `0x06071F84`. Append three words: Rose's name pointer `0x06042280`, her transfer pointer `0x06045658`, and `DemoData.layout`.
  - `0x1EC3C`: `060234DE` (undoes the EXP-0026 skip for this run).
  - `0x4B490`: `09`.
  - `0x4B5FD`: `0100010001FF`.
  - `0x0E3D8`, `0x0E3D4` and `0x245F4`: each of the three appended words' addresses minus `0x78`.
  - `0xA80B0`: the five record addresses (Cammy's P1 list `0x060A8040` + `0x70..0x80`).

  It also asserts that the default image's tables still hold the stock values these offsets replace.
- [ ] **Step 6: Make a Cammy checkpoint on the default image.** The release Track 1's SHA-256 must start `7671b4fd`. Extract it, then make the run:

```bash
rel="build/EXP-0036/release/Street Fighter Collection (USA) (Disc 2) (Track 1).bin"
./invenv.sh python -m tools.disc.iso9660 "$rel" --extract build/EXP-0042/default-files > build/EXP-0042/default-track1.json
run="$PWD/local/evidence/EXP-0042/standin"
bash research/experiments/EXP-0025/launch.sh "$run" "$PWD/build/EXP-0036/release/Street Fighter Collection (USA) (Disc 2).cue"
./invenv.sh python -B research/experiments/EXP-0025/arcade_run.py "$run" select cammy
./invenv.sh python -B research/experiments/EXP-0026/observe.py "$run" clear 60000 'load fight1-active' win
```

  Stop once `clear-vs0A.mc0` is saved. The checkpoint saved just before it in the log (`clear-vsXX.mc0`) is the pre-final checkpoint.
- [ ] **Step 7: Run the control, then the stand-in.**

```bash
t="./invenv.sh python -B research/experiments/EXP-0041/demo_trace.py $run"
$t control clear-vsXX 12000 win | tee "$run/control.log"
$t standin clear-vsXX 12000 win $(./invenv.sh python -B research/experiments/EXP-0042/standin.py build/EXP-0042/default-files) | tee "$run/standin.log"
```

  Expected: `control.log` has no `demo-setup` hit and goes live against `0A`. `standin.log` must show all of the following:
  - `pack` R4 = `BDMUS09.PAK`.
  - Five `draw` hits, speakers `01 00 01 00 01`, records `0x06070020 + 20k`, text = `TURNS`.
  - In `standin-m01..m05.png`, Rose's portrait is identical in all five (compare x<80, y 16..112 as EXP-0041 did), Bison's portrait is lower right on `01` messages, and all text is inside the boxes.
  - `live after demo` against `0A`, with no exception.
- [ ] **Step 8: Gate.** If every expectation holds, record EXP-0042 Part 1 (hashes, commands, logs, PNGs, poke list) in its README and research_log.md, then continue. If any fails, keep CAM-008 open, record the failing observation and the smallest decision it forces in research_log.md and docs/known_unknowns.md, commit, push, and stop before Task 2. Examples: no Bison portrait means its source must be found first; a corrupted layout means `DEMO_DATA` must move.
- [ ] **Step 9: Commit**: `git add research/experiments/EXP-0042 tests/unit/test_exp0042_data.py research_log.md && git commit -m "Stage the CAM-008 demo with a data-only stand-in (EXP-0042)"` then `git push`.

### Task 2: Cammy's demo pack (parallel with Task 3)

**Files:**
- Create: `research/experiments/EXP-0042/demo_pack.py`
- Test: `tests/unit/test_exp0042_pack.py`

**Interfaces:**
- Consumes: `demo_data`, `Layout`, `DEMO_DATA` (Task 1); `arcade.portrait_cells` and `arcade.PORTRAIT_SHA256` (EXP-0025).
- Produces:
  - `CROP: tuple[int, int]`: top-left (column, row) of a 5×6 window in Cammy's 10×10 roster grid.
  - `crop(cells, crop=CROP) -> list[tuple[int, int, int, bytes]]`: returns exactly 30 (x, y, palette, cell) entries, row-major. x and y are relative to the window, in multiples of 16. Palette maps bank `0x620/0x630/0x640` → `0/1/2`. Missing cells become zero cells with the palette of the previous cell, so palette runs do not grow.
  - `layout_of(cropped) -> Layout`. Cells are numbered from 1.
  - `human_block(palette96: bytes) -> bytes`: six copies, `0x240` bytes.
  - `build_demo_pack(stock: bytes, cropped, palette96: bytes, final_block: bytes) -> bytes`. `stock` is BDMUS0A.PAK. The output has four chunks, each padded to 2,048 bytes, `0x9800` bytes in all:
    - chunk 1: stock font.
    - chunk 2: zero cell, 30 cells, zeros, then `demo_data(DEMO_DATA, layout_of(cropped)).blob` at offset `0x3000`.
    - chunk 3: `human_block`, `final_block`, stock rival block, stock Shin Akuma block.
    - chunk 4: stock layouts.

- [ ] **Step 1: Write the failing tests** with synthetic inputs (a fake 0x9800-byte stock pack, a fake 76-cell roster set):
  - `test_crop_is_30_cells_in_a_5x6_grid`: positions are `(16c, 16r)` for c<5, r<6, and palettes ∈ {0,1,2}.
  - `test_missing_cells_are_blank_and_keep_the_run`.
  - `test_every_button_colour_uses_the_roster_palette`: all six `0x60` slices of `human_block(p)` equal `p`.
  - `test_pack_chunks`:
    - Length is `0x9800`.
    - Chunk 1 bytes equal stock `[0:0x1820]`.
    - Chunk 2 has a zero first cell, and cell k is at `0x2000 + 0x80*k`.
    - Chunk 2 offset `0x3000` equals the demo blob.
    - Chunk 3 at `0x6000` has blocks `[human, final, stock rival, stock Shin]`.
    - Chunk 4 at `0x7000` equals the stock `0x20C0` bytes.
- [ ] **Step 2: Run** `./invenv.sh pytest -q tests/unit/test_exp0042_pack.py`. Expected: FAIL.
- [ ] **Step 3: Choose `CROP`.** Render each window with c0 ∈ {1,2} and r0 ∈ {0,1} from `local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin` and `cammy_portrait_layout.json`. Use the EXP-0025 renderer or PIL. Save the renders as `build/EXP-0042/crop-c{c0}r{r0}.png`. Pick the one that frames her face like Bison's stock demo portrait (EXP-0041 `final-m01.png`, x<80, y 16..112): face centred, chin above the bottom row. Record the choice and the renders' hashes in the README for Colin's review.
- [ ] **Step 4: Implement** `demo_pack.py`. Add a build-time function `stock_inputs(files) -> tuple[bytes, bytes]`. It returns:
  - the 96-byte palette at `0x06043DA0` in `0.BIN`;
  - Bison's own human block (BDMUS0A.PAK chunk 3 block 0).

  It checks that the block equals BDMUS09.PAK chunk 3 block 1 and that BDMUS0A.PAK is `0x9800` bytes long.
- [ ] **Step 5: Run** the tests. Expected: PASS.
- [ ] **Step 6: Commit**: `git add research/experiments/EXP-0042/demo_pack.py tests/unit/test_exp0042_pack.py && git commit -m "Build Cammy's BDMUS1E pack (EXP-0042)"` then `git push`.

### Task 3: The four `0.BIN` hooks (parallel with Task 2)

**Files:**
- Create: `research/experiments/EXP-0042/build_demo.py`, `tests/unit/sh2_cpu.py`
- Modify: `tests/unit/test_exp0026_clear.py` (import the moved `Cpu`; behaviour unchanged)
- Test: `tests/unit/test_exp0042_hooks.py`

**Interfaces:**
- Consumes: `constants.py` (Task 1); `clear.patch_program`, `clear.DEMO_GUARD`, `clear.DEMO_GUARD_CODE` (EXP-0026); `arcade.replace`, `arcade.PROGRAM_BASE` (EXP-0025).
- Produces:
  - `assemble_cave(layout: int) -> tuple[bytes, dict[str, int]]` at `DEMO_CAVE`. Labels: `pack_lookup`, `portrait_lookup`, `cammy_scene`, `name`. The cave ends at or before `0x0600BF10`. The name string `BDMUS1E.PAK\0` is padded to 16.
  - `GUARD_CODE: bytes` at `clear.DEMO_GUARD`, no longer than `clear.DEMO_GUARD_CODE`.
  - `patch_program(program: bytes, layout: int) -> bytes`. It applies `clear.patch_program`, then the cave, the new guard, both code rewrites and the three literal swaps from the decisions table.

  Routine contracts:
  - `pack_lookup`: in r5 = ID byte; out r4 = name pointer, r5 = transfer pointer. For `1E` it returns `name` and `CAMMY_XFER`; otherwise `@(NAMES+4·ID)` and `@(XFERS+4·ID)`. It uses r0 only besides r4 and r5. It is the EXP-0025 `victory_cave` "name" routine with these tables.
  - `portrait_lookup`: in r2 = 4·ID; out r1 = `layout` for `1E` (r2 = `0x78`), otherwise `@(LAYOUTS+r2)`. It uses r0 only besides r1.
  - `cammy_scene`: in r4 = ID, PR = return address.
    - If r4 = `1E` and PR = `FINAL_RETURN`, it stores `DEMO_DATA+0x14` at `SPEAKER_PTR` and `DEMO_DATA` at `RECORD_PTR`, then jumps to `FINAL_RESUME`.
    - Otherwise it jumps to `BASE_MAP` with r4 and PR unchanged. It may use only r0–r2.
  - Guard: in r4 = ID; for `1E` it returns r0 = `FINAL_INDEX` via `rts`, otherwise it jumps to `BASE_MAP`.

- [ ] **Step 1: Move the `Cpu` class** from `test_exp0026_clear.py` into `tests/unit/sh2_cpu.py`. Add the opcodes the new routines use: `cmp/eq #imm` (`88xx`), `cmp/eq Rm,Rn`, `add Rm,Rn`, `mov Rm,Rn`, `shll2`, `extu.b`, `exts.b`, `mov.l Rm,@Rn`, `mov.l @Rm,Rn`, `mov.l @(r0,Rm),Rn`, `bt`. Add a 32-bit memory map for long reads and writes. Run `./invenv.sh pytest -q tests/unit/test_exp0026_clear.py`. Expected: PASS, with the same test count as before.
- [ ] **Step 2: Write the failing tests** in `test_exp0042_hooks.py`, each executing the assembled bytes on `sh2_cpu.Cpu`:
  - `test_stock_ids_load_their_own_pack[0..0x1D]`: r4 and r5 equal the synthetic table words for that ID.
  - `test_cammy_loads_bdmus1e`: r4 points to `b"BDMUS1E.PAK\0"` in the cave, and r5 == `0x06045678`.
  - `test_portrait_lookup`: stock IDs give the table word; `1E` gives `layout`; only r0 and r1 change.
  - `test_scene_stock_ids_and_rival_reach_base_map`: for IDs 0, 0x0A, 0x1D with either PR, and for `1E` with `RIVAL_RETURN`, the exit is `BASE_MAP`, with r4, PR and memory unchanged.
  - `test_scene_cammy_final`: the exit is `FINAL_RESUME`, and the stores are `{RECORD_PTR: 0x06070000, SPEAKER_PTR: 0x06070014}`.
  - `test_guard`: `1E` returns to PR with r0 == 9; IDs 0 and 0x1D exit to `BASE_MAP` with r4 unchanged.
  - `test_fits`: the cave length is ≤ `0x0600BF10 - 0x0600BE34`, and `len(GUARD_CODE) <= len(clear.DEMO_GUARD_CODE)`.
  - `test_patch_sites`: on a synthetic program holding the stock bytes at every site in the decisions table, plus `FF` across the cave and the EXP-0026 bytes, `patch_program` changes only those sites. On a program missing any stock byte it raises `ValueError`.
- [ ] **Step 3: Run** `./invenv.sh pytest -q tests/unit/test_exp0042_hooks.py`. Expected: FAIL.
- [ ] **Step 4: Implement** `build_demo.py` with the NWD `asm.Assembler`. Use the same import path as `arcade.victory_cave`, and `a.op(...)` for opcodes the assembler lacks.
- [ ] **Step 5: Run** all unit tests. Expected: PASS.
- [ ] **Step 6: Commit**: `git add research/experiments/EXP-0042/build_demo.py tests/unit/sh2_cpu.py tests/unit/test_exp0026_clear.py tests/unit/test_exp0042_hooks.py && git commit -m "Hook the stock demo for Cammy's final (EXP-0042)"` then `git push`.

### Task 4: Combined builder option and release reproducibility

**Files:**
- Modify: `research/experiments/EXP-0027/build_combined.py` (the `cammy` component, `build_components`, `main`, and the module docstring)
- Modify: `research/experiments/EXP-0036/release.sh` (`build()` passes `--cammy-demo skip`)
- Test: `tests/unit/test_int001_merge.py`

**Interfaces:**
- Consumes: `build_demo.patch_program(program, layout)` and `build_demo.assemble_cave` (Task 3); `demo_pack.crop`, `layout_of`, `build_demo_pack`, `stock_inputs` (Task 2); `demo_data` (Task 1).
- Produces: `cammy(files, portrait, unlock, rule, demo: str = "final")`. With `"final"` it adds the following:
  - the EXP-0042 program patch;
  - the `(CAMMY_PACK, pack, "BDMUS1D.PAK;1")` addition;
  - blocks `(DEMO_CAVE, len(cave))` and `(clear.DEMO_GUARD, len(clear.DEMO_GUARD_CODE))`.

  With `"skip"` the output is the same as today. Any other value raises `ValueError`. `CAMMY_DEMO = ("final", "skip")`.

- [ ] **Step 1: Write the failing test** `test_cammy_demo_rule_is_checked`: `build.CAMMY_DEMO == ("final", "skip")`, and `build.cammy(..., demo="bogus")` raises `ValueError` before reading any file. Use a stub `files` dict and `portrait` path; the check must come first.
- [ ] **Step 2: Run** `./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 pytest -q tests/unit/test_int001_merge.py`. Expected: FAIL.
- [ ] **Step 3: Implement** the option. Order the patches: the cammy program patches as today, then EXP-0042 last. The EXP-0029 unlock and EXP-0030 patches touch other bytes. `merge` reports any overlap as a `Conflict`.
- [ ] **Step 4: Run** all unit tests. Expected: PASS.
- [ ] **Step 5: Build and check** the following:
  - `bash research/experiments/EXP-0036/release.sh build` reports `release exit 0 output present`. The `shasum` of the built Track 1 starts `7671b4fd`. The prototype still exits 1 with the `Conflict: 0.BIN: rose and animation…` line (the INT-001 design-review failure case).
  - The default build (the `build()` command in release.sh without `--cammy-demo skip`, output `build/EXP-0042/image`) exits 0. Its log has `added BDMUS1E.PAK`, `added CDMWUS1E.PAK`, and `cammy block 0x0600be34`. Record the image and file hashes.
  - The `PL1E0.Z` and `PL1E1.Z` hashes in the default build's log equal those in the `release` log, so Cammy's Shin Akuma records are untouched.
- [ ] **Step 6: Commit**: `git add research/experiments/EXP-0027/build_combined.py research/experiments/EXP-0036/release.sh tests/unit/test_int001_merge.py && git commit -m "Add the --cammy-demo option to the combined builder (CAM-008)"` then `git push`.

### Task 5: Emulator acceptance gate

Runs A–D use separate run directories and separate Mednafen instances,
so they may run at the same time. Use the `build/EXP-0042/image` CUE
throughout, and `t` as in Task 1. Each run is P1.

**Files:**
- Modify: `research/experiments/EXP-0042/README.md` (Part 2: the gate)

- [ ] **Step 1: A, no cart.** Run `bash research/experiments/EXP-0027/cammy_checks.sh "$cue" local/evidence/EXP-0042 none cammy`. It must reach the title after the credits, as EXP-0026 did. Then, in a fresh `launch.sh` run on the same image, make the pre-final checkpoint as in Task 1 Step 6 and trace it: `$t final clear-vsXX 12000 win`. Expected:
  - `pack` R4 = `BDMUS1E.PAK`.
  - Five draws with speakers `01 00 01 00 01`, records `0x06070020 + 20k`, text = `TURNS`.
  - In `final-m01..m05.png`, Cammy's cropped portrait is upper left in her roster colours and Bison is lower right on his turns.
  - `live after demo` against `0A`, with no exception.
- [ ] **Step 2: B, 4 MiB.** Repeat A with `extram4` in place of `none`, and as `GOLD_CART=extram4` for the trace run. Expected: the same draws and text, with message PNGs equal to A's in the portrait and text areas.
- [ ] **Step 3: C, continue at the final.** For Cammy and for Rose (stock, whose final is also Bison), on this image:
  1. From `clear-vs0A.mc0`, run `observe.py … 'load clear-vs0A' lose` to the continue screen.
  2. Continue and reselect as `cammy_checks.sh continue` does.
  3. From the checkpoint `observe.py` saves at reselection, run `$t retry <that checkpoint> 12000 win`.

  Expected: Cammy and Rose agree, either both show the demo again or both go straight to the fight, and Cammy's draws (if any) match A.
- [ ] **Step 4: D, stock regression.**
  1. Run `cammy_checks.sh "$cue" local/evidence/EXP-0042 none bison`.
  2. Run `$t final clear-vs14 9000 win` from that run's checkpoint.
  3. Compare the result with EXP-0041 `final.log`.

  Expected: identical draw lines (speaker, record address, text) to EXP-0041, and no `BDMUS1E` load.
- [ ] **Step 5: Record** in EXP-0042 Part 2:
  - the commands;
  - the image, `0.BIN`, `BDMUS1E.PAK`, `PL1E0.Z` and `PL1E1.Z` hashes;
  - each log's and PNG's hash;
  - expected against observed for A–D;
  - evidence tier: emulator and static, with no hardware;
  - what is not covered: P2 as the human, other cartridges, and physical Saturn.

  If any run fails, keep CAM-008 open and record the smallest decision, as in Task 1 Step 8.
- [ ] **Step 6: Commit**: `git add research/experiments/EXP-0042/README.md && git commit -m "Record the CAM-008 acceptance runs (EXP-0042)"` then `git push`.

### Task 6: Ledger and closeout

**Files:**
- Modify: `TASKS.md` (CAM-008 → DONE in Completed tasks, CAM-009 → TODO, the start-here text and the Cammy feature row), `docs/discoveries.md` (D-058), `docs/known_unknowns.md`, `research_log.md`, `docs/cammy_arcade_scripts.md` (mark the Bison exchange as in the image, with the rewrapped lines)

- [ ] **Step 1: Run** the full checks: `./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 pytest -q`, `./invenv.sh ruff check .`, `./invenv.sh ruff format --check .`. Expected: all pass, with the test count above 111.
- [ ] **Step 2: Write D-058.** Fighter `1E` reaches the stock pre-fight demo through four hooks. It needs pack lookup, portrait lookup, scene index through the final-scene guard, and final record and speaker pointers. A pack-resident blob at `0x06070000` supplies the layout and dialogue. List the evidence from A–D and Task 1. Update known_unknowns: the opponent portrait source (still unknown, but shown working), P2, the uses of `+0x8B`, and what CAM-009 needs (a rival branch in `cammy_scene`, Dhalsim's text in the blob, `0x0604B5B0[1E]`).
- [ ] **Step 3: Inspect** `git diff --stat` and `git status`. Only tracked scripts, tests and docs may be staged; no images, packs, PNGs or checkpoints.
- [ ] **Step 4: Commit**: `git add TASKS.md docs research_log.md && git commit -m "Close CAM-008: Cammy's Bison pre-final demo (EXP-0042)"` then `git push`. Report that physical sign-off is Colin's.
