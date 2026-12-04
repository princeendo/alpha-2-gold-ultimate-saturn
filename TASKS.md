# Task Ledger

## Start here

**Next goal · INT-001.** Cammy's Arcade run is complete in Mednafen
(CAM-003). The three working prototypes and the Cammy build still have
separate images, and their program edits overlap.

```text
/plan Plan INT-001 in TASKS.md. Map the four builders' program edits and disc additions, then propose a collision-free layout and matched emulator checks.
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
| EX comparison | Stock Versus already supports reselection and a win/loss tally. Training already supports recording and replay. Same-pair rematch ranked first among the QoL candidates. | [EXP-0022](research/experiments/EXP-0022/README.md#prototype-order) |

## Open tasks

### INT-001 · Combine the three verified prototypes

**READY** · Requires AUD-002, ANI-002, and BGM-002. Cammy is optional (CAM-003).

- **Start** by comparing the [Rose builder](research/experiments/EXP-0014/build_native.py), [animation builder](research/experiments/EXP-0019/build_anim.py), and [music builder](research/experiments/EXP-0021/build_selector.py). Rose's 416-byte hook starts at `0x0600BA00`. The animation wrapper occupies 116 bytes at `0x0600BA40`. Map inherited hooks, branch targets, and appended file extents before choosing their combined locations.
- **Finish** with one reproducible image from the pinned base. Record component hashes and a disc-layout audit. On that image reproduce the Gen choices with no cart and 4 MiB, the six/five-pose jab across all three cart cases, and Rose's two sounds in both player orders with stock reselection. Use the three experiment records above as controls. Include a ready Arcade or QoL change in the hardware batch only if its own acceptance checks pass. The [Cammy Arcade builder](research/experiments/EXP-0025/README.md#binary-changes) also edits `SELECT.Z`, `PL1E0.Z`, `PL1E1.Z`, `0.BIN` at `0x0600E09A..0x0600E0D3`, `0x0600E164`, `0x0600E180`, and `0x0600BF40..0x0600BFE3`, and appends `CDMWUS1E.PAK`. The [Cammy clear builder](research/experiments/EXP-0026/README.md#binary-changes) adds `0.BIN` routines at `0x0600B990..0x0600B9FB`, `0x0600BF10..0x0600BF3B`, and `0x0600BFE4..0x0600BFFF`, a call-site edit at `0x0601EA0E..0x0601EA17`, and literals at `0x0601EABC`, `0x0601EC3C`, `0x0602FA1C`, and `0x0602FA44`. The 0.BIN header word at `0x06008004` holds `0x0600B98C`, the start of that free run; its use is unknown.

### HW-001 · Run the first grouped physical Saturn checks

**BACKLOG** · Requires INT-001 and access to a physical Saturn.

- **Start** with the verified combined image's hashes and a playable test sheet derived from INT-001. Include expected observations for a cold boot, both Gen settings, the Zangief jab, Rose's Soul Spark, and a repeated match or reselect. See the [hardware cadence](docs/enhancement_plan.md#hardware-test-cadence).
- **Finish** when a tester records the console, boot method, exact build, no-cart and 4 MiB results, and any differences from Mednafen for each case. A prepared sheet is the handoff point if hardware is unavailable. Leave the physical results pending.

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
| CAM-002 | DONE | CAM-001, IMG-001 | [EXP-0025](research/experiments/EXP-0025/README.md) verifies no-cart Arcade selection, her first win, a WINNER screen built from her stock roster portrait and palette, the four supplied quotes, the map, and the opponent-two fight in Mednafen. It also verifies throws in both directions, Spiral Arrow and Cannon Spike hits and voice samples, the locked Bison control, and a stock Bison regression. The archive slots fit every Cammy pair without a cart. |

Use `BACKLOG`, `BLOCKED`, `READY`, `IN_PROGRESS`, `DONE`, or `REJECTED`.
