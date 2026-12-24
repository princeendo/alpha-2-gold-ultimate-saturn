# EXP-0095 — 0.4.0 release candidate

Tasks: REL-005
Status: DONE; replaced by [EXP-0097](../EXP-0097/README.md), which fixes P2's map beret
Confidence: CONFIRMED in Mednafen 1.32.1 for the checks below. Not run on a console.

## Question

Does 0.3.0 plus Dramatic Battle ([EXP-0093](../EXP-0093/README.md)) package as
0.4.0, and does it still pass every check 0.3.0 passed?

## Package

[release.sh](../EXP-0036/release.sh) with `RELEASE=0.4.0` built the image in
fresh paths, encoded the patch twice, applied the package to a fresh extraction
of the original ZIP and repeated the four decoder failures. All stages passed.

| Output | Bytes | SHA-256 |
|---|---:|---|
| Track 1 | 482,811,504 | `b6cd54c6622f6803846c2a1195d5bcf0e9d35509bba82a992486a7f4fe6feb57` |
| `alpha_2_gold_ultimate.Track1.xdelta` | 9,237,308 | `c46cd20072776ca292cfe818dd8e5c54d592715f81badf4b777d3c06c006b2a6` |
| `alpha_2_gold_ultimate_0.4.0_xdelta.zip` | 8,866,535 | `3779ab1a15ca5e65edde35f1872bfd0bb067dd13dc22bf9e35655bfba071bf1f` |

Track 1 equals EXP-0093's final build, so that experiment's runs apply to it. The
patch record and ZIP hash came from one draft; the wrapper then reproduced both.
The release turns the mode on with `--dramatic on`. The builder's default stays `off`.

## What changed since 0.3.0

`0.BIN` and `SELECT.Z` differ and `DRAMA.Z` is new, which makes 451 files. EXP-0093
lists the changes. In `0.BIN`, `0x0600BA00`–`0x0600BFFF` (the Rose hook, animation
blocks and music block) and the literal at `0x060179A0` are byte-identical, and so is
every fighter's file. EXP-0035's jab pose counts and Rose timing therefore still carry
over ([EXP-0084](../EXP-0084/README.md#what-changed-since-010) lists those places).

## Release checks

All runs used this Track 1, Mednafen 1.32.1 and `-sound.volume 0`. "Assisted"
means the debugger lowered the opponent's life.

| Check | No cart | 1 MiB | 4 MiB |
|---|---|---|---|
| Dramatic Battle from a cold boot: Ryu, both rounds won (assisted), back to the title | not offered | not offered | pass, 599 main loops in 600 frames |
| Its row is dimmed and the cursor passes over it | pass | pass | not applicable |
| Classic, cold boot, assisted Arcade clear to title, then 6,000 attract frames | pass | not run | pass |
| Alpha: the same | pass | not run | pass |
| Stock Bison control: the same | pass | not run | not run |
| Classic: lose to Bison, continue, choose Classic again, assisted clear to title | pass | not run | pass |
| Alpha: the same | not run | not run | pass |
| Rival: counter poked to 5, assisted clear met Dhalsim, Shin Akuma and Bison | pass | not run | pass |
| Cammy selection in every mode, cold boot | pass | pass | pass |
| Cammy as P2, then a mirror, to Quit | pass | not run | pass |
| Classic mirror: both marks `01` in rounds one and two, Quit | pass | not run | pass |
| Gen Music, Zangief, Rose and Ryu routes against EXP-0087's logs | pass, equal | not run | pass, equal |
| Training with chosen colours: Alpha pink against dark green; Classic silver against Alpha purple | pass | not run | not run |

- Each of the four clears, three continue and two rival runs matched all four
  approved ending pictures.
- No run logged an SH-2 exception.
- The routes logs were compared without frame numbers and life. With 4 MiB the only
  other difference is one more press up, twice, to pass the new row. Without a cart
  it is the start: this run opened the menu from the title, EXP-0087's from the
  attract demo.
- In Training, each side's choice byte and colours 8 to D equal EXP-0087's.
- EXP-0093 holds the fuller Dramatic Battle checks: the whole roster, losing, pad 2
  and playing other modes afterwards.

## Harness fault

The first no-cart routes run (`routes-none-up5`) failed because I sent five presses
up from OPTION to reach Versus on every cartridge. Without 4 MiB the cursor passes
over the dimmed row, so it takes four. It passed with `GOLD_UP` left at 4.

## Not covered

A physical Saturn, Training with a cartridge, chosen colours with 1 MiB, and human
P2 Arcade runs. EXP-0093's [limits](../EXP-0093/README.md#limits) apply to the mode.

## Reproduction

`build/EXP-0095/release` and `build/release/v0.4.0` are complete; the wrapper
needs fresh paths.

`RELEASE=0.4.0` now builds EXP-0097's image; this one needs `--map-side off` too.

```sh
RELEASE=0.4.0 GOLD_SOURCE_ZIP=/path/to/original.zip \
  bash research/experiments/EXP-0036/release.sh
export QA=EXP-0095 RELEASE=0.4.0
q=research/experiments/EXP-0084/qa.sh
printf '%s\n' {classic,cammy}-{none,extram4} bison-none \
  select-{none,extram1,extram4} {p2,mirror}-{none,extram4} routes-none |
  xargs -P 5 -n 1 bash $q
GOLD_UP=5 bash $q routes-extram4
# These start from the clears above.
printf '%s\n' classic-cont-{none,extram4} cammy-cont-extram4 rival-{none,extram4} |
  xargs -P 5 -n 1 bash $q
bash research/experiments/EXP-0087/training_colours.sh regular z y
bash research/experiments/EXP-0087/training_colours.sh classic b c
r=research/experiments/EXP-0093
h=toward,toward+a,b,toward,c,-,toward+x,a
bash $r/start.sh drama-extram4   # GOLD_CART=none or extram1 for the row checks
./invenv.sh python $r/play.py local/evidence/EXP-0095/drama-extram4 menu "row 6" \
  "pick 00" "wait 3000" state "speed 600 $h -" "win 9000 $h" "until 2 9000" state
```

Then the EXP-0083 ending check on each Cammy run, as in
[EXP-0085](../EXP-0085/README.md#reproduction), with
`build/EXP-0095/release-files`. [evidence.tsv](evidence.tsv) lists the logs and
main screenshots. They stay local.
