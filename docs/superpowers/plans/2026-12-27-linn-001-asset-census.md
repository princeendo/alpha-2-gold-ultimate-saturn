# LIN-001 Lt. Linn Kurosawa Asset Census & Frame Manifest (Plan)

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to run this plan task by task. Steps use checkbox (`- [ ]`) syntax. This is a **read-only survey experiment** (`EXP-0127`): it changes **zero** disc image bytes and runs entirely offline on Windows or macOS using Python's standard library.

**Goal:** Produce a complete, hash-verified inventory of every Lt. Linn Kurosawa sprite, weapon/effect tile, QSound PCM voice/SFX clip, and on-disc `STAGE01.PAK` cameo reference, plus a 1:1 replacement manifest covering all `297` stock Chun-Li (`PL040.Z`) frames and the 4 MiB `CHA` byte budget (`< 1,024 KiB` at `0x02600000`).

**Master spec:** [2026-12-27-linn-kurosawa-roadmap.md](2026-12-27-linn-kurosawa-roadmap.md)

**Tech Stack:** `./invenv.sh python` (**pure Python stdlib only**: `struct`, `zlib`, `wave`, `zipfile`, `json`, `csv` — do **not** import `PIL` or `numpy`, which are absent from the Windows `.venv`). Reuse `tools/disc/iso9660.py`, `research/experiments/EXP-0049/cha_codec.py`, and `research/experiments/EXP-0049/frame_set.py` unchanged.

## Known Facts (Verified 2026-12-27)

- `SRC-007` (`local/references/arcade/avsp.zip`, `10,447,343` B, SHA-256 `b427b63e7878522ce065a0b5b44ad9ca72ae6e39fa803e96ddda28ed305651ea`, [avsp_roms.tsv](../../../references/avsp_roms.tsv)).
- 68000 ROM order: concatenate byte-swapped (`b[i ^ 1]`) `avpe.03d`, `avpe.04d`, `avp.05d`, `avp.06` (`0x000000..0x1FFFFF`).
- CPS-2 graphics: 64-bit `unshuffle` (`words64[0::2] + words64[1::2]`) on each 512 KiB quarter of `(avp.13m, avp.15m, avp.17m, avp.19m)` and `(avp.14m, avp.16m, avp.18m, avp.20m)`. Quarter `0` covers tiles `0x0000..0x3FFF` (including Linn `0x2000..0x2FFF`).
- Linn P1 palette: `pal 03` at `0x100060` (`0222 0fff 0feb 0eb8 0c86 0953 0631 0fa0 0f80 0e60 0b30 0bce 089b 0568 0346 0003`; index `15` transparent).
- Linn frame records start around `0x16F0F4..0x170E50+`: `w0 == 0x0002` (190 hits), `w0 == 0x0006` (177 hits), and `w0 == 0x000A` (50+ hits from `0x170C76`). Effect palettes `0x09`–`0x0F` hold flashes/blasts/arcs.
- Unencrypted QSound Z80 sample table candidate: **`avp.01 + 0x08000`** (8-byte records into concatenated 4 MiB `avp.11m + avp.12m`, which contains `47` `0x80` padding boundary runs of ≥ 16 bytes).
- Saturn Chun-Li (`PL040.Z`, `87,319` B; `PL04_CHA.BIN`, `298,394` B): 24-bit cell offset table at `0x120F4` (`4,448` cells), `297` walked frames.

## Global Constraints

- Open `EXP-0127` and set `LIN-001` to `IN_PROGRESS` in `TASKS.md` when Task 1 starts. Keep at most one experiment `IN_PROGRESS`.
- **Zero disc changes.** Read-only survey of `SRC-001` and `SRC-007` (and optional `SRC-008` donor checks).
- **Offline Windows safe:** Do **not** require `mame`, `PIL`, or `numpy`. Extract QSound PCM directly from `avp.01` + `avp.11m`+`avp.12m` in pure Python; leave live MAME 0.289 BGM cue recording to `LIN-007` (or optional note).
- Keep extracted PNGs and WAVs under ignored `build/EXP-0127/` and `local/evidence/EXP-0127/`. Track only Python scripts, synthetic unit tests, factual TSV/JSON manifests, and `research/experiments/EXP-0127/README.md`.
- Every unit test runs without proprietary ROMs or emulators.

---

### Task 1: Complete `avsp` CPS-2 Sprite & Effect Decoder (`avsp_decode.py`, TDD)

**Files:**
- Create: `research/experiments/EXP-0127/__init__.py`
- Create: `research/experiments/EXP-0127/avsp_decode.py`
- Test: `tests/unit/test_exp0127_avsp_decode.py`

**Interfaces:**
- `unshuffle_quarter(roms: Sequence[bytes], quarter: int) -> bytes`
- `cps_word_to_saturn555(word: int) -> int` (`0x8000 | (b5<<10) | (g5<<5) | r5`)
- `remap_cps_to_saturn(index: int) -> int` (`15 -> 0`, `0 -> 1`, `1..14 -> 2..15`)
- `decode_frames(rom: bytes, gfx_banks: dict[int, bytes]) -> list[AvspFrame]` covering `0x0002`, `0x0006` (resolving sub-part `(dx, dy)` table from the 68000 assembly routine referencing `0x01FDEC`/`0x01FE9C`), and `0x000A` weapon frames, plus effect tiles on palettes `0x09`–`0x0F`.
- CLI: `avsp_decode.py AVSP_ZIP OUT_DIR` writes `avsp_frames.tsv` and numbered contact sheets in `OUT_DIR` (`build/EXP-0127/`).

- [ ] **Step 1:** Write failing synthetic unit tests in `tests/unit/test_exp0127_avsp_decode.py`:
  - `test_remap_cps_to_saturn_transparency_and_outline` (`15->0`, `0->1`, `1..14->2..15`, bijection over `0..15`)
  - `test_cps_word_to_saturn555_sets_alpha_and_scales_channels` (`0x0000->0x8000`, `0x0FFF->0xFFFF`, `0x0F00->0x801F`)
  - `test_unshuffle_quarter_splits_even_odd_qwords`
  - `test_decode_0002_and_000a_synthetic_tile`
- [ ] **Step 2:** Run `.\.venv\Scripts\python.exe -m pytest -q tests/unit/test_exp0127_avsp_decode.py`. Expected: FAIL (module missing).
- [ ] **Step 3:** Inspect the 68000 sprite assembly routine around `0x01FDEC`/`0x01FE9C` in decrypted `avsp` ROM to confirm the exact `w0 == 0x0006` sub-part `(dx, dy)` lookup table.
- [ ] **Step 4:** Implement `avsp_decode.py` in pure Python stdlib and verify unit tests PASS.
- [ ] **Step 5:** Run `avsp_decode.py local/references/arcade/avsp.zip build/EXP-0127` and visually inspect all contact sheets (`0x0002`, `0x0006`, `0x000A`, effect palettes `0x09`–`0x0F`) with `read_file` to tag every pose (idle, walk, crouch, jumps, melee, katana, ground cyclone, flying knee, pistol aim/fire, hurt/knockdown, muzzle/bolt/slash effects).

### Task 2: Offline QSound PCM Table Parser & Sample Inventory (`avsp_qsound.py`, TDD)

**Files:**
- Create: `research/experiments/EXP-0127/avsp_qsound.py`
- Test: `tests/unit/test_exp0127_avsp_qsound.py`

**Interfaces:**
- `parse_sample_table(z80_rom: bytes, offset: int = 0x8000) -> list[QSoundSample]`
- `export_wav(pcm: bytes, sample: QSoundSample, out_path: Path, rate: int = 16000) -> None` (converts signed 8-bit PCM to mono WAV via stdlib `wave`)
- CLI: `avsp_qsound.py AVSP_ZIP WAV_OUT_DIR TSV_OUT` writes WAVs into ignored `local/evidence/EXP-0127/qsound_wav/` and factual inventory to `research/experiments/EXP-0127/qsound_samples.tsv`.

- [ ] **Step 1:** Write failing synthetic unit tests verifying 8-byte descriptor decoding, bounds clamping against PCM buffer length, and valid WAV header output.
- [ ] **Step 2:** Verify descriptor field order against the `47` `0x80` padding boundary runs in `avp.11m + avp.12m` and determine the actual QSound bank playback rate / key-on table layout.
- [ ] **Step 3:** Implement `avsp_qsound.py`, pass unit tests, export clips locally, and tag candidate Linn voice/katana/pulse-pistol/explosion entries in `qsound_samples.tsv`. (Note: live MAME 0.289 BGM cue recording stays deferred to `LIN-007`.)

### Task 3: On-Disc `STAGE01.PAK` / `ST01.Z` Yacht Cameo Anchor (`stage01_cameo.py`)

**Files:**
- Create: `research/experiments/EXP-0127/stage01_cameo.py`

- [ ] **Step 1:** Read `STAGE01.PAK` and `ST01.Z` from `SRC-001` Track 1 via `tools/disc/iso9660.py`.
- [ ] **Step 2:** Identify Linn Kurosawa's cameo sprite tiles and palette on Ken's yacht stage; render a magnified PNG into `build/EXP-0127/stage01_linn_cameo.png` and inspect via `read_file`.
- [ ] **Step 3:** Record exact file offsets, dimensions, and RGB555 palette words in `EXP-0127/README.md` (reference anchor for costume `C` and portrait likeness).

### Task 4: Complete `PL040.Z` → Linn Replacement Manifest & 4 MiB Budget (`chunli_manifest.py`, TDD)

**Files:**
- Create: `research/experiments/EXP-0127/chunli_manifest.py`
- Create: `research/experiments/EXP-0127/manifest.tsv`
- Test: `tests/unit/test_exp0127_chunli_manifest.py`

**Interfaces:**
- Walks all `297` stock `PL040.Z` frames (`0x120F4`, `4,448` cells) and classifies each required state/move against the [Master Spec Section 3](2026-12-27-linn-kurosawa-roadmap.md#3-complete-move-by-move-combat-specification-style-2--custom-kit) list (`avsp_frame` | `avsp_edit` | `donor_gap_fill`).
- Estimates Option A2 (`1.125×`) 16×16 cell count and `EXP-0049/cha_codec.py` compressed byte total against the **`1,024 KiB` (`0x02600000..0x026FFFFF`)** 4 MiB arena cap.

- [ ] **Step 1:** Write failing synthetic tests checking manifest schema validation, zero unmapped states, and `CHA` byte budget assertion.
- [ ] **Step 2:** Implement `chunli_manifest.py`, pass unit tests, and run against `SRC-001` Track 1 + Task 1's `avsp_frames.tsv` to emit tracked `research/experiments/EXP-0127/manifest.tsv`.
- [ ] **Step 3:** Verify exact counts of reused *AvP* frames, *AvP* edits, and gap-fill donor frames (`SRC-008` / `PL04` / `PL1E`), and confirm the estimated Option A2 `CHA` archive fits inside `0x02600000..0x026FFFFF` with generous headroom.

### Task 5: Closeout (`EXP-0127`)

- [ ] Write `research/experiments/EXP-0127/README.md` with exact inputs, commands, output SHA-256 hashes, findings, and limits (no disc change).
- [ ] Record confirmed findings in `docs/discoveries.md`, open questions in `docs/known_unknowns.md`, and session summary in `research_log.md`.
- [ ] Update `TASKS.md`: `LIN-001` → `DONE`, `LIN-002` → `READY`.
- [ ] Run pytest on `tests/unit/test_exp0127_*.py`, confirm `git status` tracks zero ROMs/PNGs/WAVs, commit, and push.

## Acceptance Criteria (`LIN-001`)

- All `w0 == 0x0002`, `0x0006`, and `0x000A` Linn frames + effect palettes `0x09`–`0x0F` decoded and visually cataloged from `SRC-007`.
- Offline QSound sample table parsed into `qsound_samples.tsv` with local WAV previews.
- `STAGE01.PAK` cameo located, rendered locally, and measured.
- Every required `PL040.Z` state mapped in tracked `manifest.tsv` with Option A2 `CHA` byte budget verified `< 1,024 KiB`.
- Pure-stdlib synthetic unit tests pass; zero disc changes; zero copyrighted assets tracked in Git.
