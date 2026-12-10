# CAM-006 Cammy Ending Implementation Plan

> **Status: done (2026-12-10).** Colin chose route A (copy and repoint); Decisions 2 and 3 took the defaults. Carried out in [EXP-0053](../../../research/experiments/EXP-0053/README.md) and [EXP-0054](../../../research/experiments/EXP-0054/README.md), which records where the build departed from this draft (NBG0 pictures instead of layout records, a grown `ENDING0A.PAK` instead of a new pack, a sixth table). Original draft note follows.
>
> Draft: written by an agent on 2026-12-10 after
> EXP-0052. Colin must choose the table route (Decision 1) and approve the
> plan before Task 2 starts. Task 1 is research only and may run first.

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A Cammy Arcade clear shows her own ending: three panels (jolt, programmed, ready) from [assets/cammy_ending](../../../assets/cammy_ending/README.md) in the stock framed layout, with the [supplied text](../../cammy_arcade_scripts.md#ending-cam-006) split into stock three-line messages, then the stock credits, ranking and title. Every stock fighter's ending is unchanged.

**Architecture:** Cammy's clear today reaches the CAM-003 hook at `0x0600BFE4` (EXP-0026), which stores the stand-in ID `0A` at `0x0604F3F4` and skips the script. This plan replaces that stand-in with a real ID `1E` ending: a 31st entry in each of the five per-fighter tables (D-069) by the route Colin picks, a new pack `ENDING1E.PAK` (cells, pages, palette, picture chunk, shared credits tail, D-055), and a 31st scene routine with its message records and layout records, modelled on Bison's step machine (`0x060699CC`).

**Tech Stack:** Python 3 via `./invenv.sh`, pytest, Night Warriors Deluxe SH-2 assembler (`../night_warriors_deluxe/tools/sh2`, read-only), Mednafen 1.32.1 agent build via `EXP-0025/launch.sh`, the builder `EXP-0027/build_combined.py`.

**Spec:** the CAM-006 row of [TASKS.md](../../../TASKS.md); [EXP-0039](../../../research/experiments/EXP-0039/README.md), [EXP-0040](../../../research/experiments/EXP-0040/README.md), [EXP-0052](../../../research/experiments/EXP-0052/README.md); D-028, D-055, D-056, D-069.

## Decisions for Colin

1. **Table route** (EXP-0052). (A, recommended) copy the five tables one entry longer to free RAM and repoint the six literals `0600E534`, `0600E540`, `0600E54C`, `0602FA48`, `0602FA24`, `0602FD00` (about 560 bytes, all IDs go through the copies). (B) a branch at each of the six reader sites that sends ID `1E` to new data and leaves stock IDs on the stock path. A needs fewer code bytes and one free range; B leaves the stock reads untouched.
2. **Text edits.** The supplied text has typos ("Pyscho", "succeeded expectations"). Default: fix to "Psycho" and "exceeded expectations", as the ledger allows.
3. **Image scope.** Default: builder default image only (`--cammy-ending on` with `--cammy-demo final`); the v0.1.0 release stays unchanged.

## Global Constraints

- Stock IDs `00`–`1D` must load the same pack, routine and sound as stock.
- Every unattended Mednafen run passes `-sound.volume 0` (`EXP-0025/launch.sh` does).
- No cart and 4 MiB both pass. Physical Saturn sign-off is Colin's.
- Images, states, dumps and generated packs stay out of Git; tests use synthetic data.
- NWD and translation repos stay read-only; record any reused tool's revision.

## Review Focus (the failure case the gate must exercise)

1. **A reader still indexing a stock table with ID `1E`.** EXP-0052 found six literal-load sites; a reader with a computed base would be missed, and the second sound read `0602FC70` was not seen running. Failure shows as a jump to `0x00200022` (routine entry `1E` = sound table data), a wrong pack, or wrong music. Task 6 watches the old tables' entry-`1E` addresses (`0604622C`, `06045D28`, `060462A4`, `0604EC6C`, `0604ECA8`) for reads during the Cammy clear and requires none.
2. **Stock regression.** A stock Bison clear and the stock ID that shares his pack and routine entries (`18`: `0x06045CB0` and `0x0604EBF4` give it Bison's values) must give the same pack loads, ending frames and credits as stock.
3. **Credits after her ending.** CAM-003 Candidates 3 and 4 left the credits black when the script was skipped. The ending must hand over to credits as stock does (substates 2–4, D-055).
4. **Continue and 4 MiB.** Her continued clear and her 4 MiB clear reach the same ending.

---

### Task 1: Remaining facts (EXP-0053, research only)

- [x] Find a free RAM range of at least 560 bytes (route A) or the code-cave bytes route B needs, untouched by a full Arcade clear and credits on both carts (write watch).
- [x] Find room for a 31st routine, its step tables, message records and layout records in `ENDING.Z` (base `0x06066000`, 107,608 bytes) and its load region. (EXP-0053: no fill inside the file; the RAM after it stays unchanged through ending and credits, so append. Read watch still owed.)
- [x] Decode the callees of Bison's steps (`0x0601C13A`, `0x060301BE`, `0x0602FC80`, others in EXP-0052) far enough to say how a step selects the picture, the backdrop page and the message, and how fades are timed.
- [x] Find when `0602FC70` runs. (EXP-0053: no static caller; probably unreached.)
- [x] Decode the placement-table grammar and type word (D-056 open points) from the three stock layout records.
- Gate: every fact backed by a static read and a quiet Mednafen trace on stock; stop and report if no free range exists.

### Task 2: Pack builder (`ENDING1E.PAK`)

- [x] From the three selected PNGs, build 16x16 4bpp tiles, palettes in CRAM `0x600`–`0x7FF`, and layout records in stock form, at the exact window size chosen in Task 1 (192x112 assumed by the preview).
- [x] Reuse a stock pack's cells, pages and credits tail unchanged.
- [x] Unit tests: round-trip decode of the built picture chunk against the quantized PNGs; chunk sizes and 2,048-byte alignment as D-055.

### Task 3: Messages and the scene routine

- [x] Split the text into 36-character, three-line message records (Decision 2 edits), placed per Task 1.
- [x] Write a 31st routine as a copy of Bison's step machine pointing at Cammy's pictures and messages.
- [x] Unit test: message line lengths and terminators; routine bytes assemble to the planned size.

### Task 4: Table route hook

- [x] Implement Decision 1 and replace the CAM-003 stand-in at `0x0600BFE4` so ID `1E` passes through.
- [x] Unit test: built `0.BIN` gives stock table values for `00`–`1D` and Cammy's values for `1E`.

### Task 5: Build integration

- [x] Add `--cammy-ending {on,off}` to `build_combined.py` (default `on` with `--cammy-demo final`; `release.sh` unchanged). Record Track 1 hashes; check the release image hash is unchanged.

### Task 6: Emulator acceptance (the gate)

- [x] Cammy Arcade clear on the default image, no cart and 4 MiB, without and with a continue: her three panels and all messages in order, then credits, ranking and title. Screenshots of each panel and message.
- [x] Failure case 1: read watch on the stock tables' entry-`1E` addresses during her clear: zero hits; no exception.
- [x] Failure case 2: stock Bison clear and one stock fighter sharing a pack on the same image: same pack loads and matching ending frames and credits as the stock image.
- [x] Record commands, input and candidate hashes, observed results and evidence tier in EXP-0054; update the ledger. Physical sign-off stays Colin's.

## Outcome (2026-12-10)

Done in Mednafen ([EXP-0054](../../../research/experiments/EXP-0054/README.md)):
default Track 1 `e946180b…ff00`, release Track 1 still `7671b4fd…c8136`.
Departures from this draft: the panels are NBG0 pictures in Bison's plane,
not sprite layout records (EXP-0053), so the pack is `ENDING0A.PAK` grown
(the directory has no room for a new file) and Bison's list reads the added
chunks; a sixth per-fighter table (layer priorities) is handled by the
routine copy; Task 1's free range is the RAM after `ENDING.Z`, sampled
(EXP-0053), with a read watch on the stock entries in Task 6. ID `18` was run on
the candidate and the reference image and matched.
