# EXP-0032 — Hear Cammy's Arcade stage music (CAM-004 gate)

- Task `CAM-004`
- Status `DONE`
- Confidence `CONFIRMED` in Mednafen 1.32.1 with no cart and 4 MiB, from
  recordings verified offline against the decoded disc streams. Emulator
  only.

## Observation and hypothesis

The [EXP-0031 gate review](../EXP-0031/README.md#gate-review-2026-12-06)
left CAM-004 open. The evidence was request breakpoints and RAM name
buffers, not sound. Rounds ended about 1.5 s after going live, so no loop
ran. Sound effects and voices were not checked. On the default image no
route reached stage `01`. No-cart routes missed `0D` and `0F`, and 4 MiB
routes missed `04` and `0D`. Stock fighters had no matched control.

Hypothesis: on the builder's default image, each Cammy Arcade fight plays
its stage's stock stream from the disc. The stream loops at the body length.
Her sound effects and voices are the same as with her theme. A stock
fighter on the same course gets the same cues on the default and `theme`
images.

## Design

No code under test changes. The candidate is the default build (Track 1
`183f12e6…4037`, the EXP-0031 image). The control is `--cammy-music theme`
(Track 1 `0742fa98…7da5`, the EXP-0029 image).

**Stages to cover.** The stage lookup at `0x0604B452` is the identity for
fighter IDs `00..11`, so each opponent's ID is its stage. Cammy's 16 rows at
`0x0604B2EF` draw opponents from `01 02 04 05 06 07 08 0B 0C 0D 0E 0F 10 11`,
then Charlie (`03`) and M. Bison (`0A`) in every row: 16 stages, all but
`00`, `09`, `12` and `13`.

**Deterministic routes.** [capture_route.sh](capture_route.sh) is the
EXP-0030 `music_route.sh gen-arcade` pad schedule with four changes:

1. `pause` is written into the agent's command file before launch, so the
   emulator halts at its first poll (frame 1). Before this, about 2 s of
   host time ran unhalted, and the same schedule drew different courses
   (exploratory runs: idle 131 gave `0x18`, `0x60` and `0x50`).
2. With the halted start the roster idle no longer moves the course
   (idles 120–127 all gave `0x50`). `GOLD_BOOT_IDLE`, the first idle after
   boot, does: 600 → `0x50`, 601 → `0x20`, 605 → `0x40`, 609 → `0x78`
   (`search3/`). In the acceptance runs each value gave the same course
   with either cart, and 600 and 601 gave the same course on either image.
3. The request breakpoint (`0x0601F8F2`, R5 = cue) is set before
   selection, so fight one's request is logged too.
4. The EXP-0028 launcher gained an opt-in `GOLD_SOUNDRECORD` that adds
   `-soundrecord`. Without it the command line is unchanged.

The four courses `0x20` (`06 11 01 0F 08 0E`), `0x78` (`11 0C 0D 06 04 0E`),
`0x50` (`0F 05 02 10 07 08`) and `0x40` (`0C 06 04 10 0F 0B`), each followed
by `03 0A`, cover all 16 stages. Each runs with no cart and 4 MiB.

**Long round.** On course `0x20`, fight one (stage `06`, cue `07`) is held
live for 8,400 frames (140.4 s) by [long_round.py](long_round.py). Every 20
frames it writes both life words back to 144 and the timer back to 99.
Every 180 frames P1 enters Spiral Arrow or Cannon Spike, alternating
facing. The CPU fights normally. The same schedule runs on the `theme`
image as the matched control. Gen Music is Arcade on these routes, so
fight two (Gen) checks the Arcade choice. The other courses use Saturn,
and course `0x78` opens on Gen.

**Stock-fighter control.** M. Bison (no Start press) from boot idle 600, on
the default and `theme` images, with each cart.

**Offline check.** [verify_capture.py](verify_capture.py) reads the
recording, the route log and the SCSP key-on trace:

1. For each fight, every stream pair on the image is a candidate: 46 pairs,
   with byte-identical pairs merged (`S0B` = `S14`). Six 2-second excerpts
   of each candidate's playback (intro, then body) are correlated
   together for onsets from 0.5 s before the request to 6 s after. The fight
   passes when the pair named in the RAM buffers ranks first, its onset is
   0–1 s after the request, and it leads the next candidate by at least
   0.08.
2. For the long round, the verifier finds the intro onset, the body onset
   and the first repeat. The repeat period must equal the body file length
   within 0.03 s. The last-second-to-first-second seam excerpt must peak
   within 10 ms of its prediction. At least 90% of the 2-second body
   excerpts at 5-second steps, in both passes, must also peak within 10 ms.
3. Key-ons that start inside the long round are attributed to SET banks by
   their exact sample bytes (EXP-0025 `match_keyons.py`). Since the gate
   review, the trace's sample counter is placed on the recording by an
   offset measured from decoded bank samples (it restarts at the SMPC clock
   change in boot), and [compare_keyons.py](compare_keyons.py) compares
   two rounds' sequences.

The fight rule was set after two exploratory captures (`stage-none-long`,
`theme-none-long`, below). A first version searched excerpts one at a time
and required 0.40 absolute. Noise peaks won there, and absolute scores
under fight sound were 0.16–0.70. The quiet Arcade Gen stream was lowest
(BGM-003), and no wrong candidate scored above 0.12. The acceptance runs
used the rule above unchanged.

## Inputs, tool versions, and configuration

| Input | Bytes | SHA-256 |
| --- | ---: | --- |
| Default image Track 1 (`build/EXP-0032/default`) | 481,282,704 | `183f12e66a3abb85eef63882820bf6575f8ee849e09b8581f6265d98901d4037` |
| `theme` image Track 1 (`build/EXP-0032/theme`) | 481,282,704 | `0742fa980ee489e80cd57f820665934c3e3b48cf6634c08a4259d5acdce47da5` |
| Track 2, both images (pinned) | 8,662,416 | `77f50b8433e190e1e597fa0fad99cfa15d66c67c56f1a63b161438447bcb5ae2` |
| CUE, both images (pinned) | 250 | `a5f0d6fd78dd1b3ea0c6089fe3620082785e496014bf8a1bf489c79919671345` |
| Builder inputs | | as [EXP-0030](../EXP-0030/README.md#inputs-tool-versions-and-configuration) |
| `default-files.json` (ISO catalog, 449 entries, no sync/mode/address errors) | 120,823 | `d1508aa7b2cbf7c1f67c748908455d116ceb659f61a5329d8c20c538f7ca815f` |
| `theme-files.json` (same) | 120,821 | `743480dfa0767c34507a5a84ce5e0f28e90f29c09700e3858c789073f1d2384e` |

- Mednafen 1.32.1 with the EXP-0010 SCSP access patch, the EXP-0008 key-on
  patch and the Cyberbots agent patch (the EXP-0011 combined build,
  `local/mednafen-build/aud-002-build/src/mednafen`, SHA-256
  `c1da9f151c5bbc737b9b7c6cf7455797d8ea28dc9b7d55634d6412f71ed9c41e`).
  The patches only log. It is used instead of the plain agent build
  (`2fc3d547…`) because only it traces key-ons. Profile `gold-us`, SDL
  dummy video and audio, `SDL_MAC_BACKGROUND_APP=1`, `-sound 1
  -sound.volume 0 -sound.rate 48000 -soundrecord RUN/run.wav`, through the
  EXP-0028 launcher. `GOLD_SCSP_KEYON=1`.
- Night Warriors Deluxe agent client and ISO validator at
  `876cd71192cd0c6e6df979bf402169d14db3471d` (MIT), unchanged.
- EXP-0028 `pads.py`, EXP-0026 `observe.py`, EXP-0025 `match_keyons.py`
  and EXP-0004 `compare_stream.py`, unchanged.
- Python 3.13.13 through `./invenv.sh`, NumPy 2.5.5, SciPy 1.18.1.

## Builds and failure case

The default and `theme` builds through `build_combined.py` reproduced the
EXP-0031 Track 1 hashes byte for byte (`image-hashes.txt`). The INT-001
design-review failure case still stops the builder before output: with
`--layout prototype` it exited 1 with `Conflict: 0.BIN: rose and animation
both claim 0x0600ba00..0x0600ba37, 0x0600ba40..0x0600bab3`, and
`build/EXP-0032/prototype` was not created.

**Layout of the tested image.** No linker map exists. The builder's
duplicate-claim check (`EXP-0027/build_combined.py` `merge()`) found no
overlap, and the gate review re-ran its components in memory. This
updates the `0.BIN` table in [EXP-0027](../EXP-0027/README.md) for the
default image:

| Range | Bytes | Owner |
| --- | ---: | --- |
| `0x0600BC80..0x0600BCA9` | 42 | Cammy stage-cue routine (EXP-0030) |
| `0x0601F8CC..0x0601F8DB` | 16 | Stage-cue hook (EXP-0030; `0x0601F8D0` keeps its stock `00`) |
| `0x06014D70`, `SELECT.Z` `0x06068FCE` | 2 + 2 | Unlock branches removed (EXP-0029) |
| ten `ST*.Z` windows | 126 each | Interrupt mask (EXP-0031, offsets in its README) |

The EXP-0027 claims are otherwise unchanged. Unclaimed `FF` in
`0x0600BC74..BCFF` is now `BC74..BC7F` and `BCAA..BCFF`. Default and
`theme` differ in 12 sectors: the two `0.BIN` sectors holding the
EXP-0030 routine and hook, and the ten windows. The unlock is in both.

## Results

All 14 acceptance captures passed `verify_capture.py` (`RESULT PASS`).
Each Cammy route reached the title through the stock credits and ranking.
No SH-2 exception was logged.

### Every fight

Each entry is stage → identified stream (score | next candidate's score).
The identified pair was the one named in RAM in every fight. Onsets were
0.27–0.54 s after the request. The no-cart and 4 MiB recordings of each
default-image course were byte-identical (see [Determinism](#determinism)),
so one line covers both carts.

| Course (boot idle), Gen Music | Image, carts | Fights |
| --- | --- | --- |
| `0x20` (601), Arcade, long round | default, none and 4 MiB | `06`→`S07` (0.284\|0.046), `11`→`S3D` (0.148\|0.053), `01`→`S02` (0.314\|0.037), `0F`→`S10` (0.282\|0.046), `08`→`S09` (0.603\|0.055), `0E`→`S0F` (0.454\|0.045), `03`→`S04` (0.678\|0.078), `0A`→`S0B`=`S14` (0.568\|0.050) |
| `0x78` (609), Saturn | default, none and 4 MiB | `11`→`S12` (0.580\|0.086), `0C`→`S0D` (0.609\|0.066), `0D`→`S0E` (0.445\|0.057), `06`→`S07` (0.247\|0.035), `04`→`S05` (0.437\|0.054), `0E`→`S0F` (0.460\|0.038), `03`→`S04` (0.707\|0.082), `0A`→`S0B` (0.568\|0.049) |
| `0x50` (600), Saturn | default, none and 4 MiB | `0F`→`S10` (0.266\|0.049), `05`→`S06` (0.516\|0.118), `02`→`S03` (0.254\|0.059), `10`→`S11` (0.519\|0.049), `07`→`S08` (0.447\|0.044), `08`→`S09` (0.607\|0.053), `03`→`S04` (0.691\|0.083), `0A`→`S0B` (0.550\|0.050) |
| `0x40` (605), Saturn | default, none and 4 MiB | `0C`→`S0D` (0.585\|0.066), `06`→`S07` (0.268\|0.039), `04`→`S05` (0.398\|0.060), `10`→`S11` (0.464\|0.053), `0F`→`S10` (0.281\|0.047), `0B`→`S0C` (0.245\|0.053), `03`→`S04` (0.732\|0.086), `0A`→`S0B` (0.546\|0.054) |
| `0x20` (601), Arcade, long round | `theme`, none | all eight → `S3C` (0.322–0.397 \| ≤ 0.053) |
| `0x20` (601), Arcade, long round | `theme`, 4 MiB | all eight → `S3C` (0.339–0.410 \| ≤ 0.057) |

On the default image every request with a logged return address (fights
2–8) returned through the EXP-0030 hook (`PR 0x0601F8D2`). Fight one's cue
(R5) was logged before selection. Every cue was its stage's table entry,
the stage word plus one. With 4 MiB the default image did not fault
anywhere, including on stage `07` (course `0x50`, after `10`).

**Coverage.** Each cart heard all 16 stages her courses can draw: `01`–`08`
and `0A`–`11`. The four stages the gate review listed as missing came from
these courses: `01` and `0F` from `0x20`, `0D` and `04` from `0x78`.

### Loop

The course-`0x20` long round held fight one (stage `06`, `S070`/`S071`)
live for 140.4 s.

| Run | Intro onset after request | Intro→body gap | Body period (file) | Seam | Body excerpts in place |
| --- | --- | --- | --- | --- | --- |
| default, none and 4 MiB | 0.541 s | −0.2 ms | 65.5315 s (65.5360 s) | +0.1 ms | 26/26 |
| `theme`, none | 0.285 s (`S3C0`) | −0.4 ms | 70.9710 s (70.9760 s) | +0.1 ms | 27/27 |
| `theme`, 4 MiB | 0.285 s | −0.4 ms | 70.9710 s (70.9760 s) | +0.1 ms | 27/27 |

The stage stream played its intro, went into its body without a gap, ran
the whole body, and looped at the seam. The period is 4.5 ms short of
the file length on stage `06`, and 5.0 ms short on her theme. This is a
steady −70 ppm offset between the stream rate and the recording clock,
like EXP-0021's −3.6 ms on 51.97 s. The exploratory `stage-none-long`
capture (course `0x60`, stage `0D`, `S0E`) gave 51.5804 s against
51.5840 s, with 20/20 excerpts in place.

### Sound effects and voices

*Corrected by the [gate review](#gate-review-2026-12-06).* The key-on
trace counts SCSP samples from the last SMPC clock change in boot, not from
power-on, so the first verifier placed every key-on 21.13 s early. Its
window missed the round's first 21 s and took 21 s after it. The verifier
now measures the offset per run (21.1276 s in all four long rounds, score
0.377–0.460 against ≤ 0.097 elsewhere), and `compare_keyons.py` compares
the sequences. The first figures (402 key-ons, 35 distinct; 4 MiB `theme`
391, 34) are kept in `accept/v1/`.

Inside the long round, the no-cart default and `theme` runs started the
same 389 bank samples, 27 distinct, in the same order on the same SCSP
slots (`keyons-c20-none.txt`: `SAME`). Start times differed by −87 to +96
trace samples (≤ 2.2 ms). The samples include Cammy's Spiral Arrow voice
`PL1E0.SET+0x6cf8` (7 times), her Cannon Spike voice `+0x53d0` (5), three
other `PL1E0` samples, opponent Sodom's (`06`) `PL060.SET` samples, and the
common bank `PLCOM.SET`. At the measured offset her 12 voice key-ons fall
0–0.6 s after the 12 special inputs of `long_round.py`; with no shift
they do not. With 4 MiB the `theme` control's fight went differently
(390 key-ons, 26 distinct; `keyons-c20-extram4.txt`: `DIFFERENT`), but it
has the same Cammy voices (`+0x6cf8` 10 times, `+0x53d0` 6 times). The
4 MiB default round is byte-identical to the no-cart one. Every key-on in
these windows came from a SET bank. The music stream started no key-on
inside the round.

### Stock-fighter control

M. Bison from boot idle 600 drew course `0x50` (`0F 05 02 10 07 08 09 00`)
on both images with both carts. All nine fights had the same stage, cue
and stream names on the default and `theme` images (`compare_cues.py`:
`SAME` for no cart and for 4 MiB). The cues were `10 06 03 11 08 09 0A 01
01`, and each fight's stream was identified offline as its stage's
(`RESULT PASS` on all four). His requests returned through the hook
(`0x0601F8D2`) on the default image and through the stock path
(`0x0601F8B2`) on `theme`.

### Gen Music

With Arcade set in Options (`0x0600BE30` = 1), the Gen fight on course
`0x20` streamed and was identified as `S3D` with each cart. With Saturn
(course `0x78`, fight one) it was `S120`/`S121`, identified as `S12`. The
Arcade stream scored lowest of all fights (0.148 against 0.053), which fits
the quieter level BGM-003 measures.

### Determinism

The halted start made each route's pad schedule land on the same frames.
`observe.py` still lets the emulator run unhalted for a moment at each
checkpoint save (`run`, `savestate`, `pause`), so later frames can drift.
The four default-image Cammy courses gave byte-identical recordings and
logs with no cart and 4 MiB, apart from the cart line. The `theme` pair
did not: its fights from two onward requested at different frames. The
two Bison recordings match across images in crossed pairs (default none
= `theme` 4 MiB, and default 4 MiB = `theme` none). In this build,
`0x24FFFFFF` (the cart ID) is read only by the Zangief/Rose staging hook
(EXP-0017), which these fights do not use. So the identical pairs probably
reflect matching drift, not cart behaviour. This does not affect the
gate, because each run was checked on its own.

## Conclusion and uncertainty

The CAM-004 gate is met in Mednafen. On the builder's default image:

- Recordings verified offline against the decoded disc streams show
  each Cammy Arcade fight playing its stage's stock stream. One stream
  ran through a full loop (intro, whole body, seam, repeat at the body
  length). Her sound effects and voices were the same as with her theme
  in the matched no-cart round. This holds with no cart and 4 MiB.
- Each cart covered all 16 stages her courses draw, including `01`.
- A stock fighter's matched route gave the same cues on the `theme` and
  default images with each cart.
- The Gen Music choice still applies on Gen's stage (`S3D` on Arcade,
  `S12` on Saturn).

Uncertainty:

- Emulator only. The physical check belongs to HW-002.
- The loop was run on one stage stream (`S07`) in the acceptance runs and
  one more (`S0E`) in the exploratory capture. The other streams were
  heard for about 15 s each, not through a loop. They are unmodified
  stock files played by the stock driver.
- The sound-effect comparison covers one matched round per cart. The
  4 MiB control round went differently, so its key-ons were compared for
  Cammy's voices only.
- The 4 MiB runs repeat the no-cart results. Nothing on these routes
  reads the cart, and the default-image recordings are byte-identical.
- The verifier's pass rule was set after two exploratory captures (see
  [Design](#design)), and its key-on clock margin after five acceptance
  runs. The onset rule does not show that the music started at the
  request: a request placed mid-body in `S07` also passes, because the
  body repeats. The onsets match the stock Bison runs per stream instead
  (gate review). The Arcade Gen fight clears the 0.08 margin by 0.015.
- Versus and Training with Cammy as P2, and the `0.BIN` routine space
  under title, attract and two-player states, are still open from the
  EXP-0031 gate review (`docs/known_unknowns.md`). That review made them
  gate conditions; Colin kept them outside CAM-004 on 2026-12-06 (see the
  [gate review](#gate-review-2026-12-06)).
- `OPENING.Z` still holds the unpatched race window, and every route here
  loads it after the last fight. Whether it needs the fix is a separate
  decision.

## Gate review (2026-12-06)

Two read-only reviews of `1250729` tested this record against the CAM-004
finish criteria. One tried to disprove memory and resource ownership from
the builder's claims, file sizes and address arithmetic. The other tried
to disprove the user-visible result from the replays, timing and
recordings. Neither ran an emulator.

**Supported.**

- The images are the claimed ones. Track 1 hashes match EXP-0031 and
  EXP-0029. Default and `theme` differ only in the 12 sectors listed under
  [Builds](#builds-and-failure-case). Every default-image request returned
  through `PR 0x0601F8D2`, every `theme` request through `0x0601F8B2`.
  All 62 `manifest.tsv` entries matched.
- Ownership. The merged claims do not overlap and equal the extracted
  files. Nothing outside points or branches into the EXP-0030 routine or
  the windows, other than the four `ST0D` table words EXP-0031 discloses.
  The hook's caller saves PR. The disc directory is consistent, and the
  appended files total 3,703 sectors, equal to the track growth. The disc
  has 46 complete stream pairs. No CAM-004 byte touches cartridge RAM.
- The cart setting was applied (`Cart:` lines in each `mednafen.log`,
  `ss.cart` in each profile, 4 MiB states larger by the cart RAM).
  Identical recordings across carts are determinism, not mislabelling.
  The crossed Bison pairs share save frames (5123 and 5126).
- G1. The verifier output reproduced byte for byte. The theme cue scored
  ≤ 0.043 on default-image fights, with no clipping and no dropouts in the
  held round. The `S07` recording repeats every 65.531 s without the
  reference decode.
- G2. The course rows in `0.BIN` give the 16 stages, and the logs cover
  all 16 with each cart. Cammy has no secret challengers (CAM-003).
- G3 and G4 as in [Results](#results).

**Refuted or overstated in the first version.** These are corrected above.

- The key-on window was 21.13 s early (see
  [Sound effects and voices](#sound-effects-and-voices)): 402 key-ons
  became 389, still the same order.
- "At most 87 samples" was −87 to +104 on the first window; it is −87 to
  +96 on the corrected one.
- The `theme` hash was abbreviated `…a5f0` (the CUE hash); it ends `…7da5`.
- `TASKS.md` said every stage was checked through a loop; only `S07` was.
- EXP-0031 put `OPENING.Z` on the opening or attract path; it also loads
  on the Arcade clear path.

**Open.**

1. Scope, decided. The EXP-0031 review said the gate was not met until
   its items 4 (Cammy as P2) and 5 (routine-space writes under title,
   attract and two-player states) were settled. This record moved them out
   of the gate, and Colin kept them outside CAM-004 on 2026-12-06. They
   stay open in `docs/known_unknowns.md`. The routine and hook bytes are
   intact in every `stage-c20-none` save state through the title
   (`clear-s155.mc0`), but no write watch has run, and no replay sends P2
   input.
2. `OPENING.Z` window execution on the clear path (known unknowns).

## Reproduction

Since [EXP-0033](../EXP-0033/README.md) the builder defaults to the BGM-003
arcade Gen level (`--gen-gain 10.41` with the peak limiter). Add
`--gen-gain 0` to every image build below to reproduce this record's images.

From the repository root in Bash, with the EXP-0030 builder inputs.

```sh
py() { ./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 python -B "$@"; }
args=(local/evidence/EXP-0003/track1-files.json local/evidence/EXP-0005/final-isolated/run.wav
      local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin)
src=local/disc_images/saturn_gold_us
ev="$PWD/local/evidence/EXP-0032"
build() { py -m research.experiments.EXP-0027.build_combined "$src" "$@"; }
build "$PWD/build/EXP-0032/prototype" "${args[@]}" --layout prototype   # exits 1
build "$PWD/build/EXP-0032/default" "${args[@]}"
build "$PWD/build/EXP-0032/theme" "${args[@]}" --cammy-music theme
for v in default theme; do
  ./invenv.sh python -B ../night_warriors_deluxe/tools/disc/iso9660.py \
    "build/EXP-0032/$v/Street Fighter Collection (USA) (Disc 2) (Track 1).bin" \
    --check > "$ev/$v-files.json"
done
exp=research/experiments/EXP-0032
for n in stage-c20 theme-c20 stage-c78 stage-c50 stage-c40 bison-stage bison-theme; do
  for cart in none extram4; do bash "$exp/runs.sh" "$n-$cart"; done   # up to 7 at once
done
bash "$exp/verify_all.sh"
./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 pytest -q
```

A course search with `GOLD_SELECT_ONLY=1` stops after fight one and
prints `0604F3E5` (course) and `0604F476` (opponents). Set
`GOLD_BOOT_IDLE` to choose another course.

## Retained evidence

Under `local/evidence/EXP-0032/` (3.8 GiB), with the images under
`build/EXP-0032/`. `manifest.tsv` (8,472 bytes, SHA-256
`2e96d0fc7a0d7109ac3c0ec021c004d3554ac5ae37880cd5843e2ae9c654b00d`)
lists the size and SHA-256 of every log, report, recording and key-on
trace below. `accept/v1/` keeps the first verifier's reports and the first
manifest (`manifest-v1.tsv`, 6,461 bytes, `a8b8e40f…997e`), before the
gate review corrected the key-on clock. `search/` holds the exploratory select-only runs, `search2/`
the halted-start checks, and `search3/` the boot-idle course map.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `prototype-layout.log` | 11,282 | `17963f52529f001e7a0838bf1d810602292e7ea290c80e645f8ccd27675fc55b` |
| `image-hashes.txt` | 838 | `d54e5d277db3ece0d8ad70599fe4d1d291e89ceb1ce5743238cf918089424d2b` |
| `accept/stage-c20-none/run.wav` | 149,926,212 | `d081448686f07c57…` (= 4 MiB) |
| `accept/stage-c78-none/run.wav` | 123,343,568 | `4ac35a8bb1793024…` (= 4 MiB) |
| `accept/stage-c50-none/run.wav` | 122,050,220 | `d0a004bd32134729…` (= 4 MiB) |
| `accept/stage-c40-none/run.wav` | 121,151,616 | `b415230a27499753…` (= 4 MiB) |
| `accept/theme-c20-none/run.wav` | 149,162,396 | `dfe56cd02fad46bb…` |
| `accept/theme-c20-extram4/run.wav` | 150,468,584 | `177bcb5ffb17f21d…` |
| `accept/bison-stage-none/run.wav` | 143,867,048 | `3d5400d7c1b9e7a9…` (= `theme` 4 MiB) |
| `accept/bison-stage-extram4/run.wav` | 143,879,888 | `1413b7bcd771d4f9…` (= `theme` none) |
| `accept/bison-stage-extram4.log` | 35755 | `b143f258caad65569fe700556084eecab4d39d7bf723c98b94051ffc43f8e53a` |
| `accept/bison-stage-none.log` | 35745 | `262c605b10116548ee77b4b125ec187e83ee32eb17cab391af451f2053ff03a0` |
| `accept/bison-theme-extram4.log` | 35758 | `90fd5e14f7af49b093eb0ae0d184fffd652c1880546e1391250cda2a522ec9c0` |
| `accept/bison-theme-none.log` | 35742 | `4e0b14fb4922e7efaad683220695b75f4ab3b50017bd12c4932f66bb6dd525d0` |
| `accept/stage-c20-extram4.log` | 35212 | `83018f3e2160e81b9b43e511d43ed7fe0842b993914176c28f6ebb6255239a45` |
| `accept/stage-c20-none.log` | 35199 | `9a40bf61e4e7f2cf6f567a6ad0b3e6106a2070a4f7e85334ec8f27e3e5f2fd20` |
| `accept/stage-c40-extram4.log` | 31905 | `acb29bdc09b8e89146b4a89f80e6026c3465899bd81d06bacb8e0fce60f38020` |
| `accept/stage-c40-none.log` | 31892 | `fc8a30cc84d086ab48e95e91c9ecffdb5a1d61dc6242cf9ddf6db145fcd739ee` |
| `accept/stage-c50-extram4.log` | 32770 | `61303a83f08c5ea8d407c241989587073374576d5b140e1a5300fbc885119916` |
| `accept/stage-c50-none.log` | 32757 | `f419642a57c41586410e8ae670c92d6f60bd0ed7952876ec14dad53bd7d4f2cf` |
| `accept/stage-c78-extram4.log` | 32163 | `d80131fde17b7ab490c17bcd50df1d166c524c39b7188563c0155e89a676863c` |
| `accept/stage-c78-none.log` | 32150 | `ea4197b5421880923e6f0955fa33a9f41d4198016af0e546de5bb554d7e91b47` |
| `accept/theme-c20-extram4.log` | 35306 | `26058e208b23da35b3423930552281fa9ea47ea9358395fe4b574cf1b3e85d68` |
| `accept/theme-c20-none.log` | 35095 | `25cf7e494d6fff3ee0b696eb7a83c99a8865e22a19a961e9ec93f568730520db` |
| `accept/bison-stage-extram4.verify.txt` | 1606 | `879a629637e11754907900f873f6064a55e4358bc21c34a966e90ba17d8b15a0` |
| `accept/bison-stage-none.verify.txt` | 1606 | `58eca16659ca113f11af2e7d2d598155db7b93ecb72de6e1fb33ea08199739f1` |
| `accept/bison-theme-extram4.verify.txt` | 1606 | `58eca16659ca113f11af2e7d2d598155db7b93ecb72de6e1fb33ea08199739f1` |
| `accept/bison-theme-none.verify.txt` | 1606 | `879a629637e11754907900f873f6064a55e4358bc21c34a966e90ba17d8b15a0` |
| `accept/stage-c20-extram4.verify.txt` | 2896 | `65bac14dafbf5cc3c21b705b93a6ed89db17fb1bbf82975c36393ea729fd0598` |
| `accept/stage-c20-none.verify.txt` | 2896 | `65bac14dafbf5cc3c21b705b93a6ed89db17fb1bbf82975c36393ea729fd0598` |
| `accept/stage-c40-extram4.verify.txt` | 1455 | `b7c4ae72af33088a8ac0559190a2059597cdf28f7b35905059b3d8e3a8114e63` |
| `accept/stage-c40-none.verify.txt` | 1455 | `b7c4ae72af33088a8ac0559190a2059597cdf28f7b35905059b3d8e3a8114e63` |
| `accept/stage-c50-extram4.verify.txt` | 1455 | `6ea82f4ce71839263d7c68d44a1097cd6f95983cbff8fbf42947a2adbd984e32` |
| `accept/stage-c50-none.verify.txt` | 1455 | `6ea82f4ce71839263d7c68d44a1097cd6f95983cbff8fbf42947a2adbd984e32` |
| `accept/stage-c78-extram4.verify.txt` | 1455 | `64f3240f7439a529f8b355551a0197fa28361e43035602fd06da97f1056aabcb` |
| `accept/stage-c78-none.verify.txt` | 1455 | `64f3240f7439a529f8b355551a0197fa28361e43035602fd06da97f1056aabcb` |
| `accept/theme-c20-extram4.verify.txt` | 2861 | `5df530fed40aa998bfd223598fe0a9e605b3b8d0463345da41521367e36dd739` |
| `accept/theme-c20-none.verify.txt` | 2893 | `690fbe6eff00f9f93abd7aff963a1914324be054038654bbb8c4a30d97cb8360` |
| `accept/keyons-c20-none.txt` | 390 | `25cb030f74a5e9ff68bdc8ec0a5c7737c3911aab360f4c8d1b459666e7dc7236` |
| `accept/keyons-c20-extram4.txt` | 360 | `df4e2ea7a22faec54c7157c3cf48845a20a18516098a6b3e01e83c4eb826126f` |
| `accept/compare-bison-extram4.txt` | 289 | `956870bc1ecb84df4c7e5ee86d011fe71e696d82791ce181eaa341cb7e3c101b` |
| `accept/compare-bison-none.txt` | 289 | `956870bc1ecb84df4c7e5ee86d011fe71e696d82791ce181eaa341cb7e3c101b` |
| `stage-none-long.log` | 35277 | `a57aa71b3af8c752203b12b8e402e0399bb2b1b232b8f41295bedfa01f0d60e7` |
| `stage-none-long.verify.txt` | 3086 | `3233f5c86dde55f731f3152244b6809f222b80299d87845df4757bb3ef6c976d` |
| `theme-none-long.log` | 35292 | `e6c962f400f40cda6bc660973f7583f851c6745a632427060c8f090f10db97f2` |
| `theme-none-long.verify.txt` | 2948 | `a4934edd36aea1a174afbc1d68a6a012b820aa5b44c189992d83a92ad7e09030` |
