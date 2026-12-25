# EXP-0108 — A 0.7.0 test disc

Task: REL-008
Status: DONE
Confidence: CONFIRMED in Mednafen for the checks below. Not run on a console.

## Question

Colin asked for a test disc with the fixes for the first console run
([EXP-0105](../EXP-0105/README.md), [EXP-0106](../EXP-0106/README.md)) and the partner's
own voice ([EXP-0107](../EXP-0107/README.md)). Does the normal builder make it, and do the
other modes still work?

## Build

`RELEASE=0.7.0` in [release.sh](../EXP-0036/release.sh):
0.6.0's options, with the builder's defaults for Start on Bison's square and the ending's
pace. Track 1 is
`a8cbb596ccf8a337849aa8ad7b8258b1a306fb9c2d76f7c35667bf21c74e38a5`, byte for byte
EXP-0107's build `v3x`, so that record's runs count here. The patch is in
[EXP-0109](../EXP-0109/README.md).

A copy went to the homelab on 2026-12-24, in File Browser under
`Inbox/Archives/Alpha2GoldUltimate-Saturn-2026-12-24-v070-test`, with a README and
`SHA256SUMS`. All three files matched there.

## Checks

Mednafen 1.32.1 with `-sound.volume 0`. "Assisted" means the debugger lowered the
opponent's life.

Every leg passed and none logged an SH-2 exception.

| Check | No cart | 1 MiB | 4 MiB |
|---|---|---|---|
| Cammy selection in every mode, cold boot | pass | pass | pass |
| Arcade as P1, cold boot, assisted clear to the title, then 6,000 attract frames | Classic Cammy; stock Bison | not run | Cammy |
| Arcade as P2, past Dhalsim, Shin Akuma and Bison to the title | not run | not run | Classic Cammy |
| Cammy as P2 in Versus, then a mirror, to Quit | pass | not run | pass |
| Classic mirror, two rounds, Quit | pass | not run | pass |
| Gen Music, Zangief, Rose and Ryu routes | pass | not run | pass |
| Dramatic Battle's row (`skip-*`) | dimmed, and the cursor passes over it | the same | lit, and the cursor stops on it |
| Dramatic Battle from a cold boot, first fight | not offered | not offered | Ryu with Ken, for the showcase clip; no log kept |

The ranking screen after a clear shows Classic Cammy in the first Cammy's blue. 0.4.0 does
the same (EXP-0097's `classic-extram4`), so it is not new.

## Not covered

A physical Saturn. The README on the homelab lists what to try there.

## Reproduction

```sh
RELEASE=0.7.0 bash research/experiments/EXP-0036/release.sh build
export QA=EXP-0108 RELEASE=0.7.0
printf '%s\n' cammy-extram4 classic-none select-{none,extram1,extram4} \
  {p2,mirror}-{none,extram4} routes-none p2-classic-extram4 bison-none |
  xargs -P 3 -n 1 bash research/experiments/EXP-0084/qa.sh
GOLD_UP=5 bash research/experiments/EXP-0084/qa.sh routes-extram4
```

[evidence.tsv](evidence.tsv) lists the logs and pictures. They stay local.
