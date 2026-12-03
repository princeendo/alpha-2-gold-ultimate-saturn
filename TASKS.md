# Task Ledger

## Current State

The patch base is *Street Fighter Collection* (USA), Disc 2 (`T-1222H V1.000`).
The [stock Mednafen baseline](research/experiments/EXP-0001/README.md) includes
the mode menu, a repeatable Arcade round, and a muted capture with game audio.
The [no-op builder](research/experiments/EXP-0002/README.md) reproduces every
pinned component and the derived CUE passes the stock Mednafen checkpoints.
The audited stock CPS-2 set `sfz2al` is the initial arcade BGM reference. The
USA PS2 anthology image and arcade inputs match the Alpha 2 EX rc5 kit.
The [Saturn cue trace](research/experiments/EXP-0004/README.md) maps two stage
streams and confirms the China street loop. The
[matched Gen replay](research/experiments/EXP-0005/README.md) traces the
Saturn request through sound RAM and maps it to CPS-II cue `0x10`.
The [arcade cue trial](research/experiments/EXP-0006/README.md) plays a
32 kHz encode of that cue through the Saturn driver with a test override.
The [dual-cue build](research/experiments/EXP-0007/README.md) keeps both
versions on one disc and plays both in matched Mednafen replays.
The [native Gen Music setting](research/experiments/EXP-0021/README.md)
selects Saturn or Arcade in Options and verifies both versions through
loop, pause, round transition, and Quit with no cart and a 4 MiB cart.
The [enhancement plan](docs/enhancement_plan.md) starts with stock Zangief
mirror versus mixed animation, followed by an independent Rose audio comparison.
The [Zangief comparison](research/experiments/EXP-0003/README.md) found
matchup-dependent poses and character files. The first 4 MiB staging target
is Zangief's mirror resource path.
The [stock residency map](research/experiments/EXP-0015/README.md) locates
the complete fighter archives and shows that mirror Zangief plus stock Rose
exceed the 1 MiB low work RAM bank by 54,303 bytes before alignment.
The [cartridge staging probe](research/experiments/EXP-0017/README.md)
moves Rose's complete mixed archive to 4 MiB expansion RAM during normal
Versus loading, with stock placements on 1 MiB and no cartridge in Mednafen.
The [native animation probe](research/experiments/EXP-0019/README.md)
restores Zangief's six-pose standing jab in this mixed matchup with 4 MiB.
The two fallback configurations display the stock five-pose jab.
The [Rose comparison](research/experiments/EXP-0008/README.md) matched the
larger, higher-rate Soul Spark call and projectile samples to `PL091.SET`
in the mirror. Stock mixed matches use `PL090.SET` on either side.
The [native Rose build](research/experiments/EXP-0014/README.md) loads
both mirror sounds in mixed Versus against Zangief through normal fighter
selection and verifies stock audio after selecting a different opponent.
The [Cammy feasibility trace](research/experiments/EXP-0024/README.md) maps
her native Arcade opponent rows, ending with Charlie and M. Bison. The
stock unlock enables her in Training but leaves Arcade selection unchanged.
The normal post-clear lookup lacks an entry for her fighter ID.
The [EX comparison](research/experiments/EXP-0022/README.md) confirms
stock Versus reselection and Training recording and replay. The leading
menu change is a same-pair Versus rematch shortcut.
The first [hardware test batch](docs/enhancement_plan.md#hardware-test-cadence)
will group several emulator-verified changes in one playable build.

## Tasks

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
| CAM-002 | READY | CAM-001, IMG-001 | Select Cammy through the normal Arcade menu, win a match, and load the next opponent using her stock Saturn fighter data. Record cartridge requirements. |
| CAM-003 | BACKLOG | CAM-002 | Complete an Arcade run as Cammy. Verify a continue, game over, final fight, and safe post-clear return. Check a stock fighter's route and the intended cartridge configurations. |
| QA-001 | BACKLOG | Prototypes selected for release | Expand verified animation, voice/effect, music, and QoL coverage to the intended release scope. Record the emulator and physical Saturn test results, using 4 MiB and no-cart configurations. |
| REL-001 | BACKLOG | QA-001 | Rebuild and round-trip the release patch from the pinned source. Record hashes, tested patchers, compatibility, and application instructions. |

Use `BACKLOG`, `BLOCKED`, `READY`, `IN_PROGRESS`, `DONE`, or `REJECTED`.
Start tasks when their dependencies are satisfied. For a blocked task, record
the missing evidence or input and the smallest check that can unblock it.
