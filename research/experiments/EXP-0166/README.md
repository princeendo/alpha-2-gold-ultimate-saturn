# EXP-0166 — Hardware intake and Versus re-entry

Complete for reproduction only. Colin reported no specific failure on the
[planned checks](../EXP-0165/sheet.md) and nine additional observations
on SFA2G-DRA-035. This is a general report, without itemized sign-off.
See the [ledger](../../../TASKS.md#hardware-follow-up) for each retest.

## Versus

Used the unchanged [EXP-0165 disc](../EXP-0165/README.md), both tracks
and CUE verified against SHA256SUMS. Instrumented Mednafen 1.32.1
(EXP-0089 launcher for exception logging), muted, 4 MiB. Controller
inputs with screenshots and read-only probes, no state reload or game
memory writes. Run in bash with a fresh name. The original run used
vs and paused between select and reenter in the same emulator.

```sh
export QA=EXP-0166 GOLD_IMAGE=build/EXP-0165/SFA2G-DRA-035
. local/session-tools/linn/env.sh
(cd "$GOLD_IMAGE" && shasum -a 256 -c SHA256SUMS)
bash research/experiments/EXP-0093/start.sh retry
w retry menu 'row 2' 'idle 480' 'snap list' 'save list'
./invenv.sh python research/experiments/EXP-0166/reentry.py "$E/retry"
stop retry
```

Expected a visible P2 name change on Start and a responsive fighter
list on the second entry. In local/evidence/EXP-0166/vs, alpha.png
and classic.png were pixel-identical despite P2 Classic selection
(rows and variants 19/4/2 and 18/30/1). Boss 1 cursor 19, fight loaded.
Pause, B, Down twice, A to quit, Start, Versus again. Black return.png.
First exception breakpoint in agent/events.log at frame 5633,
PC 06036EB4, PR 0600B76C, R3 0600B768. R3 matches EXP-0135's STUB
address. This does not identify the faulting instruction or establish
that either fighter or stage is necessary. Compare stock fighters on
Boss 1 first, then vary one selection per replay.

## Prior evidence and limits

- EXP-0162/assist/start06.png shows Adon left of Ryu with Sakura
  on the right at 99. Position alone cannot establish allegiance.
  start17.png shows Zangief facing right at the right edge. Movement
  on approach and EXP-0159's P1 cross-up check do not test CPU turning.
- EXP-0162/assist.log opens with 144 life each, 288 combined against
  144. Later P1 life can reflect carryover. HUD width and damage
  scaling need separate checks.
- EXP-0159 recorded 144 to 48 on a single-button super sequence.
  Its pass checked activation, not cost. Using the EXP-0158 unit
  fixture Live with P1 in R14 at rules_solo's meter entry, R5 +6
  returned +12 and -48 returned -96 (0xffffffa0). Check whether
  live debits reach this hook before attributing the loss to it.
- Triple Ryu colours and missing partner audio, Linn's Chun-Li call
  and the duplicate Linn selection glitch remain hardware reports.
