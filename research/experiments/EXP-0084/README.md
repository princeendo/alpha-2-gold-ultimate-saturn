# EXP-0084 — 0.2.0 release candidate

Task: REL-003
Status: DONE. Superseded by [EXP-0085](../EXP-0085/README.md), which fixes
CAM-037 and repackages 0.2.0. The hashes here are of the first candidate.
Confidence: CONFIRMED for the build, package and round trip (host SHA-256)
and the listed Mednafen 1.32.1 checks. No physical result.

## Question

Colin asked for the public release to be a new version made from the current
default build (2026-12-22). Does that build package reproducibly, and do the
0.1.0 features and the later Cammy work pass on that exact image?

Controls: the 0.1.0 results in [EXP-0034](../EXP-0034/README.md) and
[EXP-0035](../EXP-0035/README.md), and the ending results in
[EXP-0083](../EXP-0083/README.md), which used this same Track 1.

## Inputs and tools

The inputs, versions and sibling tools are those of the
[0.1.0 rebuild](../EXP-0064/README.md#macos-rebuild--2026-12-22). The builder
options are `--cammy-demo final` and its defaults. No game code or asset
changed for this record. Changes to tooling:

- [release.sh](../EXP-0036/release.sh) takes `RELEASE=0.1.0` (default) or
  `0.2.0`, and [check_faults.py](../../../tools/release/check_faults.py) takes
  `--record`.
- [qa.sh](qa.sh) is new and reuses the EXP-0025, 0026, 0028, 0029 and 0035
  drivers. [fight.py](../EXP-0025/fight.py) now waits 300 s, not 30 s, for a
  frame step.

## Package

| File | Bytes | SHA-256 |
|---|---:|---|
| Track 1 | 482,769,168 | `9f83816080df48606be1d90795ca4755c339d8626e684d2df335c5ba66021684` |
| `alpha_2_gold_ultimate.Track1.xdelta` | 9,213,811 | `9ef0beccee0b56ef08facbb9596da095151b582e048782e2ef3ecdcfa4f0a807` |
| `alpha_2_gold_ultimate_0.2.0_xdelta.zip` | 8,846,255 | `fc6671867bb30e4c539724348353f279096c2e6953a8069afad2add9d166659a` |

Track 1 equals the EXP-0083 image. Two encodes gave the same patch and ZIP.
The ZIP applied to a fresh extraction of the original archive gave the
expected Track 1, Track 2 and CUE. The prototype layout was refused, and the
decoder refused all four bad inputs.

## What changed since 0.1.0

A file comparison of the two discs found 449 and 450 files. Eleven differ
(`0.BIN`, `CDMWUS1E.PAK`, `CONT.Z`, `ENDING.Z`, `ENDING0A.PAK`, `PL1E0.Z`,
`PL1E1.Z`, `PL1E_CHA.BIN`, `PLAYER.Z`, `SELECT.Z`, `STDEMO.PAK`) and
`BDMUS1E.PAK` is new.

These are byte-identical, so EXP-0035's jab pose counts and Rose sample
timing were carried over and not measured again:

- `0.BIN`: Rose hook `0x0600BA00` (416 bytes) and its literal `0x060179A0`,
  animation blocks `0x0600BBC0` and `0x0600BC00`, music block `0x0600BD00`.
- `PP10_CHA.BIN`, `PL10_CHA.BIN`, `PL09_CHA.BIN`, `PL1F0.Z`, `PL100.Z`,
  `AZ100.SET`, `AR090.SET`, `AZ200.SET`, `S3D0.MUS`, `S3D1.MUS`.

## Emulator results

All runs used this Track 1 and `-sound.volume 0`. "Assisted" means the
debugger lowered the opponent's life.

| Check | No cart | 1 MiB | 4 MiB |
|---|---|---|---|
| Cammy selection in every mode, cold boot | pass, 33 of 33 | pass, 33 of 33 | pass, 33 of 33 |
| Cammy as P2, then a mirror, to Quit | pass | not run | pass |
| Classic mirror: both marks `01` in rounds one and two, Quit | pass | not run | pass |
| Gen Music (`S120`/`S3D0`), Zangief, Rose and Ryu routes: stage words, music names and loads equal to EXP-0028 | pass | not run | pass, `PP10_CHA.BIN` and `PL1F0.Z` against Rose |
| Classic: lose to Bison, continue, choose Classic again, assisted clear to title | pass | not run | pass |
| Alpha: the same | not run | not run | pass |
| Rival: counter poked to 5, assisted clear met Dhalsim, Shin Akuma and Bison | pass | not run | pass |
| Alpha and Classic clears without a continue, stock Bison control | [EXP-0083](../EXP-0083/README.md#mednafen-results) | not run | EXP-0083 (no Bison) |

In all five continue and rival runs the EXP-0083 checker matched the four
ending pictures at every pixel in the selected colours, in order. No Arcade run
logged an SH-2 exception. The two P2 logs differ only in the `Cart:` line.

## Defect found: Classic Cammy's figure before the first fight

After Classic Cammy is confirmed in Arcade, her small figure on the select
screen and the first opponent map is blue and purple. It is the same after a
continue. Maps after a fight are correct (EXP-0083 `classic-none`, frames
7252, 10374 and 13378), as are fights, portraits and endings. Alpha Cammy is
unaffected.

Archived `to-fight-02.png` screenshots show it correct in EXP-0056 and wrong
in EXP-0061 and every later build with that shot. The change therefore
arrived with one of the builds between them. The cause is not established.
The [EXP-0059](../EXP-0059/README.md) map change is one lead: it was tested
only on maps after a fight. Tracked as CAM-037. The image was not changed.

## Harness faults

The first select and P2 legs stopped when a frame step passed the old 30 s
wait on a loaded host. The first mirror leg used a helper that needs an image
no longer kept. Those runs are under `fault/` and were repeated after the fix.

## Reproduction

```sh
# release.sh now pins the EXP-0085 candidate. This image is its build command
# plus --confirm-beret off (commit cd3c1e1 has the original pins).
RELEASE=0.2.0 GOLD_SOURCE_ZIP=/path/to/original.zip \
  bash research/experiments/EXP-0036/release.sh
printf '%s\n' select-{none,extram1,extram4} {p2,routes,mirror,rival}-{none,extram4} \
  classic-cont-{none,extram4} cammy-cont-extram4 |
  xargs -P 4 -n 1 bash research/experiments/EXP-0084/qa.sh
for run in classic-cont-{none,extram4} cammy-cont-extram4 rival-{none,extram4}; do
  ./invenv.sh --with pillow==13.0.0 python -m research.experiments.EXP-0083.check \
    build/EXP-0083/image-files "local/evidence/EXP-0084/$run" --approved build/cammy-v5
done
```

The continue and rival legs start from EXP-0083 checkpoints.
[evidence.tsv](evidence.tsv) lists the logs. They stay local.

## Limits

No console has run this image. P2 Arcade, other cartridges and unassisted
clears were not tested. The jab and Rose measurements rest on the identity
check above.
