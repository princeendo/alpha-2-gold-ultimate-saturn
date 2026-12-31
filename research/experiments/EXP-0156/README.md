# EXP-0156 — Dramatic Survival Two-Fight Prototype (`DRA-033` Step 2)

**Status:** DONE (Mednafen 1.32.1, 4 MiB, `icache` on, `-sound.volume 0`; not tested on a physical Saturn).

## Goal

Validate a standalone two-fight Dramatic Survival prototype (`G+0x33 = 2`, fixed partner
Chun-Li `0x04`) covering:

1. Separate life carry-over and stock Survival recovery (`0x06023128`) for both P1 and the
   partner when both survive Fight 1.
2. Partner KO persistence (solo P1 enters Fight 2).
3. P1 KO handoff (surviving partner promoted to P1 under pad-1 control with zero simultaneous
   AI and carried-over recovered HP + meter).
4. Double KO exit (clean exit through results/rankings to title with no Fight 2 and no
   Continue).

## Changes

- **`research/experiments/EXP-0093/dramatic.py`** (opt-in `survival: bool = False`, default
  `False` leaves all existing builds unchanged):
  - `SURVIVAL, SURV_DRAMATIC, SURV_MATCH = 0x33, 2, 0x54`.
  - `SURV_STATE = 0x0600B758` (12 bytes at the tail of `CAVE`, before `CAVE_END = 0x0600B768`,
    4-byte aligned, persistent across fights and `DRAMA.Z` reloads, readable via
    `agent.bus_read()`): `+0 active`, `+1 p1_dead`, `+2 third_dead`, `+3 handoff`,
    `+4 p1_life` (reserved), `+6 third_life` (signed 16-bit), `+8 meter` (reserved).
  - `LOAD_ART, ART_LITERAL = 0x0600D938, 0x0601EACC` and `RANK_FIGHTER, RANK_COSTUME = 0x110, 0x111`.
  - `resident(..., survival=True, partner=...)`:
    - `art` hook (`0x0601EACC` → `LOAD_ART`): clears `SURV_STATE` on Match 0 (`G+0x54 == 0`);
      on Match 1+ with `handoff != 0`, swaps P1's `FIGHTER`, `CLASSIC`, `VARIANT`, `COLOUR`,
      `RANK_FIGHTER`, and `RANK_COSTUME` to the partner **before** `LOAD_ART` runs so artwork
      (`0x0600D938`), code (`0x0600DE04`), and voices (`0x0600DDA8`) stay matched, then clears
      `handoff` while keeping `p1_dead = 1`.
    - `fighters` (`0x0601EAD0`) and `stage` (`0x0601EAD8`): take the stock solo paths whenever
      `p1_dead | third_dead != 0`.
  - `extra(..., survival=True)`:
    - `restart()` restores signed 16-bit `SURV_STATE.third_life` into `THIRD+0x5C/+0x5E` on
      Match 1+.
    - `surv_recover` (hooked at `RECOVER_LITERAL = 0x06020208` via two-pass assembly in
      `payload_code()`, keeping `PARTNER_SLOTS`/`PARTNER_LISTS`/`TALK` offsets untouched): calls
      stock `0x06023128`, reads `RECOVER_TOTAL` (`0x0605398E`), updates `SURV_STATE` for all
      four KO states, caps surviving partner life at `144`, and on P1 KO handoff copies
      `third_hp` to `P1+0x5C/+0x5E` so the stock tick loop (`0x06020214`) visibly recovers the
      bar and saves `P1+0xF4`.
- **`research/experiments/EXP-0156/survival_proto.py`**: standalone builder (`partner=0x04`,
  `course=False`, `choose=False`, `talk=False`, `survival=True`); patches Mode Select Survival
  init `0x060276EA` (`E301` → `E302`) so Survival sets `G+0x33 = 2` directly.
- **`research/experiments/EXP-0156/verify_survival_proto.py`**: Mednafen driver for `boot` and
  all four legs (`leg1_both_survive`, `leg2_partner_ko`, `leg3_p1_ko_handoff`,
  `leg4_double_ko`).
- **`tests/unit/test_exp0156_survival_proto.py`**: SH-2 unit tests for `surv_recover` across
  all five parametrized HP/KO cases, `art` Match 0 clear and Match 1 handoff, `fighters`/`stage`
  routing, and `survival=False` preservation.

## Intermediate Failures Resolved

1. **`SURV_STATE = 0x02580000` unreadable by Mednafen agent:** `agent.bus_to_space()` maps
   only `workraml`/`workramh`. Moved `SURV_STATE` to `0x0600B758` inside `CAVE` (also safe
   without expansion RAM).
2. **`leg1` post-entry hit:** `wait_fight2()` originally waited `40` frames after
   `MAIN == (1, 2, 2, 1)`, during which CPU Charlie landed a 9-HP hit (`p1_5c = 82` while
   `p1_f4 = 91`). Trimmed the wait to `5` frames and asserted both `p1_f4` and `p1_f2`.
3. **`leg3` SH-2 crash at `0x06036EB4`:** Swapping `P1+0xA2` inside `fighters` (`0x0601EAD0`)
   ran **after** `LOAD_ART` (`0x0601EACC` → `0x0600D938`), leaving Ryu's artwork
   (`PL00_CHA.BIN`) loaded with Chun-Li's code (`PL040.Z`). Moving the Match 0 clear and
   handoff swap to `ART_LITERAL` (`0x0601EACC`) fixed the mismatch cleanly with zero exceptions.

## Build Identity

- `build/EXP-0156/proto/Street Fighter Collection (USA) (Disc 2).cue`: `250` B, SHA-256
  `a5f0d6fd78dd1b3ea0c6089fe3620082785e496014bf8a1bf489c79919671345`
- `build/EXP-0156/proto/Street Fighter Collection (USA) (Disc 2) (Track 1).bin`: `482835024` B,
  SHA-256 `6c53840cb9fc7b60b0ba58a5236e0f814ebfea46a9cb12b5a6463d2a871c4179`

## Live Mednafen Results

| Leg | Key output | Result |
|---|---|---|
| `boot` | `G+0x33=2`, `fight1 ids=['0x0', '0x1', '0x4']`, `stage=0x13` | PASS (`0` exc) |
| `leg1_both_survive` | `ids=(0, 3, 4)`, `match=1`, `total=55`, `p1=40/pre=40->95(f4=95)`, `third=70/pre=70->125`, `meter=144`, `state=(1, 0, 0, 0, 125)` | PASS (`0` exc) |
| `leg2_partner_ko` | `ids=(0, 3)`, `match=1`, `total=60`, `p1=60/pre=60->120`, `state=(1, 0, 1, 0, -1)`, `third_active=1` | PASS (`0` exc) |
| `leg3_p1_ko_handoff` | `ids=(4, 3)`, `cpu=0`, `match=1`, `total=61`, `p1_hp=111`, `meter=86`, `state=(1, 1, 0, 0, -1)`, `x=(560,560,586)` | PASS (`0` exc) |
| `leg4_double_ko` | `states=[(1,2,2,2), ..., (1,7,1,0), (2,1,0,0)]`, `match=0` | PASS (`0` exc) |

## Visual Inspection

All five PNGs in `local/evidence/EXP-0156/proto/` were inspected:

- `fight1.png`: `1st`, `0`, `SURVIVAL`, `CHUN-LI RYU` vs `KEN` on waterfall stage `0x13`.
- `leg1-fight2.png`: `2nd`, `61400`, `SURVIVAL`, `CHUN-LI RYU` vs `CHARLIE`, `LEVEL 3 MAX`
  meter carried over, both fighters rendered cleanly.
- `leg2-fight2-solo-p1.png`: `2nd`, `91200`, `SURVIVAL`, solo `RYU` vs `CHARLIE`, no partner
  nameplate or sprite.
- `leg3-fight2-handoff.png`: `2nd`, `26900`, `SURVIVAL`, solo `CHUN-LI` promoted to P1 vs
  `CHARLIE`, matching timer portrait, nameplate, sprite, `111/144` HP bar, `LEVEL 1` meter
  carried over. (Her palette resets to default P1 red/blue because the fixed-partner proto
  writes `CLASSIC=0, VARIANT=0, COLOUR=0`; Step 3 should preserve the partner's chosen colour.)
- `leg3-handoff-move.png`: Chun-Li walks forward under pad-1 input (`x=560 -> 586`, dust
  cloud at feet, timer `98`).

## CAVE Budget Note for Step 3

- `resident(course=True, choose=True, talk=True, gallery=True, survival=False)`: `1088/1112` B
  (`24` B free in `0x0600B310..0x0600B768`).
- `resident(course=False, choose=False, talk=False, gallery=False, survival=True, partner=4)`:
  `916/1096` B (`180` B free before `SURV_STATE = 0x0600B758`).
- Full integration in Step 3 will need a cave relocation or additional resident space beyond
  `0x0600B310..0x0600B768`.

## Reproduction

```bash
./invenv.sh python -m research.experiments.EXP-0156.survival_proto build/EXP-0156/proto
QA=EXP-0156 GOLD_IMAGE=build/EXP-0156/proto bash research/experiments/EXP-0093/start.sh proto
sleep 3
./invenv.sh python research/experiments/EXP-0156/verify_survival_proto.py boot local/evidence/EXP-0156/proto
./invenv.sh python research/experiments/EXP-0156/verify_survival_proto.py legs local/evidence/EXP-0156/proto
kill $(cat local/evidence/EXP-0156/proto/mednafen.pid local/evidence/EXP-0156/proto/fifo-holder.pid)
```
