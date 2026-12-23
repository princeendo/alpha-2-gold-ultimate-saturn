# EXP-0087 — 0.3.0 release candidate

Tasks: REL-004
Status: DONE
Confidence: CONFIRMED in Mednafen 1.32.1 for the checks below. Not run on a console.

## Question

Does the default build with six colours for each Cammy
([EXP-0086](../EXP-0086/README.md)) package as 0.3.0, and does it still pass
every check 0.2.0 passed?

## Package

[release.sh](../EXP-0036/release.sh) with `RELEASE=0.3.0` built the image in
fresh paths, encoded the patch twice, applied the package to a fresh extraction
of the original ZIP and repeated the four decoder failures. All stages passed.

| Output | Bytes | SHA-256 |
|---|---:|---|
| Track 1 | 482,773,872 | `2fdc8f135e07f05e98904204e07073581a5b99524051fea419d69a015a4bf8c7` |
| `alpha_2_gold_ultimate.Track1.xdelta` | 9,220,558 | `c08df05c037f7ec52bebb64bf5609044374afb7c98ec43969023328572565916` |
| `alpha_2_gold_ultimate_0.3.0_xdelta.zip` | 8,852,737 | `d009681fb49d6b3ff7e26df4c7aa503f94fb8b6548bf12bfeb83cd94dd4e4917` |

Track 1 equals EXP-0086's `face3`, so that experiment's runs apply to it. The
patch record and ZIP hash came from one draft; the wrapper then reproduced both.

## What changed since 0.2.0

Both discs hold 450 files and seven differ: `0.BIN`, `CONT.Z`, `ENDING.Z`,
`PL1E0.Z`, `PL1E1.Z`, `PLAYER.Z` and `SELECT.Z`. EXP-0086 lists the changes.
None is in `0.BIN`'s Rose hook, animation blocks or music block, or in another
fighter's file, so EXP-0035's jab pose counts and Rose timing still carry over
([EXP-0084](../EXP-0084/README.md#what-changed-since-010) lists those places).

## Release checks

All runs used this Track 1, Mednafen 1.32.1 and `-sound.volume 0`. "Assisted"
means the debugger lowered the opponent's life.

| Check | No cart | 1 MiB | 4 MiB |
|---|---|---|---|
| Classic, cold boot, assisted Arcade clear to title, then 6,000 attract frames | pass | not run | pass |
| Alpha: the same | pass | not run | pass |
| Stock Bison control: the same | pass | not run | not run |
| Classic: lose to Bison, continue, choose Classic again, assisted clear to title | pass | not run | pass |
| Alpha: the same | not run | not run | pass |
| Rival: counter poked to 5, assisted clear met Dhalsim, Shin Akuma and Bison | pass | not run | pass |
| Cammy selection in every mode, cold boot | pass, 33 of 33 | pass, 33 of 33 | pass, 33 of 33 |
| Cammy as P2, then a mirror, to Quit | pass | not run | pass |
| Classic mirror: both marks `01` in rounds one and two, Quit | pass | not run | pass |
| Gen Music, Zangief, Rose and Ryu routes against EXP-0085's logs | pass, see below | not run | pass, equal |
| Training with chosen colours: Alpha pink against dark green; Classic silver against Alpha purple | pass | not run | not run |

- Each of the four clears, three continue and two rival runs matched all four
  approved ending pictures.
- No Arcade run logged an SH-2 exception.
- The routes logs equal EXP-0085's apart from frame numbers, except the start of
  the no-cart run: it opened the menu from the attract demo, not the title. The
  emulator starts before the script's first command, so host load moves that
  point. Every later line is equal.
- In Training, each side's choice byte and colours 8 to D equal
  [EXP-0086](../EXP-0086/README.md)'s table, and the select screen, portraits
  and fight show them.

## Harness faults

- The first five clears were stopped about 7,000 frames in, with no result, so
  the host could restart (`interrupted/`).
- The first `training_colours.sh` sent two extra button presses after P1's pick.
  They confirmed the default dummy, Ken, so that run tested one Cammy only. The
  dummy's cursor also opens on Ken, so its path starts left, not right.

## Not covered

A physical Saturn, Training with a cartridge, chosen colours with 1 MiB, and human
P2 Arcade runs.

## Reproduction

`build/EXP-0087/release` and `build/release/v0.3.0` are complete; the wrapper
needs fresh paths.

```sh
RELEASE=0.3.0 GOLD_SOURCE_ZIP=/path/to/original.zip \
  bash research/experiments/EXP-0036/release.sh
export QA=EXP-0087
q=research/experiments/EXP-0084/qa.sh
printf '%s\n' {classic,cammy}-{none,extram4} bison-none \
  select-{none,extram1,extram4} {p2,routes,mirror}-{none,extram4} |
  xargs -P 5 -n 1 bash $q
# These start from the clears above.
printf '%s\n' classic-cont-{none,extram4} cammy-cont-extram4 rival-{none,extram4} |
  xargs -P 5 -n 1 bash $q
bash research/experiments/EXP-0087/training_colours.sh regular z y
bash research/experiments/EXP-0087/training_colours.sh classic b c
```

Then the EXP-0083 ending check on each Cammy run, as in
[EXP-0085](../EXP-0085/README.md#reproduction), with
`build/EXP-0087/release-files`. [evidence.tsv](evidence.tsv) lists the logs and
main screenshots. They stay local.
