# Project setup and release audit · 2026-12-12

**The Windows setup and repack checks now pass.** The full disc rebuild
passed on the original macOS host on 2026-12-22
([EXP-0064](../research/experiments/EXP-0064/README.md#macos-rebuild--2026-12-22)).

## Verification after remediation

On 2026-12-12 a clean export passed the README checks with the same
Windows tools listed below. Install the locked environment, then run
the [development checks](../README.md#development). Without the sibling
repository, 327 tests passed and 24 skips were reported. With the pinned
assembler, 601 passed and only the private integration test skipped.
Some skips apply to entire modules. Strict mypy checked 66 files.
No Ruff or mypy rules were relaxed. Use a tracked-only export for a
clean baseline if other development work is in progress.

For the second pass, from a clean export with a vacant sibling path,
set `NWD` to a read-only local Git repository containing the pinned commit.
Use Bash and keep the exported sibling outside the tracked project.

```bash
set -eo pipefail
rev=876cd71192cd0c6e6df979bf402169d14db3471d
mkdir ../night_warriors_deluxe
git -C "$NWD" archive "$rev" tools/sh2 LICENSE | tar -x -C ../night_warriors_deluxe
./invenv.sh pytest -q
```

The unmodified assembler and disassembler Git blobs were
`1ab1d1e799123fbba88819a46b5282883bcae574` and
`0214f9dd17dce605d318a70899ee18f72903a544`. The synthetic hook checks
exercise their output. The tests exposed a map hook that relied on an
indirect assembler import. It now loads the assembler at call time.

QA-003 removed scratch replacement. QA-004 now rejects failed stages,
checks the prototype error and pins ZIP metadata. Run
`bash tests/release_stages.sh` for synthetic stage checks.
[EXP-0064](../research/experiments/EXP-0064/README.md) records the
verified Windows patch and ZIP. QA-005's [portable inventory](../tools/release/check_inputs.py)
checks the six builder inputs without writing them. QA-006 remains open.

## Original audit baseline

The findings and commands below describe the earlier revision.

Reviewed `a804f2e` on Windows after fast-forwarding five commits from
`e2d324b`. This covers the repository, visible local evidence, clean setup,
source handling, experiment records, feature acceptance and release process.
It includes no new gameplay, hardware run or remote archive inspection.
The documentation corrections and follow-up tasks postdate that baseline.

## Findings in order of risk

| Priority | Finding and evidence | What would close it |
| --- | --- | --- |
| First · QA-003 | **The verifier can erase inputs.** [check_zips.py](../tools/release/check_zips.py) accepts any descendant of `local/` or `build/` as scratch, then recursively replaces it before opening the ZIP or copying the source. An existing source folder, its parent or an evidence folder passes that check. Static review only. No data loss observed. | Require fresh, dedicated scratch space. Reject overlaps with source, ZIP and record before writes. Use temporary fixtures with sentinel files to test identical, ancestor, descendant and unrelated existing paths. Until then always use a new folder under `build/`. |
| First · QA-004 | **The release wrapper can report false success.** In a clean export, [release.sh](../research/experiments/EXP-0036/release.sh) `faults` exited 0 with no patch or source. All four decoder failures were file-open errors. Fixture creation failed too. The script prints statuses, continues after errors and ends the stage with cleanup. `check` likewise echoes the verifier status and continues. | Require valid inputs and a successful control decode first. Fail on missing tools, failed setup, unexpected success, wrong failure cause, unequal archives, mismatched components or a failed earlier pipeline. Test each failure in isolation. Keep the expected prototype conflict explicit. |
| First · ENV-003 | **The README checks fail in a clean environment.** The lock installs successfully. Ordinary collection imports undeclared NumPy and external sibling modules. Some tests skip these dependencies, others import them unconditionally. Even continuation leaves five failures. | Declare numerical dependencies for mandatory tests, isolate live integrations and run sibling-dependent checks in a separate pinned environment. Keep synthetic checks runnable without media or an emulator. Require clean checkout checks in CI and report skipped coverage. No tracked CI workflow was found. |
| Before rebuilding · QA-004 | **Two release recipes diverged.** The manual command omitted `--cammy-demo skip` and fresh extraction. Both are now documented. Git Bash here lacks `shasum` and bare `python3` reached the Windows Store alias. The script uses it for fault fixtures. Windows repacking also changes two host bytes ([EXP-0064](../research/experiments/EXP-0064/README.md)). | Use `./invenv.sh` for Python and portable hashing, check prerequisites before replacing outputs, pin ZIP host metadata and compare with the original ZIP on both platforms. Verify the exact two members and patch hash as well as the resulting disc. |
| Before rebuilding · QA-005 | **Archive recovery remains unproved here.** Only EXP-0037 and EXP-0038 had local evidence directories. The [three private builder inputs](../research/experiments/EXP-0035/README.md#inputs-and-tools) and sibling checkout were absent. The local guidance covers patchers only. | Restore the inventory, isolated recording and portrait privately. Verify filenames, sizes and full hashes against EXP-0035. Record the exact sibling revision used for each tool, validate it locally, then rebuild to the release hash and repeat the negative tests. Keep machine paths private. |
| Before expanding scope · QA-006 | **Optional Cammy music has incomplete acceptance.** [EXP-0058](../research/experiments/EXP-0058/README.md) verified cue selection and looping. Its subtraction test left music in the residual. It cannot establish voice or effect parity. | Match fights under both options, check pause and round changes and compare non-music key-ons with a validated logger and offline captures. Keep this optional ROM-derived feature outside 0.1.0. |

## Clean setup results

Git Bash, uv 0.12.7, Python 3.12.14, pytest 9.2.0, Ruff 0.17.6,
mypy 2.4.1. A tracked-only export isolated the setup from this checkout's
environment, caches, private files and emulator installations. The Windows
PATH included the two patch utilities. Both executable hashes matched the
[tool guide](patching_tools.md).

| Check | Observed |
| --- | --- |
| Lock consistency and fresh sync | Passed, 14 packages installed |
| Normal pytest | Stopped at collection, 10 errors and 6 skips. Five missing `asm`, two `agent`, three `numpy` |
| Continue after collection errors | 252 passed, 27 skipped, 10 errors, 5 failed. Failures in EXP-0047 classic poke, EXP-0049 frame parts and EXP-0051 beret hooks. Four missing modules and one `None.room` error |
| Patch, packaging, SSP and smoke harness tests | 30 passed without skips |
| Ruff lint and format across the tree | 25 findings and 17 files requiring formatting |
| Strict mypy | 151 errors in 16 test files across 63 checked files. Configured scope is `tools` and `tests` |
| `tools` alone | Ruff and mypy passed, 12 source files checked by mypy |
| Bash syntax | All 58 tracked scripts parsed in Git Bash. This does not exercise external commands |

Run each command separately and retain its exit status. The final command
is a deliberate missing-input test **only inside the disposable export**.
The original wrapper replaces its own temporary fault directory.

```bash
mkdir -p build
a=$(mktemp -d build/setup-audit.XXXXXX) || exit 1
git archive a804f2e | tar -x -C "$a" || exit 1
cd "$a" || exit 1
uv lock --check
./setup_venv.sh
./invenv.sh pytest -q
./invenv.sh pytest -q --continue-on-collection-errors
./invenv.sh pytest -q tests/unit/test_disc_make_patch.py tests/unit/test_release_zips.py tests/unit/test_make_ssp.py tests/test_mednafen_harness.py
./invenv.sh ruff check . --statistics
./invenv.sh ruff format --check .
./invenv.sh mypy
./invenv.sh ruff check tools
./invenv.sh mypy tools
for f in $(find research -name '*.sh') *.sh; do bash -n "$f" || echo "$f failed"; done
bash research/experiments/EXP-0036/release.sh faults
echo "$?"
```

## Evidence and handoff

- **Source custody.** The USA Disc 2 source matched all three recorded sizes and SHA-256 values before use. The no-op copy passed. xdelta3 3.2.2 applied the original ZIP to a separate copy. Track 1, Track 2 and CUE matched the [record](../release/alpha_2_gold_ultimate_v0.1.0.json) and the local release image. The source hashes held. The ZIP contained only the patch and README. [EXP-0064](../research/experiments/EXP-0064/README.md) gives commands and full identities.
- **Repository hygiene.** The tracked tree and reachable history filename scan found no `local/` or `build/` content or common disc, patch-package, executable, save and audio extensions checked. The three PNGs are [documented fan art](../assets/cammy_ending/README.md). The three `.patch` files are instrumentation source diffs. Filename checks cannot establish contents of every historical blob. Keep future captures under ignored paths, including screenshots and `.mc0` files that lack global ignore rules.
- **Records.** EXP-0001 through EXP-0062 were present with task, status and confidence fields. At intake 59 were DONE, two REJECTED and EXP-0037 alone IN_PROGRESS despite REL-002 being blocked. It is now parked as READY pending the input fix. CAM-021 used an unsupported TODO state and is now BACKLOG. Four records (0054, 0055, 0056, 0062) had no full 64-digit digest in the README. Restore manifests before relying on short hashes. EXP-0062 also needs an executable reference run and P2 comparison in its reproduction block. Scanning headers and links cannot validate every byte change or historical checkpoint.
- **Research controls.** The [stock harness](mednafen_harness.md) and shared [agent launcher](../research/experiments/EXP-0028/launch.sh) set speaker volume zero. Keep sound enabled for recording. The harness tests cover launch behavior only. Require same-pause stock debugger comparisons before using state-derived memory, and keep build-specific states separate. Revalidate instrumentation against stock when restoring a toolchain. Sibling provenance is split between the [catalog](../references/README.md) and experiment notes.
- **Build identity.** The release is `7671b4fd…c8136`. The local optional CAM023 image matches EXP-0058 (`4c0e8fcc…d74e`). The later EXP-0061 select fix is `8c6db677…bac02140`. A file on this machine cannot identify what ran on the console. Log the exact tested hash, console, cartridge, boot device, firmware, backup state, inputs and outcome for each physical case.

## What remains before sign-off

1. For 0.1.0, retain the [QA-001 scope and exceptions](../research/experiments/EXP-0035/README.md). The Gen comparison covers one stage. The animation result covers P1 Zangief's standing jab against P2 Rose, six poses with 4 MiB and five with 1 MiB or none, with duration and timer cadence measured separately. Rose evidence covers the specified matchup and reselection. Repeat those controls on any new candidate hash before carrying claims forward.
2. Colin's package-derived console check, version decision and publishing remain open. HW-002 was a brief report without a setup table or capture. CAM023-TEST supplied no music verdict. Neither establishes a console pass for the package. Record a frame-steppable jab and audio if claiming physical pose or sample identity.
3. Keep the SSP separate until selection and both Gen settings pass in Mednafen with no cart and 4 MiB. CAM-010 is done in Mednafen (EXP-0066, D-081) in the builder's default image (`--cammy-demo final`; not the v0.1.0 release): a P1 Cammy run (no cart and 4 MiB) that meets the stock conditions on the `+0x8C` = 0 path (the `+0x8C` path, which picks him at once, is untested), with the rival check not replacing him (human `+0xE4` < 5 or Dhalsim already beaten; static reading), now fights Shin Akuma (every round in the evidence was won through debugger writes of the CPU's life and the timer; for a played run that also means confirming Cammy with X, Y or Z and losing no round: [full list](../research/experiments/EXP-0066/README.md)); the old exception's cause stays inferred. CAM-025 needs the exact hardware form, affected colours and input sequence. EXP-0062 found no divergence on the later emulator image. CAM-021 and CAM-026 remain backlog. These development questions do not expand the frozen release scope.
