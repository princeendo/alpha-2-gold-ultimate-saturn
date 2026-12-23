# EXP-0085 — Classic Cammy's small figure before the first fight

Tasks: CAM-037, REL-003
Status: DONE
Confidence: CONFIRMED in Mednafen 1.32.1. No physical result.

## Question

[EXP-0084](../EXP-0084/README.md#defect-found-classic-cammys-figure-before-the-first-fight)
found Classic Cammy's small figure blue and purple from the Arcade confirm to
the first fight. Which change causes it, and what fixes it without touching
the correct screens?

## Cause

The EXP-0083 `classic-none/roster.mc0` state on the EXP-0084 image, P1, no
cart, repeats the fault. One variable was changed: EXP-0051's 64 dispatcher
bytes were written back over [EXP-0059](../EXP-0059/README.md)'s at
`0x060498DC` in RAM.

| Dispatcher | Figure after the confirm and on the map | Colours |
|---|---|---|
| EXP-0059 (built) | 24 of 24 parts in bank `0x51` | blue and purple |
| EXP-0051 (poked) | 24 of 24 parts in bank `0x30` | green suit, green beret |

- The dispatcher colours a part as beret when its cell is `0x1721` or later
  and its SRCA base is a fighter's. EXP-0059 added base `0x8800` for the
  next-battle map, tested only after a fight.
- The confirm pose uses the same base, but its cells are numbered in the
  select screen's own table: `0x1A58`–`0x1A83`, all above `0x1721`. Bank
  `0x51` is not loaded before a fight.
- Only type-4 records reach the dispatcher. EXP-0056 made her eight roster
  frames type 6, but not the five confirm frames that follow them
  (`0x0607D024`, `D030`, `D04C`, `D07C`, `D0B0`). So those five also never
  had a red beret, before or after EXP-0059.

### A second fault: the roster figure can stay blue

With two players joined, P2's roster figure stayed in stock blue while her
portrait was green, on the EXP-0084 image too. EXP-0056 changes the figure to
her own banks only when no CRAM upload is pending (`0x06053C07` = 0). A write
log shows the background's colour cycle (`0x0601B544`, called from
`0x0606A054` and `0x0606A070`) sets that flag eight times a frame, before the
figure's handler (`0x06069226`) runs. She changed only when the cycle paused.

## Change

[confirm_beret.py](confirm_beret.py), `build_combined --confirm-beret on`
(default with `--select-cue on`). `0.BIN` is unchanged.

| File | Location | Change |
|---|---|---|
| `SELECT.Z` | `0x0607D024`–`D0E3`, `0x0607E74A`–`E7BB` | The five records become type 6 and use the space of the old records and row tables. The top cell is dropped and the beret cell is drawn last on field `0x1E` (banks `0x4E`, P2 `0x4F`) |
| `SELECT.Z` | script entries `0x06080B80` + 12·n, word `+4` | Offsets of the new records |
| `SELECT.Z` | `0x0608B32A` | `D113 6010` → `bsr take; nop`: read and clear the figure's own flag |
| `SELECT.Z` | `0x0608B42A` | `D109 E001 2100` → `bsr filled; nop; nop`: set it and the upload flag |
| `SELECT.Z` | end | New row tables, `take`, `filled` and the flag: 153,180 → 153,332 bytes, `2968710f…0c2271` |
| `SELECT.PAK` | `0x10680F`–`0x106836` | Beret cell over cell `0x1A84`, 40 bytes; file `58c86d72…82dc278` (was `b94a2d86…eadb75`) |
| `SELECT_S.PAK` | `0xFB00F`–`0xFB036` | The same; file `9704e789…73dfee4` (was `8ba643e5…1deac85`) |

- Whole cells could not move to the red bank: two beret cells also hold
  collar pixels with the same colour indices. The 38 beret pixels are the same
  in all five frames and fit one cell. EXP-0059 measured 38 for the map too.
- [cell_use.py](cell_use.py) finds cell `0x1A84` in no `SELECT.Z` record. No
  load length, cell count or part count changes.
- `--confirm-beret off` reproduces the EXP-0084 Track 1 `9f838160…21684`.

A file comparison of the two discs finds only these three files different.

## Figure checks

[confirm.sh](confirm.sh) cold boots a halted emulator and gives each image
the same inputs. `release` is the new image, `control` is `--confirm-beret off`.

| Run | Cart | New image | Control |
|---|---|---|---|
| P1 Classic | none, 4 MiB | green suit and red beret from roster to the first map | not repeated on the final script; fault present on the first |
| P1 Alpha | none | stock blue throughout | the same |
| Both Classic | none | both figures correct | P2 blue on the roster, both blue and purple after confirming |
| P1 Alpha, P2 Classic | none | each in its own colours | not run |

- No part used bank `0x51`, and no Cammy figure stayed in a stock bank.
- After the press that shows her, she used her own bank within 3 frames on
  either side. Her skin and hair pixel count did not drop on that frame, so no
  frame was drawn before her colours arrived. On the control, P1 took 7 to 10
  frames, and P2 had not changed after 12.
- The background cycle is not frame-aligned between the images. In the shots
  where it is ([compare.py](compare.py), first fixed image), Alpha equals the
  control at every pixel and Classic differs only inside the figure's box,
  (4,112)–(79,209).
- The unit tests decode every confirm frame from the source disc: all drawn
  pixels keep their positions and indices, and only the beret changes bank.

## Release package

The wrapper built the image in fresh paths, encoded the patch twice, applied
the package to a fresh extraction of the original ZIP and repeated the four
decoder failures. All stages passed.

| Output | Bytes | SHA-256 |
|---|---:|---|
| Track 1 | 482,769,168 | `384e15116286a6822bd6b0a83a042266bc8141a1b841ba7e44ddeafc5a91d1b9` |
| `alpha_2_gold_ultimate.Track1.xdelta` | 9,214,235 | `56d47983f14e433270079fbdc98d0947fe1daea1c7ce629889c9311976608a72` |
| `alpha_2_gold_ultimate_0.2.0_xdelta.zip` | 8,846,731 | `9ba2ed7fe803183cb1539ff55b99e19cac24bd62952bcea7a9e22cda74705b46` |

`0.BIN` and every fight file equal those of the first candidate, so its
[identity check against 0.1.0](../EXP-0084/README.md#what-changed-since-010)
for the jab and Rose timing still holds.

## Release checks

All runs used this Track 1 and `-sound.volume 0`. "Assisted" means the
debugger lowered the opponent's life.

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
| Gen Music, Zangief, Rose and Ryu routes: log equal to EXP-0084's apart from frame numbers | pass | not run | pass |

- The four clears gave 161 full matches with the approved ending pictures and
  showed all 48 messages in order, the same totals as EXP-0083. The three
  continue and two rival runs matched all four pictures in the selected colours.
- Classic's figure has the red beret on all eight maps after a fight
  (`classic-none`) and on the select screen after a continue. Alpha's stays blue.
- No Arcade run logged an SH-2 exception.

## Not covered

A physical Saturn, 1 MiB for the confirm pose, other fighters confirmed by P2
while P1 is Classic, and human P2 Arcade runs. The next-battle map's P2 limits
from EXP-0059 still apply.

## Harness faults

The first `confirm_run.py` pressed buttons before the roster took input and
picked Ryu; those runs are in `fault/`. It now waits for main state `1.1.2.0`
and requires Cammy's ID. The runs of the first fixed image, before the second
fault was fixed, are in `first/`.

The first five Arcade clears used the EXP-0027 script, which times its button
presses by the wall clock. The host was heavily loaded and all five stopped
with "round one did not start". They are in `fault/wallclock/`.
[qa.sh](../EXP-0084/qa.sh) now steps those legs by frame. It also called each
leg as `leg || status=$?`, which makes bash ignore `set -e` inside the leg, so
an early check could fail unseen. That is fixed. The mirror legs ran before
the fix, and their marks were counted again by hand: two of two each.

## Reproduction

```sh
RELEASE=0.2.0 GOLD_SOURCE_ZIP=/path/to/original.zip \
  bash research/experiments/EXP-0036/release.sh
# The control is the release build command plus --confirm-beret off,
# written to build/EXP-0085/control.
for i in release control; do
  for s in classic alpha classic-classic alpha-classic; do
    bash research/experiments/EXP-0085/confirm.sh $i none $s
  done
done
export QA=EXP-0085
q=research/experiments/EXP-0084/qa.sh
printf '%s\n' {classic,cammy}-{none,extram4} bison-none \
  select-{none,extram1,extram4} {p2,routes,mirror}-{none,extram4} |
  xargs -P 5 -n 1 bash $q
printf '%s\n' classic-cont-{none,extram4} cammy-cont-extram4 rival-{none,extram4} |
  xargs -P 5 -n 1 bash $q
```

The ending check for each Cammy run (add
`--control local/evidence/EXP-0071/cammy-none` for a clear without a
continue):

```sh
./invenv.sh --with pillow==13.0.0 python -m research.experiments.EXP-0083.check \
  build/EXP-0085/release-files local/evidence/EXP-0085/RUN --approved build/cammy-v5
```

[evidence.tsv](evidence.tsv) lists the logs and main screenshots. They stay local.
