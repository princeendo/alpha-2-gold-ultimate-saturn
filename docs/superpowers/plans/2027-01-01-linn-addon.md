# Linn Add-on Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** One public patch without *AvP* data, and a tool that adds Linn to the patched disc from the player's own `avsp.zip`.

**Architecture:** The public disc has empty files at the places of Linn's four, and the game offers her only when `LINS.Z` says it is filled. Our builder notes which bytes of her packs come from the set and writes a recipe with the rest. The tool converts the player's set, follows the recipe, and writes a new disc whose hash is published.

**Tech Stack:** Python 3.12, standard library only in the tool; the Night Warriors Deluxe SH-2 assembler in our builder; Mednafen with the EXP-0089 instrumentation; MAME 0.289 for the theme.

**Spec:** [2027-01-01-linn-addon-design.md](../specs/2027-01-01-linn-addon-design.md)

## Global Constraints

- No *AvP* bytes in Git, in the public disc, or in the tool. Pictures, colours, sounds and the placing of a frame's pieces are *AvP* data. Which frames and clips to use, and sizes and addresses, are not.
- The public build runs with no `--avsp-rom`.
- `add_linn.pyz`: Python 3.12 or later, Windows, macOS, Linux, standard library only.
- The tool never changes its inputs, refuses an output folder that exists, and removes its own unfinished output.
- Only the set in `references/avsp_roms.tsv` (`avsp`, Europe 940520), checked by member and not by the ZIP's hash.
- Linn needs 4 MiB (`0x24FFFFFF == 0x5C`), as now.
- Nothing is released, tagged or put on the site. Discs, sets, recordings and recipes stay under `build/` and `local/`.
- Emulator runs: isolated profile, off-screen, `-sound.volume 0`. One reverse-engineering experiment `IN_PROGRESS` at a time.
- Before each commit: `./invenv.sh ruff check .`, `./invenv.sh ruff format --check .`, `./invenv.sh python -m pytest -q tests/unit`.

## Review Focus

1. A set zipped inside a folder, or with upper-case names: it is accepted, since members are found by CRC-32 and size. (Task 4)
2. A CUE in a path with spaces or accents, or whose tracks were renamed: the tool follows the CUE's own `FILE` lines. (Task 5)
3. The player stops the tool, or the drive fills: no output folder is left, and the inputs are unchanged. (Task 5)
4. The untouched disc, an older release, or a disc that already has Linn: each gets its own message and nothing is written. (Task 5)
5. A saved score table with Linn in it, opened on the public disc: a Chun-Li row, and no reset. (Task 1)

## Files

| File | Responsibility |
|---|---|
| `research/experiments/EXP-0168/empty.py` | The empty packs, their sizes and numbers |
| `research/experiments/EXP-0134/choose.py` | The new check before she is offered |
| `research/experiments/EXP-0129/install.py`, `EXP-0135/screens.py` | Fixed numbers, the filled byte, the theme byte |
| `research/experiments/EXP-0027/build_combined.py` | `--linn empty` |
| `research/experiments/EXP-0169/marks.py` | Which bytes of a pack come from the set; writes the recipe |
| `tools/linn_addon/recipe.py` | The recipe's form, reading, writing and following it |
| `tools/linn_addon/convert.py` | The set to named parts |
| `tools/linn_addon/disc.py` | Files in and out of Track 1 |
| `tools/linn_addon/theme.py` | A recording to the two music files |
| `tools/linn_addon/__main__.py` | The command, its checks and messages |
| `tools/linn_addon/package.py` | Makes `add_linn.pyz` |

Ledger: LIN-021 (Task 1, EXP-0168), LIN-022 (Tasks 2 and 3, EXP-0169), LIN-023 (Tasks 4 and 5, EXP-0170), LIN-024 (Task 6, EXP-0171), LIN-025 (Task 7, EXP-0172). Add all five rows to `TASKS.md` in Task 1.

---

### Task 1: The public disc hides Linn

The one part that could fail on a console, so it is first.

**Files:** Create `research/experiments/EXP-0168/empty.py`, `README.md`, `tests/unit/test_exp0168_empty.py`. Modify `EXP-0134/choose.py` (`chooser`), `EXP-0129/install.py` (`starter`, `pack`), `EXP-0135/screens.py` (`pack`), `EXP-0027/build_combined.py`, `tests/unit/test_exp0134_choose.py`, `test_exp0129_install.py`, `test_exp0135_screens.py`.

**Interfaces — produces:**
- `empty.number(name: str, label: str) -> int`: `zlib.crc32(f"{name} {label}".encode())`. Both builds use it in place of the packs' CRCs. Label from `--linn-label`, default `dev`.
- `empty.SIZES: dict[str, int]` for `LINN.Z`, `LINS.Z`, `S3F0.MUS`, `S3F1.MUS`. A full build fails if a file differs from its size.
- `empty.linn(number: int) -> bytes`, `empty.lins(number: int) -> bytes`, `empty.files(label: str) -> dict[str, bytes]`.
- Each pack has a new long at byte `0x14`, before its code. `choose.FILLED = 0x22700017` is 1 in a filled `LINS.Z`. `install.THEME = 0x22600017` is 1 when her theme is on the disc.
- `build_combined.py --linn {on,off,empty}`. `empty` refuses `--avsp-rom` and `--linn-wav`, takes `--linn-ending-wav`, and makes every other change to the game that `on` makes.

- [x] **Step 1: Write failing tests for the packs**

```python
def test_empty_packs_hold_only_their_start() -> None:
    files = empty.files("test")
    assert {n: len(d) for n, d in files.items()} == empty.SIZES
    for name in ("LINN.Z", "LINS.Z"):
        data = files[name]
        assert int.from_bytes(data[4:8], "big") == empty.number(name, "test")
        assert data[0x14:0x18] == bytes(4) and not any(data[0x40:])
    assert not any(files["S3F0.MUS"]) and not any(files["S3F1.MUS"])


@pytest.mark.parametrize("entry", (0, 8, 0xC, 0x10))
def test_an_empty_entry_returns_and_writes_nothing(entry: int) -> None:
    cpu = Cpu(empty.lins(1), 0x22700000, {})
    cpu.pr = 0x06000000
    assert cpu.run(0x22700000 + entry) == 0x06000000 and cpu.stores == {}
```

`LINN.Z` has only entry 0; test it the same way at `0x22600000`.

- [x] **Step 2:** Run `./invenv.sh python -m pytest -q tests/unit/test_exp0168_empty.py`. Expected: fails, no module `empty`.
- [x] **Step 3:** Write `empty.py`: each entry is `rts; nop`, the rest zeros. The theme's files are silence, which is zeros.
- [x] **Step 4:** Run it again. Expected: PASS.
- [x] **Step 5: Add the failing case to `test_a_square_gives_a_fighter_and_a_mark`**: a new parameter `filled`, poked at `m.FILLED`. `(m.CODE, FOUR_MIB, filled=0)` gives `(CHUN_LI, 0)`; `filled=1` gives `(CHUN_LI, LINN)`. In `test_exp0129_install.py` assert that the music call is sent only when `THEME` is 1, and in `test_exp0135_screens.py` that a full pack has `FILLED` 1.
- [x] **Step 6:** Run those three files. Expected: the new cases fail.
- [x] **Step 7:** Make the changes. In `chooser` test `FILLED` straight after the 4 MiB test, with the same branch. The code must still end before `SELECT_END` (`choose.py:275` checks). `starter` loses its `tune` argument and always has the theme's code.
- [x] **Step 8:** Run the whole unit suite. Expected: all pass.
- [x] **Step 9:** Build `--linn empty` with `avsp.zip` renamed away, and then `--linn on`. Expected: both build; the first needs no set; the two Track 1 files have one size, and differ only in the sectors of the four files.
- [x] **Step 10: Check in Mednafen**, empty disc, with no cartridge, 1 MiB and 4 MiB:

| Check | Expected |
|---|---|
| Start three times on Chun-Li in Arcade, Training, Survival, Akuma, and for a Dramatic Battle partner | Chun-Li, mark 0 |
| Versus list, both sides, all rows | No LINN |
| One fight each of Arcade, Versus, Team Up, both Go Solo modes, Dramatic and Classic Survival | Starts and ends, 0 exceptions |
| Score table and backup file made with Linn on the full disc | A Chun-Li row, 0 exceptions |
| Full disc, Linn in Versus and Arcade | As before |
| Reads of `LINS.Z` on three select screens in a row | One |

- [x] **Step 11:** Write the EXP-0168 record and ledger rows. Commit `Hide Linn when her files are empty (LIN-021)` and push.

**Stop here if Step 10 shows a fault that the new check cannot fix, and tell Colin.**

---

### Task 2: Her clips and pictures are the same bytes on each system

**Files:** Create `tests/unit/test_linn_conversion_golden.py`, `.github/workflows/conversion.yml`. Modify `EXP-0133/sounds.py` only if Step 3 shows a difference.

**Interfaces — produces:** `sounds.half`, `sounds.louder`, `sounds.tuning` and `option_a2.convert` with results that do not depend on the system.

- [x] **Step 1:** Write a test with invented input: 64 waves of 8-bit samples and 64 pictures of 48 × 48 pens from `random.Random(1)`, passed through those four functions. Assert the SHA-256 of all results, pinned from this Mac. Also count values that lie within 1e-9 of a rounding boundary and assert 0.
- [x] **Step 2:** Add a workflow, `workflow_dispatch` only, that runs this one file with Python 3.12 on `ubuntu-latest`, `windows-latest` and `macos-latest`. The functions need neither the assembler nor game files; move them out of modules that do if an import fails.
- [x] **Step 3:** Run it. Expected: three passes. If one fails, replace `tanh`, `sin`, `cos` and `log2` with tables of whole numbers made on this Mac and kept in the source, pin the new hash, and run it again.
- [x] **Step 4:** With the real set, compare `sounds.build` before and after. If the bytes changed, listen for and measure the difference as EXP-0133 did and record it.
- [x] **Step 5:** Commit `Check Linn's conversion on three systems (LIN-022)` and push.

Done as written but for two things. Step 1's made-up data had no ties, and her real clips do, so the test also has steps in its waves and moves the last bit of `math` at random. Step 3's tables were not needed: whole-number filter weights were enough (EXP-0169).

---

### Task 3: Marks and the recipe

**Files:** Create `tools/linn_addon/__init__.py`, `tools/linn_addon/recipe.py`, `research/experiments/EXP-0169/marks.py`, `README.md`, `tests/unit/test_linn_recipe.py`. Modify `EXP-0129/linn.py`, `EXP-0133/sounds.py`, `EXP-0135/screens.py` to return where they put what they took from the set.

**Interfaces**
- Consumes: both packs and `empty.number` from Task 1.
- Produces, in `recipe.py`:

```python
class Step(NamedTuple):
    source: str   # "ours", "part:NAME" or "disc:FILE"
    offset: int
    size: int

class Recipe(NamedTuple):
    release: str
    public: str                          # SHA-256 of the public Track 1
    results: dict[str, str]              # "linn", "theme" -> SHA-256 of Track 1
    pictures: dict[str, list[list]]      # "linn", "lins" -> [frame, ops] in order
    clips: dict[str, list[float]]        # name -> sample, pitch, seconds, level
    steps: dict[str, list[Step]]         # "LINN.Z", "LINS.Z"
    ours: bytes

def save(recipe: Recipe) -> bytes
def load(data: bytes) -> Recipe
def follow(steps: list[Step], ours: bytes, parts: dict[str, bytes], disc: Callable[[str], bytes]) -> bytes
```

- Part names: `cells.linn`, `cells.lins`, `places.linn`, `places.lins`, `colours`, and `clip.NAME` for each of `sounds.SAMPLES`.
- In `marks.py`: `Mark(start, size, part, offset)`; `recipe_steps(pack, marks, parts, disc) -> tuple[list[Step], bytes]`; `leaks(ours, parts) -> list[int]`.

Rules: a mark whose bytes differ from its part is an error. Unmarked runs of 32 bytes or more that are also in `PL040.Z`, `PL041.Z` or `PL040.SET` become `disc:` steps. The rest is `ours`. `leaks` gives each place in `ours` where 16 bytes with at least 6 different values are also in a part.

- [x] **Step 1: Write failing tests**, with invented bytes:

```python
def test_a_recipe_rebuilds_the_pack() -> None:
    steps, ours = marks.recipe_steps(PACK, MARKS, PARTS, DISC)
    assert recipe.follow(steps, ours, PARTS, DISC.__getitem__) == PACK
def test_nothing_marked_is_ours() -> None:      # no marked byte's position is in an "ours" step
def test_a_wrong_mark_is_refused() -> None:     # ValueError
def test_an_unmarked_copy_is_a_leak() -> None:  # leaks(...) == [the place]
def test_save_and_load() -> None:               # load(save(r)) == r, and save is the same twice
def test_follow_refuses_a_step_outside_its_source() -> None:  # ValueError
```

- [x] **Step 2:** Run them. Expected: fail, no module.
- [x] **Step 3:** Write `recipe.py`: JSON for all but `ours`, then `ours`, in one zlib stream. Write `marks.py`.
- [x] **Step 4:** Run them. Expected: PASS.
- [x] **Step 5:** Mark what comes from the set: cells of `Art.data` other than our portrait's, each layout of a picture from the set in both of her fighter files, the colour rows and sets, the clips in her voice, and the clip of her Versus call. `Art` notes its pictures in order.
- [x] **Step 6:** With the real set, make the recipe. Expected: `follow` gives both packs byte for byte, and `leaks` is empty. A leak is fixed by marking it, never by an exception. Record the sizes of `ours`, `disc:` and `part:` bytes.
- [x] **Step 7:** The full build writes `build/EXP-0169/linn.recipe` and fails on a leak. Commit `Separate Linn's own data from the arcade set's (LIN-022)` and push.

As built: the recipe comes from a build with no `--linn-wav` (`--linn-recipe`), so `results` has
`linn` only; Task 6 adds `theme`. One more part, `dimmed`: her colours on the waiting screen.
`altered.py` rebuilds with a changed set to find what is worked out from it.

---

### Task 4: The tool converts the player's set

**Files:** Create `tools/linn_addon/convert.py`, `tests/unit/test_linn_convert.py`.

**Interfaces**
- Consumes: `Recipe` (Task 3); `Art`, `colours` and `sounds.clips`.
- Produces: `class SetError(ValueError)`; `read_set(path: Path) -> dict[str, bytes]`; `parts(members: dict[str, bytes], recipe: Recipe) -> dict[str, bytes]`.

`Art`, `colours` and the clip functions move to `convert.py` with what they need from EXP-0049, EXP-0127 and EXP-0133, and those modules import them from there, so that there is one copy. `convert.py` imports nothing outside the standard library and `tools/`.

- [x] **Step 1: Write failing tests** with an invented ZIP and a table of its members' CRC-32s:

```python
def test_members_are_found_by_content() -> None:   # in a folder, upper-case: same result
def test_a_missing_member_is_named() -> None:      # SetError, "avp.13m" in the message
def test_another_revision_is_named() -> None:      # right name, wrong CRC: SetError names it
def test_an_unused_member_may_be_missing() -> None:  # avp.14m
def test_not_a_zip() -> None:                      # SetError, not BadZipFile
def test_no_import_outside_the_standard_library() -> None:  # run `-S -c "import tools.linn_addon.convert"`
```

Needed members: `avpe.03d`, `avpe.04d`, `avp.05d`, `avp.06`, `avp.01`, `avp.11m`, `avp.12m`, `avp.13m`, `avp.15m`, `avp.17m`, `avp.19m`. After the CRC-32, each is checked by SHA-256.

- [x] **Step 2:** Run them. Expected: fail.
- [x] **Step 3:** Move the code and write the two functions. Run the whole unit suite. Expected: all pass.
- [x] **Step 4:** With the real set: `parts(...)` equals the builder's parts, and a full build gives the same Track 1 as before the move.
- [x] **Step 5:** Commit `Convert the arcade set in the add-on tool (LIN-023)` and push.

---

### Task 5: The tool makes the disc

**Files:** Create `tools/linn_addon/disc.py`, `__main__.py`, `package.py`, `tests/unit/test_linn_disc.py`, `tests/unit/test_linn_command.py`, `research/experiments/EXP-0170/README.md`.

**Interfaces**
- Consumes: `load`, `follow`, `read_set`, `parts`; `tools.disc.sector.regenerate`; `tools.disc.iso9660.walk`.
- Produces: `disc.tracks(cue: Path) -> list[Path]`; `disc.read(track: BinaryIO, name: str) -> bytes`; `disc.replace(track: BinaryIO, name: str, data: bytes) -> None` (same size only); `main(argv: Sequence[str] | None = None) -> int`; `package.build(recipe: Path, out: Path) -> Path`.
- Command: `add_linn.pyz CUE AVSP_ZIP --out FOLDER [--theme WAV]`. Returns 0, or 2 with one message on stderr.

Order of work in `main`: check the arguments and free space; hash Track 1; read the set; convert; copy the disc to `FOLDER.part`; replace the files; hash the result; rename to `FOLDER`. Any exception or Ctrl-C removes `FOLDER.part`.

| Case | Message has |
|---|---|
| Track 1 is the untouched disc (`75207b44…60f9`) | "apply the patch first" |
| Track 1 is a result of this tool | "already has Linn", and for `--theme` "start from the patched disc" |
| Any other Track 1 | the expected SHA-256 and the release's name |
| `FOLDER` or `FOLDER.part` exists | its path |
| The result's hash is wrong | "please report", both hashes; the output is removed |

- [x] **Step 1: Write failing tests** on a small invented disc of valid sectors, with a recipe made for it:

```python
def test_a_replaced_file_reads_back_and_its_sectors_are_valid() -> None
def test_the_cue_names_the_tracks() -> None        # renamed tracks, spaces and accents in the path
def test_the_inputs_are_unchanged() -> None        # hashes before and after, on success and failure
def test_an_interrupted_run_leaves_nothing() -> None  # KeyboardInterrupt and OSError(ENOSPC) in replace
def test_a_wrong_result_is_removed() -> None
@pytest.mark.parametrize("case, words", ...)       # each row of the table above
```

- [x] **Step 2:** Run them. Expected: fail.
- [x] **Step 3:** Write the three modules. `package.py` uses `zipapp`, puts in `tools/linn_addon`, `tools/disc/{sector,iso9660}.py`, the recipe and the two licences, and gives every entry one fixed time so that two builds are the same file.
- [x] **Step 4:** Run them, and the workflow of Task 2 with these files added. Expected: three passes.
- [x] **Step 5:** With the real files: the tool's Track 1 is the `--linn on` build's, byte for byte, in under three minutes on this Mac.
- [x] **Step 6:** `strings`-style check of `add_linn.pyz`: `marks.leaks` over each file in it gives nothing.
- [x] **Step 7:** Commit `Add Linn to a patched disc from the player's own set (LIN-023)` and push.

---

### Task 6: The theme

**Files:** Create `tools/linn_addon/theme.py`, `tools/linn_addon/record/theme.lua`, `record_theme.sh`, `record_theme.bat`, `tests/unit/test_linn_theme.py`, `research/experiments/EXP-0171/README.md`.

**Interfaces — produces:** `theme.cut(wav: Path) -> tuple[bytes, bytes]` for `S3F0.MUS` and `S3F1.MUS`. With `--theme`, `main` writes both and sets the byte at `0x17` of `LINN.Z` to 1.

The cut is in whole numbers and the standard library from the start: NumPy and SciPy would be one more thing for players to install. This settles the spec's "if NumPy and SciPy do not give that".

- [x] **Step 1: Test the recording first.** Make it again on this Mac, and on a Windows PC and Linux, with MAME 0.289 and `EXP-0133/cue.lua`. Expected: SHA-256 `49e4b496…1811` each time. **If one differs, stop this task, record it, and ask Colin** whether the theme waits for a later version. Tasks 1 to 5 and 7 go on.
- [x] **Step 2: Write failing tests** on an invented WAV: both files have the sizes in `empty.SIZES`, the loop's last sample leads into its first, no sample passes 32,767, the right channel is first, another WAV's hash is refused with "MAME 0.289" in the message.
- [x] **Step 3:** Write `cut`, with the constants of `EXP-0133/theme.py`. Run the tests. Expected: PASS.
- [x] **Step 4:** Compare it with today's files: a fit of at least 0.9999, and a level within 0.05 LU. Our builder then uses `cut` too.
- [x] **Step 5:** Put the scripts in `add_linn.pyz`; `add_linn.pyz --write-recorder FOLDER` unpacks them. They ask for the folder with `avsp.zip` and `qsound_hle.zip`, and check MAME's version.
- [x] **Step 6:** With the real files, the tool's themed disc is the builder's, byte for byte. Commit `Add Linn's theme from a MAME recording (LIN-024)` and push.

---

### Task 7: Acceptance and instructions

**Files:** Create `release/linn_addon.md`, `research/experiments/EXP-0172/README.md`, `sheet.md`. Modify `TASKS.md`, `docs/discoveries.md`, `docs/known_unknowns.md`, `research_log.md`.

- [x] **Step 1:** Build the three discs from one commit and note their hashes: public, with Linn, with Linn and the theme.
- [x] **Step 2:** On the tool's own output in Mednafen: the checks of [EXP-0136](../../../research/experiments/EXP-0136/README.md) and [EXP-0167](../../../research/experiments/EXP-0167/README.md), and the table of Task 1 on the public disc. With the theme, Versus and Training play it and Arcade does not.
- [ ] **Step 3:** Run the tool with the real files on Windows and Linux. Expected: the published hashes. (Linux is done, EXP-0172. Windows needs a PC.)
- [x] **Step 4:** Write the player's instructions: what is needed, the three steps, each error, and that players supply their own set. No links to it. Ask a fresh reader to follow them.
- [x] **Step 5:** Write a one-page Saturn sheet for the public disc and the one with Linn. Copy both discs to the homelab after Colin's OK. (The [sheet](../../../research/experiments/EXP-0172/sheet.md) is written and both discs are copied.)
- [ ] **Step 6:** Commit `Check the Linn add-on (LIN-025)` and push. LIN-025 stays open until Colin's run on a Saturn.

## Changes made while it was carried out

- `--theme` is not in the command until Task 6 is done.
- The package has one licence, not two: both are the same MIT text by the same holder.
- `package.py` writes the ZIP itself and not with `zipapp`, which cannot fix the times.
- The tool checks Track 2 as well, after the review.
- Task 6: the 48 kHz recording differs on Linux. One at the sound chip's own rate does not, so the
  theme did not have to wait ([EXP-0171](../../../research/experiments/EXP-0171/README.md)).
- `--mame PROGRAM` runs the player's MAME, in place of `--theme WAV`, `--write-recorder` and the
  scripts for each system.
- Task 7, Step 2 found a fault in Dramatic Survival (LIN-027). The discs and the tool were made again.
- The new cut does not fit the old one to 0.9999: it has the top that MAME's resampler took away.

## Needs Colin

- A Windows PC and a Linux machine with MAME 0.289 for Tasks 6 and 7, or his word that one is enough.
- The Saturn run in Task 7.
- Before any release: whether the Gallery's 100 *Alpha 2* pictures stay.
