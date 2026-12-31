# EXP-0153 — Skip Cammy's P1 `SUIT_CAVE` for Dramatic Battle partner & mask `CLASSIC & 1`

Task: DRA-033
Status: DONE
Confidence: CONFIRMED in Mednafen 1.32.1 (4 MiB, icache on); not yet seen on a console

## Observation and root cause

On `build/EXP-0152/SFA2G-LIN-017/`, Colin selected Dramatic Battle with **Linn** as P1 and
**Alpha Cammy** as partner. Right before the select screen closed, the name briefly changed to
Dhalsim (normal Dramatic Battle behavior: the closing wipe rolls Match 1's opponent into P2's slot
while the partner pick remains stored in `pick`). When Match 1 began loading, the screen went
black and reset to the Satiator menu.

Mednafen reproduced the crash immediately as an SH-2 illegal instruction at `0x06036EB4`
(`t=156`, state `(1, 2, 2, 0)` during `restart` → `setup_partner` → `SETUP(THIRD)`):

1. **Partner Cammy `SUIT_CAVE` clobber (`0x06076560` → `0x06049F6C` → `0x060BD678`):**
   - `EXP-0086/fight_colours.py` hooks `PLAYER.Z` round setup (`0x06076546`, literal `0x06076560`)
     to `SUIT_CAVE` (`0x06049F6C`) whenever `FIGHTER == 0x1E` (Alpha or Classic Cammy). For
     side 0 (`+0xA1 == 0`), `SUIT_CAVE` jumps directly to `0x060BD678` (`PL1E0.Z` + `0x1AA78`).
   - In Dramatic Battle, partner Cammy (`THIRD = 0x0609FB10`, `SIDE = 0`) runs relocated code at
     `0x02480000`, while `0x060A2C00` holds **P1's** fighter file. Whenever P1's fighter file
     exceeds `0x1AA78` bytes (`109,176` B — Linn, Rose `PL090.Z`, Zangief `PL0E0.Z`, Gen `PL110.Z`,
     Evil Ryu `PL1F0.Z`, Shin Akuma `PL200.Z`), P1's code overwrites `0x060BD678`.
   - `SETUP(THIRD)` jumped into P1's code, corrupted `R8..R15`, and returned into `0x060A00B0`
     (`contact.INPUT`, zeros). Even for shorter P1 files, `SUIT_CAVE` computed
     `SLOTS - THIRD = 0x05FFF3F8` and wrote P1's palette buffer (`0x0609F2B2`); `dramatic.py`'s
     `paint()` already colours partner Cammy.
2. **Bonus fix — Linn super-meter classification (`credit()` and `show_meter()`):**
   - `dramatic.py:credit()` and `dramatic.py:show_meter()` ORed the full `CLASSIC` (`+0x11F`) byte
     with `NO_SUPERS[fighter]`. Because Linn uses mark `2`, both treated Linn as Classic Cammy
     (no supers): `credit()` zeroed all super-meter gain for Linn in Dramatic Battle, and
     `show_meter()` misclassified Classic Cammy + Linn pairs.

## Fix

In [dramatic.py](../EXP-0093/dramatic.py):

- Added `PARTNER_SLOTS["suit"] = EXTRA + 132` (bumped `SHOTS` to `EXTRA + 136`),
  `SUIT_LITERAL, SUIT_CAVE = 0x06076560, 0x06049F6C`, and
  `SUIT_LITERAL: (SUIT_CAVE, "suit")` in `PARTNER_HOOKS`.
- Added `suit(a)` (with `"suit"` in `far`): returns immediately when `r14 == THIRD`, otherwise
  jumps to `SUIT_CAVE` preserving `r1`, `r2`, `r5`, and `r14`. Renamed the pre-existing classic
  Cammy colour-data label `"suit"` to `"suit_colours"` to avoid an assembler label collision.
- Masked `CLASSIC` with `and #1,r0` in both `credit()` and `show_meter()`, so only Classic Cammy
  (mark `1`) is treated as having no supers and Linn (mark `2`) keeps supers.

Unit tests added in [test_exp0093_dramatic.py](../../../tests/unit/test_exp0093_dramatic.py):

- `test_partners_cammy_skips_p1_suit_cave` (`THIRD` returns cleanly; `P1`/`P2` jump to
  `SUIT_CAVE`).
- `classic=2` (Linn) added to `test_classic_cammy_does_not_fill_the_meter` (`gain=6`).
- `(0x1E, 1, 0x04, 2, True)` and `(0x04, 2, 0x1E, 1, False)` added to
  `test_the_shared_meter_is_shown_for_the_partner`.

## Checks

Mednafen 1.32.1 (4 MiB, icache on, `-sound.volume 0`, isolated profiles) via
[verify_dramatic_cammy.py](verify_dramatic_cammy.py) on `build/EXP-0153/SFA2G-DRA-033/`:

| Pair | IDs `(P1, P2, THIRD)` | Meter `P1+0xBE` | Result |
|---|---|---:|---|
| `linn-alpha` (Linn + Alpha Cammy) | `((4, 2), (8, 0), (30, 0))` | `9 → 32` | 0 exceptions; Linn blue camo, Alpha Cammy pink, `CAMMY`/`LINN` names, super meter visible |
| `linn-classic` (Linn + Classic Cammy) | `((4, 2), (8, 0), (30, 1))` | `0 → 7` | 0 exceptions; Linn blue camo, Classic Cammy green suit + red beret, `CAMMY`/`LINN` names, super meter visible |
| `rose-alpha` (Rose `PL090.Z` + Alpha Cammy) | `((9, 0), (5, 0), (30, 0))` | `6 → 18` | 0 exceptions; Rose blue/gold, Alpha Cammy pink, `CAMMY`/`ROSE` names, super meter visible |
| `classic-linn` (Classic Cammy + Linn) | `((30, 1), (6, 0), (4, 2))` | `2 → 3` | 0 exceptions; `SHOW_METER` active and visible at bottom-left, P1 Classic Cammy white suit + pink beret (`A` button, confirming `SUIT_CAVE` still runs for P1), `LINN`/`CAMMY` names |

- `--linn off` control disc: `DRAMA.Z` `31,092` B
  (`5e98028a1db2aee54c14af4ec22626c450085fd0a187f70dbc6fd44757fc7274`), Track 1 `492,339,456` B
  (`3b152c812a38dc603a1064daf0258826da909e30fdec857972243719af1eaff0`; updated because `DRAMA.Z`
  changed for all Dramatic Battle builds). Temporary `build/EXP-0153/off/` removed after recording.
- Suite & lint: `pytest` 1,346 passed; `ruff check`, `ruff format --check`, `mypy`, `verify.py`
  all pass.

## Not covered

- Physical Saturn check (joins `LIN-010`).

## Reproduction

```bash
export QA=EXP-0153; . local/session-tools/linn/env.sh; mkdir -p build/$QA $E
bash research/experiments/EXP-0129/build.sh SFA2G-DRA-033 \
    --linn-wav local/evidence/EXP-0133/cue-a/run.wav \
    --linn-ending-wav assets/linn_ending/music/across_the_gate.wav
newmenu SFA2G-DRA-033
for pair in linn-alpha linn-classic rose-alpha classic-linn; do
    begin SFA2G-DRA-033 r-$pair && cp $E/menu-SFA2G-DRA-033/menu.mc0 $E/r-$pair/
    ./invenv.sh python research/experiments/EXP-0153/verify_dramatic_cammy.py $pair $E/r-$pair
    stop r-$pair
done
```

Files are in [evidence.tsv](evidence.tsv).
