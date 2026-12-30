# Dramatic Battle and Survival variants

Planning only, 2026-12-30. The two entry points and matchups are Colin's.
Names, recovery, pairings and the optional third route are proposals.

## What the player sees

Keep the two existing Mode Select rows. Show a choice immediately after confirming
a row, before fighter selection. Highlight the first choice on entry. Use the
game's confirm and cancel buttons. Cancel returns to the same row.

| Row | Choice | What happens |
| --- | --- | --- |
| Survival | Classic | Go directly to the existing Survival fighter select. |
| Survival | Dramatic | Pick your fighter and a partner once. Face the Survival opponents together. |
| Dramatic Battle | Team Up | Keep the existing partner pick and eight-fight course. |
| Dramatic Battle | Go Solo | Pick only your fighter. Face two CPU fighters together in each fight. |
| Survival | Go Solo (optional) | Face a new pair each fight under Survival rules. |

If the optional route ships, rename Survival's Dramatic choice to Team Up
so both menus read alike. Give Go Solo the caption “Fight two opponents at once.”
Keep the same number of button presses for Classic when no alternate is playable.
With no cart or 1 MiB, retain the existing Dramatic lockout and direct Survival
entry. With Dramatic disabled, leave both original paths untouched.

## DRA-033 · Dramatic Survival

1. **Trace stock first.** Start from [EXP-0029](../../../research/experiments/EXP-0029/select_gate.py)
   (Survival signature at 0x0604F3B3) and [EXP-0135](../../../research/experiments/EXP-0135/mode.py)
   (menu driver, verify row against build). Compare a win into fight two with a loss.
   Record opponent selection, round count, timer, life before and after recovery,
   meter, tally, end condition, retries and record writes. Vary damage to distinguish
   a flat award from a cap or other formula. Trace the transition writers before patching.
2. **Prove two fights with a fixed partner.** Let Survival choose the opponent
   and advance exactly once. Bypass Arcade course, dialogue and continue hooks.
   Carry each fighter's remaining life separately. Apply stock recovery to each
   survivor, capped at full. A KO lasts for the run. If only the CPU partner
   survives, let it finish the fight and give pad 1 control of it next fight.
   Prove the handoff with distinct moves and no simultaneous AI input. If both
   fall, end the run. Test both KO orders and a double KO before adding menus.
3. **Wire the choice.** Reuse [EXP-0143](../../../research/experiments/EXP-0143/README.md)
   for partner selection and preserve existing CPU or pad 2 support. With two
   humans the survivor keeps their own pad. Keep Survival's roster restrictions
   until extra fighters are proven. Verify a complete course or, if endless,
   a cycle and loss, including a timeout and return to Classic. Keep variant
   results out of Classic records. Compare Classic against the same seed and inputs.

## DRA-034 · Go Solo in Dramatic Battle

Independent of Survival. Start with [individual life](../../../research/experiments/EXP-0099/README.md)
and [course progression](../../../research/experiments/EXP-0100/README.md).

1. **Prove one fight.** Try pad 1 on the existing lone fighter and CPU control
   on both teammates. This preserves the engine's team relationships. Check
   whether input, facing, AI targets, winner flags or camera assume P1 is on
   the team. If so, isolate each assumption before deciding to reverse team
   membership. Keep the human on the left in the finished mode.
2. **Prove both KO orders.** Each CPU has its own life and the team keeps its
   existing meter rules. Either can finish alone. Both must fall for a KO win.
   Human KO loses immediately. Test throws, cross-ups, projectiles, supers,
   friendly fire prevention, simultaneous KO, timeout and draw against Team Up
   with sides exchanged. Verify HUD names, bars, voices and winner announcements.
3. **Build the course.** Use the human pick to generate the usual eight leads.
   Pair each lead with the next entry, wrapping at the end. For duplicate IDs
   scan forward to the next distinct fighter. Keep the lead's stage, portrait
   and line. Cache both IDs for a continue. Verify eight fights, loss, retry,
   final result and exit with no partner prompt or pad 2 takeover. Compare
   Team Up on the same course. Playtest pressure before tuning AI or damage.

## DRA-035 · Optional Go Solo Survival

Wait for both tasks. Keep the Survival opponent as lead. Choose a distinct
second CPU from a fixed rotation of eligible opponents indexed by fight number,
skipping the lead without consuming Survival RNG. Reuse Go Solo combat and
stock solo recovery. Count one win per pair. Compare lead order and recovery
against Classic with matched seed, damage and finish conditions. Verify either
CPU can survive the first KO, a loss ends correctly and records stay separate.

## Shared checks and order

Start with DRA-033's stock trace. Run only one reverse-engineering experiment
at a time. Share menu drawing and cancellation code, but keep course and team
assignment independent. Clear variant state on cancel, exit, reset and new mode.
Test backtracking from fighter select and repeated entry across both menus.

For each task run synthetic routing and state tests with `./invenv.sh python -m pytest`,
then cold-boot isolated stock Mednafen muted with no cart, 1 MiB and 4 MiB.
Capture matched inputs, life and meter transitions, results, frame pacing and
offline sound. Include a mixed pair and a mirror palette case. Confirm natural
wins and losses separately from forced transitions. Batch physical Saturn checks
for Colin after emulator acceptance. No release change follows from this plan.
