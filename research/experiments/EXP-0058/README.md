# EXP-0058 — Cammy's arcade theme on Gen Music's Arcade setting

Task: CAM-023
Status: DONE
Confidence: CONFIRMED (Mednafen, no cart and 4 MiB)

## Observation and hypothesis

EXP-0057 found Cammy's X-Men vs. Street Fighter theme (QSound cue `1C`,
about a 4.0 s intro and a 67.65 s loop). Colin chose to put it on the
existing Gen Music option (2026-12-11). Hypothesis: the Gen route carries
over. A pinned MAME recording is cut and encoded by EXP-0006's renderer,
appended as a new stream pair, and the EXP-0021 filename hook maps Cammy's
cue `3C` to it when the flag at `0x0600BE30` is set.

## Controlled change and prediction

`build_combined.py --cammy-wav WAV` adds `S3E0.MUS`/`S3E1.MUS` and a
selector that also maps `3C` → `3E`. Prediction: with Saturn selected,
Cammy's fights play `S3C0`/`S3C1` as before; with Arcade selected, Versus
and Training play `S3E0`/`S3E1`, the body loops every 67.648 s, and Gen
still gets `S3D0`/`S3D1`. Without `--cammy-wav`, the image is unchanged.

## Inputs, tool versions, and configuration

- Recording: `EXP-0057/sweep.sh DIR 100 1C` with stock MAME 0.289 and the
  user's `xmvsfu`/`xmvsf` sets (`SRC-004`). Two renders hash alike:
  `render-a/1C/run.wav` and `render-b/1C/run.wav`, 48 kHz stereo,
  `82475eaac4ab60689f6fc443a6cc99e24a07bee36027dcf9d3ba293ad8879dd3`.
- The base build is the default image: EXP-0056 inputs, Track 1
  `f2be4cdd495995345c364325d5a63401dbe8e7179ba79a691b149d8dc8dee4d6`.
- Mednafen 1.32.1 agent build (EXP-0028 `launch.sh`), `-sound 1
  -sound.volume 0 -sound.rate 48000`, `-soundrecord`, carts `none` and
  `extram4`.
- numpy 2.5.5, scipy 1.18.1, pillow 13.0.0; the NWD SH-2 assembler, as for
  EXP-0021.

## Procedure and exact commands

**Cut.** [cammy_cue.py](cammy_cue.py) pins the recording and the cut.
Onset: sample 737,433 (15.363 s), the first sample past |8| after the cue
write. Period: 3,247,104 samples (67.648 s, normalised correlation peak
over a 9.5 s window). That is exactly 1,057 blocks of 2,048 at 32 kHz, so
unlike Gen's body no stretch is needed. Intro: 127 blocks (8.128 s). Of
the whole-block intro lengths from 72 to 129, this one's seam matches the
next pass best (0.995 over ±50 ms, difference -19.7 dB). Gain: +12.10 dB,
the BS.1770 integrated gap between the body and Saturn `S3C1`, with
EXP-0033's limiter. `EXP-0006/build_cue.py` `render()` takes a `cue`
tuple for this (Gen's default is unchanged).

**Selector.** `EXP-0021/build_selector.py` `assemble_selector(option,
cammy=True)`. The Gen-only code is byte-identical (`948adf9f…095c`). The
Cammy variant is the same 308 bytes, so the flag stays at `0x0600BE30` and
the EXP-0042 demo cave after it is untouched:

| Address | Gen only | With Cammy |
| --- | --- | --- |
| `0x0600BD00` names | `mov r4,r0`; `cmp/eq #0x12`; `bf`; load flag; `cmp/eq #1`; `bf`; `mov #0x3D,r4`; then the replayed stock `sts.l pr`, `add #4,r6`, `mov.l`, `mov.l`, `jmp @r0`, `nop` | `mov r4,r0`; load flag; `tst r1,r1`; `bt`; `cmp/eq #0x12`; `bf`; `mov #0x3D,r4`; `cmp/eq #0x3C`; `bf`; `mov #0x3E,r4`; then `sts.l pr`, `mov.l`, `mov.l`, `jmp @r0` with `add #4,r6` in its delay slot |
| draw value | `cmp/eq #1`; `bt arcade`; load SATURN; `bra`; `nop`; load ARCADE | load SATURN; `cmp/eq #1`; `bf`; load ARCADE |

In `0.BIN`, only `0x0600BD02..BD41` (56 bytes) differ from the default
image. In `OPTION.Z`, only the draw pointer at `0x060669BC` differs
(`0x0600BD1C` → `0x0600BD20`).

**Root directory.** The stock root directory (LBAs 20–29, with `0.BIN` at
30) had 184 spare bytes spread over ten sectors, too little for two more
44-byte records. `append_files` now moves it, only when it overflows,
after the appended files: 11 sectors at LBA 209,803. It repoints the PVD
root record, the L and M path tables (root entry only; there are no
optional tables) and the `.`/`..` records. The volume is 213,647 sectors.
`tools.disc.iso9660` reads the image, with 452 files.

```sh
ev=$PWD/local/evidence/EXP-0058
research/experiments/EXP-0057/sweep.sh $ev/render-a 100 1C
./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 --with pillow==13.0.0 python -B \
  -m research.experiments.EXP-0027.build_combined local/disc_images/saturn_gold_us \
  build/EXP-0058/image local/evidence/EXP-0003/track1-files.json \
  local/evidence/EXP-0005/final-isolated/run.wav \
  local/evidence/EXP-0025/portrait-stock/cammy-portrait.bin \
  --cammy-wav $ev/render-a/1C/run.wav > $ev/build-image.log
./invenv.sh python -m tools.disc.iso9660 \
  "build/EXP-0058/image/Street Fighter Collection (USA) (Disc 2) (Track 1).bin" \
  --extract build/EXP-0058/files > build/EXP-0058/track1.json
cue="$PWD/build/EXP-0058/image/Street Fighter Collection (USA) (Disc 2).cue"
for c in none extram4; do
  GOLD_SOUNDRECORD=$ev/routes-$c/run.wav \
    research/experiments/EXP-0058/cammy_routes.sh "$cue" $ev/routes-$c $c > $ev/routes-$c.log
  ./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 python -B \
    -m research.experiments.EXP-0058.find_streams $ev/routes-$c/run.wav build/EXP-0058/files \
    S3C0@1 S3C1@5 S3E0@2 S3E1@5 S3E1@60 S3D0@1 S3D1@2 > $ev/streams-$c.txt
done
```

[cammy_routes.sh](cammy_routes.sh) runs one cold boot with pad input only:

- A: Versus, Ryu vs Cammy on RYU, Saturn setting.
- B: Gen Music set to Arcade.
- C: the same Versus fight under Arcade.
- D: Training as Cammy.
- E: Ryu vs Gen on GEN.

[find_streams.py](find_streams.py) locates 5 s excerpts of each stream in
the capture.

## Observed result and evidence

| Route | Flag | Cue request | Stream names |
| --- | --- | --- | --- |
| A Versus, Saturn | `00` | `3C` (frame 4103) | `S3C0.MUS` `S3C1.MUS` |
| C Versus, Arcade | `01` | `3C` (frame 13334) | `S3E0.MUS` `S3E1.MUS` |
| D Training, Arcade | `01` | `3C` (frame 23164) | `S3E0.MUS` `S3E1.MUS` |
| E Versus Gen, Arcade | `01` | `12` (frame 26727) | `S3D0.MUS` `S3D1.MUS` |

The names were the same 100 s into A and C. Both carts gave identical logs
apart from the cart line, and byte-identical captures (`87d1cfd0…2ccc`).

Capture matches (time, normalised correlation; `streams-none.txt`
`fcf5fad4…964d`, the same for `extram4`):

| Excerpt | Heard at | Second hit |
| --- | --- | --- |
| `S3C0` 1 s | 69.869 s, 0.818 | |
| `S3C1` 5 s | 78.349 s, 0.814 | 149.320 s, 0.459 (one `S3C1` loop later) |
| `S3E0` 2 s | 225.422 s, 0.831 (C) | 389.732 s, 0.811 (D) |
| `S3E1` 5 s | 236.549 s, 0.885 (intro start + 8.128 + 5) | 304.193 s, 0.419 (67.644 s later) |
| `S3E1` 60 s | 291.546 s, 0.837 | |
| `S3D0` 1 s / `S3D1` 2 s | 448.288 s, 0.950 / 453.128 s, 0.961 | |

The second pass scores lower for both the new and the stock loop, so that
is how the game plays a repeat, not a fault in the new stream.

Encoded seams (16-bit sample units):

| Body | Loop jump | Typical step (99.9th percentile) | Integrated loudness | Peak |
| --- | --- | --- | --- | --- |
| `S3E1` | 177 | 9,391 | -13.58 LKFS | -0.10 dBFS |
| stock `S3C1` | 11,409 | 5,448 | -13.58 LKFS | -0.31 dBFS |
| `S3D1` | 2,797 | 7,514 | -12.59 LKFS | -0.10 dBFS |

Control: without `--cammy-wav` the build reproduces Track 1
`f2be4cdd…e4d6`, before and after the code changes.

| Output | Bytes | SHA-256 |
| --- | --- | --- |
| Track 1 | 493,835,328 | `4c0e8fccdbff8281463da75458ac21943b8afe1a993ca70d943b3616c304d74e` |
| `S3E0.MUS` (LBA 204496) | 1,040,384 | `973475d4c5ed6c5e64c7b5b11b994a4948024ccd68e95ac3e34bcc435adf7736` |
| `S3E1.MUS` (LBA 205004) | 8,658,944 | `1c1c7e6cace758c9f69dcc4c5f49273c91b6e3682454a235a9056a8ba60905c5` |
| `0.BIN` | 291,368 | `09ae1965b12378b025d19a6f4fe3c184b63f05b2d4b1ca2797a5aafc72a230c4` |
| `OPTION.Z` | 4,932 | `58e58fc85833370d5d56619fd9ba604e7db13fcfe1ddfbe5a400257f894c8d6f` |
| `build-image.log` | | `6aba7588887210a4a24607501ab9ab6e81cf5682624d0f970939a02e0b5e015c` |
| `routes-none.log` / `routes-extram4.log` | | `866d6b9c…cb4e` / `6ecf11ce…f64a` |

## Conclusion and uncertainty

Confirmed in Mednafen with no cart and 4 MiB. Gen Music's Arcade setting
now plays Cammy's XvSF theme in Versus and Training, with a seamless loop
at matched loudness. Saturn keeps her stock theme, and Gen's swap still
works. The image only changes when the user supplies the recording.

Not covered:

- Sound effects and voices were not compared by measurement. This build
  logs no SCSP key-ons, and subtracting the stream from the capture left
  mostly music (the stream's playback rate drifts against the file). The
  change only touches the filename formatter for cues `12` and `3C`, plus
  new files.
- The relocated root directory is untested on hardware. A fixed-size
  directory table in the game's CD library would show first as missing
  files late in the alphabet; none were missing here: `SDDRVS.PAK`,
  `SELECT_S.PAK`, `STAGE11.PAK`, `STDEMO.PAK`, `ST11.Z` and the new
  streams all loaded. Files after `ST11.Z`, such as `WARNING.PAK`, were
  not in the logged loads.
- 1 MiB and backup-RAM carts.
- Arcade mode is unchanged: Cammy's Arcade fights play the stage's music.
- The release image and patch do not include this, because it needs the
  user's own ROM recording.

## Reproduction

See the commands above. The recording needs the `SRC-004` sets in
`local/references/arcade/` and stock MAME 0.289; `cammy_cue.py` rejects any
other recording.
