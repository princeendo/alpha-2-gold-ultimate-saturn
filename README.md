# Street Fighter Alpha 2 Gold Ultimate (Saturn)

A fan patch for the Sega Saturn version of **Street Fighter Alpha 2 Gold**. It adds
Dramatic Battle, a full Arcade story for Cammy, arcade music and restored animation.
You need your own copy of the disc.

- **See it:** [showcase page](https://princeendo.github.io/alpha-2-gold-ultimate-saturn/), with
  pictures and clips
- **Get it:** [releases](https://github.com/princeendo/alpha-2-gold-ultimate-saturn/releases)

The latest version is **0.7.0**. Every version so far is a pre-release, as testing on real
hardware goes on.

## What It Adds

### In 0.7.0

- **Dramatic Battle** (4 MiB RAM cartridge): you and a partner of your choice against one
  opponent, over eight fights.
- **Cammy from a cold boot:** a story, rival and ending in Arcade, and six costumes. Press Start
  twice on M. Bison's square, or choose `CAMMY` in the Versus list.
- **Classic Cammy:** her *Super Street Fighter II* look, with no super meter and six costumes of
  her own. Press Start once more.
- **Gen Music:** choose the Saturn or the arcade recording for Gen's stage in Options.
- **Zangief's full standing jab** against Rose (4 MiB RAM cartridge): six poses, not five.
- **Rose's Soul Spark** against Zangief has the better sounds of her mirror match.

### In the next version

These are built and run in the Mednafen emulator. They are not released yet.

- **Go Solo:** you alone against two opponents (4 MiB).
- **Dramatic Survival and Go Solo Survival** beside the original Survival (4 MiB).
- **Linn Kurosawa** from *Alien vs. Predator*, with a story and ending of her own (4 MiB). The
  patch has nothing from that game. A tool [adds her from your own arcade set](release/linn_addon.md).
- **A new name:** *Street Fighter Alpha 2 Ultimate* on the title, loading screen and credits.

### Only in a local build

These need other games that you own, so they are in no patch: the 100-picture **Art Gallery** of
the 1996 Saturn *Alpha 2*, and Cammy's arcade theme from *X-Men vs. Street Fighter*.

Without the 4 MiB cartridge the game still works. What needs it is hidden or dimmed, or plays as it
did on the original disc.

## Apply the Patch

Patch an untouched *Street Fighter Collection* (USA), Disc 2 (`T-1222H V1.000`), and not an earlier
patched image. The [notes of 0.7.0](release/notes/v0.7.0.md) have the command and the checksums.
The [release guide](release/README.md) lists every version, and its detailed parts describe 0.4.0.
Patch files are only on the releases page, not in this repository.

## What Has Been Tested

| | Mednafen | Real Saturn |
|---|---|---|
| 0.7.0 | Passed | This exact version has not been run. Later test discs have. |
| Next version | Passed in the modes checked | Test discs were played. Nine faults were found and are fixed or explained in Mednafen, and wait for a retest. |

The [task ledger](TASKS.md) has the state of each part, and
[open questions](docs/known_unknowns.md) what is not known yet.

## Development

This repository holds the tools, tests and experiment records. Game images, BIOS files and
extracted assets stay in local storage. Use Git Bash on Windows. The
[setup audit](docs/setup_audit.md) records the checks there.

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
