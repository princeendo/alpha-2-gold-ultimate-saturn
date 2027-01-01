# EXP-0157 — Full Dramatic Survival integration (`DRA-033` Step 3)

**Status:** DONE (Mednafen 1.32.1, `icache` on, `-sound.volume 0`; not tested on a physical Saturn).

## Goal

Integrate Dramatic Survival (`G+0x33 = 2`) into the default combined build (`build_combined.py`)
with:

1. A Mode Select `SURVIVAL MODE` submenu (`CLASSIC` / `DRAMATIC`, 4 MiB cartridge only) loaded
   from the new cart module `SURV.Z` at `0x02580000` (keeping `CAVE` usage under `SURV_STATE`).
2. Partner selection via `EXP-0143` keeping Survival's roster restrictions and freezing P2's
   nameplate on the chosen partner.
3. Exact chosen-palette preservation for both partner fights (`paint()`) and P1 KO handoff
   (`surv_art` calling `LOAD_PALETTE = 0x0601664C`).
4. Separate life carry-over, stock Survival recovery (`0x06023128`), Pad 2 solo handoff
   persistence, 18-opponent course boundary / All Clear exit, Classic Survival record isolation
   (`0x06046300..0x06046500`), and fallback to Classic Survival with no cart or 1 MiB RAM.

## Changes

- **`research/experiments/EXP-0093/dramatic.py`**:
  - Moved `choosing()` + `nameplate_guard` from `0.BIN`'s `CAVE` into `select_hooks()` inside
    `SELECT.Z`, leaving `SURV_STATE` at `0x0600B758` (12 B at tail of `CAVE`).
  - Added 4 MiB-only module `SURV.Z` (`SURV_CODE = 0x02580000`, `SURV_MAGIC = 0x53555256`,
    6-slot jump table `SURV_SLOTS`: `move`, `action`, `art`, `rank`, `stage`, `pad2`), loaded
    once at Mode Select `print` when `CARTRIDGE == FOUR_MIB`.
  - Fixed `picked` `rest[7]` child leak (matches stock `0x060682C0`, null-guarded): marks
    `*(CURSOR_2+60)` (`rest[7]->act = 2`) before freeing P2's cursor in both Dramatic Battle
    and Dramatic Survival.
  - Added `SELECT.Z` Survival 1P-only spawner hook (`0x060664FC`/`0x0606686C` → `0x060678DE`
    for `G+0x33 == 2`, `0x06067C60` for `1`) and three `shlr r1; bf` patches (`0x06067F4C`,
    `0x06069634`, `0x06069B38`) keeping P2's cursor, nameplate, and portrait alive in Dramatic
    Survival.
  - Added `LOAD_PALETTE = 0x0601664C` call in `surv_art` on handoff so promoted P1 reloads the
    partner's `PLAYER.COL` palette and HUD portrait.
  - Updated `paint()` for non-Cammy chosen partners (`partner >= 0x100`) to honour `pick[3]`
    (`COLOUR = 0xCC`, bit 0) while keeping `P1_ROW` collision avoidance (saving `r0` on the
    stack around `call("same_row")` because `call()` clobbers `r3`).
  - Added `SETUP_PAD_LITERAL, SETUP_PAD_STOCK = 0x0607647C, 0x0607BCEC` and `surv_pad2`:
    `surv_stage` (`ss_solo`) arms `0x0607647C → SURV_SLOTS["pad2"]` when `pad2_solo == 1`;
    `surv_pad2` writes `P1+2 = 1`, stays armed across `P2`'s `SETUP` call, and restores stock
    `0x0607BCEC` on `P1`'s `SETUP` call (or any non-Dramatic-Survival call).
- **`research/experiments/EXP-0027/build_combined.py`**: enables `extras["survival"] = True`
  and injects `SURV.Z` into the ISO using the 6-char template `"CONT.Z;1"`.
- **`tests/unit/test_exp0093_dramatic.py`**, **`tests/unit/test_exp0156_survival_proto.py`**,
  **`tests/unit/test_exp0157_dramatic_survival.py`**: unit coverage for `SURV.Z` loading,
  submenu lifecycle, `surv_action`, `surv_art` + `LOAD_PALETTE`, `surv_rank`, `surv_stage` +
  `surv_pad2`, `picked` `rest[7]` child mark, and non-Cammy chosen-partner colour/collision.
- **`research/experiments/EXP-0157/verify_dramatic_survival.py`**: Mednafen driver covering
  `no4mb`, `submenu` + `classic-regression`, `mixed` (Legs A–F), `mirror`, and `drama`.

## Integration Bugs Resolved

1. **`picked` `rest[7]` leak (`main (1, 1, 6, 2)` VDP1 bucket loop):** P2's cursor freed via
   `cursor->state = 2` without marking `*(cursor+60)->act = 2` (stock `0x060682C0`). In
   Dramatic Survival, `0xA5` (Venezuela stage banner) reused P2's cursor slot, causing the
   leaked `rest[7]` object to emit 0 sprites inside `pri=1`, steal bucket `12`'s tail command,
   and form a 75-step VDP1 infinite loop. Fixed directly in `picked` for both Dramatic Battle
   and Dramatic Survival.
2. **Chosen-partner & handoff palette mismatch:** `paint()` ignored `pick[3]` for non-Cammy
   partners (showing Chun-Li blue instead of green/red `A`), and `surv_art` did not call
   `LOAD_PALETTE = 0x0601664C` after updating `P1` fields on handoff (leaving stale palette
   bytes in VDP2 VRAM). Fixed both so `select-locked.png`, `mixed-fight1.png`,
   `mixed-fight2.png`, and `mixed-handoff.png` (plus the timer portrait) all match.
3. **Pad 2 solo handoff cleared by `PLAYER.Z` `SETUP`:** `0x06076392` clears `P1+2 = 0` after
   `LOAD_STAGE`, and `SETUP` invokes `0x0607647C` twice on the same frame (`P2` first, then
   `P1`, proven via `task-2261` watchpoints). Fixed by arming `surv_pad2` on `0x0607647C`,
   keeping it armed across `P2`'s call, and restoring `0x0607BCEC` on `P1`'s call.

## Disc Hashes

| Build | Track 1 Bytes | Track 1 SHA-256 |
|---|---:|---|
| `build/EXP-0157/default` | `519,062,880` | `f66e8e36eca49ab140f8b72b93a076a6a96f35b8ce1c836cf5363936cb0aea99` |
| `build/EXP-0157/linn-off` | `492,341,808` | `4923fed18790ade9dcb387454d27de6cd63ac789a080091d57afa0cded6c1440` |

## Live Mednafen Results (`build/EXP-0157/default`, `icache` on, `-sound.volume 0`)

| Cart | Leg | Key output | Result |
|---|---|---|---|
| `extram4` | `submenu` | `open=(1, 0, 0) down=(1, 1, 0) cancel=(0, 0, 0)` | PASS |
| `extram4` | `classic-regression` | `p1=0x0 playing=0`, `record_diffs=42` | PASS (`0` exc) |
| `extram4` | `mixed` (Fight 1) | `pick=[1, 0, 4, 1] PLAYING=1`, `ids=['0x0', '0x1', '0x4']`, `stage=0x13`, `locked_snapped=True`, `CHUN_A_GREEN` in `PARTNER_ROW` | PASS (`0` exc) |
| `extram4` | `mixed` Leg A (both survive) | `ids=(0, 3, 4) total=55 p1=40->95(f4=95) third=70->125 meter=144` | PASS (`0` exc) |
| `extram4` | `mixed` Leg B (P1 KO handoff) | `meta=(4, 0, 1, 1, 0) pick=[1, 0, 4, 1] x=(560,560,615)`, `CHUN_A_GREEN` in `P1_ROW` (`0x06054A0C`) | PASS (`0` exc) |
| `extram4` | `mixed` Leg C (timeout win) | `match=1` | PASS (`0` exc) |
| `extram4` | `mixed` Leg D (loss record isolation) | `end_main=(2, 1, 0, 0) record_diffs=0` | PASS (`0` exc) |
| `extram4` | `mixed` Leg E (18-fight boundary) | `match=17 ids=(0, 2, 4) last_opp=2`, then `end_main=(2, 1, 0, 0) record_diffs=0` | PASS (`0` exc) |
| `extram4` | `mixed` Leg F (Pad 2 solo handoff) | `p1_id=0x4 p1_pad=1` | PASS (`0` exc) |
| `extram4` | `mirror` | `ids=(0, 1, 0)` | PASS (`0` exc) |
| `extram4` | `drama` regression | `ids=(0, 6, 30)` | PASS (`0` exc) |
| `none` | `no4mb` | `G+0x33=1 sub=(0, 0, 0)` | PASS (`0` exc) |
| `extram1` | `no4mb` | `G+0x33=1 sub=(0, 0, 0)` | PASS (`0` exc) |

## Visual Inspection

All 10 fresh PNGs in `local/evidence/EXP-0157/cart-4mb/` were inspected via `read_file`
([evidence.tsv](evidence.tsv)):

- `submenu-classic.png` / `submenu-dramatic.png` / `submenu-cancel.png`: crisp `SURVIVAL MODE`
  submenu highlight toggle and full 9-row Mode Select restore on cancel.
- `select-partner.png`: crisp `"PICK PARTNER"`, 1P/2P Ryu, Survival roster intact.
- `select-locked.png`: `SURVIVAL MODE`, P2 `CHUN-LI` nameplate frozen after opponent overwrite,
  Chun-Li in green/red `A` costume.
- `mixed-fight1.png` / `mixed-fight2.png`: `CHUN-LI RYU` vs `KEN`/`CHARLIE`, `1st`/`2nd`,
  `LEVEL 3 MAX` meter carried over, partner Chun-Li in green/red `A` costume.
- `mixed-handoff.png`: solo `CHUN-LI` promoted to P1 (`2nd`, `152700`, `SURVIVAL`) wearing the
  exact matching green/red `A` costume and green/red HUD timer portrait.
- `mirror-fight1.png`: `RYU RYU` vs `KEN` (`1st`, `0`, `SURVIVAL`); partner Ryu overlaps P1 Ryu
  at frame 5 spawn, so distinct-palette collision avoidance is covered by unit test
  `test_chosen_partner_non_cammy_uses_picked_colour_and_avoids_p1`.
- `dra-regression.png`: Dramatic Battle `CAMMY RYU` vs `SODOM` with Cammy in her `X` blue
  costume behind Ryu.

## Not Covered

- Physical Saturn check (joins `LIN-010`).

## Reproduction

```bash
export QA=EXP-0157; . local/session-tools/linn/env.sh
rm -rf build/$QA/default build/$QA/linn-off
bash research/experiments/EXP-0129/build.sh default \
  --linn-wav local/evidence/EXP-0133/cue-a/run.wav \
  --linn-ending-wav assets/linn_ending/music/across_the_gate.wav
bash research/experiments/EXP-0129/build.sh linn-off --linn off
GOLD_IMAGE=build/$QA/default GOLD_CART=extram4 bash research/experiments/EXP-0093/start.sh cart-4mb
./invenv.sh python research/experiments/EXP-0093/play.py $E/cart-4mb menu
for leg in submenu mixed mirror drama; do
  ./invenv.sh python research/experiments/EXP-0157/verify_dramatic_survival.py $leg $E/cart-4mb
done
```
