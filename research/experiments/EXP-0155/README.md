# EXP-0155 — Fix four real-Saturn bugs reported on `SFA2G-DRA-033`

Task: DRA-037
Status: DONE
Confidence: CONFIRMED in Mednafen 1.32.1 (4 MiB, icache on); not yet seen on a console

## Observations and root causes

Testing `build/EXP-0153/SFA2G-DRA-033/` on a physical Saturn, Colin reported four bugs:

1. **Dramatic Battle 2P select nameplate flashed to Match 1 opponent:**
   - `SELECT.Z` table entry `0x06082E80` points to `0x060695FA` (nameplate object update). When
     `object+5 != 0`, it branches to `0x06069698`, which compares `slot+0xA2` against cached
     `object+102` and calls `0x0606979C(slot)` on mismatch.
   - Once P1 finishes the style/speed menus, `0x060231C6` writes Match 1's opponent into
     `P2+0xA2`, causing `0x060695FA` to redraw P2's nameplate as the opponent before the closing
     wipe exits.
2. **Linn's HUD portrait (and Score Ranking icon) faced away from her opponent:**
   - Stock P1 HUD face (`VDP1 0x42F68`) faces **right** and P2 (`0x43468`) is H-flipped by VDP1;
     `assets/linn_ending/hud/A.txt` (48×33) was authored facing **left**.
   - Simple mirroring put her face behind the round timer digits (`cols 33..47` on P1); mirroring
     and shifting left by `8` px places her flush left of the timer with zero occlusion (and VDP1
     mirrors P2 symmetrically). `rank_face()` was likewise facing left.
3. **Partner Cammy stayed burnt after fire when P1 was Linn:**
   - `EXP-0091/contact.py:one` wrote `0x0000` into `P1_ROW[0]` as a write-detection sentinel
     before calling `base.ONE`, copying `P1_ROW` into `KEPT`. Stock fighters have word 0 = `0x8000`
     in `PLAYER.COL` / `STORED` (`0x0609F2A2`), so when burn ended and `0x0607CFB4` restored
     `STORED` → `P1_ROW`, `same(P1_ROW, KEPT)` became false and `same(P1_ROW, STORED)` became true,
     restoring `PLAIN` → `ROW`.
   - Linn's `STORED[0]` is `0x0000`, so `KEPT == STORED`; `same(P1_ROW, KEPT)` stayed true and
     partner Cammy never unburned.
4. **Partner Cammy picked with `X` wore pink instead of her `X` blue palette:**
   - `EXP-0093/dramatic.py:paint()` hardcoded `"pink"` for Alpha Cammy partners and ignored the
     0–5 button choice saved in `pick[0]` (`partner - 2`).

## Fixes

1. **[dramatic.py](../EXP-0093/dramatic.py)** (`nameplate_guard`, `patch_select`) and
   **[build_combined.py](../EXP-0027/build_combined.py)**:
   - Added `NAMEPLATE, NAMEPLATE_AT = 0x060695FA, 0x06082E80`, `WIPE_STATE = 0x06053538`, and
     `SELECT_END = 0x0608F2C0`.
   - When `choose=True` (`"roster" in at`), appended `nameplate_guard()` to `SELECT.Z` and pointed
     `0x06082E80` at it. When `G+FLAG == 2`, `object+5 != 0`, `@(64, r4) == P2`, and
     `G+PLAYING == 1` (partner already picked), it skips `0x06069698` and runs only the
     closing-wipe timer check (`*(uint16_t*)(0x06053538+20) > 0xB0` → increment `object+4`).
   - Updated `build_combined.py` so any file from `mode.build()` that grows past its stock length
     moves into `grown` (removing it from `merged`).
2. **[screens.py](../EXP-0135/screens.py)** (`HUD_SHIFT = 8`, `face`, `rank_face`):
   - Left `assets/linn_ending/hud/A.txt` and `checksums.sha256` untouched (`verify.py` passes).
   - Mirrored each row in `face()` horizontally, shifted left by `HUD_SHIFT = 8` (zero-padding the
     right), and switched `split("\n")` to `splitlines()` (fixing 4 trailing zero bytes caught by
     the new unit test).
   - Mirrored `rank_face()` horizontally (`line[::-1][len(line) - FACE_LEFT - 32 :][:32]`, i.e.
     `rev[12:44]`) while preserving the two cut corners.
3. **[contact.py](../EXP-0091/contact.py)** (`frame`, `entry["one"]`):
   - Changed `mov #0, r0` (`0xE000`) to `mov #1, r0` (`0xE001`) so the write-detection sentinel
     `0x0001` differs from both stock `0x8000` and Linn's `0x0000`.
4. **[dramatic.py](../EXP-0093/dramatic.py)** (`extra`, `paint`, `cammy_chosen`):
   - When `partner is not None and partner >= 0x100`, read `pick[0]` (`0..5` = `X/A/Y/B/Z/C`,
     clamped to `0` if `>= 6`) and copy the matching `EXP-0086` suit from `alpha_suits` (stock `X`
     blue, stock `A` teal/green, `REGULAR[2..5]`) or `classic_suits` (`CLASSIC[0..5]`) via
     `cammy_pick_suit` (flipping `r6 ^= 1` on P1 suit collision and preserving `r6` around
     `longs(a, 3)`).
   - Updated Alpha cloak selection (`r6 & 1` chooses set 1) and Classic `BERET_ROW` writes (using
     `classic_berets[r6]`, guarded when P1 is also Classic Cammy). Placed `cammy_chosen` after
     `same_row` so `opponent_colours`'s conditional branches reach `painted`.

## Disc hashes

Built with `bash research/experiments/EXP-0129/build.sh SFA2G-DRA-037` (same flags as `EXP-0153`):

| File | Bytes | SHA-256 |
|---|---:|---|
| `build/EXP-0155/SFA2G-DRA-037/Street Fighter Collection (USA) (Disc 2) (Track 1).bin` | 519,060,528 | `e57a6ee21866e9c6be3fd307275b5b65197277c2fc3873b4ddd34a850021d61d` |
| `build/EXP-0155/SFA2G-DRA-037/Street Fighter Collection (USA) (Disc 2) (Track 2).bin` | 8,662,416 | `77f50b8433e190e1e597fa0fad99cfa15d66c67c56f1a63b161438447bcb5ae2` |
| `build/EXP-0155/SFA2G-DRA-037/Street Fighter Collection (USA) (Disc 2).cue` | 250 | `a5f0d6fd78dd1b3ea0c6089fe3620082785e496014bf8a1bf489c79919671345` |
| `--linn off` control Track 1 (removed after hashing) | — | `a790f39320c011da47edfa24b983816c98b695928efbb616bcd2c5752e6aa95c` |

Key relocated/added files: `DRAMA.Z` `31,372` B (`a271d886…06ea`), `SELECT.Z` `154,436` B
(`5423d9c8…de3d`).

## Verification

Unit & static checks:
- `pytest`: 1,363 passed in 10.21s (added `test_nameplate_guard_freezes_p2_name_after_partner_pick`,
  `test_chosen_partner_cammy_uses_picked_colour`, parametrized
  `test_a_repaint_of_the_partner_lasts_until_it_is_undone` over `0x9333`/`0x8000`/`0x0000`, and
  added `test_hud_face_faces_right_and_clears_timer`).
- `ruff check`, `ruff format --check` (644 files), `mypy` (101 files), and
  `assets/linn_ending/verify.py` all pass.

Mednafen 1.32.1 (4 MiB, icache on, `-sound.volume 0`, isolated profiles) via
[verify_dra037.py](verify_dra037.py):

| Mode | Result |
|---|---|
| `linn-alpha-x` | Select: `P2+0xA2=06` (Sodom), `PLAYING=1`, 2P nameplate stayed **`CAMMY`** (`partner-picked.png`, `after-opponent-set.png`). Start: suit `fb0ce28cca08b184a100815e` (`X` blue), Linn HUD face right flush left of timer `98` (`start.png`). Burn proof: `p1_row[0]=0001`, `stored[0]=0000`, `bp write` log on `0x06053FCC` confirmed frame `3788` painted `801f801f…` and frame `3789` automatically restored `PLAIN` (`b20c8842…`, suit `fb0ce28cca08b184a100815e`). In the halt-at-`0x060A108C` capture, `burned suit=801f801f801f801f801f801f` (pre-VBlank shadow RAM; pixels unchanged until VBlank) and `unburned suit=fb0ce28cca08b184a100815e`. The 6 logged events in that run were the script's own `bpmode halt` breakpoints (`0607609E`/`060A1062`), not CPU faults (`06036EB4-06036ED3`). |
| `linn-alpha-a` | Suit `bbd29b0e9a8a9206894280de` (Alpha `A` green), 0 exceptions (`start.png`). |
| `linn-classic-x` | Suit `c735b2b1a22c91888108815e`, beret `801f801a80158010800a` (Classic green + red beret), 0 exceptions (`start.png`). |
| `linn-classic-a` | Suit `ffffef79deaed5cea8c6d5dd`, beret `d5ddc998b934acef9ca9` (Classic white + pink beret), 0 exceptions (`start.png`). |
| `versus-linn` | Both P1 and P2 picked Linn row 19 (`(4, 2)`), HUD shows P1 facing right and P2 facing left symmetrically across timer `97` with zero occlusion, 0 exceptions (`versus-linn-hud.png`). |

All PNGs are listed in [evidence.tsv](evidence.tsv) and were visually inspected.

## Not covered

- Physical Saturn check (joins `LIN-010`).

## Reproduction

```bash
export QA=EXP-0155; . local/session-tools/linn/env.sh; mkdir -p build/$QA $E
bash research/experiments/EXP-0129/build.sh SFA2G-DRA-037 \
    --linn-wav local/evidence/EXP-0133/cue-a/run.wav \
    --linn-ending-wav assets/linn_ending/music/across_the_gate.wav
newmenu SFA2G-DRA-037
for m in linn-alpha-x linn-alpha-a linn-classic-x linn-classic-a versus-linn; do
    begin SFA2G-DRA-037 r-$m && cp $E/menu-SFA2G-DRA-037/menu.mc0 $E/r-$m/
    ./invenv.sh python research/experiments/EXP-0155/verify_dra037.py $m $E/r-$m
    stop r-$m
done
```
