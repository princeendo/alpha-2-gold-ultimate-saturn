# EXP-0152 — Hook the first-fight course lookup (`0x060231C6`) for Linn

Task: LIN-017
Status: DONE
Confidence: CONFIRMED in Mednafen 1.32.1 (4 MiB, icache on); not yet seen on a console

## Observation and root cause

On `build/EXP-0151/SFA2G-LIN-016/`, Colin reported that picking Linn (with `Z`) started Fight 1
against **Charlie**, and after winning, the map showed **Gen** as the next opponent while still
displaying Match 1.

Trace of `0.BIN` and `SELECT.Z`:

- `story.py` hooked `COURSE_CALL` (`0x060204B4` → `0x06023408`), which selects the opponent
  **after** Fight 1 and on subsequent fights.
- **Before Fight 1**, the game instead calls `0x060231C6` (via `SELECT.Z` literal `0x060669F0`
  and `0.BIN` literal `0x06014B44`), which calls `0x060232C0` to pick Fight 1 from
  `0x0604A3EF` (`+ 0x80 * 4 = 0x0604A5EF` for Chun-Li/Linn).
- When course row 1 (`G+0x61 = 0x08`) was selected, Fight 1 read **stock** Chun-Li's row 1
  (`03 0F 08 0D 05 0E 00 0A`, starting with **Charlie `03`**). Defeating Charlie set bit `03`
  in the beaten mask, and then `choose_course` swapped in **Linn's** row 1
  (`11 0F 08 0D 05 0E 00 0A`, starting with **Gen `11`**). Because Gen (`11`) was still unbeaten
  in slot 0, the game queued Gen and kept the Match-1 count at 0. (The `Z` button itself was
  not the cause; it simply landed on row 1.)

## Fix

In [story.py](../EXP-0135/story.py):

- Added `FIRST_COURSE_CALL = 0x06014B44`, `SELECT_COURSE_CALL = 0x060669F0`, and
  `FIRST_COURSE_TARGET = 0x060231C6`.
- Added `"first course": FIRST_COURSE_CALL` to `CALLS` and `choose_first_course()`, which checks
  the active human slot (`human()`, `r3` from `r4 = G`) and copies Linn's or stock Chun-Li's
  16 course rows into `0x0604A5EF` before jumping to `0x060231C6`.
- In `Story.install()`, redirected `SELECT_COURSE_CALL` (`0x060669F0`) only when it currently
  holds `0x060231C6`, because `SELECT.Z` reloads from disc on every select screen and is not
  loaded in Versus mode.

## Checks

Mednafen 1.32.1 (4 MiB, icache on, `-sound.volume 0`, isolated profiles) via
[verify_first_course.py](verify_first_course.py) on `build/EXP-0152/SFA2G-LIN-017/`:

| Check | Result |
|---|---|
| `linn` (pick Linn with `Z`) | At Fight 1: `count=0 opp=06 row1=110f080d050e000a`, zero `03` Charlie in all 16 rows, 0 exceptions |
| `row1` (forced `G+0x61 = 0x08`, pick Linn with `Z`) | Fight 1 `count=0 opp=11` (Gen) → Fight 2 `count=1 opp=0F` (Dhalsim) → Fight 3 `count=2 opp=08` (Birdie), 0 exceptions |
| `chunli` (pre-dirty `0x0604A5EF` with Linn's rows, pick stock Chun-Li) | Fight 1 restored stock rows (`row1=030f080d050e000a`), byte-equal to stock |
| `versus` (enter Versus list, pick Linn vs Ryu) | `P1=04 P2=00`, 0 exceptions |
| `--linn off` | Track 1 SHA-256 `36a838da5386631ef7805b3667b33b7e35db16c1b05c4d1fe6fb0bfadc857a1b` (unchanged) |
| Suite & lint | `pytest` 1,339 passed; `ruff check`, `ruff format --check`, `mypy`, `verify.py` all pass |

## Not covered

- Physical Saturn check (joins `LIN-010`).

## Reproduction

```bash
export QA=EXP-0152; . local/session-tools/linn/env.sh; mkdir -p build/$QA $E
bash research/experiments/EXP-0129/build.sh SFA2G-LIN-017 \
    --linn-wav local/evidence/EXP-0133/cue-a/run.wav \
    --linn-ending-wav assets/linn_ending/music/across_the_gate.wav
newmenu SFA2G-LIN-017
for mode in linn row1 chunli versus; do
    begin SFA2G-LIN-017 r-$mode && cp $E/menu-SFA2G-LIN-017/menu.mc0 $E/r-$mode/
    ./invenv.sh python research/experiments/EXP-0152/verify_first_course.py $mode $E/r-$mode
    stop r-$mode
done
```

Files are in [evidence.tsv](evidence.tsv).
