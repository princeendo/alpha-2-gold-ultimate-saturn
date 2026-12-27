# Lt. Linn Kurosawa (4 MiB) — Master Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan phase-by-phase and task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking. Execute one bounded reverse-engineering experiment (`IN_PROGRESS`) at a time per [AGENTS.md](../../../AGENTS.md).

**Goal:** Add **Lt. Linn Kurosawa** (from CPS-2 *Alien vs. Predator*, `SRC-007`) as a playable, full-featured 4 MiB Expansion RAM fighter in Sega Saturn *Street Fighter Alpha 2 Gold* (`SRC-001`), built on **Chun-Li (`04`)**'s fighter overlay chassis (`PL040.Z` / `PL041.Z`) with **Option A2** (`1.125×` *AvP* + 1 px dark outline + de-doubling cleanup) sprites, a custom **Style 2** Katana + *AvP*/*MvC* Pulse Pistol moveset (not a 1:1 Chun-Li clone), QSound voices/SFX, *AvP* BGM, dedicated fighter ID `22`, Arcade story/ending, and Dramatic Battle support.

**Architecture:** Reuses the proven Saturn engine patterns from Cammy (`CAM-001`–`CAM-041`), 4 MiB Expansion RAM staging (`EXP-0017`–`EXP-0019`), Gallery containerization (`EXP-0111`), and Dramatic Battle (`EXP-0088`–`EXP-0121`). A new Python/SH-2 builder ingests the user-supplied `avsp.zip` (`SRC-007`) at build time via `--avsp-rom PATH` (like `--cammy-wav` and `--gallery`), leaving zero copyrighted *AvP*/*MvC* bytes in Git or in `SRC-001`-only public xdelta patches. Combat mechanics are proven first on a temporary sub-mark (`04` + `slot+0x11F = 2`) before expanding the CD 460-file cap and relocating the ~25 per-ID tables for dedicated fighter ID `22`.

**Tech Stack:** Python 3 via `./invenv.sh`, pytest, Night Warriors Deluxe SH-2 assembler/disassembler (`../night_warriors_deluxe/tools/sh2`, read-only), `cha_codec.py` / `frame_set.py` (`EXP-0049`), MAME 0.289 (for offline *AvP* QSound/BGM capture), Mednafen 1.32.1 (`-sound.volume 0` for unattended runs), `EXP-0027/build_combined.py`.

**Spec & Starting Evidence:**
- Task ledger: `LIN-001`..`LIN-010` in [TASKS.md](../../../TASKS.md)
- Source catalog: `SRC-007` (`avsp.zip`, [avsp_roms.tsv](../../../references/avsp_roms.tsv)) and `SRC-008` (`mvsc.zip`, [mvsc_roms.tsv](../../../references/mvsc_roms.tsv)) in [references/README.md](../../../references/README.md)
- Key discoveries: [D-022](../../discoveries.md) (cached 4 MiB cart `0x02401000+`), [D-060](../../discoveries.md) (super-KO counter `+0xE4`), [D-062](../../discoveries.md) / [EXP-0046](../../../research/experiments/EXP-0046/README.md) (per-ID tables & `00`–`21` ID occupancy), [D-068](../../discoveries.md) (multi-bank overlay parts), [D-105](../../discoveries.md) (unused Task-4 stack `0x0600B00C..0x0600B807`), [D-107](../../discoveries.md) (`+0x1D000` P1/P2 `.Z` relocations), [D-114](../../discoveries.md) (CPU scripts), [D-116](../../discoveries.md) (4 MiB gate `0x24FFFFFF == 0x5C`), [D-119](../../discoveries.md) (round setup `0x0607616E` & 4 object lists), [D-125](../../discoveries.md) (super start/finish restore), [D-127](../../discoveries.md) (`.SET` format), [D-130](../../discoveries.md) (460-file CD cap), [D-137](../../discoveries.md) / [D-145](../../discoveries.md) (5 colour banks per fighter), [EXP-0121](../../../research/experiments/EXP-0121/README.md) (throw-hold table `+0x24`).

---

## Locked Design Rulings (Colin, 2026-12-27)

### 1. Hardware Gate: 4 MiB Expansion RAM Required
- Gate check: `0x24FFFFFF == 0x5C` ([D-116](../../discoveries.md)), matching Dramatic Battle (`EXP-0093`).
- With no cart or 1 MiB RAM cart, Linn is cleanly dimmed/refused at selection with no expansion-RAM writes, and all stock fighters/modes remain byte-for-byte unaffected.
- With 4 MiB attached, her full `PL22_CHA.BIN` archive and extended assets stage in cached cartridge space **`0x02401000+`** ([D-022](../../discoveries.md), >2 MiB free headroom), enabling uncut animation frames, weapon/muzzle-flash overlays, and optional cart-streamed QSound voice clips (`EXP-0107` pattern).

### 2. Visual Target: Option A2 (`1.125×` *AvP* + 1 px Dark Outline + De-doubling Cleanup)
- Primary art source: `SRC-007` (`avsp.zip`, CPS-2 *Alien vs. Predator*). `SRC-008` (`mvsc.zip`) contains **no official Linn Kurosawa sprite** and is used solely as a fighting-game pose/effect donor reference alongside on-disc fighters (`PL04`, `PL1E`, `PL06`, `PL0E`, `PL07`).
- Official *Alpha 2* anchor: Linn's cameo sprite in Ken's San Francisco Bay yacht stage (`STAGE01.PAK` / `ST01.Z`) provides an authentic on-disc colour and proportion reference.
- Decoded *AvP* P1 palette (`pal 03`, ROM offset `0x100060`):
  `0222 0fff 0feb 0eb8 0c86 0953 0631 0fa0 0f80 0e60 0b30 0bce 089b 0568 0346 0003`
  (index `15` transparent; converted from 4-bit CPS-2 `0RGB` to Saturn RGB555 via `round(c * 31 / 15)`).
- Empirical idle bounding boxes measured on 2026-12-27 (local preview in ignored `build/linn_preview/` and `build/visualizations/linn-gameplay-comparison.html`):

| Fighter / Source | Bounding Box | Notes |
| --- | --- | --- |
| Dan (`0C`) | `66×94 px` | Upright tall reference |
| Cammy (`1E`) | `72×89 px` | Female *Alpha 2* athletic anchor |
| Sakura (`0D`) | `76×87 px` | Compact fighter anchor |
| Chun-Li (`04`) | `90×86 px` | Wide martial-arts stance & host chassis |
| *AvP* Linn `1:1` (`0x16F0F4`, tile `0x2000`, `6×4`) | `55×80 px` | Only 6 px shorter than Chun-Li idle |
| **Option A2 (`1.125×` *AvP* + 1 px `#101018` outline)** | **`62×90 px`** | **Locked target:** matches Cammy's eye level |

- Option A2 pipeline: `1.125×` upscale → crisp 1 px dark outer silhouette (`#101018`) → deterministic + hand cleanup of doubled scanlines/columns → ~50 gap-fill frames for fighting-game-specific states absent in *AvP* (stand/crouch/air blocks, extra crouch/air normals, dizzy/burn/shock, and the 74-record being-thrown table), built from *AvP*'s crouch/weapon clusters (`0x16F606`, `0x16F6C8`, `0x16FBE0`, `0x170C76`, `0x170D86`, `0x170E5A`) plus `SRC-008` / `PL04` / `PL1E` donor skeletons.

### 3. Host Chassis: Chun-Li (`04`, `PL040.Z` / `PL041.Z`)
Measured from `SRC-001` Track 1 on 2026-12-27:
- **Size & Free In-Slot Headroom:** `PL040.Z` (`0x060A2C00`) and `PL041.Z` (`0x060BFC00`) are each **`87,319` bytes** inside a `118,784`-byte (`0x1D000`) per-side slot, leaving **`31,465` bytes (~31 KB) of contiguous free SH-2 code/data space** (`0x060B8117..0x060BFBFF`).
- **Relocation Map:** Comparing `PL040.Z` vs. `PL041.Z` yields **`1,129` exact 32-bit internal pointers**, every single one differing by `+0x1D000`.
- **Dispatch Table (`PL040.Z + 0x8F14`, RAM `0x060ABB14` → `0x0600C000` / `0x0600C100`):**
  - Entry `0x060A2C00` copies 44 pointers into the per-side function table and writes projectile handlers directly into the global `shots` list:
    - `0x0600C210` → **`0x060A5AE8`** (*Kikouken* handler — replaced with *Pulse Pistol*)
    - `0x0600C254` → **`0x060A5C5C`** (*Kikoushou* handler — replaced with *Pulse Barrage / Smartgun Overdrive*)
  - Key slots in the 44-entry table:

| Offset | Address (`PL040.Z`) | Role |
| --- | --- | --- |
| `+0x04` | `Z+0x0242` | Main fighter state machine |
| `+0x10..+0x1C` | `Z+0xCB68..0xCEA8` | Hitbox / hurtbox / attack attribute tables |
| `+0x24` | `Z+0x4A18` | Throw-hold opponent offset table (6 B per pose × opponent) |
| `+0x44` | `Z+0x10BC` | Human command-input parser (replaced for `QCF`/`QCB`/`DP`) |
| `+0x6C` | `Z+0x120F4` | 24-bit cell offset table (4,448 cells in stock `PL04_CHA.BIN`) |
| `+0x70` | `Z+0x0EB44` | Frame entry base |
| `+0x90` | `Z+0x10A8` | CPU AI command routine (stock AI scaffolding kept & adapted) |

- **Kept from Chun-Li:** Planted, stout ground/air physics, triangle **wall-jump**, block/hitstun/knockdown/wakeup states, throw/being-thrown plumbing, Alpha Counter & Custom Combo hooks, Super-freeze/KO plumbing, and CPU AI scaffolding.

### 4. Approved Combat Kit — Style 2 + Custom Specials & Supers
Not a 1:1 Chun-Li clone — all moves below live cleanly inside `PLxx0.Z` / `PLxx1.Z`:

- **Normals (18 standard + 1 command normal):**
  - `LP` / `LK` (Stand, Crouch, Jump): Fast martial-arts starters.
  - `MP` / `HP` (Stand, Crouch, Jump): **Katana slashes** (standing mid-range slash, crouching low katana thrust from `02:16F6C8`, jumping diagonal slash), with crisp blade-trail sprites on dedicated effect palette rows `71`–`74`.
  - `MK` / `HK` (Stand, Crouch, Jump): Stout martial-arts kicks + *AvP* sliding sweep on `Crouch HK`.
  - **`Forward + HP` (*Quick-Draw Shot*):** Command normal firing a fast single Pulse Pistol bolt directly.
- **Specials (Crisp `QCF` / `QCB` / `DP` parser — no mash or charge gates):**
  1. ***Pulse Pistol* (`QCF + P`, replaces *Kikouken* `shots[4]` `0x060A5AE8`):** Full-screen high-velocity plasma blasts with muzzle flash (removes `0x060B1450`'s short fizzle-out range timer; `0x060B1444` velocity table replaced). `LP` = 1 fast shot, `MP` = 2-shot burst, `HP` = 3-shot rapid burst with brief holster recovery.
  2. ***Anti-Air Pulse Shot* (`DP + P`):** Upward `45°–60°` diagonal plasma shot/burst using *AvP* upward-aim frames (`0A:170D5A`–`0A:170DB2`).
  3. ***Senkuu Zan* / Katana Gale Slice (`QCB + P`, replaces *Hyakuretsukyaku*):** Forward-lunging katana slash (`LP`/`MP`/`HP` scaling distance and blade-wave hitbox).
  4. ***Ground Cyclone* (`QCB + K`, replaces *Spinning Bird Kick*):** Low-profile advancing spin/slide sweep from *AvP* with upper-body projectile-invulnerable hurtbox to duck high fireballs; knockdown on hit.
  5. ***Flying Knee / Acrobatic Dive* (`QCF + K`, replaces *Sen'enshuu*):** Forward-arcing *AvP* flying knee (`02:16FBE0`) overhead mobility tool.
- **3 Super Combos (3-Level Super Gauge):**
  1. ***Pulse Barrage / Smartgun Overdrive* (`QCF, QCF + P`, replaces *Kikoushou* `shots[21]` `0x060A5C5C`):** *MvC*-style full-screen rapid plasma/beam volley.
  2. ***Hyper Senkuu Zan* (`QCB, QCB + P`, replaces *Hazan Tenshoukyaku*):** Massive advancing + rising katana energy wave.
  3. ***13th Corps Cyber Rush* (`QCF, QCF + K`, replaces *Senretsukyaku*):** High-speed dash-in martial-arts + multi-slash katana rush ending in a point-blank pulse blast.

---

## Global Constraints & Distribution Boundary

- **Source protection:** Keep `SRC-001`, `SRC-007`, and `SRC-008` immutable in ignored `local/` paths. Track only scripts, SH-2 sources, factual metadata, and synthetic unit tests in Git.
- **Patch boundary:** Gate the builder behind `--avsp-rom PATH` (and `--linn {on,off}`, defaulting to `off` when `--avsp-rom` is omitted). When `off`, reproduce all prior release Track 1 hashes byte for byte. Public `SRC-001`-only xdelta patches must never contain bytes copied from `avsp.zip` or `mvsc.zip`.
- **Emulator discipline:** Stock Mednafen 1.32.1 first with isolated profile and `-sound.volume 0` for every unattended run. When testing audio, keep emulated sound enabled and verify saved captures offline. Record physical Saturn results separately from emulator results.
- **Tooling:** Use `./invenv.sh` for Python tooling and keep ordinary `pytest` unit tests independent of proprietary ROMs and emulator installations.

---

## Phased Task Breakdown (`LIN-001`–`LIN-010`)

### Phase 0 — Asset Census & Complete Frame Manifest

#### Task `LIN-001`: Complete `avsp` & `STAGE01` Asset Census and `PL040.Z` Frame Manifest
- **Depends on:** `SRC-001`, `SRC-007` (cataloged)
- **Changes disc?** No (read-only research experiment).
- **Files to create:** `research/experiments/EXP-NNNN/` (manifest script, contact sheets in `build/`, README).
- [ ] Decode **all** Linn Kurosawa frames in `SRC-007` (`w0 == 0x0002`, multi-part `w0 == 0x0006` + sub-part placement table, and `w0 == 0x000A` weapon frames), plus effect palettes `09`–`0F` (muzzle flashes, plasma bolts, slash arcs).
- [ ] Sweep `avsp` QSound sound bank (`avp.01`, `avp.11m`, `avp.12m`) in stock MAME 0.289 (using the `EXP-0057` queue-sweep method) to catalog Linn's voice clips, katana slashes, pulse pistol fire, explosions, and stage BGM cue(s).
- [ ] Extract and inspect Linn's official on-disc cameo sprite from `STAGE01.PAK` / `ST01.Z` for colour/proportion anchoring.
- [ ] Walk all `297` stock `PL040.Z` frames and produce a 1:1 replacement manifest mapping every required state (idle, walk, crouch, jump, wall-jump, 18 normals + `F+HP`, 5 specials, 3 supers, blocks, hitstun, dizzy, knockdown, wakeup, throw/74-pose being-thrown) to either an `avsp` source frame, an `avsp` edit, or a gap-fill donor (`SRC-008` / `PL04` / `PL1E`).
- [ ] **Gate:** Every required `PL040.Z` state has an assigned source and byte budget in the manifest; zero unmapped states.

---

### Phase 1 — Chassis Tooling & Falsifiable Combat Proof

#### Task `LIN-002`: `PL040.Z` / `PL041.Z` Disassembly & Relocatable Overlay Builder
- **Depends on:** `LIN-001`
- **Changes disc?** No.
- **Files to create:** `linn_overlay.py` + synthetic unit tests under `tests/unit/`.
- [ ] Disassemble all 44 dispatch entries of `PL040.Z` (`+0x8F14`), specifically mapping `+0x04` (state machine), `+0x10..+0x1C` (hit/hurt/attack boxes), `+0x24` (throw-hold table), `+0x44` (human command parser), `+0x90` (CPU routine), `shots[4]` (`0x060A5AE8`), and `shots[21]` (`0x060A5C5C`).
- [ ] Build a reproducible `PLxx0.Z` / `PLxx1.Z` emitter using the exact `1,129`-entry `+0x1D000` relocation map (verified against stock `PL040.Z` / `PL041.Z` round-trip byte identity).
- [ ] Add synthetic `pytest` unit tests covering relocation, frame-entry repointing, and bounds checking against the `0x1D000` slot limit (`31,465` B free tail).
- [ ] **Gate:** Unmodified round-trip reproduces stock `PL040.Z` and `PL041.Z` byte for byte; synthetic SH-2 tail-append test passes.

#### Task `LIN-003`: 4 MiB Sub-ID Combat Gate (`04` + `slot+0x11F = 2`)
- **Depends on:** `LIN-002`
- **Changes disc?** Prototype build option only (no ID `22` or UI redesign yet).
- [ ] Implement Option A2 (`1.125×` + `#101018` 1 px outline) encoder using `EXP-0049/cha_codec.py` to pack a minimal prototype `CHA.BIN` staged in cached 4 MiB RAM (`0x02401000+`, gated on `0x24FFFFFF == 0x5C`).
- [ ] Hook fighter load when Chun-Li `04` has temporary test mark `slot+0x11F == 2` to load prototype Linn `.Z` and `CHA.BIN`.
- [ ] Run matched Mednafen (`-sound.volume 0`, 4 MiB) checks on P1 and P2: idle, walk, crouch, jump, triangle wall-jump, one Katana normal, one full-screen *Pulse Pistol* shot (`shots[4]` prototype with extended lifetime), taking hits, and being thrown.
- [ ] Verify clean refusal/fallback on no cart and 1 MiB.
- [ ] **Gate (Go/No-Go before ID `22` & UI work):** Zero SH-2 exceptions, zero VDP1 corruption, solid 60 fps pacing, full-screen projectile travels end-to-end and hits, and stock Chun-Li (`+0x11F == 0`) matches control runs.

---

### Phase 2 — Full Style-2 Moveset & Custom SH-2 Specials/Supers

#### Task `LIN-004`: Style-2 Normals, Blade Trails & `F+HP` Quick-Draw Shot
- **Depends on:** `LIN-003`
- **Target:** Complete 18 A2 normals + `Forward + HP` *Quick-Draw Shot*.
- [ ] Wire `LP`/`LK` martial-arts starters, `MP`/`HP` **Katana slashes** (including crouching low thrust `02:16F6C8` and air slash), `MK`/`HK` kicks + *AvP* slide sweep (`Crouch HK`), and `F+HP` quick-draw single shot.
- [ ] Configure dedicated effect palette rows `71`–`74` (P1) / `6C`–`6F` (P2) ([D-137](../../discoveries.md), [D-145](../../discoveries.md)) for katana slash arcs, muzzle flashes, and plasma bolts.
- [ ] Measure hitbox reach, startup/active/recovery ticks, hitstop, move duration, and game timer cadence separately in Mednafen (4 MiB) against matched controls.
- [ ] **Gate:** All 19 normals execute cleanly on P1 and P2, hit/block/whiff properly, and preserve stock game speed.

#### Task `LIN-005`: Custom `QCF`/`QCB`/`DP` Motion Parser, 5 Specials & 3 Supers
- **Depends on:** `LIN-004`
- **Tooling:** NWD SH-2 assembler (read-only) placing new code inside the `31,465`-byte free tail of `PLxx0.Z` / `PLxx1.Z`.
- [ ] Replace Chun-Li's mash/charge gates in `+0x44` (`Z+0x10BC`) with crisp `QCF`, `QCB`, `DP`, `QCF×2`, and `QCB×2` command parsers.
- [ ] Implement the 5 specials: *Pulse Pistol* (`QCF+P`, 1/2/3-shot burst), *Anti-Air Pulse Shot* (`DP+P`, `45°–60°` diagonal), *Senkuu Zan* (`QCB+P`), *Ground Cyclone* (`QCB+K`, upper-body projectile invulnerability + knockdown), and *Flying Knee* (`QCF+K`).
- [ ] Implement the 3 supers: *Pulse Barrage / Smartgun Overdrive* (`QCF,QCF+P` replacing `shots[21]`), *Hyper Senkuu Zan* (`QCB,QCB+P`), and *13th Corps Cyber Rush* (`QCF,QCF+K`).
- [ ] Verify Super-KO counter `+0xE4` arming ([D-060](../../discoveries.md)), screen dim/trail/finish restore ([D-125](../../discoveries.md)), Custom Combo compatibility, and Alpha Counter execution.
- [ ] **Gate:** Every special and super works on P1, P2, and mirror matches with 4 MiB, with no stuck stage dim, no leaked projectile slots, and clean CPU AI execution.

---

### Phase 3 — Complete Sprite Sheet & Costumes

#### Task `LIN-006`: Complete Option A2 Sprite Sheet, 74-Pose Thrown Table & 6 Palettes
- **Depends on:** `LIN-005`
- [ ] Finalize all remaining Option A2 frames (blocks, hitstun, dizzy, burn/shock, knockdown, wakeup, win/intro/taunt, Alpha Counter) with de-doubling cleanup of `1.125×` line/column artifacts and crisp 1 px `#101018` outlines.
- [ ] Build the complete **74-record being-thrown array** (matching Cammy's `0x6A98..0x6E0F`, [D-084](../../discoveries.md)) and test being thrown by stock fighters across the roster (including Ryu, Chun-Li, Zangief, Rose, Dan, Bison, and Cammy).
- [ ] Author 6 distinct costume palettes in `PLAYER.COL` (P1 `X/Y/Z/A/B/C`, including `AvP` P1 orange/steel-blue default, P2 alternate, and camo/stealth/classic nods) and confirm all effect banks remain readable in every colour.
- [ ] **Gate:** Zero missing/corrupted sprites across the entire move list and tested throws; visual sign-off contact sheet generated in `build/`.

---

### Phase 4 — Audio (Voices, Weapon SFX & Stage BGM)

#### Task `LIN-007`: `.SET` Voices/Weapon SFX & *AvP* BGM Stream (`S3F0`/`S3F1`)
- **Depends on:** `LIN-001`, `LIN-005`
- [ ] Build a `.SET` repacker ([D-127](../../discoveries.md)) mapping Linn's *AvP* QSound voice clips, katana slashes, and pulse-pistol shots into sound IDs `0x60`–`0x9F` (using 4 MiB cart streaming per `EXP-0107` if total clip bytes exceed the ~100 KB SCSP window).
- [ ] Capture Linn's *AvP* theme/stage cue via MAME 0.289, loudness-match to Saturn body (BS.1770 + `-0.1 dBFS` peak limiter per `EXP-0033`), and encode stereo 32 kHz `S3F0.MUS` / `S3F1.MUS` (intro + seamless loop seam per `EXP-0058`).
- [ ] Test audio with emulated sound enabled in Mednafen and verify offline WAV captures: cue loops cleanly across rounds/pause, SFX and voices remain intact when switching soundtracks and overlapping opponent/stage sounds.
- [ ] **Gate:** Offline capture checks match voice/SFX key-ons and loudness within `±1.0 LU` with zero clipping.

---

### Phase 5 — Dedicated Fighter ID `22`, CD Limit Expansion & 4 MiB Selection

#### Task `LIN-008`: Fighter ID `22`, CD 460-File Expansion & 4 MiB Selection UI
- **Depends on:** `LIN-006`, `LIN-007`
- [ ] Solve Gold's 460-file CD library cap (`0x060169BC`, [D-130](../../discoveries.md); Gallery builds already use 455/460) by either enlarging/repointing the directory array in `0.BIN` or packing Linn's auxiliary files into one container `.PAK` (`EXP-0111` LBA-offset loader).
- [ ] Relocate the ~25 tightly packed per-ID tables in `0.BIN` (inventoried via `EXP-0046/scan_id.py` and `EXP-0042`) into verified free RAM/Task-4 stack (`0x0600B00C..0x0600B807`, [D-105](../../discoveries.md), checking all existing `EXP-0086` allocations!) and widen the base-map mask `ID & 0x1F` (`0x06046FB4`) to accept **`22`** without disturbing mirror slots `1F`–`21`.
- [ ] Wire 4 MiB-gated selection in `SELECT.Z` and the Versus list (`0x06047B44`): add a Start-press slot (e.g. Ken's cell as a nod to her `STAGE01` cameo, or Guy's cell) and a `LINN` Versus row, dimmed/refused with a clear message when `0x24FFFFFF != 0x5C`.
- [ ] Verify Dramatic Battle compatibility (`EXP-0098` / `EXP-0115`): P1 Linn + stock partner, stock P1 + Linn partner, and Linn + Linn (with `0x02540000` voice streaming and `0x0607A5D0` throw-hold alignment).
- [ ] **Gate:** ID `22` boots cleanly across Arcade, Versus (P1/P2/mirror), Training, Survival, and Dramatic Battle with 4 MiB; cleanly refused with no cart and 1 MiB; zero regressions on IDs `00`–`21`.

---

### Phase 6 — Presentation, Arcade Story & Hardware Sign-off

#### Task `LIN-009`: Portraits, HUD Face, Arcade Course, Demos & 4-Panel Ending
- **Depends on:** `LIN-008`
- [ ] Create Bengus-style 45-colour (3 × 16-colour bank) select/VS/`CDMWUS22`/`BDMUS22` portraits, `48×33` fight HUD portrait, `LINN` nameplate tiles, and animated select mini-sprite.
- [ ] Add 16 Arcade course rows ending in Charlie and M. Bison, Rival dialogue (Ken or Chun-Li/Cammy) with 5-record `BDMUS22.PAK` (`EXP-0042` / `EXP-0043`), generic Shin Akuma compatibility (`EXP-0066`), and Bison final exchange.
- [ ] Add a 4-panel `192×112` Arcade ending (`EXP-0083` format, credits/ranking return to title) and keep stock fighters' endings byte-identical.
- [ ] **Gate:** Full P1 and P2 Arcade clears reach ending, credits, ranking, and title in Mednafen (4 MiB) with zero exceptions.

#### Task `LIN-010`: Combined Build Integration, Regression Matrix & Physical Saturn Gate
- **Depends on:** `LIN-009`
- [ ] Wire `--avsp-rom PATH` and `--linn {on,off}` cleanly into `research/experiments/EXP-0027/build_combined.py` with ownership conflict checks (when `off`, reproduces prior release Track 1 hash byte for byte).
- [ ] Run full automated regression matrix in Mednafen:
  - **No cart & 1 MiB:** Linn cleanly refused; Gen Music, Cammy, Zangief/Rose controls unchanged.
  - **4 MiB:** Arcade clear (with rival, Shin Akuma, continue), Versus P1/P2/mirror, Training (all 19 normals, 5 specials, 3 supers), Survival, Dramatic Battle, Gallery coexistence, and audio captures.
- [ ] Prepare Satiator + 4 MiB Action Replay physical Saturn test disc and checklist for Colin; record emulator vs. physical Saturn results separately.
- [ ] **Gate:** All Mednafen checks pass, unit suite green, and physical Saturn check sheet completed and logged.

---

## Key Risks & Mitigations

| Risk | Mitigation |
| --- | --- |
| `0.BIN` Task-4 stack (`0x0600B00C..0x0600B807`) already holds `EXP-0086` code (768 B + 160 B buffer) | Measure exact remaining bytes in `LIN-008` and place relocated ID tables in the unused remainder, a grown `SELECT.Z`/`0.BIN` cave, or cached cart RAM (`0x02400000+`) only for non-hot tables (per [D-113](../../discoveries.md)). |
| 460-file CD table limit nearly full (455/460 with Gallery) | Containerize Linn's packs into 1–2 files (`LINN.PAK` via `EXP-0111` LBA-offset trick) or widen the `0x060169BC` table in `LIN-008`. |
| `1.125×` nearest-neighbor doubling on faces/armor lines | Deterministic heuristic pass + targeted hand cleanup on key poses (idle, crouch normals, victory, portraits) in `LIN-006`. |
| 4 MiB cart bus speed penalty for hot SH-2 code | Keep `PLxx0.Z` / `PLxx1.Z` in **Work RAM-H** (`0x060A2C00` / `0x060BFC00`, 31.4 KB free in-slot!), not cart RAM, so frame pacing stays locked at 60 fps ([D-113](../../discoveries.md)). |
| Physical Saturn VDP1 command limit / SCSP voice streaming under heavy multi-shot supers | Cap active simultaneous plasma bolts & trail parts; measure peak VDP1 commands in `LIN-005` (`< 1,025`) and verify on real Saturn in `LIN-010`. |
| Copyrighted `avsp.zip` / `mvsc.zip` bytes | Strict build-time ingestion (`--avsp-rom PATH`); zero ROM bytes or extracted assets in Git or public xdelta patches. |
