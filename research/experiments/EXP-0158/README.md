# EXP-0158 — Go Solo Dramatic Battle one-fight prototype (`DRA-034` Step 1)

**Status:** DONE (Mednafen 1.32.1, `extram4`, `icache` on, `-sound.volume 0`; not tested on a physical Saturn).

## Goal

Prove a standalone one-fight Go Solo Dramatic Battle prototype — one human (`P1` Ryu on the
left) vs two CPU fighters (`P2` M. Bison + `THIRD` Chun-Li `0x04` on the right) — using the
Side-1 dual of `DRAMA.Z`, without modifying `dramatic.py` or `build_combined.py`.

## Design (Side-1 dual of `DRAMA.Z`)

Static analysis confirmed `P1` is hardcoded to the left side across `0.BIN` and `PLAYER.Z`
(spawn, left bar/meter/portrait/name, `G+HUMAN=1`, `G+RESULT` bits, Continue, course, talk,
and Survival carry-over). Cloning `THIRD` from `P2` keeps every left-side assumption intact:

| P1 constant (`DRAMA.Z`) | Side-1 dual (`EXP-0158/solo.py`) |
|---|---|
| `base.TABLE` (`0x0600C000`) | `P2_TABLE` (`0x0600C100`, 44 longs) |
| `P1_ART` / `P1_ART_COPY` (`0x06053710`/`0x06053714`) | `P2_ART` / `P2_ART_COPY` (`0x06053718`/`0x0605371C`) |
| `HISTORY` / `P1_HISTORY` (`0x0604CED8`/`0x06063964`) | `P2_HISTORY_PTR` / `P2_HISTORY` (`0x0604CEDC`/`0x06063A64`) |
| `P1_BANK` (`0x70`), `P1_ROW` (`0x06054A0C`), `STORED` (`0x0609F2A2`) | `P2_BANK` (`0x6B`), `P2_ROW` (`0x0605496C`), `P2_USUAL` (`0x0609F302`) |
| `SETUP_CODE` (`0x06076338` → `base.P1_CODE`) | `P2_SETUP_CODE` (`0x0607646C` → `base.P2_CODE`) |
| `P1_OUT` (`0x06084930`: `E202 → E200`) | `P2_OUT` (`0x06084944`: `E201 → E200`) |
| `MEMORY` on `P2` (`0x25C`, `0x280`) | `P1_MEMORY` on `P1` (`0x25D`, `0x281`) |
| `BAR_END` (`0x060FD54C`, right-to-left) | `P2_BAR_START` (`0x060FD560`, left-to-right, `0x407E` attr) |

## Files

- `research/experiments/EXP-0158/solo.py`: Side-1 dual payload builder (`area_solo`,
  `extra_solo`, `payload`). Note: `voices_solo` stubs clip streaming for the Step-1
  prototype; full voice streaming joins Step 2.
- `research/experiments/EXP-0158/solo_proto.py`: standalone prototype disc builder
  (`second_cpu = 0x04`, `course=False, choose=False, talk=False, gallery=False,
  survival=False`).
- `research/experiments/EXP-0158/verify_go_solo_proto.py`: Mednafen driver for `boot`,
  `controls`, `ko_p2_first`, `ko_third_first`, and `ko_p1_loss`.
- `tests/unit/test_exp0158_go_solo_proto.py`: 15 SH-2 unit tests covering assembly/size
  budgets, `own_life_solo` across all 5 KO states, `rules_solo` `meter` doubling only for
  human `P1`, `hits_solo` Side-1 memory swap + `SHOTS_BODY`, and `paint_solo` avoiding both
  `P1_ROW` and `P2_ROW`.

## Bugs Caught & Fixed During Step 1

1. `own_life_solo` inverted `TIME_OVER == 0` branch (`bf` → `bt`) caught by
   `test_own_life_solo_ko_logic[100--1--1-0-1-False]` before booting an emulator.
2. `restart_solo` let `SETUP(THIRD)` overwrite `P2_ROW` (`0x0605496C`) and `P2_USUAL`
   (`0x0609F302`) with Chun-Li's `set 0` palette (caught visually on the first `fight1.png`
   where M. Bison wore Chun-Li's blue/peach palette). Fixed by saving `P2_ROW` (32 B) and
   `P2_USUAL` (3×32 B via `COPY_ROW`) into `p2_saved` around `SETUP(THIRD)` and setting
   `0x06053C06 = 1`.
3. `paint_solo` used `contact.P1_ROW` (patched to `P2_ROW`), which would have skipped
   checking `P1_ROW`; switched to saved `STOCK_P1_ROW`.
4. `area_solo` initially placed `pushing_solo` in `contact.HITS_END` (`0x060A0A50`);
   moved to `SLOTS["push"]` in `EXTRA` matching `DRAMA.Z`.

## Build Identity

- `build/EXP-0158/proto/Street Fighter Collection (USA) (Disc 2).cue`: `250` B, SHA-256
  `a5f0d6fd78dd1b3ea0c6089fe3620082785e496014bf8a1bf489c79919671345`
- `build/EXP-0158/proto/Street Fighter Collection (USA) (Disc 2) (Track 1).bin`:
  `482,832,672` B, SHA-256
  `1de1606e9969584ed368ff792ad5e3ee2d3a2f109e095c3b95bf76089f7ed004`

## Live Mednafen Results (`extram4`, `icache` on, `-sound.volume 0`)

| Leg | Key output | Result |
|---|---|---|
| `boot` | `ids=(0, 10, 4) cpus=(0, 1, 1) xs=(560, 708, 844)` | PASS (`0` exc) |
| `controls` | `x0=(560, 887, 895) x1=(629, 918, 951) p1_link=0x604f984` | PASS (`0` exc) |
| `ko_p2_first` | mid: `main=(1, 2, 2, 1) link=0x609fb10`; end: `p1_wins=1` | PASS (`0` exc) |
| `ko_third_first` | mid: `main=(1, 2, 2, 1) link=0x604f984`; end: `p1_wins=1` | PASS (`0` exc) |
| `ko_p1_loss` | `p2_wins=1` | PASS (`0` exc) |

## Visual Inspection

All 6 fresh PNGs in `local/evidence/EXP-0158/proto/` were inspected via `read_file`
([evidence.tsv](evidence.tsv)):

- `fight1.png`: human `RYU` (left) vs CPU `M.BISON` (stock red/black/grey + matching HUD
  portrait) and CPU `CHUN-LI` (blue/yellow); clean `RYU` / `M.BISON CHUN-LI` HUD.
- `fight-mid.png`: M. Bison throwing a Psycho Shot while Chun-Li leaps in behind him.
- `ko-p2-down.png` / `ko-p2-win.png`: M. Bison knocked down with round live and bar swapped
  to Chun-Li, followed by Ryu KO'ing Chun-Li in mid-air (`p1_wins=1`).
- `ko-third-down.png` / `ko-third-win.png`: Chun-Li knocked down with round live and M. Bison
  charging, followed by Ryu KO'ing M. Bison (`p1_wins=1`).

## Notes / Follow-up for Step 2

- On `ko-p2-down.png` / `ko-third-down.png`, the far-right cell of P2's life bar stayed yellow
  and `set_life` left one purple cell on P1's bar while mid-update; Step 2 should verify right-bar
  fill order against natural hits (no `set_life`).
- Full voice streaming (`voices_solo`), throws, cross-ups, projectiles, supers, simultaneous KO,
  timeout, draw, and `no-cart`/`1 MiB` checks belong in Step 2; 8-fight course + `TEAM UP` /
  `GO SOLO` Mode Select submenu belong in Step 3.
- Emulator-only; not tested on a physical Saturn.

## Reproduction

```bash
./invenv.sh python -m research.experiments.EXP-0158.solo_proto build/EXP-0158/proto
export QA=EXP-0158 GOLD_IMAGE=build/EXP-0158/proto
. local/session-tools/linn/env.sh
rm -rf $E/proto
GOLD_CART=extram4 bash research/experiments/EXP-0093/start.sh proto
./invenv.sh python research/experiments/EXP-0093/play.py $E/proto menu
for leg in boot controls ko_p2_first ko_third_first ko_p1_loss; do
  ./invenv.sh python research/experiments/EXP-0158/verify_go_solo_proto.py $leg $E/proto
done
```
