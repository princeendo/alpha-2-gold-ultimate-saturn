# EXP-0087 — 0.3.0 release candidate

Tasks: REL-004
Status: IN_PROGRESS
Confidence: package CONFIRMED. The emulator release checks have not run yet.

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

Not finished. The first five clears were stopped about 7,000 frames in, with no
result, so the host could restart (`interrupted/`).

### To resume

`build/EXP-0087/release` and `build/release/v0.3.0` are complete. Do not rerun
the wrapper; it needs fresh paths.

```sh
export QA=EXP-0087 RELEASE=0.3.0
q=research/experiments/EXP-0084/qa.sh
printf '%s\n' {classic,cammy}-{none,extram4} bison-none \
  select-{none,extram1,extram4} {p2,routes,mirror}-{none,extram4} |
  xargs -P 5 -n 1 bash $q
# These start from the clears above.
printf '%s\n' classic-cont-{none,extram4} cammy-cont-extram4 rival-{none,extram4} |
  xargs -P 5 -n 1 bash $q
# New and never run yet: Training with chosen colours.
bash research/experiments/EXP-0087/training_colours.sh regular z y
bash research/experiments/EXP-0087/training_colours.sh classic b c
```

Then run the EXP-0083 ending check on each Cammy run as in
[EXP-0085](../EXP-0085/README.md#reproduction), with
`build/EXP-0087/release-files`. Compare the routes logs with EXP-0085's. Write
the results table here and `evidence.tsv`, add the research log entry, remove
the pending note from the release guide, and set REL-004 to DONE.
