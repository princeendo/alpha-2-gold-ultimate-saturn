# Go Solo and Survival
SFA2G-DRA-035 · 4 MiB · Start here

Copy the entire SFA2G-DRA-035 folder to the card. Keep both BIN files beside the CUE. Verify SHA256SUMS on the card and launch the CUE. Track 1 begins 8223bbd31d4b. Keep this test disc private.

Date __________  Saturn / region __________________  Loader / firmware __________________

Cartridge / switch position ________________________  Pads / settings ____________________

Use a tick for pass, X for fail and a dash for untested. Record the test ID and a clip for any failure. A lost fight alone is not a defect. Record the last pair reached even if you cannot clear a course.

## Menus and records
- [ ] A1  Cold boot with 4 MiB. Survival lists Classic, Dramatic and Go Solo. Dramatic Battle lists Team Up and Go Solo. Check Up/Down wrap, B cancel, re-entry and switching between menus.
- [ ] A2  In Classic Survival, pick one fighter, win a fight and lose. Check normal life recovery and ranking for a qualifying score. Photograph the records before testing the variants.

## Survival / Go Solo
- [ ] S1  Pick Ryu once. No partner prompt. P1 starts left against two distinct CPUs. Check names, portraits, HUD, separate opponent life, shared enemy meter, voices and mirror colours.
- [ ] S2  Beat the lead first. On another attempt beat the second CPU first. Each survivor can move, attack and take damage. Both must fall for a KO win. Pad 2 cannot take over.
- [ ] S3  Finish hurt. The counter advances once per pair. Only P1 recovers, with Classic-style recovery and remaining life carried forward. Both next opponents start fresh. Check meter carryover.
- [ ] S4  Lose with one CPU still standing. Expect results without Continue. Check Classic records against A2. Re-enter Classic and confirm normal one-on-one play.
- [ ] S5  If reachable, play through fight 18 without a reset. Check all transitions, final result, exit and records. Note the pair and fight number if interrupted. Best reached __________

## Survival / Dramatic
- [ ] D1  Choose Ryu and Chun-Li with A for green. Win with both hurt. Check both names, colours, separate life and recovery, shared meter and one advance. Try a matching pair for colour clashes.
- [ ] D2  Let the partner fall and finish with P1. Next fight is solo. Reverse the order and let the partner win. The surviving partner keeps the chosen colour and responds to pad 1.
- [ ] D3  With a human partner on pad 2, lose P1 and finish with the partner. Check that pad 2 keeps control next fight. Start a fresh game afterward and verify pad 1 works again.
- [ ] D4  Check timeout, team loss, exit and unchanged Classic records. If reachable, check the fight 18 clear. Note slowdown, missing sprites, muted voices or stalls during loads.

# Dramatic Battle and Linn
SFA2G-DRA-035 · 4 MiB · Combat and regression checks

## Dramatic Battle / Go Solo
- [ ] G1  Pick one fighter. Check the lead's portrait, dialogue and stage. Try both enemy KO orders. P1 KO loses immediately. Test time expiry against combined enemy life and a draw if possible.
- [ ] G2  Try throws on each CPU, crossing between them, projectiles and supers. Check facing, camera, hit effects, friendly fire, voices, KO and round calls. Pad 2 must not join or take over.
- [ ] G3  Note both opponents and the stage in fight two. Lose, continue and reselect the same fighter. Both opponents and the stage should repeat. No partner prompt.
- [ ] G4  If reachable, complete eight fights. The next lead normally joins the current lead, skipping duplicates. Fight eight wraps to the first lead. Check COMPLETE bonus, title and clean re-entry.

## Dramatic Battle / Team Up
- [ ] T1  Choose Ryu with Linn for two fights. Check partner selection, opening talk, both names, individual life, shared meter, voices, colours and normal advancement. Try two pads.
- [ ] T2  Pick Linn first, then Alpha Cammy and Classic Cammy in separate runs. Check two fights each. No reset. CAMMY stays on the partner nameplate until transition. Linn's face points toward the timer.
- [ ] T3  Repeat partner colours with X and A. Alpha should be blue and green respectively. Classic should be green with red beret and white with pink beret. After a fire hit, colours return to normal.
- [ ] T4  Check Linn can fill and spend super meter. Reverse to Classic Cammy first and Linn second. Shared meter stays visible. Try Rose with Alpha Cammy as a second crash check.

## Linn selection and moves
Outside Versus, press Start three times on Chun-Li for Linn. On M. Bison press Start twice for Alpha Cammy or three times for Classic. In Versus, Linn is below Cammy, one Up from Ryu.

- [ ] L1  In Arcade and Training, check LINN, select portrait, mini-sprite, VS art, HUD, winner art and idle animation. Look for bad tiles, jitter, timer overlap, flicker and unusual loading delays.
- [ ] L2  Facing right, try forward + heavy punch at range. No meter cost on block. Try every strength of quarter-circle forward + punch (1/2/2 shots) and forward, down, down-forward + punch.
- [ ] L3  Try quarter-circle back + punch, back quarter-circle + kick, and forward quarter-circle + kick at all strengths. Check animation, hit effects and Linn's voice.
- [ ] L4  Try double quarter-circle forward + punch or kick and double quarter-circle back + punch. Test a jumping opponent. Compare slowdown to Chun-Li. Check all four win quotes over multiple wins.

# Arcade, sound and fallback
SFA2G-DRA-035 · Longer checks and results

## Linn on 4 MiB
- [ ] L5  Start Arcade on pad 2 alone. Check the right-side portrait and controls. Lose and continue. Look for a dim costume-matched figure, Linn's cry on Start and cursor returning to Linn.
- [ ] L6  Check fight one advances, especially if Gen appears first. Without the rival conditions, expect Ryu at fight seven. On a clean run earn five super-combo KOs with no lost rounds or continues. Check Charlie's insertion, five lines and costume-matched portrait.
- [ ] L7  Check Bison's five-line conversation and portrait, or Shin Akuma first if earned. After victory check four ending pictures, twelve messages, two sword flashes in picture two, music hits in sync, credits, Linn's ranking portrait and return to title.
- [ ] L8  Versus with two pads. Try Linn on both sides, then Linn against Chun-Li and Dhalsim. Fire repeatedly against shots and flames. Check distinct colours, voices and wins on Linn's own row. Enter another mode immediately afterward.
- [ ] L9  Use Linn in Survival and in Akuma Mode. In Akuma Mode try five fights or ten minutes of repeated shots from both sides. Watch for resets. Open Gallery, then play Arcade as Classic Cammy.

## Stereo and transitions
- [ ] M1  Listen to Linn's stage for two minutes. Check stereo, loop, voices and effects. Her ending should play Across the Gate. No select-screen name call is expected.
- [ ] M2  Set GEN MUSIC to ARCADE. Check Gen and Cammy against the arcade stereo reference if available. Record left/right audio if unsure. Compare with Saturn music. Check loops, pause, round changes, effects and voices.

## Cartridge fallback
- [ ] F1  Power off before changing cartridges. With no cart, Dramatic Battle is unavailable. Survival goes directly to Classic. No Linn on Chun-Li or below Cammy in Versus. Win as Chun-Li.
- [ ] F2  Repeat F1 with 1 MiB if available. Power off and restore 4 MiB. Check both submenus and Linn return. A saved ranking may show Chun-Li until character select has loaded.

## Report
For a reset, freeze or corrupt screen, capture the last action, then power cycle before retrying. Include audio for voice or music issues. Mark conditional checks you could not reach as untested.

ID ______  Mode / fight __________  Fighters / colours __________________  Pad __________

Last input ___________________  Expected / observed __________________________________

Repeats after cold boot? ____________  Photo or video __________________________________
