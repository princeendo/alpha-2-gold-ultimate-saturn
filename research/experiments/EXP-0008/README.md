# EXP-0008 — Rose Soul Spark in mirror and mixed Versus

- Task `AUD-001`
- Status `DONE`
- Confidence `CONFIRMED` for the light-punch Soul Spark call and projectile
  effect in the tested Versus matchups.

## Hypothesis and controls

Gold may select different Rose voice or effect samples against another
Rose. The [Zangief comparison](../EXP-0003/README.md) found matchup-dependent
SET files and gives one reason to test audio separately.

Compare the same light-punch Soul Spark on each player side. Use the
pinned USA Gold disc, default Versus speed, both players set to Manual,
the China street stage, and no cartridge. Compare Rose versus Rose to
Rose versus Zangief and Zangief versus Rose. Each recording starts from
its matchup's active round checkpoint. Move both players to opposite
corners. Jump over the projectile so the comparison excludes contact.
Run a control from the same checkpoint with the same directional
inputs and jumps, omitting only the punch that fires the projectile.

## Stock recordings

The screenshots show the same China street and both fighters at opposite
corners. Each action replay fires two light-punch Soul Sparks. The opponent
jumps over both and the life bars stay full. An earlier quarter-circle input
produced a normal punch. A half-circle forward followed by light punch
produced the projectile in Gold. An earlier jump let the projectile hit
the descending fighter. The final schedule delays the jump by 190 ms.
[Capcom Alpha 2 manual](https://www.videogamemanual.com/ps1/Street%20Fighter%20Alpha%202%20%28USA%29.pdf#page=24)

Record stereo at 48 kHz in stock Mednafen 1.32.1. Reuse the unchanged
[SDL replay interposer](../EXP-0005/sdl_replay.c), compiled by Apple clang
21.0.0. It only submits the key schedule to the emulator process and requires
SDL dummy video. The host stays muted and Mednafen still records game audio.

Subtract each control from its matching action replay sample for sample.
The three quiet check windows cancel exactly in both channels of all four
pairs. Compare the remaining Soul Spark audio from 4.70 s and 8.20 s in the
WAVs, 0.86 s per shot. Use the channel on Rose's side and align by maximum
normalized correlation within ±0.10 s. Higher mixed-match RMS and the
waveform change replicate on both player sides. The far channel is quieter
in every pairing. The combined waveform includes both the call and effect.

| Rose's side | Shot | Mirror/mixed correlation | Mixed gain on Rose's channel |
| --- | ---: | ---: | ---: |
| P1 | 1 | 0.425 | +1.17 dB |
| P1 | 2 | 0.507 | +1.12 dB |
| P2 | 1 | 0.428 | +1.15 dB |
| P2 | 2 | 0.544 | +1.10 dB |

## Sample selection and playback

The [Mednafen 1.32.1 trace patch](scsp-keyon.patch) logs the SCSP sample
start, byte count, SHA-256, and slot registers when a sound starts. Its input
archive has SHA-256 `de7eb94ab66212ae7758376524368a8ab208234b33796625ca630547dbc83832`.
The patch applies to Mednafen's GPL-2.0-or-later sources and logs without
changing the emulated registers or memory. Use the same stock USA disc,
BIOS, checkpoint, and replay inputs in both emulator builds.

Two additional 8-bit PCM key-ons occur per shot. The call starts first and
the projectile effect follows about 0.24–0.25 s later. The control replays
have neither key-on in these windows. The second shot repeats the same
sample hashes and slot register values in each run. Track 1 user data
contains an exact byte match for each sound-RAM sample range.

| Pairing | Event | Disc file and offset | Bytes | Pitch word | Effective PCM rate |
| --- | --- | --- | ---: | --- | ---: |
| Mirror | Call | `PL091.SET` + `0x02DE` | 13,505 | `0x7156` | 14,707.18 Hz |
| Mirror | Projectile | `PL091.SET` + `0x2682E` | 6,576 | `0x7000` | 11,025 Hz |
| Mixed | Call | `PL090.SET` + `0x6A68` | 7,155 | `0x69D1` | 8,015.73 Hz |
| Mixed | Projectile | `PL090.SET` + `0x02DE` | 3,287 | `0x6800` | 5,512.50 Hz |

The mirror addresses are `0x462DE` and `0x6C82E` on either side. The mixed
addresses are `0x4CA68` and `0x462DE` on P1 and `0x65A68` and `0x5F2DE`
on P2. The mixed sample digests are identical across sides, including the
P2 mixed matchup where the default palette differs from P2 mirror.
Both sounds use direct-send level 7 and pan `0x15` on P1 or `0x07` on P2
in both matchups. The envelope register values match across pairings.

To validate the trace against the stock emulator, read the verified
byte range from Track 1 and apply the logged pitch. Match 190 ms of the
call before the effect starts. Fit and subtract that call from the stock
residual, then match 450 ms of the second sample. On Rose's near channel,
call correlations were 0.9980–0.9999 and effect correlations were
0.9874–0.9982 across the eight stock shots. The wall-clock replay can
shift a key-on by a refresh. Stock and trace P2 mirror residuals match
at zero lag with correlation 1.0000 to four decimal places in both trials.

Gold chooses higher-rate, larger samples for both sounds in the mirror.
The result covers this move at one strength, three pairings, one stage,
and no-cart Mednafen. The two whole SET files are 190,464 and 104,448
bytes on disc. The rest of Rose's voice and effect set and peak sound-RAM
residency remain open.

## Reproduction

Run from the repository root. The starting state is the common Versus
roster checkpoint from EXP-0003. Use EXP-0001's isolated stock profile and
BIOS. The retained round states and run identities are in the
[evidence manifest](evidence.md).

```sh
exp=research/experiments/EXP-0008
evidence=local/evidence/EXP-0008
slot='Street Fighter Collection (USA) (Disc 2).18cdb5effbcf57b5bd4cb162ac0403f8.mc0'
base="local/evidence/EXP-0003/menu/profile/mcs/$slot"
pair=mirror
side=1
mkdir -p "$evidence"
./invenv.sh python -B "$exp/schedule.py" roster "$pair" > "$evidence/$pair-roster.keys"
roster=$(bash "$exp/capture.sh" "$pair-roster" "$base" "$evidence/$pair-roster.keys")
checkpoint="$roster/profile/mcs/$slot"
./invenv.sh python -B "$exp/schedule.py" spark "$pair" --side "$side" > "$evidence/spark.keys"
./invenv.sh python -B "$exp/schedule.py" control "$pair" --side "$side" > "$evidence/control.keys"
action=$(bash "$exp/capture.sh" "$pair-p$side-spark" "$checkpoint" "$evidence/spark.keys")
control=$(bash "$exp/capture.sh" "$pair-p$side-control" "$checkpoint" "$evidence/control.keys")
```

Use the `mirror` checkpoint for sides 1 and 2, `p1-mixed` for side 1,
and `p2-mixed` for side 2. Confirm that the projectile appeared twice
and the final screenshot has both life bars full.

Build the trace with Apple clang 21.0.0, SDL 2.32.74, and Homebrew
dependencies under `/opt/homebrew`:

```sh
tree="$PWD/local/mednafen-build"
source_dir=$(mktemp -d "$tree/rose-source.XXXXXX")
build_dir=$(mktemp -d "$tree/rose-build.XXXXXX")
tar -xf "$tree/mednafen-1.32.1.tar.xz" --strip-components=1 -C "$source_dir"
patch -d "$source_dir" -p1 -i "$PWD/$exp/scsp-keyon.patch"
(
  set -e
  cd "$build_dir"
  CPPFLAGS=-I/opt/homebrew/include LDFLAGS=-L/opt/homebrew/lib \
    "$source_dir/configure" --enable-ss --with-external-lzo \
    --with-external-libzstd --with-external-mpcdec --disable-nls --disable-apple2 \
    --disable-gb --disable-gba --disable-lynx --disable-md --disable-nes \
    --disable-ngp --disable-pce --disable-pce-fast --disable-pcfx --disable-psx \
    --disable-sasplay --disable-sms --disable-snes --disable-snes-faust \
    --disable-ssfplay --disable-vb --disable-wswan
  make -j8
)
trace=$(GOLD_SCSP_KEYON=1 GOLD_MEDNAFEN="$build_dir/src/mednafen" \
  bash "$exp/capture.sh" "$pair-p$side-spark-trace" "$checkpoint" "$evidence/spark.keys")
control_trace=$(GOLD_SCSP_KEYON=1 GOLD_MEDNAFEN="$build_dir/src/mednafen" \
  bash "$exp/capture.sh" "$pair-p$side-control-trace" "$checkpoint" "$evidence/control.keys")
./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 python -B "$exp/verify_samples.py" \
  "$side" local/evidence/EXP-0003/track1-files.json "$trace/mednafen.log" \
  "$action/run.wav" "$control/run.wav"
```

Run `compare_audio.py` with the side number followed by the stock mirror
action, mirror control, mixed action and mixed control WAVs. The catalog
is the independently validated Track 1 inventory from EXP-0003.
