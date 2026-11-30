# Task Ledger

## Current State

The repository scaffold and source-identification tool are in place. The
exact Saturn patch base and arcade BGM reference still need to be identified.
Start with `SRC-001` when a candidate Saturn dump is available. Track emulator
and physical hardware results independently.

## Tasks

| ID | Status | Depends on | Acceptance criteria |
| --- | --- | --- | --- |
| ENV-001 | DONE | | Project guides, ignore rules, reproducible tooling, and synthetic tests are in place. |
| SRC-001 | READY | ENV-001 | Catalog the Saturn image components with sizes and SHA-256 hashes. Identify the region, product code, revision, and track layout. Select one patch base. |
| SRC-002 | READY | ENV-001 | Identify the exact arcade music reference and document its provenance and relationship to the Saturn title. |
| EMU-001 | BACKLOG | SRC-001 | Boot the untouched image in stock Mednafen. Record settings and repeatable checkpoints for menus, a match, music, and representative animation. |
| IMG-001 | BACKLOG | EMU-001 | Prove a repeatable separate-output image workflow with a no-op build. Compare layout and hashes, then boot the derived image against the stock checkpoints. |
| BGM-001 | BACKLOG | SRC-002, EMU-001 | Identify the Saturn music playback path. Map a representative stage cue and its transitions against the arcade reference. |
| BGM-002 | BACKLOG | BGM-001, IMG-001 | Demonstrate a selectable stock/arcade cue in one match. Verify looping, transitions, voices, and sound effects. |
| ANI-001 | BACKLOG | EMU-001 | Identify a suitable animation reference and compare one matched move. Establish any frame differences and where graphics data and timing are controlled. |
| ANI-002 | BACKLOG | ANI-001, IMG-001 | Demonstrate additional frames in one move with 4 MiB expansion RAM. Verify move duration, game speed, and the no-cart fallback. |
| QA-001 | BACKLOG | BGM-002, ANI-002 | Expand verified coverage to the intended release scope. Record the emulator and physical Saturn test results, using 4 MiB and no-cart configurations. |
| REL-001 | BACKLOG | QA-001 | Rebuild and round-trip the release patch from the pinned source. Record hashes, tested patchers, compatibility, and application instructions. |

Use `BACKLOG`, `BLOCKED`, `READY`, `IN_PROGRESS`, `DONE`, or `REJECTED`.
Start tasks when their dependencies are satisfied. For a blocked task, record
the missing evidence or input and the smallest check that can unblock it.
