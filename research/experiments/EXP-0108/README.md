# EXP-0108 — A 0.7.0 test disc

Task: REL-008
Status: IN_PROGRESS (the emulator checks are running)
Confidence: pending. Not run on a console.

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

The results go here when the runs end.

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
