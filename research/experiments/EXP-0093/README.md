# EXP-0093 — Can Dramatic Battle be a mode on the disc?

Task: DRA-006 (stage 5 of the [EXP-0088 plan](../EXP-0088/README.md#plan))
Status: DONE
Confidence: CONFIRMED in Mednafen for the checks below. Not run on a console.

## Question

[EXP-0092](../EXP-0092/README.md) played whole matches with a third fighter added
to a saved fight. Can the disc itself offer that: a Mode Select row, a choice of
fighter, and a clear refusal without the 4 MiB cartridge, with every other mode
unchanged?

## Result

**Yes, stage 5 passes in Mednafen.** With `--dramatic on`, Mode Select has a
DRAMATIC BATTLE row. The chosen fighter and a partner fight M. Bison together.

| Check on the new mode | Result |
|---|---|
| 4 MiB: select, fight, win | Both rounds, bonus, "all clear", high-score name, title |
| Match lost | Winner's quote, "game over", title |
| All 30 fighters on the roster, and Classic Cammy, 6 seconds each | Load, fight and show the partner in other colours |
| CPU partner; pad 2 joining in a fight; one pad only | Work |
| No cartridge, 1 MiB | Row dimmed, "DRAMATIC NEEDS 4MB"; the cursor passes over it both ways |
| Speed in play, five runs | 3,040 main loops in 3,043 frames |
| After it: attract loop, Arcade, then the mode again | Work; no partner outside the mode, and the hooks are out |

The fighters were set by number just before loading, except Ryu, Ken, Charlie, Adon
and both Cammys, who were picked on the select screen. Bison's life was lowered by the
debugger to win and the partners' to lose.

| Release check on the other modes (cold boot) | No cart | 1 MiB | 4 MiB |
|---|---|---|---|
| Selection and a fight in Arcade, Versus and Training; selection in Survival and Akuma | pass | pass | pass |
| Classic Cammy, assisted Arcade clear to title and 6,000 attract frames | not run | not run | pass |
| Alpha Cammy, the same | pass | not run | not run |
| Cammy as P2, then a mirror, to Quit | pass | not run | not run |
| Classic mirror, two rounds, Quit | not run | not run | pass |
| Gen Music, Zangief, Rose and Ryu routes | not run | not run | pass |

The routes' log equals 0.3.0's apart from frame numbers and life. Akuma Mode was also
played to its own ending scene, with its own labels.

## How it works

[dramatic.py](dramatic.py) adds the mode as the last build step,
`--dramatic on` (default `off`).

Akuma Mode already is one choice of fighter, one fight, then "all clear" or "game
over". Its flag, `0x0604F3B8`, is only tested for zero in
the stock game, so 2 there means Dramatic Battle and the stock flow does the rest.

- **Mode Select.** The row stands under Akuma Mode. With any cartridge but 4 MiB it
  is dimmed, reads "DRAMATIC NEEDS 4MB", and the cursor passes over it. The game
  asks the cartridge's own number at `0x24FFFFFF` (`5C` for 4 MiB).
- **The fight.** The opponent is always M. Bison on his stage. The partner is a copy
  of the chosen fighter in that fighter's other colours; Cammy's partner is pink,
  or green if she is pink herself.
- **Who plays the partner.** The CPU, until pad 2 is used, then pad 2 until the fight
  ends. Fighters without CPU scripts (both Cammys and the alternate versions, `15`
  and up) copy pad 1 instead.
- **Loading.** `DRAMA.Z` (8,852 bytes, new) holds stages 2 to 4's code. It is loaded
  before the fighters. The partner needs a copy of P1's code at a cartridge address.
  Each fighter's file for side 2 differs from the one for side 1 only in its own
  addresses, so comparing the two shows which longs to move.
- **Leaving.** Hooks into the game go in after the fight's files have loaded and come
  out when the fight ends.

## Changes to the disc

Three files: `0.BIN`, `SELECT.Z` and the new `DRAMA.Z`.

| Address in `0.BIN` | Original | New | Purpose |
|---|---|---|---|
| `0x0600B310`–`0x0600B5EB` | zero | code, texts, tables | The part that stays in memory |
| `0x060275F8` | `0604CC64` | `starts` | What each row starts |
| `0x06027EB4`, `0x06028060` | `0604CD4C` | `rows` | The rows |
| `0x06027EB8` | `0601DD6A` | `print` | Shows the row as allowed with 4 MiB |
| `0x0604CD8C` | `06027EDC` | `move` | The cursor passes over it without |
| `0x06027E0A` | `7C1C` | `7C20` | Two more rows drawn |
| `0x06027F2E` | `E507` | `E508` | The last row's number |
| `0x0604CCEE` + 12 × 0–7 | lines 2, 6, 9, 12, 15, 18, 21, 24 | 1, 4, 7, 10, 13, 16, 22, 25 | Room for the row, at line 19 |
| `0x0602EED8` | `060430DC` | `fight_name` | "DRAMATIC" in the fight |
| `0x0601EABC` | `0600BCBC` | `opponent` | M. Bison, without the talk |
| `0x0601EAD0` | `0600DE04` | `fighters` | Load `DRAMA.Z`, then the fighters |
| `0x0601EAD8` | `0600DC98` | `stage` | Put the hooks in, then the stage |
| `0x0604EB90`, `EBA8`, `EBC4`, `EBDC` | `0602F9C2` | `clear` | No Akuma scene after "all clear" |

| Address in `SELECT.Z` | Original | New | Purpose |
|---|---|---|---|
| `0x060663BC` | `0606C2F4` | `select_name` | "DRAMATIC MODE" on the select screen |
| `0x06068FDA` | `27788B06` | `47018906` | Only flag 1 takes the roster without Cammy |
| `0x06066A6C` | `60302008` | `63302338` | Read the flag into r3 |
| `0x06066A74` | `85427001` | `8542303C` | Go on by the flag's value, past Akuma's picture |
| `0x06066A7A`–`0x06066A89`, `0x06066AB8` | six clears | the same, one place later | Room to start the wipe's countdown at `0x0604F374` |

The labels' addresses are in `resident()`. The hooks that go in for a fight are
EXP-0092's, listed in `STOCK` with their original values.

## Faults found and fixed

- **Arcade hung while loading its first fight.** The runs stopped there, before any
  later mode. The hook at `0x0601EABC` used r3 for
  its jump. EXP-0066's guard at the stock address expects the caller's r3 there and
  called itself until the stack ran over the game. Dramatic Battle never reaches
  that line, so only the checks of the other modes showed it. A
  [unit test](../../../tests/unit/test_exp0093_dramatic.py) now covers it.
- **The partner first had P1's own colours.** Ryu's two sets share their first eight
  colours, and the comparison stopped there.
- **Akuma's picture and "Australia" came after the choice of fighter**, as in his own
  mode. Skipping them first left the next wipe counting down from 0, which wraps.
- **Test scripts, not the game.** `pick cammy` pressed the wrong button and left her
  square. A saved state from an earlier build brought its old `0.BIN` along, so runs
  that leave the mode must start from a cold boot. `vs_routes.sh` counts rows up from
  OPTION and needs `GOLD_UP=5` here.

## A crash found on the way, not from this mode

In Akuma Mode, with Akuma's life set to 1 by the debugger, one exact run reset the
console in the frame where he hit Ryu. It repeats on 0.3.0 and on this build, with
either cache setting. Without the edit it did not happen, and two other edited runs
passed. Whether normal play can reach it is unknown
([open question](../../../docs/known_unknowns.md)).

## Limits

- Mednafen only. No console run.
- One opponent and stage. No story, no ending, no choice of partner.
- The partner is a copy of P1; EXP-0092's other limits stand.
- Dan and Sakura start almost on one spot with their partner, since their entrances
  move them.
- With EXP-0092's rules, time over was not run again here.
- P1's name stays on the left; the arcade alternates the two.
- The mode is not in a release. `--dramatic` defaults to `off`, and that build's
  Track 1 is still 0.3.0's, `2fdc8f13…f8c7`.

## Reproduction

```sh
r=research/experiments/EXP-0093
bash $r/build.sh build/EXP-0093/release
export GOLD_IMAGE=build/EXP-0093/release
bash $r/start.sh NAME                      # GOLD_CART=none or extram1 for the others
w="./invenv.sh python $r/play.py local/evidence/EXP-0093/NAME"
h=toward,toward+a,b,toward,c,-,toward+x,a
$w menu "row 6" "pick 00" "wait 3000" "save start" "speed 600 $h -" state
$w "load start" "win 6000 $h" "until 2 6000" "watch 9000"
QA=EXP-0093 RELEASE=dramatic bash research/experiments/EXP-0084/qa.sh \
  select-{none,extram1,extram4} classic-extram4 cammy-none mirror-extram4 p2-none
GOLD_UP=5 QA=EXP-0093 RELEASE=dramatic bash research/experiments/EXP-0084/qa.sh \
  routes-extram4
```

Evidence stays under `local/evidence/EXP-0093/`, listed in
[evidence.tsv](evidence.tsv).
