# Task Ledger

## Start here

**Next step · HW-001 physical run (Colin).** The
[HW-001 sheet](research/experiments/EXP-0028/sheet.md) covers the EXP-0027
image. In Mednafen, every case was reached with only the pad and the stock
menus, including the Versus STAGE SELECT and the stock `CAM` unlock
(EXP-0028). Colin runs the sheet on a Saturn with no cart and with 4 MiB,
then returns the setup table and results. The image is on his Satiator
card in `SFA2G-HW-001`, verified by SHA-256 after a remount.

```text
/goal Record Colin's HW-001 sheet results in TASKS.md and EXP-0028, separately from the emulator results, and open a task for each difference.
```

Use the task ID with either command. For a plan, identify the first
controlled check and the evidence that would settle it. For a goal, follow
the [operating contract](AGENTS.md) through verification, commit, and push.
Keep one reverse-engineering experiment active at a time. If blocked,
record the missing input or observation and the smallest check that
would let the task resume.

## Current state

The pinned base is *Street Fighter Collection* (USA), Disc 2,
`T-1222H V1.000`. The [no-op build](research/experiments/EXP-0002/README.md)
reproduces the stock CUE and tracks. The following results have emulator
evidence. Physical Saturn verification is pending. Evidence for EXP-0001 through EXP-0024
and the experiment images are in the 2026-12-03 homelab archive. Use
`local_agent_guidance.md` to restore them before reusing their checkpoints.

| Feature | Verified scope | Evidence |
| --- | --- | --- |
| Gen Music | Options selects Saturn or Arcade for Gen's stage. Both loop and survive pause and round transition with no cart and 4 MiB. Cold boot defaults to Saturn. | [EXP-0021](research/experiments/EXP-0021/README.md) |
| Zangief animation | In Versus against P2 Rose, P1 Zangief's standing jab shows six poses with 4 MiB and five with 1 MiB or no cart. Whiff duration and timer cadence were measured. | [EXP-0019](research/experiments/EXP-0019/README.md) |
| Rose audio | Against Zangief in either Versus slot, light Soul Spark plays the mirror call and projectile sound. Reselecting Rose versus Ryu restores the stock mix. | [EXP-0014](research/experiments/EXP-0014/README.md) |
| Cammy | With the stock unlock set, Arcade selects Cammy from the Bison cell. With no cart or 4 MiB she wins through Charlie and Bison, shows her own WINNER screen, and returns to title through the stock credits and ranking. Continue, reselection, and game over work. She has no ending story, secret challengers, or pre-final boss demo. | [Arcade run](research/experiments/EXP-0026/README.md) · [First win](research/experiments/EXP-0025/README.md) |
| Combined image | One image carries Gen Music, the 4 MiB Zangief jab, Rose's Soul Spark, and Cammy's Arcade run. Each passes its prototype's checks with no cart and 4 MiB (the jab also with 1 MiB), with paced replays matched to the control runs. One paced 4 MiB Rose P2 trace has 15 of Zangief's 16 Lariat key-ons; the Rose prototype alone shows the same trace with no cart, so the count follows replay timing. | [EXP-0027](research/experiments/EXP-0027/README.md) |
| Hardware sheet | Sheet H1–H7 for the combined image uses only the pad and the stock menus. Versus stages come from the stock STAGE SELECT (A on both pads), and Cammy comes from the stock `CAM` unlock after a Bison clear. With no cart and 4 MiB, each route reaches the stage, music, fighter archives, and added files of its EXP-0027 gate run. Physical results are pending. | [EXP-0028](research/experiments/EXP-0028/README.md) · [Sheet](research/experiments/EXP-0028/sheet.md) |
| EX comparison | Stock Versus already supports reselection and a win/loss tally. Training already supports recording and replay. Same-pair rematch ranked first among the QoL candidates. | [EXP-0022](research/experiments/EXP-0022/README.md#prototype-order) |

## Open tasks

### HW-001 · Run the first grouped physical Saturn checks

**BLOCKED** on Colin's physical run. The [sheet](research/experiments/EXP-0028/sheet.md) is prepared, and its routes pass in Mednafen ([EXP-0028](research/experiments/EXP-0028/README.md)).

- **Start** with the [EXP-0027](research/experiments/EXP-0027/README.md) image (Track 1 `775037cc…c494`, original Track 2 and CUE) and a playable test sheet derived from its gate. Include expected observations for a cold boot, both Gen settings, the Zangief jab, Rose's Soul Spark in both orders, a repeated match or reselect, and Cammy's Arcade clear. Ask the tester to note whether Zangief's Lariat sounds the same with no cart and 4 MiB in the Rose P2 match. The emulator shows its key-on count varying with replay timing on both the combined and Rose-only images, so a difference is not expected to follow the cart. See the [hardware cadence](docs/enhancement_plan.md#hardware-test-cadence).
- **Done so far (emulator):** EXP-0028 rebuilt the image with the recorded hashes and repeated the design-review failure case (`--layout prototype` exits 1 on the Rose/animation collision). It wrote sheet cases H1–H7. With no cart and 4 MiB it reached every Versus case through STAGE SELECT, with the stage words, music, fighter archives, and packed SETs of the gate runs. It unlocked Cammy through a Bison clear and `CAM` initials, then selected her from the Bison cell.
- **Satiator card (2026-12-04):** the three EXP-0027 files are in `SFA2G-HW-001` on Colin's Satiator SD card, with a `SHA256SUMS` file. All three hashes matched after the card was unmounted and remounted. The stock `Street Fighter Collection (USA) (Disc 2)` entry was left unchanged.
- **Finish** when a tester records the console, boot method, exact build, no-cart and 4 MiB results, and any differences from Mednafen for each case. Leave the physical results pending until then. **Unblock:** Colin runs the sheet on a Saturn from the Satiator entry. The Satiator replaces the CD drive, so the cartridge slot stays free for the 4 MiB cart (the SoR collection checked this coexistence in its EXP-0053). H7 can be cut to one cart if two Arcade clears per cart are too long.

### QA-001 · Verify the selected release scope

**BACKLOG** · Requires selected release features and their verified builds. Reuse HW-001 results for matching build hashes and cases.

- **Start** by naming the features and coverage intended for this release. Use the [enhancement plan](docs/enhancement_plan.md#release-evidence) and [open questions](docs/known_unknowns.md) to identify uncovered cases. Give each newly selected cue, matchup, or QoL change its own bounded task.
- **Finish** with a coverage table for the release build, including settings, modes, fighter order, event, old saves, transitions, and cart configuration as applicable. Record emulator and physical results separately, exercise no cart and 4 MiB, and list known exceptions.

### REL-001 · Round-trip the release patch

**BACKLOG** · Requires QA-001.

- **Start** with the [release guide](release/README.md), source manifest, and QA-verified build hashes.
- **Finish** when a fresh copy of the pinned source patched with the documented xdelta package matches every intended output hash. Record patcher versions, components to retain, additional input identities if needed, compatibility, and application instructions.

## Candidates for a later plan

| Candidate | First bounded question | Starting evidence |
| --- | --- | --- |
| Same-pair Versus rematch | Can one action at the post-match list repeat the pair and settings while preserving the tally, mirror and mixed loads, and ordinary reselection? | [Ranked QoL candidates](research/experiments/EXP-0022/README.md#prototype-order) |
| Broader soundtrack | Which arcade cue matches one additional Saturn event? Establish the source, loop, transition, and stock fallback before extending the selector. | [Saturn stream map](research/experiments/EXP-0004/README.md) · [Gen comparison](research/experiments/EXP-0005/README.md) |
| Cammy content | Should a Cammy clear show her own ending, meet Shin Akuma or a rival, or get a pre-final boss demo? Choose the content, then build one piece through the stock script, `BDMUS`, or challenger tables. | [Deferred scope](research/experiments/EXP-0026/README.md#uncertainty-and-scope) |
| Broader fighter coverage | For one additional move or sound event, does a matched stock mirror/mixed comparison show a reproducible difference? | [Stock Zangief](research/experiments/EXP-0003/README.md) · [Stock Rose](research/experiments/EXP-0008/README.md) |

The [enhancement plan](docs/enhancement_plan.md#other-ex-and-quality-of-life-candidates)
retains the remaining EX candidates in priority order.

## Completed tasks

| ID | Status | Depends on | Acceptance criteria |
| --- | --- | --- | --- |
| ENV-001 | DONE | | Project guides, ignore rules, reproducible tooling, and synthetic tests are in place. |
| SRC-001 | DONE | ENV-001 | Catalog the Saturn Gold image components with sizes and SHA-256 hashes. Identify the region, product code, revision, and track layout. Select one patch base. |
| SRC-002 | DONE | ENV-001 | Identify the exact arcade music reference and document its provenance and relationship to the Saturn title. |
| REF-EX-001 | DONE | ENV-001 | Verify the EX kit and its media requirements against the supplied inputs. Record the Saturn comparison candidates. |
| EMU-001 | DONE | SRC-001 | Boot the untouched image in stock Mednafen. Record settings and repeatable checkpoints for menus, a match, music, and representative animation. |
| IMG-001 | DONE | EMU-001 | Prove a repeatable separate-output image workflow with a no-op build. Compare layout and hashes, then boot the derived image against the stock checkpoints. |
| BGM-001 | DONE | SRC-002, EMU-001 | Identify the Saturn music playback path. Map a representative stage cue and its transitions against the arcade reference. |
| BGM-002 | DONE | BGM-001, IMG-001 | [EXP-0021](research/experiments/EXP-0021/README.md) verifies native Gen Music selection, loops, pause/resume, round two, Quit, and matched non-music events with no cart and 4 MiB in Mednafen. |
| ANI-001 | DONE | EMU-001 | Compare stock Zangief mirror and mixed matchups. Record pose durations, move timing, and the cause of any repeatable difference. |
| AUD-001 | DONE | EMU-001 | Compare the same Rose voice and effect in stock mirror and mixed matchups. Check side, sample identity, playback and mix. Record the tested scope even if the result is negative. |
| MEM-001 | DONE | IMG-001 and either ANI-001 or AUD-001 | [EXP-0016](research/experiments/EXP-0016/README.md) measures stock fighter archive transfers and residency. [EXP-0017](research/experiments/EXP-0017/README.md) verifies bounded 4 MiB staging, 1 MiB and no-cart fallbacks, and a same-session mirror reselect in Mednafen. |
| AUD-002 | DONE | AUD-001, IMG-001 | Restore the confirmed light Soul Spark call and effect in a normal Rose–Zangief mixed match. [EXP-0014](research/experiments/EXP-0014/README.md) verifies both sides, overlapping stock Lariat and BGM, same-session fallback, and recovery from a missing SET. Physical tests belong to QA-001. |
| ANI-002 | DONE | ANI-001, MEM-001 | [EXP-0019](research/experiments/EXP-0019/README.md) verifies one additional standing jab pose, matched whiff duration and round timer cadence, and stock 1 MiB and no-cart fallbacks in Mednafen. |
| EX-001 | DONE | REF-EX-001, EMU-001 | [EXP-0022](research/experiments/EXP-0022/README.md) compares the stock Saturn and USA EX rc5 menus, roster access, Versus flow, and Training. It ranks a same-pair rematch, visible form access, and same-stage Training restart. |
| CAM-001 | DONE | EMU-001, REF-EX-001 | [EXP-0023](research/experiments/EXP-0023/README.md) verifies Cammy selection and combat in Training and the Arcade roster gate. [EXP-0024](research/experiments/EXP-0024/README.md) verifies the native unlock, Bison's route and clear, Cammy's stock route rows, and the ending table boundary. |
| CAM-003 | DONE | CAM-002 | [EXP-0026](research/experiments/EXP-0026/README.md) verifies a game over, a continue with reselection, and clears through Charlie and Bison with and without a continue, with no cart and with 4 MiB, each returning through credits and ranking to the title in Mednafen. Stock Bison's route through his own ending is unchanged. Cammy's ending content, secret challengers, and boss demo are deferred. |
| INT-001 | DONE | AUD-002, ANI-002, BGM-002, CAM-003 | [EXP-0027](research/experiments/EXP-0027/README.md) builds one reproducible image with all four prototypes. It records the component hashes and a disc-layout audit, and shows the review's Rose/animation byte collision. On that image the Gen choices (no cart and 4 MiB), the six- and five-pose jab (4 MiB, 1 MiB, none), Rose's two sounds in both orders with reselection, and Cammy's clears and continue pass in Mednafen. Paced replays matched to the controls, and wrappers validated on the control recordings, replace the host-clock replays. Physical results belong to HW-001. |
| CAM-002 | DONE | CAM-001, IMG-001 | [EXP-0025](research/experiments/EXP-0025/README.md) verifies no-cart Arcade selection, her first win, a WINNER screen built from her stock roster portrait and palette, the four supplied quotes, the map, and the opponent-two fight in Mednafen. It also verifies throws in both directions, Spiral Arrow and Cannon Spike hits and voice samples, the locked Bison control, and a stock Bison regression. The archive slots fit every Cammy pair without a cart. |

Use `BACKLOG`, `BLOCKED`, `READY`, `IN_PROGRESS`, `DONE`, or `REJECTED`.
