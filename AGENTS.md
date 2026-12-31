# Agent Operating Contract

Work on the Sega Saturn release of Street Fighter Alpha 2 Gold. The initial
goals are selectable arcade BGM and restoration of animation frames with the
4 MiB Expansion RAM cartridge. Use the Night Warriors Deluxe workflow and
the [research protocol](docs/research_protocol.md).

## Before Each Session

1. Read `local_agent_guidance.md` if it exists. Keep machine-specific paths
   and preferences there and out of Git.
2. Read the current state and dependencies in [TASKS.md](TASKS.md).

## Research and Artifacts

1. Debug one step at a time. Test one hypothesis per experiment and change
   one variable where practical. Keep at most one reverse-engineering
   experiment `IN_PROGRESS`.
2. Preserve original media. Record the release identity, component filenames,
   byte sizes, and SHA-256 hashes before using a source. Put generated images in
   `build/` and keep source media and raw evidence under ignored `local/` paths.
3. Treat published references and sibling findings as leads. Keep Night
   Warriors Deluxe, the Saturn translation repos, and their inputs read-only.
   Record the source repo, path, revision, license, and changes for reused
   tooling. Validate its behavior here before relying on it for game findings.
4. Record significant experiments in `research/experiments/EXP-NNNN/`, using
   the [experiment template](research/experiments/README.md). Preserve exact
   commands, versions, input and output identities, expected and observed
   results, and reproduction instructions. Record inconclusive or rejected
   hypotheses in [research_log.md](research_log.md).
5. For each binary change, record the location, original and replacement
   bytes, purpose, and observed result. Use repeatable before/after evidence
   for visible or audible changes. Use save states as build-specific checkpoints.
   Validate any save-state memory extraction against a stock debugger dump of
   the same paused moment before using the extracted region as evidence.
6. Use stock Mednafen first with an isolated project profile. For every
   unattended run, including UI-driven runs, pass `-sound.volume 0`. When
   testing audio, keep emulated sound enabled and verify the saved capture
   offline. Document the reason, version, and validation for any instrumentation.
   Record physical Saturn results separately from emulator results.
7. Use `./invenv.sh` for Python tooling. Keep ordinary tests independent of
   proprietary inputs and emulator installations.
8. Keep game images, firmware, extracted assets, captures, saves, RAM dumps,
   emulator binaries, and generated patches out of Git. Curated,
   web-optimized showcase media (screenshots, sprite renders, and compressed
   gameplay clips) under `site/media/` for the GitHub Pages site are tracked
   intentionally. Track scripts, factual metadata, and synthetic fixtures.
   Follow the [release guide](release/README.md) when preparing distributable
   patch assets.
9. Render HTML visualizations as local files only. Do not publish them as
   Claude artifacts or upload them to any other service. Follow the
   [visualization guide](docs/visualizations.md).

## Feature Acceptance

- Compare music under matched game conditions. Track the source and mapping
  for each tested cue, including loops and transitions. Check that switching
  soundtracks preserves sound effects and voices.
- Compare the same fighter, move, input timing, and game settings when
  counting animation frames. Measure move duration and game speed separately.
  Test the stock path without expansion RAM, the enhanced path with 4 MiB,
  and the fallback for other tested cartridge configurations. Record covered
  fighters, moves, stages, and modes.

## Release Page

On every new release (or release candidate promoted for distribution), update
the GitHub Pages showcase in `site/` (`site/index.html`, `site/app.js`,
`site/styles.css`, and curated media in `site/media/` via
`tools/site/build_media.py` and `tools/site/capture_clips.py`). Update version
badges, feature descriptions, screenshots/models/gameplay clips, patch hashes
and instructions, emulator vs. physical Saturn testing status, and citations
separating official sources from novel additions so the live page stays aligned
with the release. Pushes touching `site/` deploy automatically via
`.github/workflows/pages.yml`.

## Session Closeout

Run the relevant checks, inspect the intended diff, and update the ledger and
research log. Mark tasks done once their acceptance criteria are met. Record
confirmed results in [docs/discoveries.md](docs/discoveries.md) and open questions
in [docs/known_unknowns.md](docs/known_unknowns.md). Commit each completed
user-requested task and push to the configured upstream branch. Use ordinary
pushes and report blockers.

## Storage review

At session closeout after building, capturing or staging a test disc, check
`build/` and `local/` for obsolete outputs. Keep active work, pending hardware
tests, the last known-good comparison build, original inputs, saves, unique
evidence and tracked showcase media. Check the ledger before retiring a build.

Move only reproducible, superseded scratch outputs to recoverable Trash.
For material worth keeping, verify the private project archive against a
full file list and SHA-256 hashes before retiring a local copy. If access
or verification fails, retain the files and report the gap. Never empty
Trash during routine cleanup.

At the same closeout, automatically remove verified redundant copies of
generated builds, staging files and captures in this project's homelab
archive without a separate prompt. Follow the local access guidance.
Nextcloud and host paths can point to the same files and direct deletion
can bypass Trash.

1. Choose a permanent keeper in the project archive before deleting anything.
   Exclude all keepers from the deletion batch. Preserve the items above and
   any path needed by a handoff, script, share or archive manifest.
2. Verify distinct underlying files, matching sizes and fresh SHA-256 hashes
   on both sides. For folders require identical relative paths and file types
   throughout, including hidden entries. Check any supplied checksums too.
   Skip links, special files, active writes and uncertain matches.
3. Recheck for changes immediately before removal. Remove only the verified
   redundant files and then empty directories. Verify the keeper afterward.
   Log the removed and retained paths, bytes, checks and restore steps
   privately. Run the homelab health check. Report failures and leave
   unverified candidates untouched.
