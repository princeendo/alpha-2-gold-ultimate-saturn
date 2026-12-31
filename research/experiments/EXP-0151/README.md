# EXP-0151 — Linn's dialogue portrait from roster D and standard rival rules

Task: LIN-016
Status: DONE
Confidence: CONFIRMED in Mednafen 1.32.1 (4 MiB, icache on); not yet seen on a console

## Question

Can Linn match standard *Street Fighter Alpha 2 Gold* character behavior by (1) cropping her
pre-fight dialogue portrait directly from her Capcom-style roster portrait D
([EXP-0148](../EXP-0148/README.md)) and (2) removing Charlie from her Arcade course rows and
letting the stock rival check (5 super-combo KOs, 0 rounds lost, 0 continues) trigger him
naturally?

## Answer

Yes. Both changes live cleanly in `LINS.Z` (and its loader checksum) with no stock file
modified:

1. **Dialogue portrait:** `story.portrait()` now crops the 5 × 6 cell (80 × 96) window at
   `DIALOGUE_CROP = (5, 1)` (columns 5–9, rows 1–6) from `assets/linn_ending/roster/D.txt`
   instead of loading the older standalone `assets/linn_ending/dialogue/D.txt`. Her existing
   costume recolouring (`screens.costumes`) works on it unchanged, matching her fighter sprite
   on every talk screen.
2. **Standard rival rules:** `story.rows()` keeps Chun-Li's 16 course rows (`RYU` at slot 7,
   `BISON` at slot 8) and replaces every `CHARLIE` (`03`) in slots 1–6 with `GEN` (`11`,
   Chun-Li's stock rival, absent from all 16 rows). `story.decide_rival()` no longer spoofs
   `+0xD3`, `+0xE4`, `G+0x1C`, or the opponent ID; it sets `0x0604B5B0[04]` to `03` for Linn
   (or `11` for stock Chun-Li) and tail-calls the stock rival check unmodified.

This also confirms end-to-end (previously open in [EXP-0131](../EXP-0131/README.md)) that
Linn's super combos naturally increment the rival counter `P1+0xE4` (`0x0604F668`) from 0 to 5
and trigger the stock mid-boss challenger sequence without any counter poke.

## Changes to the game

Only `LINS.Z` and its checksum in `0.BIN` (in [story.py](../EXP-0135/story.py)):

| Function | Was (EXP-0135 / EXP-0150) | Now |
|---|---|---|
| `portrait()` | Reads `assets/linn_ending/dialogue/D.txt` | Crops `(5, 1)` 5 × 6 cells from `assets/linn_ending/roster/D.txt` |
| `rows()` | First 6 of Chun-Li's with `RYU` for `CHARLIE`, then `CHARLIE`, `BISON` | Chun-Li's 16 rows with `GEN` (`11`) for `CHARLIE` (`03`), keeping `RYU`, `BISON` |
| `decide_rival()` | Forces `LOST=0`, `CONT=0`, `FINISHES=5` on Charlie and `FINISHES=0` elsewhere | Sets `0x0604B5B0[04]` (`03` Linn, `11` Chun-Li) and jumps to stock check |

`assets/linn_ending/dialogue/D.txt` and `checksums.sha256` remain untouched so
`assets/linn_ending/verify.py` continues to pass.

## Checks

Mednafen 1.32.1 (4 MiB, instruction cache emulated, `-sound.volume 0`, isolated profiles),
driven by [verify_rival.py](verify_rival.py) against `build/EXP-0151/SFA2G-LIN-016/`:

| Check | Result |
|---|---|
| `nosuper` (P1 Linn, button `y` olive costume, normal KOs only) | Full Arcade clear `06 0C 09 0F 0B 10 00 14 0A` to title, 0 exceptions. `P1+0xE4` stayed `0`. **Charlie never appeared.** Fight 7 was Ryu (`00`), Shin Akuma (`14`, `scene=2B demo=FF`) triggered naturally, and fight 9 was Bison (`0A`, `scene=04 demo=00`). Screenshots show Linn's cropped `roster/D.txt` portrait in olive colors on both Shin Akuma and Bison talks. |
| `super` (P1 Linn, button `a` default costume, *Pulse Barrage* KOs, unpoked `+0xE4`/`+0xD3`/`G+0x1C`) | `P1+0xE4` incremented naturally `0 → 1 → 2 → 3 → 4 → 5` across fights 1–3 (`06`, `0C`, `09`) with `P1+0xD3=0`. **Fight 4 triggered Charlie (`03`, `scene=19 demo=01`, `HERE COMES A NEW CHALLENGER!!`)**, played all 5 dialogue lines with Linn's cropped `roster/D.txt` portrait in blue/silver colors and Charlie's portrait, then resumed cleanly through `0F 0B 10 00 0A` (no second Charlie fight), ending, credits, ranking, and title with 0 exceptions. |
| `chunli` (P1 stock Chun-Li, `SQUARE=04+0`) | `0x0604B5B0[04] == 11` (Gen), course rows at `0x0604A5EF` match stock (`010e09100b0f000a…`), fight 1 won with 0 exceptions. |
| `--linn off` | Track 1 SHA-256 `36a838da5386631ef7805b3667b33b7e35db16c1b05c4d1fe6fb0bfadc857a1b` (unchanged from EXP-0145/0150). |
| Tests & lint | `pytest` 1,338 passed; `ruff check`, `ruff format --check`, `mypy`, and `assets/linn_ending/verify.py` all pass. |

Visual verification confirmed no clipping, seam, or palette issues on either costume (`a` blue/silver, `y` olive/grey) or against Shin Akuma, Charlie, or M. Bison.

Note on earlier feedback: the user also asked about a possible audio fault during the Capcom green-lattice logo (`NEW_LOGO.CPK`). A stock-vs-`EXP-0150` Mednafen A/B recording showed identical raw PCM (`0.9995+` correlation, no dropouts/clicks, only a `+1.07 s` boot seek delay from the relocated root directory), and all boot/movie files (`NEW_LOGO.CPK`, `MOVIE.Z`, `SDDRVS.PAK`) are byte-identical to stock. The user retracted that item as likely default behavior.

## Not covered

- Physical Saturn sign-off (joins `LIN-010`).
- Losing a round or continuing before 5 super KOs as Linn (handled directly by the unmodified stock rival check).

## Reproduction

```bash
export QA=EXP-0151; . local/session-tools/linn/env.sh; mkdir -p build/$QA $E
bash research/experiments/EXP-0129/build.sh SFA2G-LIN-016 \
    --linn-wav local/evidence/EXP-0133/cue-a/run.wav \
    --linn-ending-wav assets/linn_ending/music/across_the_gate.wav
bash research/experiments/EXP-0129/build.sh off --linn off
newmenu SFA2G-LIN-016
begin SFA2G-LIN-016 nosup && cp $E/menu-SFA2G-LIN-016/menu.mc0 $E/nosup/
./invenv.sh python research/experiments/EXP-0151/verify_rival.py nosuper $E/nosup y
stop nosup
begin SFA2G-LIN-016 sup && cp $E/menu-SFA2G-LIN-016/menu.mc0 $E/sup/
./invenv.sh python research/experiments/EXP-0151/verify_rival.py super $E/sup a
stop sup
begin SFA2G-LIN-016 chun && cp $E/menu-SFA2G-LIN-016/menu.mc0 $E/chun/
./invenv.sh python research/experiments/EXP-0151/verify_rival.py chunli $E/chun
stop chun
```

Files are in [evidence.tsv](evidence.tsv).
