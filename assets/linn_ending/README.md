# LIN-009 · Shore Leave

The selected story inputs are ready for implementation. No hook, disc patch or emulator acceptance is included. Keep the current LIN-008 selection path intact. Check the live ledger before assigning an ID or a pack name.

## Start here

From the repository root run `./invenv.sh python assets/linn_ending/verify.py`. This reads the [script](../../docs/linn_arcade_script.md), [machine-readable cues](story.json), indexed sources and checksums. In an extracted package use `python3 assets/linn_ending/verify.py` from its root.

- Use `four/01D2.txt`, `02F.txt`, `03D2.txt` and `04DB3-D.txt` in order. These follow the [Cammy format](../cammy_ending/README.md) read by EXP-0083 four.py. Supply Linn's own directory and IDs in her future loader. Preserve Cammy's constants. Each source starts with 19 RGB555 banks on the RGB444 grid. The next 84 lines encode a 12 × 7 grid of 16 × 16 tiles. Each has a decimal bank and 256 row-major hex pixels, indices 1–15.
- Use [roster D](roster/D.txt) for select, VS and victory (LIN-013, in place of the first choice, C). The canvas is 192 × 160: three RGB555 banks on the RGB444 grid and 12 × 10 tiles in the dialogue format below. The selected PNG and its source are in `local/linn_ending/roster_d/`. The ending converter does not regenerate it. It is another picture than `dialogue/D.txt`.
- Use [HUD A](hud/A.txt) facing left for P1 and mirrored for P2. The first line lists the exact approved RGB888 colours in index order starting at 1. The next 33 rows each contain 48 hexadecimal indices. Zero is transparent. Verify the live HUD bank, RGB555 mapping, split sprites and overlap with the clock and bars before packing. The native PNG and six-reference brief are in `local/linn_ending/native/A.png` and `local/linn_ending/prompts/hud-A.zip`.
- Use `dialogue/D.txt` as the preserved standalone 80 × 96 pre-fight study (still verified by `verify.py`). Since `LIN-016` ([EXP-0151](../../research/experiments/EXP-0151/README.md)), `story.portrait()` crops the live 5 × 6 dialogue portrait at `(5, 1)` directly from `roster/D.txt`, matching stock fighter and Cammy behavior with all six costume colours. Refer to EXP-0042 demo_pack.py and EXP-0043 for layout runs, speaker tables and five-turn records. Source Charlie and Bison from the target disc. Do not bake in the review backgrounds.
- The JSON lines are literal screen text. Use the speaker field to select the upper box for Linn and the lower box for the opponent. Keep the ending prefixes exactly once. The three yacht cues have no prefix. Hold counts are 60 fps preview targets. For each picture-only flash, subtract falloff times absolute distance from the cue-relative zero-based peak frame from each RGB increment, floor at zero, then add to the base picture and saturate at 255. Test palette isolation from the text and backdrop before enabling the effect.

## Approved LINN lettering · ART-044

Select and HUD use the same 26 × 8 silhouette with separate shading. VS uses 54 × 16. Transparent originals are under `local/linn_ending/nameplates/` in the private package. Preserve the existing game buffers and align the visible pixels inside them. The mockup coordinates refer to the visible ink. Use the role and mark from LIN-008 instead of assuming a new slot.

EXP-0135 already routes the select, VS and HUD names. Its VS silhouette matches. The initial small-letter routine included three extra columns. The compact cuts relative to the first lit CHUN-LI column are LI [34,44) and N [22,30) twice. Keep side-specific colour assignment. The matching helper is in `nameplates.py`. The private `nameplates/spacing.diff` targets only the spacing in the parallel worktree snapshot. Check the current implementation before applying any patch.

With EXP-0135 present and the extracted disc files available, run `./invenv.sh --with pillow python assets/linn_ending/nameplates.py`. It reports the live mask differences and tests compact spacing in memory. A nonzero exit means integration still needs attention. Also inspect screen placement and shading in Mednafen.

The private `review/select-captures.zip` contains two 352 × 224 stills from EXP-0135/s1, before the spacing adjustment. They show stance and confirmation with a menu. The existing STANCE and PICKED mappings own the mini-sprite. Keep these separate from the static roster portrait.

## Review and recovery

The indexed conversions reduce colours to fit the bank budgets. The original approvals are unchanged. [Comparison](../../build/LIN-009/comparison.png) shows approvals on the left and conversions on the right. The private archive preserves the repository paths. The four originals of the ending are in [masters/](masters/) (1642 × 958) and [native/](native/) (192 × 112, what `convert.py` reads), under `checksums.sha256`. They are fan-made art of Capcom's characters from image generators, unchanged, with the generator's own C2PA record in each master. Keep the rest of the supplied `local/linn_ending/` tree ignored. Its `native/` and `masters/` also hold the portrait, roster and HUD artwork, `review/` the previously approved previews and pre-fight stills, and `prompts/` the generator records. The current script and story.json supersede older text inside prompt archives. The videos show the original approvals.

For optional regeneration from the local originals run `./invenv.sh --with pillow python assets/linn_ending/convert.py`. It writes candidates only under `build/LIN-009/`. Compare both text directories with the committed sources before adopting any change. Keep disc-derived references and videos out of Git and release bundles.

## Remaining LIN-009 work

Confirm LIN-008 integration first. Resolve the live pack mapping, select, VS and victory placement, HUD palette and sprite layout, victory quotes, nameplate placement, course and rival triggers. Preserve the generic Shin Akuma exchange. Test the Charlie and Bison routes, all four ending transitions, picture-only flash, lettering and credits for P1 and P2 in 4 MiB Mednafen. Recheck Cammy and stock paths. Record hardware results separately. Dialogue portrait D remains exclusive to dialogue.
