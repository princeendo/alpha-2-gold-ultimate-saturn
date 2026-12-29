# Lt. Linn Kurosawa (4 MiB) — Codified Technical Specification & Master Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan phase-by-phase and task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking. Execute one bounded reverse-engineering experiment (`IN_PROGRESS`) at a time per [AGENTS.md](../../../AGENTS.md).
>
> **Ready to execute next:** [LIN-001 (`EXP-0127`) execution plan](2026-12-27-linn-001-asset-census.md).

**Goal:** Add **Lt. Linn Kurosawa** (from CPS-2 *Alien vs. Predator*, `SRC-007`) as a playable, full-featured 4 MiB Expansion RAM fighter in Sega Saturn *Street Fighter Alpha 2 Gold* (`SRC-001`), built on **Chun-Li (`04`)**'s fighter overlay chassis (`PL040.Z` / `PL041.Z`) with **Option A2** (`1.125×` *AvP* + 1 px dark outline + de-doubling cleanup) sprites, a custom **Style 2** Katana + *AvP*/*MvC* Pulse Pistol moveset (not a 1:1 Chun-Li clone), QSound voices/SFX, *AvP* BGM, dedicated fighter ID `22`, Arcade story/ending, and Dramatic Battle support.

**Architecture:** Reuses proven Saturn engine patterns from Cammy (`CAM-001`–`CAM-041`), 4 MiB Expansion RAM staging (`EXP-0017`–`EXP-0019`), Gallery containerization (`EXP-0111`), and Dramatic Battle (`EXP-0088`–`EXP-0121`). A new Python/SH-2 builder ingests the user-supplied `avsp.zip` (`SRC-007`) at build time via `--avsp-rom PATH` (like `--cammy-wav` and `--gallery`), keeping zero copyrighted *AvP*/*MvC* bytes in Git or in `SRC-001`-only public xdelta patches. Combat mechanics are proven first on a temporary sub-mark (`04` + `slot+0x11F = 2`) before packing `LINN.PAK` for the 460-file CD cap and relocating the ~25 per-ID tables for dedicated fighter ID `22`.

**Tech Stack:** Python 3 via `./invenv.sh` (pure stdlib `struct`, `zlib`, `wave`, `zipfile`, `json`, `csv` for asset/manifest tooling — no `PIL`/`numpy` dependency in `.venv`), pytest, Night Warriors Deluxe SH-2 assembler/disassembler (`../night_warriors_deluxe/tools/sh2`, read-only), `cha_codec.py` / `frame_set.py` (`EXP-0049`), MAME 0.289 (optional for offline *AvP* BGM recording in `LIN-007`), Mednafen 1.32.1 (`-sound.volume 0` for unattended runs), `EXP-0027/build_combined.py`.

**Spec & Starting Evidence:**
- Task ledger: `LIN-001`..`LIN-010` in [TASKS.md](../../../TASKS.md)
- Next turn-key plan: [2026-12-27-linn-001-asset-census.md](2026-12-27-linn-001-asset-census.md) (`EXP-0127`)
- Source catalog: `SRC-007` (`avsp.zip`, [avsp_roms.tsv](../../../references/avsp_roms.tsv)) and `SRC-008` (`mvsc.zip`, [mvsc_roms.tsv](../../../references/mvsc_roms.tsv)) in [references/README.md](../../../references/README.md)
- Key discoveries: [D-022](../../discoveries.md) (cached 4 MiB cart `0x02401000+`), [D-060](../../discoveries.md) (super-KO counter `+0xE4`), [D-062](../../discoveries.md) / [EXP-0046](../../../research/experiments/EXP-0046/README.md) (per-ID tables & `00`–`21` ID occupancy), [D-068](../../discoveries.md) (multi-bank overlay parts), [D-105](../../discoveries.md) (Task-4 stack `0x0600B00C..0x0600B807`), [D-107](../../discoveries.md) (`+0x1D000` P1/P2 `.Z` relocations), [D-113](../../discoveries.md) (cartridge bus speed penalty for hot code), [D-114](../../discoveries.md) (CPU scripts), [D-116](../../discoveries.md) (4 MiB gate `0x24FFFFFF == 0x5C`), [D-119](../../discoveries.md) (round setup `0x0607616E` & 4 object lists), [D-125](../../discoveries.md) (super start/finish restore), [D-127](../../discoveries.md) (`.SET` format), [D-130](../../discoveries.md) (460-file CD cap), [D-137](../../discoveries.md) / [D-139](../../discoveries.md) / [D-145](../../discoveries.md) (5 colour banks per fighter & KO cry `0x63`), [EXP-0121](../../../research/experiments/EXP-0121/README.md) (throw-hold table `+0x24`).

---

## Locked Design Rulings (Colin, 2026-12-27)

1. **Hardware gate:** **4 MiB Expansion RAM required** (`0x24FFFFFF == 0x5C`, [D-116](../../discoveries.md)). Cleanly dimmed/refused with 1 MiB or no cart (matching Dramatic Battle `EXP-0093`). No expansion-RAM writes occur without a verified 4 MiB cart.
2. **Visual target:** **Option A2** (`1.125×` *AvP* + 1 px `#101018` dark outer outline + de-doubling cleanup + ~50 gap-fill frames). `SRC-008` (`mvsc.zip`) has **no official Linn Kurosawa sprite** and is strictly a pose/effect donor reference alongside on-disc fighters (`PL04`, `PL1E`, `PL06`, `PL0E`, `PL07`).
3. **Host chassis:** **Chun-Li (`04`, `PL040.Z` / `PL041.Z`)**, preserving her planted, stout, responsive ground/air physics, triangle wall-jump, core defensive/hit/knockdown/throw plumbing, Alpha Counter / Custom Combo / Super-freeze hooks, and CPU AI scaffolding.
4. **Combat kit:** **Style 2** — martial-arts `LP`/`LK`/`MK`/`HK`, **Katana slashes** on `MP`/`HP` (standing, crouching, jumping), *AvP* sliding sweep on `Crouch HK`, command normal **`Forward + HP` (*Quick-Draw Shot*)**, 5 crisp `QCF`/`QCB`/`DP` specials (no mash or charge gates), and 3 custom Super Combos.
5. **Distribution boundary:** Build-time ingestion via `--avsp-rom PATH` (and `--linn {on,off}`, defaulting to `off` when `--avsp-rom` is omitted). When `off`, prior release Track 1 hashes reproduce byte for byte. Zero copyrighted `avsp`/`mvsc` bytes are ever committed to Git or placed in `SRC-001`-only public xdelta patches.

---

## 1. Collision-Free Work RAM & 4 MiB Cartridge Memory Map

Verified against existing allocations in `EXP-0017`, `EXP-0018`, `EXP-0093`, `EXP-0098`, `EXP-0107`, and `EXP-0115` (cached cartridge alias `0x02400000..0x027FFFFF`; probe byte `0x24FFFFFF == 0x5C`).

### Work RAM-H (`0x06000000..0x060FFFFF` — Hot Code Stays Here)

| Range | Size | Owner / Purpose |
| --- | ---: | --- |
| `0x0600B00C..0x0600B807` | 2,044 B | Unused Task-4 stack ([D-105](../../discoveries.md)); `EXP-0086` already holds 768 B code + 160 B buffer here — measure remaining bytes in `LIN-008` |
| `0x060A2C00..0x060BFBFF` | `0x1D000` (118,784 B) | **P1 overlay `PL220.Z`** (`PL040.Z` base is `87,319` B → **`31,465` B free contiguous SH-2 tail** at `0x060B8117..0x060BFBFF`) |
| `0x060BFC00..0x060DCBFF` | `0x1D000` (118,784 B) | **P2 overlay `PL221.Z`** (identical size; every internal 32-bit pointer `+0x1D000`) |

> Hot per-frame SH-2 fighter code must stay in Work RAM-H, never in cartridge RAM, to avoid the bus-speed slowdown measured in [D-113](../../discoveries.md).

### 4 MiB Expansion RAM (`0x02400000..0x027FFFFF`, Cached Alias)

| Range | Size | Owner / Purpose | Status |
| --- | ---: | --- | --- |
| `0x02401000..0x0247FFFF` | ~508 KiB | Zangief/Rose 4 MiB P2 archive (`EXP-0018`, `419,803` B) | Reserved (untouched) |
| `0x02480000..0x0249FFFF` | 128 KiB | Dramatic Battle P3 relocated `.Z` (`EXP-0093`/`0098`) | Reserved (untouched) |
| `0x024A0000..0x0253FFFF` | 640 KiB | Dramatic Battle P3 `CHA.BIN` (`EXP-0098`) | Reserved (untouched) |
| `0x02540000..0x0255FFFF` | 128 KiB | Dramatic Battle P3 `.SET` voice streaming (`EXP-0107`) | Reserved (untouched) |
| `0x02560000..0x025AFFFF` | 320 KiB | Dramatic Battle runtime code, colours (`0x02570000`), work (`0x025A0000`) | Reserved (untouched) |
| **`0x02600000..0x026FFFFF`** | **1,024 KiB** | **Linn `PL22_CHA.BIN` 4bpp LZ cell archive** (>10,000 16×16 cells; shared in mirror; leaves Work RAM-L `0x00200000`/`0x00290B10` free for any stock opponent) | **Linn arena** |
| **`0x02700000..0x0277FFFF`** | **512 KiB** | Extended weapon/projectile/overlay cells & reserve staging (also supports Linn + two fighters in Dramatic Battle) | **Linn arena** |
| **`0x02780000..0x027BFFFF`** | **256 KiB** | *AvP* QSound PCM voice/weapon sample staging (`EXP-0107`-style streaming if clips exceed ~100 KiB SCSP window) | **Linn arena** |
| **`0x027C0000..0x027FFFFF`** | **256 KiB** | Cold/non-hot lookup metadata staging | **Linn arena** |

---

## 2. Chun-Li `PL040.Z` / `PL041.Z` Chassis Contract

Verified from `SRC-001` Track 1 disassembly on 2026-12-27:
- **Overlay size:** `87,319` bytes (`0x15517`), leaving **`31,465` bytes** (`0x7AE9`) free inside the `0x1D000`-byte slot.
- **Relocation invariant:** Exactly **`1,129` 32-bit aligned internal pointers** differ by `+0x1D000` (`118,784`) between `PL040.Z` (`0x060A2C00`) and `PL041.Z` (`0x060BFC00`). Dramatic Battle (`EXP-0098`) uses this exact pair diff to relocate a third copy to `0x02480000`.
- **Entry & table copy (`0x060A2C00`):** Copies **44 pointers** from `PL040.Z + 0x8F14` (`0x060ABB14`) into `0x0600C000` (P1) or `0x0600C100` (P2), writes `+0xA4`/`+0xA8`/`+0xAC` side slots (`0x0600C0A4`/`C0A8`/`C0AC` or `C1A4`/`C1A8`/`C1AC`), and registers two projectile handlers directly in the global `shots` list (`0x060A2CF0..0x060A2CFA`):
  - `*(0x0600C210)` (`shots[4]`) = **`0x060A5AE8`** (`Z+0x02EE8`, *Kikouken* → *Pulse Pistol* / *Anti-Air Pulse Shot*)
  - `*(0x0600C254)` (`shots[21]`) = **`0x060A5C5C`** (`Z+0x0305C`, *Kikoushou* → *Pulse Barrage / Smartgun Overdrive*)

### Verified 44-Entry Dispatch Table (`PL040.Z + 0x8F14`, Base `0x060A2C00`)

| Offset | Address | `Z+offset` | Known Role / Notes |
| --- | --- | --- | --- |
| `+0x00` | `0x060A2C00` | `Z+0x00000` | Round init & dispatch-table installer |
| `+0x04` | `0x060A2E42` | `Z+0x00242` | Main fighter state machine |
| `+0x08` | `0x060A3120` | `Z+0x00520` | Fighter sub-update / air or special hook (see `EXP-0128`) |
| `+0x0C` | `0x060A2D7A` | `Z+0x0017A` | State helper (see `EXP-0128`) |
| `+0x10` | `0x060AF768` | `Z+0x0CB68` | Animation table: basic, 64 (`EXP-0127`) |
| `+0x14` | `0x060AF868` | `Z+0x0CC68` | Animation table: attacks, 96 |
| `+0x18` | `0x060AF9E8` | `Z+0x0CDE8` | Animation table: hurt, 48 |
| `+0x1C` | `0x060AFAA8` | `Z+0x0CEA8` | Animation table: hurt, second case, 48 |
| `+0x20` | `0x060A7484` | `Z+0x04884` | Shared handler / stub |
| `+0x24` | `0x060A7618` | `Z+0x04A18` | **Throw-hold opponent offset table** (6 B per pose × opponent, [EXP-0121](../../../research/experiments/EXP-0121/README.md)) |
| `+0x28` | `0x060A2D58` | `Z+0x00158` | State check helper |
| `+0x2C` | `0x060A77C0` | `Z+0x04BC0` | Fighter routine (see `EXP-0128`) |
| `+0x30` | `0x060A7698` | `Z+0x04A98` | Fighter routine (see `EXP-0128`) |
| `+0x34` | `0x060A76D0` | `Z+0x04AD0` | Fighter routine (see `EXP-0128`) |
| `+0x38` | `0x060AFB68` | `Z+0x0CF68` | Data table (see `EXP-0128`) |
| `+0x3C` | `0x060A5096` | `Z+0x02496` | Fighter routine (see `EXP-0128`) |
| `+0x40` | `0x060A3424` | `Z+0x00824` | **Command recogniser**: motion rows to specials ([EXP-0128](../../../research/experiments/EXP-0128/disasm_notes.md)) |
| `+0x44` | `0x060A3CBC` | `Z+0x010BC` | Runs the special chosen at `+0x152` ([EXP-0128](../../../research/experiments/EXP-0128/disasm_notes.md)) |
| `+0x48` | `0x060A3CBC` | `Z+0x010BC` | Same |
| `+0x4C` | `0x060AF868` | `Z+0x0CC68` | Table pointer (alias of `+0x14`) |
| `+0x50` | `0x060A7484` | `Z+0x04884` | Shared handler / stub |
| `+0x54` | `0x060AB714` | `Z+0x08B14` | Data table |
| `+0x58` | `0x060AB7EC` | `Z+0x08BEC` | Data table |
| `+0x5C` | `0x060AB86C` | `Z+0x08C6C` | Data table |
| `+0x60` | `0x060AB914` | `Z+0x08D14` | Alternate-colour / setup table (`0x060ABA74` when mirror) |
| `+0x64` | `0x060AB734` | `Z+0x08B34` | Data table |
| `+0x68` | `0x060A7484` | `Z+0x04884` | Shared handler / stub |
| `+0x6C` | `0x060B4CF4` | `Z+0x120F4` | **24-bit cell offset table** (`4,448` cells in stock `PL04_CHA.BIN`) |
| `+0x70` | `0x060B1744` | `Z+0x0EB44` | **Frame entry base** (signed offsets from animation records) |
| `+0x74` | `0x060A9540` | `Z+0x06940` | Animation / data pointer |
| `+0x78` | `0x060A9550` | `Z+0x06950` | Animation / data pointer |
| `+0x7C` | `0x060AAEAC` | `Z+0x082AC` | Animation / data pointer |
| `+0x80` | `0x060AAE9C` | `Z+0x0829C` | Animation / data pointer |
| `+0x84` | `0x060A3C2C` | `Z+0x0102C` | Fighter routine (see `EXP-0128`) |
| `+0x88` | `0x060A5470` | `Z+0x02870` | Fighter routine (see `EXP-0128`) |
| `+0x8C` | `0x060A583C` | `Z+0x02C3C` | Fighter routine (see `EXP-0128`) |
| `+0x90` | `0x060A3CA8` | `Z+0x010A8` | Same for a CPU fighter |
| `+0x94` | `0x060A5096` | `Z+0x02496` | Alias of `+0x3C` |
| `+0x98` | `0x060A3A1C` | `Z+0x00E1C` | Fighter routine (see `EXP-0128`) |
| `+0x9C` | `0x060A3AC8` | `Z+0x00EC8` | Fighter routine (see `EXP-0128`) |
| `+0xA0` | `0x060AB7B8` | `Z+0x08BB8` | Data table |
| `+0xA4` | `0x060A2D8E` | `Z+0x0018E` | Table slot (overwritten at init `0x060A2CCA..0x060A2CEE` with `0x060A5E60` = `Z+0x03260`) |
| `+0xA8` | `0x060A2DA0` | `Z+0x001A0` | Table slot (overwritten at init with `0x060A5F7C` = `Z+0x0337C`) |
| `+0xAC` | `0x060A2DBE` | `Z+0x001BE` | Table slot (overwritten at init with `0x060AB894` = `Z+0x08C94`) |

### Verified *Kikouken* Projectile Constants (`shots[4]`, `0x060A5AE8`)

| Symbol / Role | Address | `Z+offset` | Behavior to Replace |
| --- | --- | --- | --- |
| Spawn/state jump table | `0x060B1434` | `Z+0x0E834` | Dispatch by `obj+4` |
| Frame/anim descriptor | `0x060B142C` | `Z+0x0E82C` | Written to `obj+0x6C` |
| Horizontal velocity table (3 × u32) | `0x060B1444` | `Z+0x0E844` | Replace with high-velocity *Pulse Pistol* speeds |
| Range / lifetime table (3 × u8) | `0x060B1450` | `Z+0x0E850` | Written to `obj+0x9C`; remove short fizzle-out cap for full-screen reach |
| Active update jump table | `0x060B1454` | `Z+0x0E854` | Dispatch by `obj+5` |
| Spawn offsets | `0x060A5B48`/`52`, `0x060A5B5A` | `Z+0x02F48`/`52`, `Z+0x02F5A` | `X ± 88 px`, `Y − 56 px` — retune to Linn's pistol barrel height/reach |

---

## 3. Complete Move-by-Move Combat Specification (Style 2 + Custom Kit)

### Normals (18 Standard + 1 Command Normal) & System Mechanics

| Input | Move Name | Visual / Source Anchor | Effect Row (P1 / P2) | Notes |
| --- | --- | --- | --- | --- |
| `Stand/Crouch/Jump LP` | Quick Jab / Palm | *AvP* fast brawler punches | — | Fast combo starter |
| `Stand/Crouch/Jump LK` | Snap Kick | *AvP* light kicks | — | Fast low/air starter |
| `Stand MP` | Katana Cross-Slash | *AvP* katana + slash arc | `71` / `6C` | Mid-range poke |
| `Stand HP` | Heavy Katana Cleave | *AvP* katana + wide arc | `71` / `6C` | Strong reach, cancellable |
| `Crouch MP` | Low Tactical Poke | *AvP* crouch strike | — | Fast cancelable low |
| `Crouch HP` | Low Katana Thrust | `02:16F6C8` (`62×61` → A2 `70×69`) | `71` / `6C` | Long crouching slash |
| `Jump MP` / `HP` | Air Katana Slashes | *AvP* / donor air slash | `71` / `6C` | Horizontal / downward-arcing |
| `Stand MK` / `HK` | Tactical / Roundhouse Kick | *AvP* kicks | — | Stout footsies |
| `Crouch MK` | Low Shin Kick | *AvP* crouch edit | — | Cancellable low |
| `Crouch HK` | Sliding Sweep | *AvP* slide sweep | — | Knockdown |
| `Jump MK` / `HK` | Air Kick / Heavy Dive Kick | *AvP* air kicks | — | Cross-up / air-to-air |
| **`Forward + HP`** | ***Quick-Draw Shot*** | `0A:170C76` + bolt | `72` / `6D` | **Command normal:** 1 fast full-screen *Pulse Pistol* bolt, crisp holster recovery |
| Jump at wall | Triangle Wall-Jump | Kept from `PL040.Z` + *AvP* pose | — | Matches *AvP* wall-jump |
| `F/B + MP/HP/MK/HK` close | Combat Toss / Cyber Slam | *AvP* grab + updated `+0x24` | — | Hold offsets retuned for Linn |
| Block + `B, DB, D + P/K` | Alpha Counter | Quick katana slash / shot | `71`/`72` | Uses stock meter cost |
| `HP+HK` | Custom Combo | Stock `PLAYER.Z` hook | — | Must stay compatible with weapon/bolt spawns |

### 5 Custom Specials (`QCF` / `QCB` / `DP` rows in the recogniser `Z+0x0824` — Zero Mash/Charge)

| Input | Move Name | Replaces | Behavior & Source Frames |
| --- | --- | --- | --- |
| `QCF + P` | ***Pulse Pistol*** | *Kikouken* (`shots[4]`, `0x060A5AE8`) | Full-screen plasma bolts + muzzle flash (`72`/`6D`). `LP` = 1 fast shot, `MP` = 2-shot burst, `HP` = 3-shot rapid burst + brief holster recovery (`0A:170C76` stand / `0A:170E5A` crouch ref) |
| `DP + P` | ***Anti-Air Pulse Shot*** | New branch in `shots[4]` | Upward `45°–60°` diagonal plasma shot/burst covering jump-ins (`0A:170D5A`–`0A:170DB2`) |
| `QCB + P` | ***Senkuu Zan*** (Katana Gale Slice) | *Hyakuretsukyaku* | Forward-lunging katana slash (`LP`/`MP`/`HP` scaling distance, damage & blade-wave hitbox on `71`/`6C`) |
| `QCB + K` | ***Ground Cyclone*** | *Spinning Bird Kick* | Low-profile advancing spin/slide sweep from *AvP*; upper-body projectile-invulnerable hurtbox (ducks high fireballs); knockdown on hit |
| `QCF + K` | ***Flying Knee / Acrobatic Dive*** | *Sen'enshuu* | Forward-arcing *AvP* flying knee (`02:16FBE0`) overhead/mobility tool |

### 3 Custom Super Combos (3-Level Gauge)

| Input | Move Name | Replaces | Behavior & Checks |
| --- | --- | --- | --- |
| `QCF, QCF + P` | ***Pulse Barrage / Smartgun Overdrive*** | *Kikoushou* (`shots[21]`, `0x060A5C5C`) | *MvC*-style full-screen rapid plasma/beam volley (`L1` = 6 hits, `L2` = 10 hits, `L3` = 15 hits + knockback, row `73`/`6E`) |
| `QCB, QCB + P` | ***Hyper Senkuu Zan*** | *Hazan Tenshoukyaku* | Advancing katana rush into a giant rising crescent energy wave (`L1`/`L2`/`L3` hit/height scaling) |
| `QCF, QCF + K` | ***13th Corps Cyber Rush*** | *Senretsukyaku* | High-speed dash-in melee + multi-slash katana auto-combo ending in a point-blank pulse blast |

> All 3 Supers must arm `+0xE4` on KO ([D-060](../../discoveries.md)), restore stage/CRAM after finish ([D-125](../../discoveries.md)), and keep total active VDP1 commands well below `1,025`.

---

## 4. Sprite, Palette, Audio, Container & ID `22` Specifications

### Sprite Pipeline & Mandatory Index Remap (`CPS-2` → `Saturn CHA`)
- **CPS-2 `avsp` decoding:** Concatenate byte-swapped (`b[i ^ 1]`) 68000 ROMs `avpe.03d`, `avpe.04d`, `avp.05d`, `avp.06` (`0x000000..0x1FFFFF`). Unshuffle each 512 KiB quarter of `(avp.13m, avp.15m, avp.17m, avp.19m)` and `(avp.14m, avp.16m, avp.18m, avp.20m)` via 64-bit even/odd split (`words64[0::2] + words64[1::2]`).
- **Critical transparency index remap:** CPS-2 uses **index `15` as transparent**, while Saturn `CHA` 4bpp uses **index `0` as transparent**:
  - `CPS 15` → **Saturn `0`** (transparent)
  - `CPS 0` → **Saturn `1`** (dark outline, `0x0222` → Saturn `0x8842`)
  - `CPS 1..14` → **Saturn `2..15`**
- **Option A2 processing:** `1.125×` nearest-neighbor upscale (`55×80` idle → **`62×90`** idle) → 1 px dark outer silhouette (`#101018` / Saturn index `1`) → deterministic + hand cleanup of doubled rows/columns → `EXP-0049/cha_codec.py` 4bpp LZ cell packing.
- **Empirical `avsp` P1 palette (`pal 03` at `0x100060`):**
  `0222 0fff 0feb 0eb8 0c86 0953 0631 0fa0 0f80 0e60 0b30 0bce 089b 0568 0346 0003`
  Converted to Saturn RGB555 (`0x8000 | (b5<<10) | (g5<<5) | r5`, where `c5 = round(c4 * 31 / 15)`).
- **5-row CRAM banks ([D-137](../../discoveries.md), [D-145](../../discoveries.md)):**
  - P1 `70` / P2 `6B`: Linn body
  - P1 `71` / P2 `6C`: Katana slash arcs & *Senkuu Zan* wave
  - P1 `72` / P2 `6D`: Pulse Pistol muzzle flash & plasma bolts
  - P1 `73` / P2 `6E`: *Pulse Barrage* / Smartgun overdrive beams
  - P1 `74` / P2 `6F`: Reserve / secondary combat sparks
- **6-button `PLAYER.COL` costume plan:** `X` = *AvP* P1 Orange/Steel-Blue, `A` = *AvP* P2 Cobalt/Silver, `Y` = Colonial Marine Olive/Khaki, `B` = *AvP* Crimson/Gold, `Z` = Stealth Spec-Ops Black/Cyan, `C` = `STAGE01` Cameo / Classic Tribute.

### Audio & QSound Specification
- **Offline QSound sample table (`avp.01 + 0x08000`):** 8-byte descriptors (`bank: u8, start_le: u16, loop_le: u16, end_le: u16, unity: u8`) indexing concatenated `avp.11m + avp.12m` (4 MiB, 8-bit signed PCM; `47` `0x80` boundary padding runs observed). Exact sample rate, loop semantics, and Linn cue indices are verified in `LIN-001`.
- **Saturn `.SET` mapping ([D-127](../../discoveries.md)):** Sound IDs `0x60`–`0x9F` (`0x63` = KO cry per [D-139](../../discoveries.md)). If total Linn voice/SFX PCM exceeds the ~100 KiB per-side SCSP window, stage clips in `0x02780000..0x027BFFFF` and stream using the `EXP-0107` pattern.
- **Stage/Theme BGM:** Stereo 32 kHz `S3F0.MUS` (intro) + `S3F1.MUS` (seamless loop), BS.1770 loudness-matched with `-0.1 dBFS` peak limiter (`EXP-0033` / `EXP-0058`).

### CD 460-File Limit & `LINN.PAK` Container Design
- Gold's CD library (`0x060169BC`, [D-130](../../discoveries.md)) caps total disc files at **460** (455 already used with Gallery).
- Keep Linn's ISO 9660 footprint to **≤ 4 files** (or widen `0x060169BC` if needed alongside `S3F0`/`S3F1`):
  - `PL220.Z` / `PL221.Z` (overlay pair; or packed inside `LINN.PAK`)
  - **`LINN.PAK`** — single sector-aligned (2,048 B boundary) container holding `PL22_CHA.BIN`, `PL220.SET`, `CDMWUS22.PAK`, `BDMUS22.PAK`, `ENDING22.PAK`, loaded via an LBA-offset reader modelled on `EXP-0111`.
  - Optional `S3F0.MUS` / `S3F1.MUS` (only when `--avsp-rom` BGM extraction is enabled; widen `0x060169BC` if total exceeds 460).

### Dedicated Fighter ID `22` Per-ID Table Relocation Map (`0.BIN`, `SELECT.Z`, `ENDING.Z`, `CONT.Z`)
Every table below is capped at 30–34 entries today (`00`–`21` occupied, [EXP-0046](../../../research/experiments/EXP-0046/README.md)). `LIN-008` audits all literal readers via `EXP-0046/scan_id.py` and extends/relocates them to accept **`22`** without disturbing mirror slots `1F`–`21`:
- **Overlays & graphics:** `0x06044770` (P1 `.Z`), `0x060447F8` (P2 `.Z`), `0x06044648` (CHA name), `0x06044880` (CHA size).
- **Pre-fight demo & win/loss packs:** `0x06046064` (`BDMUS`), `0x060458D8` (`BDMUS` list), `0x06045F20`/`0x06045F98`/`0x06045438`/`0x060454B0`/`0x06045EA8`/`0x06045E30` (`CDMWUS`/`CDMLUS` packs & lists).
- **Endings:** `0x060461B4`, `0x06045CB0`, `0x0604622C`, `0x0604EBF4`, `0x0604EC6C`, `0x0604EAD0` (appended table pattern already proven by `EXP-0054`/`EXP-0070`!).
- **Records & palettes:** `0x06046D70`/`0x06046DE8` (per-ID records), `0x060477FC`/`0x06047878` (select records), `0x0604F1AC` (victory palette), `0x0604EFEC` (`PLAYER.COL` offset).
- **Base map & mirror:** `0x06046FB4` (widen **`ID & 0x1F`** mask to handle `0x22`), `0x060494A9` (mirror check).
- **Arcade course & dialogue:** `0x0604B452` (stage), `0x0604B434` (beaten bit), `0x0604B472` (scene index), `0x0604B5B0` (rival), `0x0604EDF4` (box offset), `0x0604ECC0` (portrait offsets), `0x0604A3EF` (16 × 8-byte course rows).
- **Select / Continue:** `SELECT.Z` grids (`0x06082900` / `0x06082978`), Versus list (`0x06047B44`), `CONT.Z` figure palettes (`0x05C57FAC`).

---

## 5. Phased Task Breakdown (`LIN-001`–`LIN-010`)

### Phase 0 — Asset Census & Complete Frame Manifest

#### Task `LIN-001` (`EXP-0127`): Complete `avsp` & `STAGE01` Asset Census and `PL040.Z` Frame Manifest
- **Execution plan:** [2026-12-27-linn-001-asset-census.md](2026-12-27-linn-001-asset-census.md)
- **Depends on:** `SRC-001`, `SRC-007` (cataloged) · **Changes disc?** No (read-only).
- **Files:** `research/experiments/EXP-0127/{avsp_decode.py,avsp_qsound.py,stage01_cameo.py,chunli_manifest.py,manifest.tsv,README.md}` + `tests/unit/test_exp0127_*.py`.
- [ ] Decode all `w0 == 0x0002`, `w0 == 0x0006` (resolving 68000 sub-part `(dx, dy)` assembly), and `w0 == 0x000A` Linn frames + effect palettes `09`–`0F`; emit contact sheets in `build/EXP-0127/`.
- [ ] Parse `avp.01 + 0x08000` QSound descriptor table into `avp.11m + avp.12m` offline (pure Python, zero MAME requirement); export WAVs to `local/evidence/EXP-0127/qsound_wav/` and write sample inventory TSV.
- [ ] Extract Linn's `STAGE01.PAK` / `ST01.Z` yacht cameo tiles & RGB555 palette.
- [ ] Walk all `297` `PL040.Z` frames and emit tracked `manifest.tsv` mapping every state to `avsp_frame` / `avsp_edit` / `donor_gap_fill` + byte budget (`< 1,024 KiB` at `0x02600000`).
- [ ] **Gate:** Zero unmapped required states; pure-stdlib unit tests pass; no ROM/PNG/WAV tracked in Git.

### Phase 1 — Chassis Tooling & Falsifiable Combat Proof

#### Task `LIN-002` (`EXP-0128`): `PL040.Z` / `PL041.Z` Disassembly & Relocatable Overlay Builder
- **Depends on:** `LIN-001` · **Changes disc?** No.
- **Files:** `research/experiments/EXP-0128/linn_overlay.py`, `disasm_notes.md`, `tests/unit/test_exp0128_overlay.py`.
- [ ] Disassemble all remaining unmapped slots in the 44-entry table (`+0x08`, `+0x0C`, `+0x2C..+0x38`, `+0x3C`, `+0x40`, `+0x84..+0x8C`, `+0x98..+0x9C`, `+0xA4..+0xAC`), `+0x04` state machine, `+0x10..+0x1C` boxes, `+0x24` throw-hold table, `+0x44` parser, `+0x90` CPU AI, and `shots[4]` / `shots[21]`.
- [ ] Emit matched `PLxx0.Z` / `PLxx1.Z` pairs from the exact `1,129`-entry `+0x1D000` relocation map with bounds checking against `0x1D000` (`31,465` B free tail).
- [ ] **Gate:** Unmodified round-trip reproduces stock `PL040.Z` and `PL041.Z` byte for byte; synthetic SH-2 tail-append and overflow-rejection tests pass.

#### Task `LIN-003` (`EXP-0129`): 4 MiB Sub-ID Combat Gate (`04` + `slot+0x11F = 2`)
- **Depends on:** `LIN-002` · **Changes disc?** Prototype build flag only (no ID `22` or UI yet).
- [ ] Pack minimal Option A2 prototype `CHA.BIN` (using `CPS 15 → Saturn 0` remap + `EXP-0049/cha_codec.py`) staged at **`0x02600000`** (gated on `0x24FFFFFF == 0x5C`).
- [ ] Hook fighter load when Chun-Li `04` carries temporary mark `slot+0x11F == 2`.
- [ ] Run matched Mednafen (`-sound.volume 0`, 4 MiB) checks on P1 and P2: idle, walk, crouch, jump, triangle wall-jump, 1 Katana normal, 1 full-screen *Pulse Pistol* shot (`shots[4]` extended lifetime), hitstun, and being thrown. Verify clean refusal on no cart and 1 MiB.
- [ ] **Gate (Go/No-Go before ID `22` & UI work):** Zero SH-2 exceptions, zero VDP1 corruption, locked 60 fps pacing, full-screen bolt connects, stock Chun-Li (`+0x11F == 0`) matches control runs.

### Phase 2 — Full Style-2 Moveset & Custom SH-2 Specials/Supers

#### Task `LIN-004` (`EXP-0130`): Style-2 Normals, Blade Trails & `F+HP` Quick-Draw Shot
- **Depends on:** `LIN-003`
- [x] Implement all 18 Option A2 normals + `Forward + HP` *Quick-Draw Shot* (Section 3 table).
- [x] Wire effect rows `71`–`74` (P1) / `6C`–`6F` (P2) for katana trails, muzzle flashes, and bolts.
- [x] Measure hitbox reach, startup/active/recovery ticks, hitstop, move duration, and game timer cadence separately in Mednafen (4 MiB).
- [x] **Gate:** All 19 normals hit/block/whiff cleanly on P1 and P2 with stock game speed preserved.

#### Task `LIN-005` (`EXP-0131`): Custom `QCF`/`QCB`/`DP` Parser, 5 Specials & 3 Supers
- **Depends on:** `LIN-004`
- [x] Assemble custom SH-2 routines inside the `31,465` B free tail of `PLxx0.Z` / `PLxx1.Z` via NWD SH-2 assembler (read-only).
- [x] Replace the mash/charge checks of `+0x40` (`Z+0x0824`) with crisp `QCF`, `QCB`, `DP`, `QCF×2`, and `QCB×2` parsers.
- [x] Implement all 5 specials and 3 supers (Section 3 table), verifying `+0xE4` super-KO arming ([D-060](../../discoveries.md)), stage dim/restore ([D-125](../../discoveries.md)), Custom Combo/Alpha Counter compatibility, and peak VDP1 commands `< 1,025`.
- [x] **Gate:** Every special and super works on P1, P2, mirror, and CPU AI with 4 MiB; zero stuck dims or leaked projectile slots.

### Phase 3 — Complete Sprite Sheet & Costumes

#### Task `LIN-006` (`EXP-0132`): Complete Option A2 Sheet, 74-Pose Thrown Table & 6 Palettes
- **Depends on:** `LIN-005`
- [x] Complete all ~50 gap-fill frames (blocks, hitstun, dizzy, burn/shock, knockdown, wakeup, intro/win/taunt, Alpha Counter) with `1.125×` de-doubling cleanup and 1 px `#101018` outlines.
- [x] Populate full 74-record being-thrown array (matching [D-084](../../discoveries.md)) and test throws from Ryu, Chun-Li, Zangief, Rose, Dan, Bison, and Cammy.
- [x] Add all 6 `PLAYER.COL` costume palettes (Section 4) and verify weapon/effect contrast in every colour.
- [x] **Gate:** Zero missing/glitched poses across move list and tested throws; visual review contact sheet built under `build/`.

### Phase 4 — Audio (Voices, Weapon SFX & Stage BGM)

#### Task `LIN-007` (`EXP-0133`): `.SET` Voices/Weapon SFX & *AvP* BGM Stream (`S3F0`/`S3F1`)
- **Depends on:** `LIN-001`, `LIN-005`
- [x] Build `.SET` repacker ([D-127](../../discoveries.md)) mapping *AvP* QSound voices, katana slashes, and pulse-pistol SFX to IDs `0x60`–`0x9F` (using `0x02780000` cart streaming per `EXP-0107` if clips exceed ~100 KiB SCSP RAM).
- [x] Capture *AvP* theme/stage cue via MAME 0.289, BS.1770 loudness-match with `-0.1 dBFS` peak limiter (`EXP-0033`), and encode stereo 32 kHz `S3F0.MUS` / `S3F1.MUS` (`EXP-0058`).
- [x] Verify offline Mednafen captures (emulated sound enabled): seamless loop across rounds/pause, SFX and voices intact across soundtrack switches and overlaps.
- [x] **Gate:** Offline capture checks match key-ons and loudness within `±1.0 LU`, zero clipping.

### Phase 5 — Dedicated Fighter ID `22`, CD Limit Expansion & 4 MiB Selection

#### Task `LIN-008` (`EXP-0134`): Fighter ID `22`, `LINN.PAK` / CD Table Expansion & 4 MiB UI
> **Done another way (2026-12-28).** Linn has no ID of her own: she is Chun-Li `04` with the mark 2 at `+0x11F`. No per-ID table moved, and her files are `LINN.Z` and the build's, not `LINN.PAK`. She is on Ken's square. Read "ID `22`" below, and in Section 4 and `LIN-009`, as "`04` with the mark 2". See [EXP-0134](../../../research/experiments/EXP-0134/README.md).

- **Depends on:** `LIN-006`, `LIN-007`
- [x] Build `LINN.PAK` sector-aligned container (and widen `0x060169BC` if needed for `S3F0`/`S3F1` alongside Gallery).
- [x] Relocate/extend all per-ID tables listed in Section 4 (auditing Task-4 stack remainder against `EXP-0086`) and widen `ID & 0x1F` (`0x06046FB4`) to accept `22` without disturbing `1F`–`21`.
- [x] Add 4 MiB-gated selection in `SELECT.Z` (Start-press slot on Ken's cell — matching her `STAGE01` cameo — or Guy's cell) and `LINN` Versus list row (`0x06047B44`), dimmed/refused when `0x24FFFFFF != 0x5C`.
- [x] Verify Dramatic Battle (`EXP-0098`/`EXP-0115`): P1 Linn + stock partner, stock P1 + Linn partner, Linn + Linn (checking `0x02600000` vs `0x024A0000` isolation and `0x0607A5D0` throw-hold alignment).
- [x] **Gate:** ID `22` boots cleanly across Arcade, Versus (P1/P2/mirror), Training, Survival, and Dramatic Battle with 4 MiB; cleanly refused on no cart / 1 MiB; zero regressions on `00`–`21`.

### Phase 6 — Presentation, Arcade Story & Hardware Sign-off

#### Task `LIN-009` (`EXP-0135`): Portraits, HUD Face, Arcade Course, Demos & 4-Panel Ending
- **Depends on:** `LIN-008`
- **As built:** by the mark on Chun-Li, not ID `22`, so one file `LINS.Z` holds it all; the rival is Charlie ([EXP-0135](../../../research/experiments/EXP-0135/README.md)).
- [x] Build 45-colour (3 × 16-colour bank) select/VS/`CDMWUS22`/`BDMUS22` portraits, `48×33` HUD face, `LINN` nameplate tiles, and animated select mini-sprite.
- [x] Add 16 Arcade course rows ending in Charlie and M. Bison, 5-record Rival dialogue (Ken or Chun-Li/Cammy) in `BDMUS22.PAK` (`EXP-0042`/`EXP-0043`), Shin Akuma compatibility (`EXP-0066`), and Bison final exchange.
- [x] Add 4-panel `192×112` Arcade ending (`EXP-0083` format, credits/ranking return to title) keeping stock endings byte-identical.
- [x] **Gate:** Full P1 and P2 Arcade clears reach ending, credits, ranking, and title in Mednafen (4 MiB) with zero exceptions.

#### Task `LIN-010` (`EXP-0136`): Combined Build Integration, Regression Matrix & Physical Saturn Gate
- **Depends on:** `LIN-009`
- **As built:** disc and [sheet](../../../research/experiments/EXP-0136/sheet.md) are ready; the physical run is Colin's ([EXP-0136](../../../research/experiments/EXP-0136/README.md)).
- [x] Wire `--avsp-rom PATH` and `--linn {on,off}` into `research/experiments/EXP-0027/build_combined.py` with ownership conflict checks (`off` byte-identical to prior release Track 1 hash).
- [x] Run full Mednafen matrix: no cart & 1 MiB (clean refusal + stock parity); 4 MiB (Arcade clear with rival/Shin Akuma/continue, Versus P1/P2/mirror, Training full moveset, Survival, Dramatic Battle, Gallery coexistence, audio captures).
- [ ] Build Satiator + 4 MiB Action Replay physical Saturn test disc and checklist for Colin; record emulator vs. hardware results separately.
- [ ] **Gate:** Mednafen matrix green, unit tests pass, physical Saturn check sheet completed and logged.

---

## 6. Key Risks & Mitigations

| Risk | Mitigation |
| --- | --- |
| `CPS 15` vs `Saturn 0` transparency mismatch | Enforce explicit remap `15 → 0, 0 → 1, 1..14 → 2..15` in `avsp_decode.py` with unit tests. |
| `0.BIN` Task-4 stack (`0x0600B00C..0x0600B807`) shares space with `EXP-0086` | Measure remaining bytes in `LIN-008`; overflow only cold/non-hot tables to `0x027C0000` (per [D-113](../../discoveries.md)). |
| 460-file CD cap (455/460 with Gallery) | Bundle Linn assets inside single sector-aligned `LINN.PAK` (`EXP-0111` pattern) and widen `0x060169BC` if needed. |
| `1.125×` nearest-neighbor line/column doubling | Deterministic cleanup + targeted hand touch-up on idle, crouch normals, victory, and portraits in `LIN-006`. |
| Cart bus latency on hot SH-2 code | Keep `PL220.Z`/`PL221.Z` in Work RAM-H (`0x060A2C00`/`0x060BFC00`, 31.4 KiB free tail), never cart RAM. |
| Physical Saturn VDP1 command budget / SCSP streaming | Cap simultaneous plasma bolts & trail parts; measure `< 1,025` commands in `LIN-005`; validate on console in `LIN-010`. |
| Copyrighted `avsp.zip` / `mvsc.zip` bytes | Strict build-time `--avsp-rom PATH` ingestion; zero ROM/media bytes in Git or public xdelta patches. |
