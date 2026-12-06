# Task Ledger

## Start here

**Next step · CAM-004, then BGM-003.** HW-001 is done. Colin ran the
[sheet](research/experiments/EXP-0028/sheet.md) on a Saturn on 2026-12-04
([results](research/experiments/EXP-0028/README.md#physical-results-2026-12-04)).
CAM-005 is done in Mednafen: the builder's default image offers Cammy from
a cold boot ([EXP-0029](research/experiments/EXP-0029/README.md)). The
same image requests her Arcade fights' stage cues and has the race fix
([EXP-0030](research/experiments/EXP-0030/README.md),
[EXP-0031](research/experiments/EXP-0031/README.md)). The 2026-12-06
[gate review](research/experiments/EXP-0031/README.md#gate-review-2026-12-06)
reopened CAM-004, because the music was never captured and not every stage
was covered with each cart. BGM-003 covers the quieter Arcade Gen level.
HW-002 rechecks all three on the next image.

```text
/goal Complete CAM-004 against the current committed ledger: on the default image, capture Cammy's Arcade stage music with sound and verify it offline against the stock streams, including one loop and the sound effects and voices, cover the missing stages per cart, run a matched stock-fighter control, then commit and push.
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
evidence. The combined image also has the 2026-12-04 physical run
(HW-001). Other builds have not been tested on hardware. Evidence for
EXP-0001 through EXP-0024 is in the 2026-12-03 homelab archive, and
evidence for EXP-0025 through EXP-0029 is in the 2026-12-05 archive. The
experiment images through EXP-0029 are in those archives too, including
the HW-001 image. Only EXP-0021 and EXP-0030 evidence, and the restored
EXP-0025 portrait input, remain in the checkout. Use
`local_agent_guidance.md` to restore the rest before reusing their
checkpoints.

| Feature | Verified scope | Evidence |
| --- | --- | --- |
| Gen Music | Options selects Saturn or Arcade for Gen's stage. Both loop and survive pause and round transition with no cart and 4 MiB. Cold boot defaults to Saturn. | [EXP-0021](research/experiments/EXP-0021/README.md) |
| Zangief animation | In Versus against P2 Rose, P1 Zangief's standing jab shows six poses with 4 MiB and five with 1 MiB or no cart. Whiff duration and timer cadence were measured. | [EXP-0019](research/experiments/EXP-0019/README.md) |
| Rose audio | Against Zangief in either Versus slot, light Soul Spark plays the mirror call and projectile sound. Reselecting Rose versus Ryu restores the stock mix. | [EXP-0014](research/experiments/EXP-0014/README.md) |
| Cammy | With the stock unlock set, Arcade selects Cammy from the Bison cell. With no cart or 4 MiB she wins through Charlie and Bison, shows her own WINNER screen, and returns to title through the stock credits and ranking. Continue, reselection, and game over work. She has no ending story, secret challengers, or pre-final boss demo. | [Arcade run](research/experiments/EXP-0026/README.md) · [First win](research/experiments/EXP-0025/README.md) |
| Combined image | One image carries Gen Music, the 4 MiB Zangief jab, Rose's Soul Spark, and Cammy's Arcade run. Each passes its prototype's checks with no cart and 4 MiB (the jab also with 1 MiB), with paced replays matched to the control runs. One paced 4 MiB Rose P2 trace has 15 of Zangief's 16 Lariat key-ons; the Rose prototype alone shows the same trace with no cart, so the count follows replay timing. | [EXP-0027](research/experiments/EXP-0027/README.md) |
| Default unlock | The builder's default image offers Cammy from a cold boot with the unlock byte clear: Arcade and Training on the M. Bison cell (Start twice), and a CAMMY row in the Versus list. Survival and Akuma keep the stock table. Stock cells and the first Start press are unchanged. Her clears, continue, and a stock Bison clear pass with no unlock write. The selection gate also passes with 1 MiB and when booting with a stock-disc save. No cart, 1 MiB and 4 MiB, Mednafen only. | [EXP-0029](research/experiments/EXP-0029/README.md) |
| Hardware run | On an NTSC-J Saturn with a Satiator, the combined image passed H1–H6 with no cart and 4 MiB: Gen Music in both settings, Rose's Soul Spark in both orders, and reselect. The checks were by eye and ear, with no recording. The jab pose count was not judged. With 4 MiB, the stock `CAM` unlock and a Cammy Arcade clear worked. The unlock was lost at power off, and her fights played her music on every stage. Mednafen reaches every sheet route with no cart and 4 MiB. | [EXP-0028](research/experiments/EXP-0028/README.md#physical-results-2026-12-04) · [Sheet](research/experiments/EXP-0028/sheet.md) |
| Cammy stage music (partial) | In the builder's default image, each logged Cammy Arcade fight requests its stage's stock cue and loads its stream names, with no cart, 1 MiB and 4 MiB. Versus and Training request her theme, Bison's requests follow the stock table, and the Gen choice applies on Gen's stage. Interrupts are masked across a stock object-list race in ten stage overlays, which faulted her 4 MiB Gen → Dhalsim transition in 18 of 24 timing offsets; with the fix it passes all 24 and the stage objects match the unfixed image at 15-frame samples. Not yet shown: audible playback, loops, sound effects and voices, stage `01`, and a matched stock-fighter control. Mednafen only. | [EXP-0030](research/experiments/EXP-0030/README.md) · [EXP-0031](research/experiments/EXP-0031/README.md) |
| EX comparison | Stock Versus already supports reselection and a win/loss tally. Training already supports recording and replay. Same-pair rematch ranked first among the QoL candidates. | [EXP-0022](research/experiments/EXP-0022/README.md#prototype-order) |

## Open tasks

### CAM-004 · Give Cammy's Arcade fights the opponent's stage music

**READY** · Reopened by the 2026-12-06 gate review. Physical difference from HW-001.

- **Result so far:** [EXP-0030](research/experiments/EXP-0030/README.md) found that the stock request gives cue `3C` whenever either fighter is `1E`, in every mode. Its 58-byte `0.BIN` change uses the stage word in Arcade. On Colin's decision (2026-12-06), [EXP-0031](research/experiments/EXP-0031/README.md) masks interrupts across the stock object-list race that this exposed, in ten stage overlays. From the failing checkpoint all 24 timing offsets pass. On the default image, 66 logged fights in eight cold-boot routes with no cart, 1 MiB and 4 MiB loaded their stage's stream names, and every logged request was its stage's cue. Versus and Training requested `3C`, and Gen Music applied on Gen's stage.
- **Gate review (2026-12-06):** two read-only reviews of `ed4e6e1` found the code and memory use sound, but the gate not met ([details](research/experiments/EXP-0031/README.md#gate-review-2026-12-06)). The evidence is request breakpoints and RAM name buffers, not sound. Rounds were ended after about 1.5 s, so no loop ran. Sound effects and voices were not checked. On the default image no route reached stage `01`; no-cart routes missed `0D` and `0F`, and 4 MiB routes missed `04` and `0D`. Stock fighters have no matched control. The review also found an unpatched eleventh copy of the race window in `OPENING.Z`.
- **Finish** when, on the default image with no cart and 4 MiB in Mednafen:
  - a capture with sound of Cammy Arcade fights, verified offline against the decoded stock streams, shows her stage's music through at least one loop, with her sound effects and voices present;
  - every stage her courses can draw has a logged fight with each cart, including `01`;
  - a stock fighter's matched route (same course and cart) on the EXP-0029 `--cammy-music theme` image and on the default image gives the same cues;
  - the Gen Music choice still applies on Gen's stage.
  The physical check belongs to HW-002. Decide separately whether `OPENING.Z` needs the same fix (see [known unknowns](docs/known_unknowns.md)).

### BGM-003 · Match the Arcade Gen music level to the Saturn arrangement

**READY** · Physical difference from HW-001.

- **Observation:** on hardware, the arcade arrangement of Gen's theme sounded "a little quieter than Saturn" with both carts. Its level has not been measured.
- **Start** by measuring the loudness of one loop body in the decoded `S3D0`/`S3D1` and `S120`/`S121` streams, and in matched Mednafen captures. See [EXP-0005](research/experiments/EXP-0005/README.md) and [EXP-0021](research/experiments/EXP-0021/README.md). Decide whether to scale the arcade PCM at build time, and with what tolerance.
- **Finish** when the two choices are within the stated tolerance offline and in a Mednafen capture, with no clipping and with loops and transitions unchanged. The physical check belongs to HW-002.

### HW-002 · Recheck the HW-001 differences on hardware

**BACKLOG** · Requires CAM-004 and BGM-003 on the default image (EXP-0029 unlock, EXP-0031 stage music), in one verified image.

- **Start** with a short sheet for the new image. It should cover Cammy from a cold boot in Arcade, Versus, and Training (no clear or initials), her stage music against two or three opponents, the Gen Music levels, and an H1–H6 regression pass. A capture with sound would also settle the H4 pose count and the H5 mirror samples. The HW-001 checks were by eye and ear with no recording, so those two items remain unconfirmed.
- **Finish** when the tester records the console, boot method, build, and no-cart and 4 MiB results for each case.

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
| HW-001 | DONE | INT-001 | [EXP-0028](research/experiments/EXP-0028/README.md) prepared the sheet and reached every route in Mednafen. On 2026-12-04 Colin ran it on an NTSC-J Saturn with a Satiator (beta firmware 157): H1–H6 passed with no cart and 4 MiB, and the Cammy unlock and clear passed with 4 MiB. The unlock was lost at power off, and Cammy's fights played her music on every stage. The differences are tracked in CAM-004, CAM-005, BGM-003, and HW-002. |
| CAM-005 | DONE | CAM-003, HW-001 | [EXP-0029](research/experiments/EXP-0029/README.md) finds the readers of the unlock byte `0x0600CC3A` and removes the two branches that decide selection (`SELECT.Z` `0x06068FCE` and `0.BIN` `0x06014D70`, four bytes). From a cold boot with the byte clear, with no cart and with 4 MiB, Arcade and Training select Cammy from the M. Bison cell and Versus lists her. Survival and Akuma keep the stock table. Stock cells are unchanged, and her clears, continue, and a stock Bison clear pass in Mednafen. `--unlock earned` reproduces the EXP-0027 image. A gate review follow-up made the selection gate assert its result, and passed it with 1 MiB and when booting with a stock-disc save ([follow-up](research/experiments/EXP-0029/README.md#gate-review-follow-up-2026-12-05)). Colin accepted the other-mode rule on 2026-12-05. The physical check belongs to HW-002. |
| CAM-002 | DONE | CAM-001, IMG-001 | [EXP-0025](research/experiments/EXP-0025/README.md) verifies no-cart Arcade selection, her first win, a WINNER screen built from her stock roster portrait and palette, the four supplied quotes, the map, and the opponent-two fight in Mednafen. It also verifies throws in both directions, Spiral Arrow and Cannon Spike hits and voice samples, the locked Bison control, and a stock Bison regression. The archive slots fit every Cammy pair without a cart. |

Use `BACKLOG`, `BLOCKED`, `READY`, `IN_PROGRESS`, `DONE`, or `REJECTED`.
