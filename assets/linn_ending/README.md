# LIN-009 · Shore Leave

The selected story inputs are ready for implementation. No hook, disc patch or emulator acceptance is included. Keep the current LIN-008 selection path intact. Check the live ledger before assigning an ID or a pack name.

## Start here

From the repository root run `./invenv.sh python assets/linn_ending/verify.py`. This reads the [script](../../docs/linn_arcade_script.md), [machine-readable cues](story.json), indexed sources and checksums. In an extracted package use `python3 assets/linn_ending/verify.py` from its root.

- Use `four/01D2.txt`, `02F.txt`, `03D2.txt` and `04DB3-D.txt` in order. These follow the [Cammy format](../cammy_ending/README.md) read by EXP-0083 four.py. Supply Linn's own directory and IDs in her future loader. Preserve Cammy's constants. Each source starts with 19 RGB555 banks on the RGB444 grid. The next 84 lines encode a 12 × 7 grid of 16 × 16 tiles. Each has a decimal bank and 256 row-major hex pixels, indices 1–15.
- Use [portrait C](roster/C.txt) for select, VS and victory. Reuse C unchanged. The quote and stats in the victory mockup are placeholders. The trial canvas is 144 × 160, with three RGB555 banks and 9 × 10 tiles in the dialogue format below. Validate the actual cell layout and compression before packing. The selected PNG and prompt are in `local/linn_ending/native/C.png` and `local/linn_ending/prompts/roster-C.zip`. The ending converter does not regenerate C.
- Use [HUD A](hud/A.txt) facing left for P1 and mirrored for P2. The first line lists the exact approved RGB888 colours in index order starting at 1. The next 33 rows each contain 48 hexadecimal indices. Zero is transparent. Verify the live HUD bank, RGB555 mapping, split sprites and overlap with the clock and bars before packing. The native PNG and six-reference brief are in `local/linn_ending/native/A.png` and `local/linn_ending/prompts/hud-A.zip`.
- Use `dialogue/D.txt` for Linn in both pre-fight scenes. Same text convention, three RGB555 banks, 5 × 6 tiles, index zero transparent. Pad each palette to 16 slots with a leading transparent slot for packing. Refer to EXP-0042 demo_pack.py and EXP-0043 for layout runs, speaker tables and five-turn records. Source Charlie and Bison from the target disc. Do not bake in the review backgrounds.
- The JSON lines are literal screen text. Use the speaker field to select the upper box for Linn and the lower box for the opponent. Keep the ending prefixes exactly once. The three yacht cues have no prefix. Hold counts are 60 fps preview targets. For each picture-only flash, subtract falloff times absolute distance from the cue-relative zero-based peak frame from each RGB increment, floor at zero, then add to the base picture and saturate at 255. Test palette isolation from the text and backdrop before enabling the effect.

## Review and recovery

The indexed conversions reduce colours to fit the bank budgets. The original approvals are unchanged. [Comparison](../../build/LIN-009/comparison.png) shows approvals on the left and conversions on the right. The private archive preserves the repository paths. Keep the supplied `local/linn_ending/` tree ignored. Its `native/` and `masters/` hold the original artwork, `review/` the previously approved previews and pre-fight stills, and `prompts/` the generator records. The current script and story.json supersede older text inside prompt archives. The videos show the original approvals.

For optional regeneration from the local originals run `./invenv.sh --with pillow python assets/linn_ending/convert.py`. It writes candidates only under `build/LIN-009/`. Compare both text directories with the committed sources before adopting any change. Keep disc-derived references and videos out of Git and release bundles.

## Remaining LIN-009 work

Confirm LIN-008 integration first. Resolve the live pack mapping, select, VS and victory placement, HUD palette and sprite layout, victory quotes, name tiles, course and rival triggers. Preserve the generic Shin Akuma exchange. Test the Charlie and Bison routes, all four ending transitions, picture-only flash, lettering and credits for P1 and P2 in 4 MiB Mednafen. Recheck Cammy and stock paths. Record hardware results separately. Portrait D remains exclusive to dialogue.
