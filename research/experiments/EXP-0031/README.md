# EXP-0031 — Close the stage-overlay object-list race

- Task `CAM-004`
- Status `DONE` for the race fix. The [gate review](#gate-review-2026-12-06)
  left the CAM-004 gate open, and [EXP-0032](../EXP-0032/README.md) closed it
- Confidence `CONFIRMED` in Mednafen 1.32.1 for the race fix and for the
  cue each logged fight requested, with no cart, 1 MiB and 4 MiB. Audible
  playback was not captured.

## Observation and hypothesis

[EXP-0030](../EXP-0030/README.md#4-mib-fault-after-gen) gave Cammy's Arcade
fights their stage music, but with 4 MiB, after an Arcade Gen fight, her
next fight on Dhalsim's stage faulted in 18 of 24 timing offsets. The
cause is a stock race (D-044): `ST07.Z` adds stage objects to the
dispatcher list in two steps with interrupts open, and VBlank-IN's
dispatcher can clear the count between them. On 2026-12-06 Colin chose to
patch the race as part of CAM-004 rather than keep her theme.

Hypothesis: masking interrupts across the two steps removes the fault and
leaves the stage objects unchanged.

## Where the race is

A scan of every `ST*.Z` overlay (all load at `0x06066000`) for the
dispatcher count literal `0x06063EAC` found ten overlays that add to the
list. In each, the same 126-byte window runs from the count increment to
the list store. The `bt` just before it skips to its end. `ST0E` and
`ST12` order some of the window's later instructions differently, and
`ST0E` reads its object table through `r14`, but the first 19 words and
the store are the same in all ten.

| Overlay | Window (file offset) | Runtime address | Window SHA-256 |
| --- | --- | --- | --- |
| `ST01.Z` | `0xF04` | `0x06066F04` | `ce426939…` |
| `ST04.Z` | `0x934` | `0x06066934` | `ce426939…` |
| `ST05.Z` | `0xBA8` | `0x06066BA8` | `ce426939…` |
| `ST07.Z` | `0xBF4` | `0x06066BF4` | `ce426939…` |
| `ST0C.Z` | `0xF5C` | `0x06066F5C` | `ce426939…` |
| `ST0D.Z` | `0xD2C` | `0x06066D2C` | `ce426939…` |
| `ST0E.Z` | `0x102E` | `0x0606702E` | variant |
| `ST0F.Z` | `0x930` | `0x06066930` | `ce426939…` |
| `ST10.Z` | `0x11A8` | `0x060671A8` | `ce426939…` |
| `ST12.Z` | `0x982` | `0x06066982` | variant |

`ce426939…` is `ce42693966e878d1e99c92cf719f665b50cbf423c5f67498cb5f87dede47abdd`.
No branch outside a window targets its inside, and no long word points
into one. In `ST0D`, four words of a repeating 32-byte data table decode
as `bra` into its window. They lie 3.5 KiB past the routine in a table,
not code. Among `0.BIN` and the `ST*.Z` overlays, the only other users of
the count are `0.BIN` setup (`0x060271D0`, which clears it) and the
dispatcher itself. The scan did not cover the other Track 1 files. The
gate review found an eleventh copy of the window, unpatched, in
`OPENING.Z` (see the [gate review](#gate-review-2026-12-06)).

## Controlled change and prediction

[build_race.py](build_race.py) checks each window's structure and rewrites
it in place, with the same length:

| Window words | Stock | Fixed |
| --- | --- | --- |
| — | — | `4F03 0002 CBF0 400E`: `stc.l sr,@-r15; stc sr,r0; or #0xF0,r0; ldc r0,sr` (save SR, mask 15) |
| 0–9 | count increment, `r0 = (n - 1) * 2`, table bump | unchanged |
| 10–13 | `6041 600D 70FF 4008`: `r0 = (@r4 - 1) * 4` | `4000`: `shll r0` (r0 already holds `(n - 1) * 2`) |
| 14 | `mov.l @(r0,r1),r5` (`r14` in `ST0E`) | unchanged |
| 15–18 | `6041 600D 70FF 4000`: `r0 = (@r4 - 1) * 2` | `4001`: `shlr r0` |
| 19–62 | the rest, through `mov.l r5,@(r0,r10)` | unchanged, 4 bytes earlier |
| — | — | `4F07 0009`: `ldc.l @r15+,sr; nop` (restore SR) |

`@r4` does not change inside the window, and the only write in between
(`mov.w r3,@(r0,r6)`, `r6` above `r4`) cannot alias it, so the shifts
give the same index as the recomputation. r0 is dead at the window start.
The one internal branch moves with its target, so its displacement is
unchanged. T is set again before its next read, so restoring SR restores
only the mask in effect. In ST07 terms the masked window is
`0x06066BF4..0x06066C6F`, with the increment at `0x06066C00` and the store
at `0x06066C6C`.

`--cammy-music stage` now applies the EXP-0030 `0.BIN` edit and this fix
together. `0.BIN` is unchanged from EXP-0030, and each overlay keeps its
size and LBA.

Prediction: from the EXP-0030 checkpoint, the cue `08` sweep passes at
every offset. The increment and store run with the interrupt mask at 15,
and VBlank-IN never enters between them. With cue `3C`, where neither
image faults, the stage tables and the dispatcher list match the EXP-0030
image frame for frame. The EXP-0030 gate passes from a cold boot.

## Inputs, tool versions, and configuration

The inputs, Mednafen build, profile and launcher are those of
[EXP-0030](../EXP-0030/README.md#inputs-tool-versions-and-configuration).
The EXP-0025 portrait was restored from the 2026-12-05 archive with the
recorded hash (`8cc6166c…105e`).

New tools:

- [build_race.py](build_race.py) makes the overlay edit.
- [compare_state.py](compare_state.py) prints SHA-256 prefixes of the ST07
  object tables and the dispatcher list every 15 frames from a
  checkpoint.
- EXP-0030 [nest_trace.py](../EXP-0030/nest_trace.py) gained `--pc` for the
  moved instructions.

## Builds

| Build | Track 1 SHA-256 |
| --- | --- |
| `--cammy-music stage` (candidate, `build/EXP-0031/image`) | `183f12e66a3abb85eef63882820bf6575f8ee849e09b8581f6265d98901d4037` |
| `--cammy-music theme` (`build/EXP-0031/theme`) | `0742fa980ee489e80cd57f820665934c3e3b48cf6634c08a4259d5acdce47da5` (EXP-0029) |

Track 2 and the CUE are the pinned originals. The candidate's `0.BIN` is
the EXP-0030 candidate's (`58415866…28b4`). Against the EXP-0030 candidate
Track 1, ten sectors differ, one per overlay, each by its window's 125 or
126 user bytes. The EXP-0027 audit gained a step for the overlays: with
`stage`, each overlay on the image must equal `build_race.py` applied to
the stock file. It passed, and the `theme` audit log is unchanged byte for
byte. The ISO validator read 449 root entries with no sync, mode or
address errors. The INT-001 failure case still stops the builder before
output with `Conflict: 0.BIN: rose and animation both claim
0x0600ba00..0x0600ba37, 0x0600ba40..0x0600bab3`, exit 1.

| Overlay | Bytes | Fixed SHA-256 |
| --- | ---: | --- |
| `ST01.Z` | 10,848 | `d0e05dde233236ac80e804af920e91b9a60aa11353fa2601aa4a58a97974dac9` |
| `ST04.Z` | 12,422 | `c3bf12521ea962fffaf6bfe65c1710729e2145c3e1ab196f1c7e160e500890a1` |
| `ST05.Z` | 4,754 | `92e105dcbf21dee4bf10bc7ec74cca854f23acbb9f25fd56122dd7d823e4f7d9` |
| `ST07.Z` | 9,602 | `78aab4716df329e924460f905a9ea3405801bf90bd92b67579ebcd699a78e7c2` |
| `ST0C.Z` | 8,582 | `e6f863e03f4e943e221e6a02250f6eac09239e3c18c8db663664c1bfbd71edb5` |
| `ST0D.Z` | 7,896 | `6fb51b39780d44f1e9a8bd6c2656e5c4f2cfb026de0e96bc448bc9ce6b800b33` |
| `ST0E.Z` | 28,504 | `1fadce1aef2a4a8bf62f786d8416815844dcd18760c50c27ccc688326c0b7de2` |
| `ST0F.Z` | 15,396 | `6cb5ec2a730ab9d45370d86121e5e81f6fa86158b87c521c817acd6a4e580615` |
| `ST10.Z` | 15,910 | `563b20ba554750df705d4f1ad421bb4d492e07d96f265424b718d4fc29c54752` |
| `ST12.Z` | 19,958 | `cfffde1351c67e08d77a336a31347aa7508c385465588b9ada0e217c4b7146cc` |

## Checkpoint results

All from the EXP-0030 checkpoint `clear-vs11.mc0` (SHA-256
`9df96e34…c48d`, round one of Cammy's 4 MiB Arcade Gen fight, course
`0x70`). It holds the EXP-0030 candidate `0.BIN` in RAM, which the fix does
not change, and `ST07.Z` loads from the disc at the transition. So the
overlay is the only difference between the two images in these runs.

**Sweep.** With cue `08`, the EXP-0030 sweep passed at every offset
0–23 on the fixed image (`sweep-cue08-a..d`), against 18 faults on the
stock overlay. The `a` and `b` runs stopped answering the agent together
after three offsets each, between 09:36:09 and 09:36:39, and their
emulators were not responding to `status`. That points at the host, not
the game. Offsets 3–11 and 15–23 were rerun as `c` and `d`.

**Trace.** `nest_trace.py --pc` for 3,600 frames on the fixed image
(`nest-fixed`) logged every ST07 increment (`0x06066C00`) and list store
(`0x06066C6C`) with SR `0x000000F0` or `0x000001F0` (mask 15) and the
restore right after each store: 455 of each from the first ST07 window at
frame 2566, 284 from the stage music request at frame 2986. VBlank-IN
(`0x0600F308`) entered 1,112 times from frame 2566. 1,111 entries had R15
`0x06008788` (the idle main loop). The other, at frame 2986, had R15
`0x06009F50`: it was taken inside the ST07 routine right after the SR
restore at `0x06066C6E`, between two objects. That is the request frame
overrunning into the window, with VBlank-IN held off until the store was
done. No exception was taken. (The first version of this record gave 282
increments and 688 entries, "always" with the idle R15. Those counts do
not reproduce from the log, and the idle-R15 claim was wrong. Recounted
2026-12-06 in the [gate review](#gate-review-2026-12-06).)

**Behaviour.** With cue `3C` written to the table, where neither image
faults, `compare_state.py` printed identical lines on the EXP-0030 and
EXP-0031 images for all 300 samples over 4,485 frames: 65 on Gen's stage,
192 on Dhalsim's and 43 on stage `02`. On Dhalsim's stage the ST07 tables
took 84 different values and the dispatcher list 87, so the comparison is
not of constant memory.

## Acceptance runs

All from cold boots of the candidate, with the EXP-0030 tools. Up to five
emulators ran at once. Each line is one fight's stage word and the stream
names in the music buffers at `0x06062AD8`/`0x06062AEC` when the round went
live (`SCC0.MUS`/`SCC1.MUS`, named by the cue `CC`). `3D*` is the
Arcade Gen selection (`S3D0`/`S3D1`) with Gen Music on Arcade.

| Run | Cart, Gen Music, course | Fights (stage → streams) | End |
| --- | --- | --- | --- |
| `route-cammy-none` | None, Saturn | `04→05 0C→0D 11→12 08→09 05→06 10→11 03→04 0A→0B` | Title |
| `route-cammy-extram4` | 4 MiB, Saturn | `0B→0C 0F→10 05→06 0C→0D 11→12 10→11 03→04 0A→0B` | Title |
| `route-cammy-extram4-second` | 4 MiB, Saturn | `08→09 0E→0F 06→07 11→12 0B→0C 0F→10 03→04 0A→0B` | Title |
| `route-cammy-extram1` | 1 MiB, Saturn | `0D→0E 02→03 11→12 04→05 10→11 05→06 03→04 0A→0B` | Title |
| `route-cammy-none-gen130` | None, Arcade, `0x70` | `0E→0F 06→07 0B→0C 11→3D* 07→08 02→03 03→04 0A→0B` | Title |
| `route-cammy-extram4-gen130` | 4 MiB, Arcade, `0x70` | `0E→0F 06→07 0B→0C 11→3D* 07→08 02→03 03→04 0A→0B` | Title |
| `route-bison-none` | None, Saturn | `11→12 0C→0D 0D→0E 06→07 04→05 0E→0F 09→0A 00→01 00→01` | Title |
| `route-bison-extram4-gen130` | 4 MiB, Arcade, `0x58` | `0E→0F 07→08 10→11 05→06 01→02 0F→10 09→0A 00→01 00→01` | Title |

`route-cammy-extram4-gen130` is the EXP-0030 route that faulted, on the
same course: Gen with the Arcade music, then Dhalsim's stage. It now
reaches the title. The mode gates (`modes-stage-none`,
`modes-stage-extram4`) passed every check: Arcade played its stage's cue
(`0006` → `S070`, `000D` → `S0E0`), Versus and Training kept cue `3C`, and
Gen Music read Saturn at boot. Every requested cue was its stage's table
entry, and every logged request returned through the EXP-0030 call at
`0x0601F8D2`.

These routes loaded nine of the ten fixed overlays: `ST01`, `ST04`,
`ST05`, `ST07`, `ST0C`, `ST0D`, `ST0E`, `ST0F` and `ST10`. No course drew
stage `12`.

After the runs the builder default went back to `--cammy-music stage`.
The default build is byte for byte the tested candidate (Track 1
`183f12e6…4037`), and its audit log equals the candidate's.

## Conclusion and uncertainty

The race fix works in Mednafen. From the checkpoint that faulted in 18 of
24 timing offsets, the fixed overlay passed all 24. The two steps ran
masked, and the stage objects matched stock at every 15-frame sample where
neither image faults. From cold boots, every logged Cammy Arcade fight
requested its stage's cue and had its stage's stream names in the music
buffers, with no cart, 1 MiB and 4 MiB. The course that faulted now
reaches the title, Versus and Training request her theme, the Gen choice
applies on Gen's stage, and Bison's requests follow the stock table. The
first version of this record said this closed the CAM-004 gate. The
[gate review](#gate-review-2026-12-06) found that it does not: the music
was not captured, and not every stage was covered with each cart.

Uncertainty:

- Emulator only. The physical check belongs to HW-002.
- `ST12` was patched and audited but no course loaded it.
- The masked window delays VBlank-IN by at most about 60 instructions per
  object on frames that already overrun. Frames that finish in time never
  meet the mask. No timing change showed in the comparison or the routes.
- Why Cammy's 4 MiB state led the request frame into the window, when
  Bison's did not, is still unknown. The fix does not depend on it.
- Bison's Gen-Arcade route drew course `0x58` this time, without Gen. His
  Gen-Arcade fight on this `0.BIN` is covered by EXP-0030, and the overlays
  do not touch music.

## Gate review (2026-12-06)

Two read-only reviews of `ed4e6e1` tested this record against the CAM-004
gate ("each Cammy fight plays the stock music for its stage, with no cart
and 4 MiB in Mednafen; stock fighters' music unchanged; the Gen Music choice
still applies on Gen's stage; build on the default image"). One review
checked memory and file ownership from the built image. The other checked
the user-visible result from the logs. Neither ran an emulator.

**Supported.**

- The default build is the tested image. `build/EXP-0031/image` and
  `build/EXP-0031/default` have the same Track 1 hash (`183f12e6…4037`).
- In all 66 logged fights of the eight routes, the buffers held the
  stage's stream names. In the 58 with a logged request (each route's first
  fight starts before the breakpoint is set), R5 was the stage table's cue
  and PR was `0x0601F8D2`. The cue table is the stock `01 02 … 14 3C`.
- With Gen Music on Arcade, stage `11` requested `12` and the buffers held
  `S3D0`/`S3D1`, with no cart and 4 MiB. With Saturn, they held
  `S120`/`S121`.
- The race fix holds. `sweep-cue08.log` (EXP-0030) faulted at D = 0–8 and
  15–23. The `a`–`d` runs here cover D = 0–23 with no fault, all from the
  checkpoint `9df96e34…c48d`. Here "pass" means no exception within 240
  frames of the request (`EXP-0030/race_sweep.py:57`).
- In each of the ten overlays, the image file equals `patch_overlay` applied
  to the stock file, has the same length, and differs only inside its
  window. The windows' sectors match `sector-diff.txt`, and their EDC
  recomputes.
- An independent disassembly found the window code correct: the branch
  and literal-pool targets, SR save and restore on every exit, mask 15, and
  r0 dead at entry. The shifts are exact because the loop guard makes the
  count at least 1. The `0.BIN` hook's branches and literals also check
  out. Neither edit refers to cartridge RAM.
- The matched course-`0x70` 4 MiB routes have the same gaps between
  requests before and after the fix: 8144→11153→14044 in EXP-0030 and
  8145→11154→14045 here.
- `pytest`: 60 passed.

**Refuted or overstated in the first version.** These are corrected above.

- "The only other users of the count are `0.BIN` setup and the dispatcher."
  `OPENING.Z` (223,220 bytes, SHA-256 `a152dcfa…`) has literals
  `0x06063EAC` at file offsets `0x270` and `0x67C4`, and `0x06063EB0` at
  `0x67D8`. It has an eleventh copy of the race window at `0x6702`
  (preceded by `893E`; window SHA-256 `40bdb2fd…25df4`), which
  `build_race.patch_window` accepts. The build does not patch it. It is
  probably on the opening or attract path, outside the gate.
  *Correction (EXP-0032 gate review):* it is also on the Arcade clear path.
  All 14 EXP-0032 routes load it at `0x06068000` after the last fight, in
  main state `(1,7,1,0)` before the title (for example
  `accept/stage-c20-none.log`: frame 45520, `PR 0601E5EC`). Whether its
  window runs there is not shown; no exception was logged.
- "VBlank-IN … always with R15 `0x06008788`," and the counts 282 and 688.
  See the corrected trace paragraph.
- "Frame for frame." `compare_state.py` samples every 15 frames.

**Open.** The gate is not met until these are settled.

1. **Playback was not captured.** No WAV or PCM file exists under
   `local/evidence/EXP-0030` or `EXP-0031`. The launcher runs
   `-sound.volume 0` with no capture (`EXP-0028/launch.sh:28`). The evidence
   is the request breakpoint and the RAM name buffers
   (`EXP-0026/observe.py:155-160`). Rounds end by RAM pokes about 1.5 s after
   they go live, so loops and the `SCC0`→`SCC1` handoff never ran. Nothing
   tested whether sound effects and voices survive the change of soundtrack
   (AGENTS.md, Feature Acceptance).
2. **Not every stage was covered with each cart.** On this image the Cammy
   routes reached stages `02`–`08` and `0A`–`11`, but never `01`, which her
   courses can draw. The no-cart routes also missed `0D` and `0F`, and the
   4 MiB routes missed `04` and `0D`. EXP-0030 reached `01` with no cart
   (`route-cammy-none-gen-idle120`, `S020`/`S021`), but on the unfixed
   `ST01`.
3. **Stock fighters have no matched control.** "Unchanged" rests on the
   stock table and Bison in Arcade only. EXP-0030's only stock-rule control
   drew a different course. Versus and Training with stock fighters were not
   run on this image.
4. **The mode gates are narrow.** Versus was P1 Cammy against P2 Ryu, with P2
   pressing menu buttons only. Cammy as P2 was not run. Training has no
   expected cue (`EXP-0030/mode_music.py:94-103`), so its check passes
   whatever it logs. It logged `3C`.
5. **Ownership of the `0.BIN` routine space is not proven.**
   `0x0600BC80..0x0600BCA9` lies in the `FF` run that may be uninitialised
   storage (`docs/known_unknowns.md`). Static checks found no other
   reference to it, but no write watch has covered title, attract and
   two-player states.

Smaller points: no linker map exists. The builder's duplicate-claim check
(`EXP-0027/build_combined.py`, `merge()`) stands in for one, and the
EXP-0027 program layout table does not list `0x0601F8CC..0x0601F8DB` or
`0x0600BC80..0x0600BCA9`. `build_combined.py` applies `patch_stages` to the
stock overlay files, so it would drop any earlier edit to an `ST*.Z` file.
There is none today. Whether the slave SH-2 or DMA touches the count is
not known; the mask covers only master-CPU interrupts.

## Reproduction

Since [EXP-0033](../EXP-0033/README.md) the builder defaults to the BGM-003
arcade Gen level (`--gen-gain 10.41` with the peak limiter). Add
`--gen-gain 0` to every image build below to reproduce this record's images.

From the repository root in Bash, with the EXP-0030 inputs (restore the
EXP-0025 portrait from the 2026-12-05 archive as `local_agent_guidance.md`
describes).

```sh
py() { ./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 python -B "$@"; }
args=(local/evidence/EXP-0003/track1-files.json local/evidence/EXP-0005/final-isolated/run.wav
      local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin)
src=local/disc_images/saturn_gold_us
ev="$PWD/local/evidence/EXP-0031"
name='Street Fighter Collection (USA) (Disc 2)'
build() { py -m research.experiments.EXP-0027.build_combined "$src" "$@"; }
build "$PWD/build/EXP-0031/prototype" "${args[@]}" --layout prototype   # exits 1
build "$PWD/build/EXP-0031/image" "${args[@]}"                           # default: stage
build "$PWD/build/EXP-0031/theme" "${args[@]}" --cammy-music theme
py -m research.experiments.EXP-0027.audit "build/EXP-0031/image/$name (Track 1).bin" "${args[@]}"
py -m research.experiments.EXP-0027.audit "build/EXP-0031/theme/$name (Track 1).bin" \
  "${args[@]}" default theme
new="$PWD/build/EXP-0031/image/$name.cue"
exp=research/experiments/EXP-0030
for cart in none extram4; do bash "$exp/mode_music.sh" "$new" "$ev" "$cart" stage --expect stage; done
for cart in none extram1 extram4; do bash "$exp/music_route.sh" "$new" "$ev" "$cart" cammy; done
bash "$exp/music_route.sh" "$new" "$ev" none bison
for cart in none extram4; do
  GOLD_ROSTER_IDLE=130 bash "$exp/music_route.sh" "$new" "$ev/gen130" "$cart" cammy gen-arcade
done
GOLD_ROSTER_IDLE=130 bash "$exp/music_route.sh" "$new" "$ev/bison-gen130" extram4 bison gen-arcade
./invenv.sh pytest -q
```

The checkpoint runs use a launch with the candidate and 4 MiB
(`GOLD_CART=extram4 bash research/experiments/EXP-0028/launch.sh RUN
"$new"`), with the EXP-0030 checkpoint copied into `RUN`:

```sh
py "$exp/race_sweep.py" RUN clear-vs11 0 23
py "$exp/nest_trace.py" RUN clear-vs11 3600 --pc 0600F308 0602E004 0602E044 \
  06066BCC 06066BF4 06066C00 06066C6C 06066C6E 0601F8F2
py research/experiments/EXP-0031/compare_state.py RUN clear-vs11 4500 49993 3C
```

Run `compare_state.py` again from a launch of the EXP-0030 candidate image
and diff the two outputs.

## Retained evidence

Under `local/evidence/EXP-0031/` (422 MiB) and the images under
`build/EXP-0031/`. The checkpoint is in `local/evidence/EXP-0030/`.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `prototype-layout.log` | 11,201 | `d20940e61ab8480ab4a42aff8f4a3935ca3f673a3d8788313bd1d6a3fc088f00` |
| `audit.log` | 23,937 | `e408f5079d7463002ac944422c9a02a188d79996d31a90ac93958e1aa0dd0129` |
| `audit-default.log` | 23,937 | `e408f5079d7463002ac944422c9a02a188d79996d31a90ac93958e1aa0dd0129` |
| `audit-theme.log` | 22,007 | `84bcd8e75970948cf42bdb32821ddaaec560f6f3848c868807cee88b2fc96e74` |
| `image-hashes.txt` | 832 | `8a4820fb89718b4c3425b920d60dad70218b7b5f5fa8b1ff46c7d03e0a359ae6` |
| `default-hashes.txt` | 422 | `17f5bd27109845e2cc19eb1fea35d0be1c146671d31100e134f072785520a4fe` |
| `sector-diff.txt` | 427 | `cfa2fa920f2d411765a273c35908fe2d4f54cc7b268b412d3c42e2036b0866ce` |
| `image-files.json` | 120,821 | `f7ab51ec831088106df73d6b4e9a639d0ab609411da4692f6bc4cf1fcad57457` |
| `fault/sweep-cue08-a.log` | 1,779 | `bb41d106a0072e00d34d4310733e44c96d592fb6a8e22089354ab9d163c091f2` |
| `fault/sweep-cue08-b.log` | 1,779 | `6c6cb766662654a599b2288f3aec68cc18edd64cb5bf70aa799c0fc7bb80484c` |
| `fault/sweep-cue08-c.log` | 373 | `eea9bd5d54e9a815241f338e4ab823a224bfad6d5fd01bb41b3633da59a39831` |
| `fault/sweep-cue08-d.log` | 373 | `9b411977a552766a873e861886f13b76456caaf9fcd90bf57aa76b69787df1a4` |
| `fault/nest-fixed.log` | 967,848 | `419ced3c4aa1527451c00e8bc6d7291eed776e2628b095da6e990444f672174a` |
| `fault/state-old.log` | 13,135 | `2ca6c8ac00354d2e28c9bc993cdf574d275752bffc1d536134c28f7ceb1b9eae` |
| `fault/state-new.log` | 13,135 | `2ca6c8ac00354d2e28c9bc993cdf574d275752bffc1d536134c28f7ceb1b9eae` |
| `route-cammy-none.log` | 25,415 | `0a4b0ec1146304101b91c558cfd1a7333566d31e250c3b9b6c68b7217a257188` |
| `route-cammy-extram4.log` | 25,422 | `9fbc052b92914ed70e151eea9b2af07c7b4353e07bc044681a6a7bc7af32d7b6` |
| `route-cammy-extram4-second.log` | 25,476 | `405553da3c306e1d1fea8eff443063a08db40e654ffbaa34d9fceba09af7955e` |
| `route-cammy-extram1.log` | 25,197 | `1cb84a089967a78b576222f05b388cfd20f59a36e880c07a000830363c151dac` |
| `route-bison-none.log` | 29,338 | `694a6d1f8d5f939846ee821800b316158332104fd95a4297dc077f357b852c45` |
| `route-cammy-none-gen130.log` | 31,728 | `3ee7fc0cedd629742a388e334e37052fbeb604dc2cd2a9fc1acc50b01f1da67f` |
| `route-cammy-extram4-gen130.log` | 31,924 | `22309b3e3dfddf6880f7878998e357ada5fef774ba008cc2a7d82125b870f6d3` |
| `route-bison-extram4-gen130.log` | 35,534 | `6b095448a292a4eaa13aecdfdf4f3cb3eaf0c75284cb491d18918170cc273ead` |
| `modes-stage-none.log` | 2,818 | `29d97c392957ee107d5dd04d64e7287f4dc590601af5a851719c86ba75d1b65e` |
| `modes-stage-extram4.log` | 2,831 | `4cdca019d5477bce78862ea8261cd02f0168eb91f962457ad5bb336ddf234be4` |
