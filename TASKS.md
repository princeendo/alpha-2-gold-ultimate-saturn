# Task Ledger

## Start here

**Next step · Colin's sign-off of the release package.** REL-001 is done. On 2026-12-07 the 0.1.0 xdelta package turned a
fresh copy of the pinned source into the release image, Track 1
`7671b4fd31eaa1adafb1c1b6d1570b0786e308607ca698a8bdc28255ae2c8136`
with the stock Track 2 and CUE
([EXP-0036](research/experiments/EXP-0036/README.md)). The package is
`build/release/v0.1.0/alpha_2_gold_ultimate_0.1.0_xdelta.zip`
(`8ef518eb…2548`), and the [release guide](release/README.md) has its
instructions. Nothing is published or tagged. Three things are Colin's:
the physical check of a disc made from the package, the version label
(`0.1.0` from `pyproject.toml`), and publishing. REL-002, an optional `.ssp`
patch, is `BLOCKED` on runtime checks: the Windows patcher rebuilt it and
the disc passed static inspection, but its moved-file layout has not passed
the selection and music checks in Mednafen. The rebuilt image reached
the title sequence with no cart and 4 MiB. Explicit Start mapping and the F1
help shortcut showed no visible response to automated keypresses; the cause remains unproven
([EXP-0037](research/experiments/EXP-0037/README.md#windows-input-investigation-2026-12-07)).
The rebuilt image is on the Satiator card as `SFA2G-SSP-TEST`, with both
copied files hash-verified. Colin reports that Cammy selection and Gen music
in both settings passed on hardware with no cart and 4 MiB. The specified
Mednafen checks remain outstanding ([physical report](research/experiments/EXP-0037/README.md#physical-results-2026-12-07)).
CAM-007 is done ([EXP-0041](research/experiments/EXP-0041/README.md)).
The next Cammy step, CAM-008, waits on a decision that is Colin's. With
the wording kept, the supplied Bison and Dhalsim exchanges each need five
dialogue records, and a stock final or mid-boss scene has four. Either
allow a code change that gives Cammy's scenes a fifth record, or approve
shortened wording. To work on something else, plan one of the candidates
below.

```text
/plan <candidate>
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
(HW-001), and the builder's default image has the 2026-12-06 run
(HW-002, reported as a pass with no scan or recording). Other builds have
not been tested on hardware. Evidence for
EXP-0001 through EXP-0024 is in the 2026-12-03 homelab archive, and
evidence for EXP-0025 through EXP-0029 is in the 2026-12-05 archive. The
experiment images through EXP-0029 are in those archives too, including
the HW-001 image. Only EXP-0021 and EXP-0030 to EXP-0032 evidence, and the restored
EXP-0025 portrait input, remain in the checkout. Use
`local_agent_guidance.md` to restore the rest before reusing their
checkpoints.

| Feature | Verified scope | Evidence |
| --- | --- | --- |
| Gen Music | Options selects Saturn or Arcade for Gen's stage. Both loop and survive pause and round transition with no cart and 4 MiB. Cold boot defaults to Saturn. On the default image the arcade body plays within 0.1 LU of the Saturn body (BS.1770): +10.41 dB with a 2 ms peak limiter at -0.1 dBFS, no clipping, loop timing unchanged. The stock arcade level was 10.4 LU lower. | [EXP-0021](research/experiments/EXP-0021/README.md) · [Level](research/experiments/EXP-0033/README.md) |
| Zangief animation | In Versus against P2 Rose, P1 Zangief's standing jab shows six poses with 4 MiB and five with 1 MiB or no cart. Whiff duration and timer cadence were measured. | [EXP-0019](research/experiments/EXP-0019/README.md) |
| Rose audio | Against Zangief in either Versus slot, light Soul Spark plays the mirror call and projectile sound. Reselecting Rose versus Ryu restores the stock mix. | [EXP-0014](research/experiments/EXP-0014/README.md) |
| Cammy | With the stock unlock set, Arcade selects Cammy from the Bison cell. With no cart or 4 MiB she wins through Charlie and Bison, shows her own WINNER screen, and returns to title through the stock credits and ranking. Continue, reselection, and game over work. She has no ending story, secret challengers, or pre-final boss demo. | [Arcade run](research/experiments/EXP-0026/README.md) · [First win](research/experiments/EXP-0025/README.md) |
| Combined image | One image carries Gen Music, the 4 MiB Zangief jab, Rose's Soul Spark, and Cammy's Arcade run. Each passes its prototype's checks with no cart and 4 MiB (the jab also with 1 MiB), with paced replays matched to the control runs. One paced 4 MiB Rose P2 trace has 15 of Zangief's 16 Lariat key-ons; the Rose prototype alone shows the same trace with no cart, so the count follows replay timing. | [EXP-0027](research/experiments/EXP-0027/README.md) |
| Default unlock | The builder's default image offers Cammy from a cold boot with the unlock byte clear: Arcade and Training on the M. Bison cell (Start twice), and a CAMMY row in the Versus list. Survival and Akuma keep the stock table. Stock cells and the first Start press are unchanged. Her clears, continue, and a stock Bison clear pass with no unlock write. The selection gate also passes with 1 MiB and when booting with a stock-disc save. No cart, 1 MiB and 4 MiB in Mednafen; a hardware pass was reported in HW-002. | [EXP-0029](research/experiments/EXP-0029/README.md) |
| Hardware run | On an NTSC-J Saturn with a Satiator, the combined image passed H1–H6 with no cart and 4 MiB: Gen Music in both settings, Rose's Soul Spark in both orders, and reselect. The checks were by eye and ear, with no recording. The jab pose count was not judged. With 4 MiB, the stock `CAM` unlock and a Cammy Arcade clear worked. The unlock was lost at power off, and her fights played her music on every stage. Mednafen reaches every sheet route with no cart and 4 MiB. On 2026-12-06 Colin reported that the default image passed every HW-002 case: Cammy from a cold boot in Arcade, Versus and Training, her Arcade stage music over three fights, the Gen level through pause and round two, and H4–H6. No scan, setup table or recording came back. | [EXP-0028](research/experiments/EXP-0028/README.md#physical-results-2026-12-04) · [EXP-0034](research/experiments/EXP-0034/README.md#physical-results-2026-12-06) |
| Cammy stage music | On the builder's default image, Cammy's Arcade fights play their stage's stock music with no cart and 4 MiB: recordings of all 16 stages her courses draw, each identified offline among the image's 46 stream pairs, and one stream through intro, body and loop seam at the body length. Her sound effects and voices match the `theme` image key-on for key-on in a matched round. Versus and Training keep her theme. A stock fighter's matched route gives the same cues on both images, and the Gen choice applies on Gen's stage. Interrupts are masked across a stock object-list race in ten stage overlays. Mednafen; a hardware pass over three fights was reported in HW-002. | [EXP-0032](research/experiments/EXP-0032/README.md) · [EXP-0031](research/experiments/EXP-0031/README.md) · [EXP-0030](research/experiments/EXP-0030/README.md) |
| Release patch | The 0.1.0 xdelta package (`8ef518eb…2548`, patch `df25ab05…d35f`) applied to a fresh extraction of the original ZIP gives Track 1 `7671b4fd…c8136` with the stock Track 2 and CUE, equal to the direct build. xdelta3 3.2.2 is the only patcher tested; it refuses the patched track, a one-byte-changed source, Track 2 and a damaged patch. The patched copy passes the cold-boot selection gate in Mednafen with no cart and 4 MiB. Not published; no console has run a disc made from the package. | [EXP-0036](research/experiments/EXP-0036/README.md) · [Release guide](release/README.md) |
| EX comparison | Stock Versus already supports reselection and a win/loss tally. Training already supports recording and replay. Same-pair rematch ranked first among the QoL candidates. | [EXP-0022](research/experiments/EXP-0022/README.md#prototype-order) |

## Open tasks

| ID | Status | Depends on | Acceptance criteria |
| --- | --- | --- | --- |
| CAM-008 | BLOCKED | CAM-007 | Before her final against M. Bison, a Cammy Arcade run shows the supplied [Bison exchange](docs/cammy_arcade_scripts.md#final-m-bison-cam-008) through the stock demo path, replacing the current skip. No cart and 4 MiB; with and without a continue as stock behaves; a stock fighter's final demo unchanged. Blocked on Colin's decision: the exchange needs five records, one per speaker turn, and a final scene has four slots before the Shin Akuma records ([EXP-0041](research/experiments/EXP-0041/README.md#fit-of-the-supplied-scripts)). Either allow a code change that gives Cammy a fifth record, or approve shortened wording. |
| CAM-009 | BLOCKED | CAM-008 | When a Cammy Arcade run meets the stock mid-boss conditions, she fights Dhalsim after the supplied [Dhalsim exchange](docs/cammy_arcade_scripts.md#mid-boss-dhalsim-cam-009); a run that misses them does not. Needs a rival entry for ID `1E` (`0x0604B5B0` is indexed by fighter) and a narrower challenger guard. Win, loss and continue on that fight, no cart and 4 MiB, and a stock fighter's rival fight unchanged. At 32 characters the supplied exchange needs five records against four rival slots (EXP-0041), so the CAM-008 decision applies here too. `0x0604B5B0[1E]` reads `09` today. |
| CAM-010 | BLOCKED | CAM-008 | When a Cammy Arcade run meets the stock Shin Akuma conditions, she fights him before Bison after the generic exchange stock fighters see. The EXP-0026 failure (exception `0x06036EC4` as he walks in) does not occur. Win, loss and continue, then the Bison demo and final; no cart and 4 MiB; stock Bison's Shin Akuma route unchanged. |
| CAM-006 | BLOCKED | CAM-003 | Give a Cammy Arcade clear her own ending from the supplied transcript (edits allowed, such as "exceeded expectations"), packed into the image. [EXP-0039](research/experiments/EXP-0039/README.md) surveyed the stock format and the supplied video. Colin chose the stock framed layout (2026-12-07). [EXP-0040](research/experiments/EXP-0040/README.md) decoded the picture format: 16x16 sixteen-colour tiles with per-tile palettes and layout tables in `ENDING.Z`. Colin selected three source panels (2026-12-07), ordered jolt, programmed, ready, tracked in [assets/cammy_ending](assets/cammy_ending/README.md) (see research log): the original chair panel, with panel 3 recoloured to its palette. A 192x112 preview under assumed palette limits holds up. The packer, exact output sizing, panel 1's soft glows and panel 3's near-black darks remain. The [supplied text and panel mapping](docs/cammy_arcade_scripts.md#ending-cam-006) are recorded. Blocked on the design; queued after CAM-007. Next check: the placement-table grammar and Bison's script routine. |
| REL-002 | BLOCKED | REL-001 | Offer an optional SSP next to the xdelta. The official Windows patcher rebuilt the reproducible SSP (`1e498125…2764`); all 449 release files match, the audio and header are intact, and the disc fits a 74-minute CD. All files moved. Colin reports Cammy selection and both Gen settings passed on hardware with no cart and 4 MiB; the specified Mednafen selection and Gen checks remain outstanding. See [EXP-0037](research/experiments/EXP-0037/README.md#physical-results-2026-12-07). `saturn-patcher-egui` cannot add files; name the official patcher if shipped. |

## Candidates for a later plan

| Candidate | First bounded question | Starting evidence |
| --- | --- | --- |
| Same-pair Versus rematch | Can one action at the post-match list repeat the pair and settings while preserving the tally, mirror and mixed loads, and ordinary reselection? | [Ranked QoL candidates](research/experiments/EXP-0022/README.md#prototype-order) |
| Broader soundtrack | Which arcade cue matches one additional Saturn event? Establish the source, loop, transition, and stock fallback before extending the selector. | [Saturn stream map](research/experiments/EXP-0004/README.md) · [Gen comparison](research/experiments/EXP-0005/README.md) |
| Broader fighter coverage | For one additional move or sound event, does a matched stock mirror/mixed comparison show a reproducible difference? | [Stock Zangief](research/experiments/EXP-0003/README.md) · [Stock Rose](research/experiments/EXP-0008/README.md) |

The [enhancement plan](docs/enhancement_plan.md#other-ex-and-quality-of-life-candidates)
retains the remaining EX candidates in priority order.

## Completed tasks

| ID | Status | Depends on | Acceptance criteria |
| --- | --- | --- | --- |
| ENV-002 | DONE | ENV-001 | Windows xdelta3 and independent bspatch are available on the user PATH, their sources and setup are documented, and focused synthetic tests pass without missing-tool skips. [Guide](docs/patching_tools.md). |
| EMU-002 | DONE | EMU-001 | Bounded Windows stock Mednafen launcher, private profile and provenance manifest, synthetic checks and reusable guide; initialization observed, gameplay not asserted. [EXP-0038](research/experiments/EXP-0038/README.md). |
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
| CAM-007 | DONE | CAM-003 | [EXP-0041](research/experiments/EXP-0041/README.md) decodes the stock pre-fight demo on stock M. Bison, from a static read checked against traced Shin Akuma, final and forced mid-boss demos in Mednafen with no cart. `BDMUSxx.PAK` has four chunks: the font, the human's portrait tiles, portrait colours (human, final, rival and Shin Akuma blocks) and shared portrait layouts. The dialogue is ASCII in the human's own overlay, in a 35-entry record list with rival, final and Shin Akuma records at +`0x60`, +`0x70` and +`0x80`. Speaker strings at `0x0604B5D0`/`0x0604B62F` (indexed by `0x0604B472[ID]`) and `0x0604B68E` put the human in the upper box and the opponent in the lower box. A record has at most 3 lines, and 32 characters show in either box. Rival and final scenes have 4 slots each, and a fifth message reads the Shin Akuma slot. Every overlay, Cammy's `PL1E0.Z` included, holds its own copy of the generic Shin Akuma exchange. The name and transfer tables have no room for a 31st entry. The rival and Shin Akuma conditions are recorded. The INT-001 design-review failure case still exits 1. Emulator and static evidence only. |
| INT-001 | DONE | AUD-002, ANI-002, BGM-002, CAM-003 | [EXP-0027](research/experiments/EXP-0027/README.md) builds one reproducible image with all four prototypes. It records the component hashes and a disc-layout audit, and shows the review's Rose/animation byte collision. On that image the Gen choices (no cart and 4 MiB), the six- and five-pose jab (4 MiB, 1 MiB, none), Rose's two sounds in both orders with reselection, and Cammy's clears and continue pass in Mednafen. Paced replays matched to the controls, and wrappers validated on the control recordings, replace the host-clock replays. Physical results belong to HW-001. |
| HW-001 | DONE | INT-001 | [EXP-0028](research/experiments/EXP-0028/README.md) prepared the sheet and reached every route in Mednafen. On 2026-12-04 Colin ran it on an NTSC-J Saturn with a Satiator (beta firmware 157): H1–H6 passed with no cart and 4 MiB, and the Cammy unlock and clear passed with 4 MiB. The unlock was lost at power off, and Cammy's fights played her music on every stage. The differences are tracked in CAM-004, CAM-005, BGM-003, and HW-002. |
| BGM-003 | DONE | HW-001 | [EXP-0033](research/experiments/EXP-0033/README.md) measured the arcade Gen body 10.41 LU below the Saturn body offline (BS.1770, ±1 LU tolerance) and 10.38 LU in game. The mixer gain is the same for both streams. A clip-free linear gain (+8.7 dB) left -1.71 LU offline and -1.70/-1.58 LU in Mednafen, and that gate failed. Colin chose a peak limiter on 2026-12-06. `--gen-gain 10.41` with the limiter (now the builder default) gives -0.00 LU offline and +0.08/+0.09 LU in matched Mednafen captures with no cart and 4 MiB. No sample clips. The loop period and handoff equal the control's, and only the two arcade files change. The limiter acts on seven spans of 5–8 ms. `--layout prototype` and the unlimited matching gain still exit 1 and write nothing. The physical check belongs to HW-002. A [gate review](research/experiments/EXP-0033/README.md#gate-review-2026-12-06) of `23bd72c` supported the level, clipping and ownership claims. Pause and round-two transitions, sound effects after a soundtrack switch, and the limiter by ear were not tested; Colin moved them to HW-002 (2026-12-06). |
| CAM-004 | DONE | CAM-003, HW-001 | [EXP-0030](research/experiments/EXP-0030/README.md) uses the stage word for Cammy's Arcade request, and [EXP-0031](research/experiments/EXP-0031/README.md) masks the stock object-list race it exposed in ten stage overlays (Colin's decision, 2026-12-06). [EXP-0032](research/experiments/EXP-0032/README.md) closes the gate review's gaps on the default image with no cart and 4 MiB: recordings verified offline against the decoded streams for all 16 stages her courses draw (including `01`), one loop with its seam, matched sound effects and voices against the `theme` image, a matched M. Bison route with the same cues on both images, and Gen Music on Gen's stage. Mednafen only; the physical check belongs to HW-002. Whether `OPENING.Z` needs the race fix is a separate decision. A [gate review](research/experiments/EXP-0032/README.md#gate-review-2026-12-06) of `1250729` supported the criteria and corrected the key-on clock (389 matched key-ons, not 402). Colin kept the EXP-0031 review's P2 and routine-space items outside CAM-004 (2026-12-06); they stay in the known unknowns. |
| CAM-005 | DONE | CAM-003, HW-001 | [EXP-0029](research/experiments/EXP-0029/README.md) finds the readers of the unlock byte `0x0600CC3A` and removes the two branches that decide selection (`SELECT.Z` `0x06068FCE` and `0.BIN` `0x06014D70`, four bytes). From a cold boot with the byte clear, with no cart and with 4 MiB, Arcade and Training select Cammy from the M. Bison cell and Versus lists her. Survival and Akuma keep the stock table. Stock cells are unchanged, and her clears, continue, and a stock Bison clear pass in Mednafen. `--unlock earned` reproduces the EXP-0027 image. A gate review follow-up made the selection gate assert its result, and passed it with 1 MiB and when booting with a stock-disc save ([follow-up](research/experiments/EXP-0029/README.md#gate-review-follow-up-2026-12-05)). Colin accepted the other-mode rule on 2026-12-05. The physical check belongs to HW-002. |
| HW-002 | DONE | CAM-004, CAM-005, BGM-003 | [EXP-0034](research/experiments/EXP-0034/README.md) prepared the sheet for the builder's default image (Track 1 `7671b4fd…c8136`), checked every route in Mednafen with no cart and 4 MiB, and copied the image to the Satiator card as `SFA2G-HW-002`. On 2026-12-06 Colin reported that all cases passed: Cammy from a cold boot, her Arcade stage music, the Gen level with the BGM-003 carry-over checks, and H4–H6. The report was one line, with no scan, setup table or recording, so the console and cart were not recorded for this run, and the H4 pose count and H5 mirror samples remain unconfirmed by capture. No difference was reported, so no task was opened. |
| QA-001 | DONE | HW-002 | [EXP-0035](research/experiments/EXP-0035/README.md) rebuilds the builder's default image through the normal entry point, byte for byte equal to the HW-002 image (Track 1 `7671b4fd…c8136`), and `--layout prototype` still exits 1. On that hash, with no cart and 4 MiB in Mednafen, the following pass: Cammy as P2 and in a mirror, the jab with 4 MiB, 1 MiB and no cart (pose masks equal to EXP-0019), and Rose in both orders plus the reselect (key-ons equal to EXP-0027 through every fight). The coverage table keeps emulator and physical (HW-001, HW-002) results apart and lists nine known exceptions. On 2026-12-06 Colin chose this image, with those exceptions, as the release scope. Physical sign-off of the release package stays with Colin. |
| REL-001 | DONE | QA-001 | [EXP-0036](research/experiments/EXP-0036/README.md) rebuilds the release image through the normal entry point (Track 1 `7671b4fd…c8136`; `--layout prototype` still exits 1), makes the xdelta patch (`df25ab05…d35f`, plain VCDIFF, deterministic) and the reproducible 0.1.0 zip (`8ef518eb…2548`), and applies the zip to a fresh extraction of the original ZIP: Track 1, Track 2 and the CUE match every intended hash and the build byte for byte. xdelta3 3.2.2 exits 1 on four wrong inputs and can leave an incomplete output, so the instructions require the SHA-256 check. The patched copy passes the EXP-0029 selection gate in Mednafen with no cart and 4 MiB. The [release guide](release/README.md) records the patcher version, the components to keep (Track 2 and the CUE), the instructions and the coverage; no additional input is needed. Other patchers are untested. Publishing and the physical sign-off stay with Colin. |
| CAM-002 | DONE | CAM-001, IMG-001 | [EXP-0025](research/experiments/EXP-0025/README.md) verifies no-cart Arcade selection, her first win, a WINNER screen built from her stock roster portrait and palette, the four supplied quotes, the map, and the opponent-two fight in Mednafen. It also verifies throws in both directions, Spiral Arrow and Cannon Spike hits and voice samples, the locked Bison control, and a stock Bison regression. The archive slots fit every Cammy pair without a cart. |

Use `BACKLOG`, `BLOCKED`, `READY`, `IN_PROGRESS`, `DONE`, or `REJECTED`.
