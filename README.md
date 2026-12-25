# Street Fighter Alpha 2 Gold Ultimate (Saturn)

Street Fighter Alpha 2 Gold Ultimate is a work-in-progress patch project for the
Sega Saturn version of **Street Fighter Alpha 2 Gold**. It follows the research
and release workflow used by **Night Warriors Deluxe**. The repository holds
source-identification tooling, the task ledger, and experiment records. Game
images, BIOS files, and extracted assets stay in local storage.

**Release showcase page:**
<https://princeendo.github.io/alpha-2-gold-ultimate-saturn/> (built from
[`site/`](site/) via GitHub Pages).

## Planned Features

- **Arcade BGM option.** Offer the arcade music alongside the original Saturn
  soundtrack, with the Saturn soundtrack as the initial default.
- **More animation frames with the 4 MiB RAM cartridge.** Compare moves with
  a reference release to find candidates for frame restoration. Test whether
  expansion RAM can restore those frames in ordinary play while preserving
  game speed and combat timing. Retain stock animation when the expansion is
  unavailable.
- **Matchup-dependent voices and sound effects.** Test the reported improvement
  in Rose mirror matches and identify what would reproduce it against other
  fighters. The [implementation plan](docs/enhancement_plan.md) covers this
  comparison, Zangief animation, arcade music, and EX-style improvements.
- **Playable Cammy in Arcade.** Check whether the Saturn fighter can run
  through Arcade from selection to completion. The development build now
  includes her [four-panel ending](assets/cammy_ending/README.md) in both
  Alpha and Classic colours, as does the 0.4.0 release candidate.

The patch base is *Street Fighter Collection* (USA), Disc 2 (`T-1222H V1.000`),
which contains *Alpha 2 Gold*. The initial arcade BGM reference is *Street
Fighter Zero 2 Alpha* on CPS-2. See the [source catalog](references/README.md)
and [task ledger](TASKS.md).

[Street Fighter Alpha 2 EX](https://arcadepatches.com/sfa2-ex/) is a design
reference for making fighters and modes easier to reach and for improving
Training. The [EX reference notes](references/alpha2_ex.md) describe what to
compare against stock Saturn Gold before choosing changes.

## Patch Files

The [release guide](release/README.md) describes the 0.4.0 xdelta patch: the
exact source image and hashes, how to apply it, what was tested, and its
known limits. The patch has passed its round trip but is not published
yet. Patch files stay out of the repository.

## Development

The [setup audit](docs/setup_audit.md) records the clean Windows checks
and the outstanding release checks. Use Git Bash on Windows.

Use Python 3.12 or newer and [uv](https://docs.astral.sh/uv/). From the repo root:

```sh
./setup_venv.sh
./invenv.sh pytest -q
./invenv.sh ruff check .
./invenv.sh ruff format --check .
./invenv.sh mypy
bash tests/release_stages.sh
```

The lock includes NumPy and SciPy. pytest reports skips for missing
external patchers, the optional assembler and private integration inputs.
See [patching tools](docs/patching_tools.md) for xdelta3 and bspatch.

For the optional assembler pass, rerun `./invenv.sh pytest -q` in a
separate clean export with a read-only sibling at
`../night_warriors_deluxe/tools/sh2/`. The verified files are `asm.py`
and `disasm.py` from [Night Warriors Deluxe](https://github.com/princeendo/night_warriors_deluxe/tree/876cd71192cd0c6e6df979bf402169d14db3471d/tools/sh2)
(MIT, unchanged). See the [audit follow-up](docs/setup_audit.md#verification-after-remediation)
for the exact setup and counts. This pass needs no disc or emulator.

Keep original media under `local/disc_images/` or `local/references/`. Pass
the CUE and each track to the source-identification tool and record the output
in the [source catalog](references/README.md). Substitute the actual release
description and paths in this example.

```sh
./invenv.sh python -m tools.disc.hash_source --json \
  --description 'Saturn region, product code, revision' \
  'local/disc_images/saturn/source.cue' 'local/disc_images/saturn/track01.bin'
```

Keep generated images and patch packages under `build/` and private research
evidence under `local/`. The [MIT license](LICENSE) covers the project tooling
and documentation.

## Project Guides

- [Agent operating contract](AGENTS.md) and [task ledger](TASKS.md)
- [Research protocol](docs/research_protocol.md) and
  [experiment template](research/experiments/README.md)
- [Research log](research_log.md), [confirmed findings](docs/discoveries.md),
  and [open questions](docs/known_unknowns.md)
- [Source catalog and tool provenance](references/README.md)

- [Mednafen smoke harness](docs/mednafen_harness.md) — isolated launches and reusable setup
- [External patching tools](docs/patching_tools.md) — installation and verification
