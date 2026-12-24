# EXP-0104 — A 0.6.0 test disc

Task: REL-007
Status: DONE (a test disc; no package)
Confidence: CONFIRMED in Mednafen for the checks below. Not run on a console.

## Question

Colin asked for a test disc with Dramatic Battle's opening lines
([EXP-0103](../EXP-0103/README.md)). Does the normal builder make it, and do the other
modes still work?

## Build

The builder's `--dramatic` takes a fourth value, `talk`: `course` and the lines.
`RELEASE=0.6.0` in [release.sh](../EXP-0036/release.sh) uses it, for the `build` stage
only. Track 1 is
`7ebac72ec2e340c65e3874ee2d5fb013e1786f14d09c3151c84a173384b2c1d6`, byte for byte
EXP-0103's build `d`, so that record's runs count here.

The disc was moved on 2026-12-24 to the homelab, in File Browser under
`Inbox/Archives/Alpha2GoldUltimate-Saturn-2026-12-24-v060-test`, with a README and
`SHA256SUMS`. All three files matched there before the local copy was removed.

## Checks

Mednafen 1.32.1 with `-sound.volume 0`. "Assisted" means the debugger lowered the
opponent's life. Every leg passed and none logged an SH-2 exception.

| Check | No cart | 1 MiB | 4 MiB |
|---|---|---|---|
| Cammy selection in every mode, cold boot | pass | pass | pass |
| Arcade as P1, cold boot, assisted clear to the title, then 6,000 attract frames | Classic Cammy; stock Bison | not run | Cammy |
| Arcade as P2, past Dhalsim, Shin Akuma and Bison to the title | not run | not run | Classic Cammy |
| Cammy as P2 in Versus, then a mirror, to Quit | pass | not run | pass |
| Classic mirror, two rounds, Quit | pass | not run | pass |
| Gen Music, Zangief, Rose and Ryu routes | pass | not run | pass |
| Dramatic Battle's row is dimmed and the cursor passes over it | pass | pass | not applicable |
| Dramatic Battle from a cold boot: Adon with Cammy, first fight | not offered | not offered | pass |

Arcade after Dramatic Battle in the same boot is EXP-0103's `ar2`.

## Not covered

A physical Saturn.

## Reproduction

```sh
RELEASE=0.6.0 bash research/experiments/EXP-0036/release.sh build
export QA=EXP-0104 RELEASE=0.6.0
printf '%s\n' cammy-extram4 classic-none select-{none,extram1,extram4} \
  {p2,mirror}-{none,extram4} routes-none p2-classic-extram4 bison-none |
  xargs -P 3 -n 1 bash research/experiments/EXP-0084/qa.sh
GOLD_UP=5 bash research/experiments/EXP-0084/qa.sh routes-extram4
```

[evidence.tsv](evidence.tsv) lists the logs and pictures. They stay local.
