# EXP-0030 — Stage music for Cammy's Arcade fights

- Task `CAM-004`
- Status `REJECTED` (gate failed with 4 MiB; [EXP-0031](../EXP-0031/README.md) fixed the race, and its [gate review](../EXP-0031/README.md#gate-review-2026-12-06) left the gate open)
- Confidence `CONFIRMED` for the music rule and the fault mechanism, Mednafen only

## Observation and hypothesis

On an NTSC-J Saturn with 4 MiB, Cammy's Arcade fights on the EXP-0027
image played her music on every stage instead of the opponent's stage
music (Colin, 2026-12-04,
[EXP-0028](../EXP-0028/README.md#physical-results-2026-12-04)). The
EXP-0025 to EXP-0029 Mednafen runs did not log stage music during her
fights.

Hypothesis: the stock stage-music request chooses her theme by fighter
ID, for every mode, and Arcade inherits that rule once she can enter it.

## Stock music choice

The stage music request is in `0.BIN` at `0x0601F8B2..0x0601F8F4`
(EXP-0005 traced its cue table and dispatch). A static read of the
stock program gives this order:

| Address | Stock code | Effect |
| --- | --- | --- |
| `0x0601F8B2..B8` | Read the word at `r14 + 0x42`; `bf 0x0601F8F6` | A nonzero word skips the request. |
| `0x0601F8BA..C4` | `r5 = 0x0604F384`, `r12 = 0x0604998C`; read `0x0604F410` | A nonzero byte uses cue table entry 2. |
| `0x0601F8CC..E4` | Read P1 `0x0604F626` and P2 `0x0604FA26`; `cmp/eq #0x1E` | Either fighter ID `1E` (Cammy) sets the stage index to 20. |
| `0x0601F8E6..E8` | `mov #0x40,r0`; `mov.w @(r0,r5),r11` | Otherwise the index is the stage word `0x0604F3C4`. |
| `0x0601F8EA..F4` | `r5 = 0x0604998C[index]`; `jsr 0x060193D6` with `r4 = 1` | Starts the cue. |

The cue table at `0x0604998C` holds `01..14` for stages `00..13`, so
stage `11` (Gen) is cue `12` (EXP-0005). Entry 20 is `3C`. A cue `CC`
streams `SCC0.MUS` and `SCC1.MUS`. The Cammy test does not look at the
mode. In stock Versus and Training, where the earned unlock offers her,
she has her theme on every stage. Arcade reaches the same test once
EXP-0025 lets her in.

A scan of the stock `0.BIN` for SH-2 branches finds none from outside
`0x0601F8CC..E9` into `0x0601F8CE..E9`, and no long word that points
into it. The block's PC-relative literals at `0x0601F936` (`00A2`),
`0x0601F938` (`04A2`) and `0x0601F968` (`0x0604F584`) have no other
user. The called routine at `0x060193D6` writes `r1` and `r2` before it
reads them.

## Controlled change and prediction

Keep the stock rule outside Arcade and use the stage word in Arcade.
Arcade is the mode with both the Versus byte `0x0604F3B3` and the Training
byte `0x0604F3B4` clear (EXP-0025 mode table, rechecked by the EXP-0029
gate on every run). Survival and Akuma keep the stock roster table, so
Cammy cannot be in their fights.

[build_music.py](build_music.py) checks the stock bytes and the free cave
before each edit.

| File and CPU address | File offset | Original | Replacement | Purpose |
| --- | --- | --- | --- | --- |
| `0.BIN` `0x0601F8CC..DB` | `0x178CC` | `D426 9032 004C 600C 881E 8904 902E 004C` | `D002 400B 0009 8B08 A009 EB14 0600 BC80` | Call the routine at `0x0600BC80` (literal at `0x0601F8D8`). T clear: the stock stage-word load at `0x0601F8E6`. T set: index 20, then `0x0601F8EA`. |
| `0.BIN` `0x0600BC80..A9` | `0x3C80` | `FF` × 42 | 42-byte routine | Arcade (both mode bytes zero): `rts` with T clear. Otherwise the stock test: T set when P1 or P2 is `1E`. |

The routine, with `r5 = 0x0604F384`:

```text
0600BC80 E02F  mov #0x2F,r0
0600BC82 015C  mov.b @(r0,r5),r1      Versus byte 0x0604F3B3
0600BC84 7001  add #1,r0
0600BC86 005C  mov.b @(r0,r5),r0      Training byte 0x0604F3B4
0600BC88 201B  or r1,r0
0600BC8A 2008  tst r0,r0
0600BC8C 8B02  bf 0600BC94
0600BC8E 000B  rts
0600BC90 0008  clrt                   Arcade: stage word
0600BC92 0009  nop
0600BC94 9007  mov.w @(0600BCA6),r0   02A2
0600BC96 005C  mov.b @(r0,r5),r0      P1 ID 0x0604F626
0600BC98 881E  cmp/eq #0x1E,r0
0600BC9A 8902  bt 0600BCA2
0600BC9C 9004  mov.w @(0600BCA8),r0   06A2
0600BC9E 005C  mov.b @(r0,r5),r0      P2 ID 0x0604FA26
0600BCA0 881E  cmp/eq #0x1E,r0
0600BCA2 000B  rts
0600BCA4 0009  nop
0600BCA6 02A2 06A2
```

The stock code zero-extends the ID before `cmp/eq #0x1E`. The routine
compares the sign-extended byte, which equals `1E` for the same bytes
only. The stock bytes `0x0601F8DC..E5` are no longer reachable and are
left unchanged. `0x0600BC80` lies in the free `FF` run after the INT-001
animation wrapper (`0x0600BC00..BC73`) and before the EXP-0021 cave at
`0x0600BD00`.

Prediction: on the candidate, each of Cammy's Arcade fights requests the
cue of its stage word and streams that cue's files. On the control,
every one of her fights requests cue `3C`. Versus and Training with
Cammy keep cue `3C` on both images. Stock fighters request the cue of
their stage on both. With Gen Music set to Arcade, a Cammy fight on
Gen's stage streams `S3D0.MUS` and `S3D1.MUS`.

## Inputs, tool versions, and configuration

| Input | Bytes | SHA-256 |
| --- | ---: | --- |
| Pinned Track 1 (`T-1222H V1.000`) | 481,282,704 | `75207b448782106373899c626596620fc899d0a0b68de93a053d7fb3211f60f9` |
| Pinned Track 2 | 8,662,416 | `77f50b8433e190e1e597fa0fad99cfa15d66c67c56f1a63b161438447bcb5ae2` |
| Pinned CUE | 250 | `a5f0d6fd78dd1b3ea0c6089fe3620082785e496014bf8a1bf489c79919671345` |
| Catalog `local/evidence/EXP-0003/track1-files.json` | 119,217 | `6ca4a98a20b75004bdada3fbaae1391ec43db884c5f70c7b62ead6fc9d8cf04e` |
| EXP-0005 `final-isolated/run.wav` | 29,568,048 | `dfb503d4f8d7ef79b19a734fb7780499f23ecc5aeabfec443e736985957cff59` |
| EXP-0025 `portrait-stock/cammy-portrait.bin` | 9,728 | `8cc6166c6fa0ccae50db856010f8e2d815f406ba9297f1919cf06f74d7a3105e` |

- Mednafen 1.32.1 agent build (Cyberbots `build-agent`), SHA-256
  `2fc3d547354b4506c59da282d0aeedda63ac02b515d9c5150648ed738b0aeaaf`,
  the isolated `gold-us` profile, SDL dummy video and audio,
  `SDL_MAC_BACKGROUND_APP=1`, and `-sound.volume 0`, through the EXP-0028
  launcher. Runs went two at a time.
- Night Warriors Deluxe agent client, SH-2 disassembler, and ISO
  validator at `876cd71192cd0c6e6df979bf402169d14db3471d` (MIT), unchanged.
- EXP-0025 `arcade_run.py`, EXP-0028 `pads.py`, and the EXP-0029
  `select_gate.Gate` class, unchanged. EXP-0026 `observe.py` gained an
  opt-in `music` step. Without it the script runs as before.
- Python 3.13 through `./invenv.sh`, NumPy 2.5.5, SciPy 1.18.1.

New tools in this directory:

- [build_music.py](build_music.py) makes the edit. The combined builder
  applies it in its Cammy component with `--cammy-music stage`. The
  acceptance runs below used `stage` as the default. After the gate failed,
  the default went back to `theme`, which omits the edit and, with the
  default unlock, reproduces the EXP-0029 image. Both rebuilds after the
  change gave the same Track 1 hashes as before (`rebuild/hashes.txt`).
- [mode_music.py](mode_music.py) and [mode_music.sh](mode_music.sh)
  cold-boot one image and reach a live Cammy round in Arcade, Versus and
  Training with the EXP-0029 gate. They log each stage music request and
  check the stream names against the cue table.
- [music_route.sh](music_route.sh) runs a full Arcade route and logs the
  stage word, the requested cue and the stream names of every fight. Its
  `gen-arcade` mode sets Gen Music to Arcade in Options and selects
  Cammy with pad input only.
- [fault_pc.py](fault_pc.py) halts at the SH-2 exception entries and prints
  the stacked PC and the dispatcher list.
- [nest_trace.py](nest_trace.py) logs the VBlank-IN handler, the
  dispatcher and the stage routine with R15 and SR from a checkpoint.
- [race_sweep.py](race_sweep.py) restores one checkpoint, waits D frames,
  wins the rounds, and reports whether the next stage music request is
  followed by an exception, for a range of D in one session.

## Builds and failure case

The INT-001 design-review failure case, the Rose/animation byte
collision, was repeated on the changed builder. With `--layout prototype`
it stops before creating its output directory, with the same message as
in EXP-0027 and EXP-0029:

```text
Conflict: 0.BIN: rose and animation both claim 0x0600ba00..0x0600ba37, 0x0600ba40..0x0600bab3
```

It exited with status 1 and `build/EXP-0030` did not exist afterwards.

| Build | Track 1 SHA-256 | `0.BIN` |
| --- | --- | --- |
| `--cammy-music theme` (control, now the default) | `0742fa980ee489e80cd57f820665934c3e3b48cf6634c08a4259d5acdce47da5` | `dd62030d03a6aa08e2b805c0c9be1cf4034eb481de3cabadb4bafd4755abfaa4` |
| `--cammy-music stage` (candidate) | `e07da2e7b6202f307a28594a9773a1feccb377e40a1b678c3ea05aba64c9462f` | `58415866a17c4f74b468955ba9b4c5fcb88ca1c5652531cb7aa7472308e728b4` |

The control's Track 1 equals the EXP-0029 candidate, so the option keeps
the verified build reproducible. Both Track 1 files are 481,282,704
bytes. Track 2 (`77f50b84…5ae2`) and the CUE (`a5f0d6fd…1345`) are the
pinned originals in both builds. `SELECT.Z`, `PL1E0.Z`, `PL1E1.Z` and
`OPTION.Z` are unchanged from EXP-0029. A sector comparison of the two
Track 1 files found two differing sectors: 37 (user offsets
`0x480..0x4A9`, the 42-byte routine at `0x0600BC80`) and 77 (user
offsets `0xCC..0xDB`, the hook at `0x0601F8CC`). No other user byte
differs.

The EXP-0027 [audit](../EXP-0027/audit.py) passed on both builds. For the
candidate it reports 1,373 `0.BIN` bytes changed from stock (the control
has 1,316), each claimed by one component. Cammy claims 457 (399 before,
plus 58: the 16-byte hook and the 42-byte routine). Fifty-seven of these
differ from stock. The `00` of `0x0601F8D0` keeps its value. Every
prototype `0.BIN` is still reproduced. The control's audit log is byte
for byte the EXP-0029 `audit.log`. The ISO validator read 449 root
entries on the candidate with no sync, mode, or address errors.

## Mode gate

[mode_music.sh](mode_music.sh) cold-boots one image, lets the EXP-0029
gate reach a live Cammy round in Arcade, Versus and Training by pad input,
and logs each stage music request. All three runs passed every EXP-0029
selection check as well.

| Run | Arcade (stage, cue, names) | Versus (stage `00`) | Training (stage `01`, 600 frames on) |
| --- | --- | --- | --- |
| Control, no cart | `000E`, `3C`, `S3C0`/`S3C1` | `3C`, `S3C0`/`S3C1` | `3C`, `S3C0`/`S3C1` |
| Candidate, no cart | `0010`, `11`, `S110`/`S111` | `3C`, `S3C0`/`S3C1` | `3C`, `S3C0`/`S3C1` |
| Candidate, 4 MiB | `0010`, `11`, `S110`/`S111` | `3C`, `S3C0`/`S3C1` | `3C`, `S3C0`/`S3C1` |

Gen Music read Saturn at boot in each run. Versus and Training keep the
stock rule on both images, as designed.

## Arcade routes

[music_route.sh](music_route.sh) logs every fight of one Arcade run from a
cold boot. The course follows input timing (EXP-0024), so each run reports
its course offset `0x0604F3E5` and opponent list `0x0604F476`. Each line
below is one fight: the stage word, then the requested cue. Every
requested cue streamed its own `SCC0.MUS` and `SCC1.MUS`, except as
marked. On the candidate, every logged request, Bison's included, returned
through `0x0601F8D2`, the new call. The agent attaches after the first
fight's request, so the request lines start at the second fight; the
stream names cover every fight.

| Run | Image, cart, Gen Music | Fights (stage → cue) | End |
| --- | --- | --- | --- |
| `route-control-cammy-none` | Control, none, Saturn | `08 0E 06 11 11 0B 0F 03 0A` → all `3C` | Title |
| `route-cammy-none` | Candidate, none, Saturn | `0F→10 05→06 02→03 10→11 07→08 08→09 03→04 0A→0B` | Title |
| `route-cammy-extram4` | Candidate, 4 MiB, Saturn | `0C→0D 06→07 04→05 10→11 0F→10 0B→0C 03→04 0A→0B` | Title |
| `route-bison-none` | Candidate, none, Saturn | `06→07 11→12 01→02 0F→10 08→09 0E→0F 09→0A 00→01 00→01` | Title |
| `route-cammy-none-gen-idle120` | Candidate, none, Arcade | `0E→0F 07→08 10→11 05→06 01→02 0F→10 03→04 0A→0B` | Title |
| `route-cammy-none-gen130` | Candidate, none, Arcade | `0C→0D 06→07 04→05 10→11 0F→10 0B→0C 03→04 0A→0B` | Title |
| `route-cammy-extram4-gen130` | Candidate, 4 MiB, Arcade | `0E→0F 06→07 0B→0C 11→12*`, then `07→08` | SH-2 exception, frame 16,955 |
| `route-bison-extram4-gen-candidate` | Candidate, 4 MiB, Arcade | `0E→0F 06→07 0B→0C 11→12* 11→12* 07→08 02→03 09→0A 00→01 00→01` | Title |
| `route-bison-extram4-gen-control` | Control, 4 MiB, Arcade | `10→11 01→02 0C→0D 0B→0C 0E→0F 07→08 09→0A 00→01 00→01` | Title |

`12*`: cue `12` with Gen Music on Arcade (`0x0600BE30` = 1). The EXP-0021
selector streamed `S3D0.MUS` and `S3D1.MUS`.
With Gen Music on Saturn, Bison's Gen fight streamed `S120`/`S121`. The
control's Cammy fights all streamed `S3C0`/`S3C1`, which reproduces the
hardware observation. Bison's fights request the cue of their stage on
both images. His 4 MiB, Gen-Arcade candidate route has the same first
seven stages as the Cammy run that faulted, including Gen then Dhalsim.

## 4 MiB fault after Gen

In `route-cammy-extram4-gen130` the Gen fight streamed the Arcade Gen
files. Within three frames of the next fight's request (Dhalsim, stage `07`,
cue `08`), the CPU took the general illegal-instruction exception at
`0x06036EB4`. The run's `clear-vs11.mc0` (round one of the Gen fight)
reproduces the fault at the same frame every time (`repeat1`, `repeat2`).
From that checkpoint, a write to the cue-table entry for stage `07`
(work RAM `0x06049993`) set to `12` or `3C` before the transition avoids
the fault (`cue12`, `cue3C`).

**Mechanism.** Write watches and logged breakpoints from the checkpoint
(`watch1`, `halt1`, `nest-fault`, and `nest-cue3c` as a control) give
this chain:

1. The object dispatcher `0x0602E004` runs from the VBlank-IN handler
   `0x0600F308`. It walks the word count at `0x06063EAC` and the list at
   `0x06063EB0`, then clears the count at `0x0602E044`.
2. The main loop calls the stage overlay at `0x06066000` from
   `0x0601EDB0` (`ST07.Z`, stock, SHA-256 `589a84d2…a437b` in both the
   stock and built Track 1). Its routine at `0x06066BCC` adds stage
   objects to the same list: `0x06066BF4..F8` increments the count, and
   about 60 instructions later `0x06066C6A..70` reads the count again and
   stores the object at `list[count - 1]`. It runs with SR `0x100`
   (interrupt mask 0), so VBlank-IN can run between the two.
3. In the frame of the music request, the main loop overruns its frame in
   both traces. With cue `3C`, VBlank-IN interrupts the request itself
   (handler R15 `0x06009F3C`), before the stage routine. With cue `08`, it
   lands between `0x06066BF8` and `0x06066C70` (handler R15
   `0x06009F50`). The dispatcher clears the count. The stage routine
   resumes, computes index −1 (R0 `0xFFFFFFFC`) and writes a list pointer
   over the count word, which then reads `0x0607`.
4. In the next VBlank-IN, the dispatcher walks 1,543 entries past the end
   of the list and calls through a bad handler. The CPU stacks PC
   `0x00000604` and takes the exception.

On all other frames of the traces the handler entered with R15
`0x06008788` (the main loop idle) or during loading. The handler, the
dispatcher, the main loop and `ST07.Z` are stock bytes in the candidate.
The same routine signature is in `ST04`, `ST05`, `ST0C` and `ST0F`. The
CAM-004 edit changes only which cue Cammy's Arcade fights request, and so
how long the request frame runs.

**Timing sweep.** [race_sweep.py](race_sweep.py) shifted the timeline
from each checkpoint by 0 to 23 frames before the round wins. One
emulator ran each line, with 4 MiB and the candidate image.

| Checkpoint | Cue for stage `07` | Faults | Passes |
| --- | --- | ---: | ---: |
| Cammy `clear-vs11` | `08` (candidate rule) | 18 (D = 0–8, 15–23) | 6 (D = 9–14) |
| Cammy `clear-vs11` | `3C` written to the table entry (stock rule's cue) | 0 | 24 |
| Bison `clear-vs11` (`route-bison-extram4-gen-candidate`) | `08` (stock rule) | 0 | 24 |

Every fault was `0x06036EB4` within two frames of the request. The Bison
checkpoint is the same Gen fight on the same course (`0x70`), with Gen
Music on Arcade, and requests the same cue for the same stage. A first
Bison sweep over D = 0–47 also passed every delay, but a second sweep
started on the same run directories by mistake, so its logs are kept
only as `sweep-bison-collided-*` and are not counted.

## Conclusion

The music rule works. Each candidate Cammy Arcade fight requested and
streamed its stage's stock cue, with no cart and with 4 MiB. The Gen
choice applied on Gen's stage. Versus and Training kept the stock rule,
and stock fighters' cues were unchanged.

The gate still fails. With 4 MiB, after an Arcade Gen fight, Cammy's next
fight on Dhalsim's stage faults in 18 of 24 timing offsets. The same
transition with her theme, or with Bison and the same cue, did not fault
in any. The race that faults is in stock code: the `ST07.Z` stage routine
updates the dispatcher's object list in two steps with interrupts open.
Before this change, Cammy's Arcade fights always requested cue `3C`, and
these runs never reached the race with it. Why her 4 MiB state lets the
stage cue's request frame end inside the window, when Bison's does not,
is not known.

The design needs revision before CAM-004 can close. The smallest decision
for Colin is whether CAM-004 may also change stock stage code: make the
`ST04`, `ST05`, `ST07`, `ST0C` and `ST0F` routine safe against VBlank-IN
(for example by masking interrupts between its count increment and list
store), and then rerun this sweep and the routes. The alternative is to
keep her theme in Arcade (`--cammy-music theme`), which leaves the HW-001
difference. Until then the builder default is `theme`, so HW-002 and
other work build the verified EXP-0029 image.

**Follow-up (2026-12-06).** Colin chose to patch the race.
[EXP-0031](../EXP-0031/README.md) masks interrupts across it in ten stage
overlays. `--cammy-music stage` now applies both edits and is the default
again. The fault no longer occurs, but the
[gate review](../EXP-0031/README.md#gate-review-2026-12-06) found the gate
still open: no audio capture, and incomplete stage coverage per cart.

Evidence tier: Mednafen 1.32.1 agent build only, no cart and 4 MiB.
Nothing here was run on a Saturn. The physical check belongs to HW-002.

### Limits

- Training's request comes after NORMAL MODE. Its value was recorded on
  both images, not checked against an expected cue.
- The routes cover the stages their courses drew, not every stage with
  every cart. Stage `07` faulted only after an Arcade Gen fight with
  4 MiB. It passed in `route-cammy-none` and
  `route-cammy-none-gen-idle120` (no cart).
- The 1 MiB cart was not run.
- Mednafen's CD and CPU timing decide where the interrupt lands. Whether
  hardware has the same window is unknown.

## Reproduction

Since [EXP-0033](../EXP-0033/README.md) the builder defaults to the BGM-003
arcade Gen level (`--gen-gain 10.41` with the peak limiter). Add
`--gen-gain 0` to every image build below to reproduce this record's images.

From the repository root in Bash. Restore the EXP-0025 portrait from the
2026-12-05 archive first (member
`local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin`, as in
`local_agent_guidance.md`).

```sh
py() { ./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 python -B "$@"; }
args=(local/evidence/EXP-0003/track1-files.json local/evidence/EXP-0005/final-isolated/run.wav
      local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin)
src=local/disc_images/saturn_gold_us
ev="$PWD/local/evidence/EXP-0030"
name='Street Fighter Collection (USA) (Disc 2)'
build() { py -m research.experiments.EXP-0027.build_combined "$src" "$@"; }
build "$PWD/build/EXP-0030/prototype" "${args[@]}" --layout prototype   # exits 1
build "$PWD/build/EXP-0030/theme" "${args[@]}"                           # default
build "$PWD/build/EXP-0030/image" "${args[@]}" --cammy-music stage
py -m research.experiments.EXP-0027.audit "build/EXP-0030/theme/$name (Track 1).bin" "${args[@]}"
py -m research.experiments.EXP-0027.audit "build/EXP-0030/image/$name (Track 1).bin" \
  "${args[@]}" default stage
old="$PWD/build/EXP-0030/theme/$name.cue"
new="$PWD/build/EXP-0030/image/$name.cue"
exp=research/experiments/EXP-0030
bash "$exp/mode_music.sh" "$old" "$ev" none theme --expect theme
for cart in none extram4; do bash "$exp/mode_music.sh" "$new" "$ev" "$cart" stage --expect stage; done
bash "$exp/music_route.sh" "$old" "$ev/control" none cammy
for cart in none extram4; do bash "$exp/music_route.sh" "$new" "$ev" "$cart" cammy; done
bash "$exp/music_route.sh" "$new" "$ev" none bison
GOLD_ROSTER_IDLE=130 bash "$exp/music_route.sh" "$new" "$ev/gen130" extram4 cammy gen-arcade
GOLD_ROSTER_IDLE=130 bash "$exp/music_route.sh" "$new" "$ev/bison-gen-candidate" extram4 bison gen-arcade
./invenv.sh pytest -q
```

The Gen-Arcade course follows input timing. `GOLD_ROSTER_IDLE=130` gave
course `0x70` (Gen, then Dhalsim) in the recorded runs; check the
`0604F3E5` read and retry with other values if it differs.

The sweep, one emulator per line, from a launch with the candidate and
4 MiB (`GOLD_CART=extram4 bash research/experiments/EXP-0028/launch.sh
RUN "$new"`, then copy the checkpoint into `RUN`):

```sh
py "$exp/race_sweep.py" RUN clear-vs11 0 23                # Cammy, cue 08
py "$exp/race_sweep.py" RUN clear-vs11 0 23 49993 3C       # Cammy, cue 3C
py "$exp/race_sweep.py" RUN clear-vs11 0 23                # Bison checkpoint
```

`fault_pc.py RUN clear-vs11` and `nest_trace.py RUN clear-vs11 3600`
give the halt and the handler trace.

## Retained evidence

Under `local/evidence/EXP-0030/`, 521 MiB in all, with the two images
under `build/EXP-0030/`.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `prototype-layout.log` | 11,328 | `73e3d8f556b23437b26296a006fb107a3747359c7bb22e063229c1865c9b4cda` |
| `audit.log` (candidate) | 22,007 | `da4693342eb8f6e57b9eeb78d12c8c55f8a68d81707c89217ca27b2e52326460` |
| `audit-theme.log` (control) | 22,007 | `84bcd8e75970948cf42bdb32821ddaaec560f6f3848c868807cee88b2fc96e74` |
| `rebuild/hashes.txt` | 570 | `3c13b53f4f37acdbf92fec05637a1467309c82b0e5c4e2a87d38b05e745dae5c` |
| `image-files.json` | 120,821 | `a0fd917da4b9f3981119872e28b58a7c18b86f6e8b883851486bd2a7fdab6a31` |
| `sector-diff.txt` | 137 | `ca330028a034a30d54083cbb2aa8ff08eb45663931baff01caf7480090beb19c` |
| `modes-theme-none.log` | 2,818 | `e90762e1c7f71557ff63e8c2c1677d3f45314f6d81168fa30cff2bc7c5d7e79e` |
| `modes-stage-none.log` | 2,818 | `2d4b6aba27c227437ab8d20524b3d6231a3e73fefce78cfce5f02228c5fb7ad7` |
| `modes-stage-extram4.log` | 2,831 | `3a78caa0bbd34368759c6056450a0061dd51cf6dd4f98bba6a8b358c632af4ce` |
| `route-control-cammy-none.log` | 25,605 | `ace36f56c2f85f28227a71ca1faddb1b484f5add0fb48824f5aa6cd99ee890ea` |
| `route-cammy-none.log` | 25,200 | `0953258b9d82117e80e6b3a4ad8e67b1747c586eef62aa2f5c2bf360c42c63f8` |
| `route-cammy-extram4.log` | 25,018 | `c19f623bd3d2bab145614018771fc2d71d8a02cc9f36e0ebf2ba5c20157521de` |
| `route-bison-none.log` | 29,004 | `f259b4d451eee0e88893866d4db7a75cae634ecca3c39e6cbdec68628da1c7c3` |
| `route-cammy-none-gen-idle120.log` | 31,815 | `6631677d766486acedbbc5a9464b3af5226240c1d84edccffd9cc7885b85597f` |
| `route-cammy-none-gen130.log` | 32,136 | `4ec415c41775dbf000cd10bf0cdb96a1387118764aa5c53f4da64c58bc00df6f` |
| `route-cammy-extram4-gen130.log` | 19,164 | `75809e38320411ff07af713e2011f0b2634e35a2117828176996dc970640620f` |
| `route-bison-extram4-gen-candidate.log` | 35,971 | `6aa6cc4d42ae9bd8813e2a41ad24eaa6141641a0dd5db6330867d418530df359` |
| `route-bison-extram4-gen-control.log` | 35,558 | `a73cf51cc6ca19f41bce121cae19770eb8f68dfed54cac0de243d031b7d99d95` |
| `gen130/route-cammy-extram4-gen-arcade/clear-vs11.mc0` | 2,411,860 | `9df96e3477dc17d4413c5a9c43070de6a3f8f8fb226c0e61428dd33ce0b8c48d` |
| `bison-gen-candidate/route-bison-extram4-gen-arcade/clear-vs11.mc0` | 2,360,583 | `b67e635c9fd4188426cb1df48844575a0f85613630eed567e51940fdb1283bb3` |
| `fault/repeat1.log` | 3,131 | `acd47292cf57d3081454dc29e9ca08b20754793bf5a372a7a0aed0f6934362cc` |
| `fault/repeat2.log` | 3,131 | `8f62e2f43840e8332159003fbf363a6dcf670acdce3e1ae1b13ebfbb3c09868a` |
| `fault/halt1.log` | 20,484 | `b1223a1266fa7d7be322a3eacd1c9bb8332ac0ca14570fe8e89d230c9686d501` |
| `fault/watch1.log` | 65,326 | `c4daf762ff578dfb99759c1757c85a0c9837ed86a82ee8408356f4b537a5a164` |
| `fault/cue12.log` | 4,317 | `311efabaa6423d9a59c36171d6853beb9e858325a3edf27395b100e89e2aa2d7` |
| `fault/cue3C.log` | 4,250 | `939354fe2dceb185f493de6c1ff6da9a9db70d650cb9ee43644f236497ab2e7b` |
| `fault/ram-06060000-at-request.bin` | 131,072 | `ce72367e46152feff1f4bb7bf73c53b022bfa7bbec79d4e9486d5f41d3cabbd7` |
| `fault/nest-fault.log` | 596,029 | `738228ac82e33708506f095d586dfa1bbe89dcfdad01748ca03f2f5cf5190ce4` |
| `fault/nest-cue3c.log` | 806,417 | `eb46efe491d89493640f2a808e3cb1fa4c65d7b68b856ae9f7f6046ae50f5afe` |
| `fault/sweep-cue08.log` | 1,597 | `a3dda12c5572731f340fd918149a84922d9fcd2993be008ef2dab4cc49629a00` |
| `fault/sweep-cue3c.log` | 988 | `c04e5b1f7b2e2ab7b900109f511a7d15345fca740caa1237765808c622d515c3` |
| `fault/sweep-bison2-a.log` | 496 | `f3b7ff7004362a6a0e440abd9a631d949ee9750ba3e5f3d1b5b96385f5cb9378` |
| `fault/sweep-bison2-b.log` | 496 | `25463e35b1a34747d2f317dce6def149b12049f110174768f61bdcbd12c91eea` |
