# EXP-0159 — Go Solo combat, voices, and edge-case verification

Task: `DRA-034` (Step 2 of 3)
Status: DONE in Mednafen (emulator-only; not run on a physical Saturn).
Confidence: CONFIRMED in Mednafen 1.32.1 (`icache` on, `-sound.volume 0`).

## Goal

Complete Step 2 of `DRA-034` ([dramatic variants plan](../../../docs/superpowers/plans/2026-12-30-dramatic-variants.md)) on the isolated Go Solo prototype (`research/experiments/EXP-0158/solo.py` and `solo_proto.py`) without modifying `dramatic.py` or `build_combined.py`:

1. Fix the right-side life bar cell range (`P2_BAR_START`) after Step-1 captures showed a stale far-right cell on swaps.
2. Tighten `own_life_solo` for Side-1 win-icon marking, timeout preservation, simultaneous Double KO (`RESULT = 3`), and `FINISH_TYPE` preservation on P1 KO.
3. Replace Step-1 `voices_solo` stubs with full Side-1 clip streaming (including optional `linn`/`LINN_SIZES` plumbing), using channels `(2, 6)` while `P2` stands and `(3, 4)` once `P2` is KO (with a `too_long` guard so voices never cut back onto KO-held channel `2`).
4. Verify combat mechanics, edge cases, voices (offline WAV + sound RAM), 3-way mirror palette separation, frame pacing, and `none`/`extram1` cart lockouts in Mednafen.

## Changes

- [`research/experiments/EXP-0158/solo.py`](../EXP-0158/solo.py):
  - `P2_BAR_START`: changed `SCREEN + 0xD8 * 4` (`0x060FD560`) to `SCREEN + 0xD9 * 4` (`0x060FD564`), matching stock `0.BIN` `0x060259FE..0x06025B66` (18 right-bar cells `0xD9..0xEA`).
  - `own_life_solo`: added Side-1 win-icon mark when `P2` fell before `THIRD` beat `P1`; branched directly to `life_done` when `TIME_OVER != 0` so `judge_solo`'s `RESULT` is untouched; checked CPUs even when `P1` is KO so Simultaneous KO produces `RESULT = 3`; cleared `FINISH_TYPE` only while `P1` is alive.
  - `voices_solo`: full Side-1 dual of `dramatic.voices()` (`speak`, `clip`, `stream`, `words`, `keep_calls`, `calls_back`, `hushed`, `channel`, `clips`, `sound_map`), optional `linn: bool = False`, channels `(2, 6)` while `P2` stands vs `(3, 4)` when `P2` is KO, and `too_long` guard against reverting onto KO-held channel `2`.
  - Cart payload size: `extra_solo` = `7,076 / 12,288` B (`5,212` B free).
- [`research/experiments/EXP-0158/solo_proto.py`](../EXP-0158/solo_proto.py): added `--second-cpu` CLI argument (default `0x04` Chun-Li).
- [`tests/unit/test_exp0159_go_solo_combat.py`](../../../tests/unit/test_exp0159_go_solo_combat.py): 27 SH-2 unit tests covering `P2_BAR_START`, timeout/double-KO/win-icon rules, `judge_solo`, `voices_solo` channels and `too_long` guard, `LOSING_CRY` redirect, `keep_calls`/`calls_back` round-trip, 3× Ryu mirror palette selection, and cart budget. (42/42 Go Solo tests pass with `test_exp0158_go_solo_proto.py`.)
- [`research/experiments/EXP-0159/verify_go_solo_combat.py`](verify_go_solo_combat.py): Mednafen verification driver.

## Disc Builds

| Build | `--second-cpu` | Track 1 bytes | Track 1 SHA-256 |
|---|---|---:|---|
| `build/EXP-0159/proto/` | `0x04` (Chun-Li) | 482,835,024 | `dbe3ca22a1960bf25d708d99ae526c7157fa1e80e3528a989b107df93fa8c0b3` |
| `build/EXP-0159/mirror/` | `0x00` (Ryu) | 482,835,024 | `02decb67b9f4475783dae6d88ad7e96bbb962f7456adbe058eeb68658e50d6f7` |
| `build/EXP-0159/mirror-bison/` | `0x0A` (M. Bison) | 482,835,024 | `5469210ba5c54174f8603de83f5790fb987aee9b6b292a1a3a672cbb22caa215` |

## Mednafen Results (`icache` on, `-sound.volume 0`)

| Check | Cart / Build | Result |
|---|---|---|
| `boot` | `extram4` / `proto` | PASS — `ids=(0, 10, 4) cpus=(0, 1, 1) xs=(560, 720, 832) exc=0` |
| `natural_bar` | `extram4` / `proto` | PASS — `swaps=2 d8_0=0x407e39a0 d8_1=0x407e39a0 p2=136 third=137 attrs=['0x407e'] exc=0` |
| `ko_p2_first_natural` | `extram4` / `proto` | PASS — mid `main=(1, 2, 2, 1) wins=0 link=0x609fb10 d9..ea=0x407e39b2..0x407e39b2`, end `wins=1 result=1 exc=0`, entered R2 `exc=0` |
| `ko_third_first_natural` | `extram4` / `proto` | PASS — mid `main=(1, 2, 2, 1) wins=0 link=0x604f984 d9..ea=0x407e39b2..0x407e39b2`, end `wins=1 result=1 exc=0`, entered R2 `exc=0` |
| `throws` | `extram4` / `proto` | PASS — `p1->p2=True p1->third=True stuck=(0, 0, 0) exc=0` |
| `crossup` | `extram4` / `proto` | PASS — `ax0=560 ax1=693 p2x=622 link=0x604f984 exc=0` |
| `projectiles_and_ff` | `extram4` / `proto` | PASS — `proj=True third=144->138 hit=True ff_p2=144 ff_third=144 exc=0` |
| `supers` | `extram4` / `proto` | PASS — `meter=144->48 flash=True exc=0` |
| `double_ko` | `extram4` / `proto` | PASS — `result=3 exc=0` |
| `timeout_and_draw` | `extram4` / `proto` | PASS — `win: res=1`, `loss: res=2`, `draw: res=3` (all `to=0xff exc=0`) |
| `pacing` | `extram4` / `proto` | PASS — `loops_in_300=298 exc=0` |
| `voices` (`scspram`) | `extram4` / `proto` | PASS — `clips_written=True calls_match=True diff_bytes=0 exc=0` (note: Mednafen `physical` space did not expose cart RAM `0x0249E73C`, so channel switch `(2,6)->(3,4)` is verified by SH-2 unit tests) |
| `voices` (offline WAV) | `extram4` / `proto` | PASS — `local/evidence/EXP-0159/voices/fight.wav` (`126.17 s`), normalized cross-correlation via `EXP-0107/at.py`: `PL040.SET` (Chun-Li) **`0.843`** (key 75 @ `13.50 s`), `0.554` (key 60 @ `11.69 s`); `PL0A0.SET` (M. Bison) **`0.864`** (key 65 @ `7.60 s`), `0.734` (key 70 @ `10.51 s`); `PL000.SET` (Ryu) **`0.548`** (key 64 @ `12.07 s`), `0.426` (key 67 @ `6.18 s`). Post-20s window mostly sat in victory pose `(1,2,2,2)` (top `0.226` Chun-Li, `0.261` Ryu). |
| `mirror` | `extram4` / `mirror` | `ids=(0, 10, 0) distinct_rows=3 exc=0` — dark-blue alternate Ryu beside white P1 Ryu and red M. Bison |
| `mirror-bison` | `extram4` / `mirror-bison` | PASS — `ids=(10, 10, 10) distinct_rows=3 exc=0` (`p1` red, `p2` black/grey, `th` purple/blue) |
| `cart` | `none` / `proto` | PASS — `after row(6) main=(1, 0, 0, 0) exc=0` (locked) |
| `cart` | `extram1` / `proto` | PASS — `after row(6) main=(1, 0, 0, 0) exc=0` (locked) |

## Visual Inspection (`read_file`)

All 14 fresh PNGs in `local/evidence/EXP-0159/` inspected:
- `boot-fight1.png`: clean Ryu / M. Bison / Chun-Li spawn, matching HUD names and portraits.
- `natural-bar-p2.png`, `natural-bar-third.png`: Ryu throwing Bison (`TECH. BONUS`) and hitting Chun-Li; far-right cell (`0x060FD5A8`) updates cleanly to purple empty with zero stray yellow pixels; cell `0xD8` untouched.
- `ko-p2-down.png`, `ko-p2-win.png`: Bison KO'd face-down with Chun-Li full 18/18 yellow bar; then both KO'd with crisp `K.O.` banner and clean 18/18 purple empty bar.
- `ko-third-down.png`, `ko-third-win.png`: Chun-Li KO'd face-down with Bison full 18/18 yellow bar; then Bison KO'd with crisp `K.O.` banner and clean 18/18 purple empty bar.
- `throw-0x604f584-0x604f984.png`, `throw-0x604f584-0x609fb10.png`: clean throws (`FIRST ATTACK 1500pts.`), zero lockups.
- `crossup.png`: Ryu landed between Bison (left) and Chun-Li (right) and turned cleanly to face left toward Bison.
- `projectile-hit-third.png`: Ryu mid-Hadouken recovery right in front of Chun-Li after projectile hit (`144->138`).
- `super-flash.png`: Shinku Hadouken super flash with darkened stage and blue fireball charge.
- `double-ko.png`, `timeout-draw.png`: crisp `DOUBLE K.O.` and `TIME OVER` banners.
- `mirror-ryu.png`, `mirror-bison.png`: white Ryu vs red Bison vs dark-blue Ryu; and true 3× M. Bison mirror with red (left), black/grey (center), and purple/blue (right) sprites and matching P1/P2 portraits.

## Next Step

Step 3 (`EXP-0160`): integrate `SOLO.Z` into default `build_combined.py`, add the `TEAM UP`/`GO SOLO` Mode Select submenu (reusing `SURV.Z` + `"FIGHT TWO OPPONENTS AT ONCE."` caption), and implement the 8-fight Go Solo course + continue caching with full Team Up / Survival / Classic regressions.
