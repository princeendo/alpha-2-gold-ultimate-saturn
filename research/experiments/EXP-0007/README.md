# EXP-0007 — Both Gen soundtracks on one disc image

- Task `BGM-002`
- Status `DONE`
- Confidence `CONFIRMED` for the image layout and both cue paths in the
  matched Mednafen replays.

## Hypothesis and control

Keep the stock `S120.MUS` and `S121.MUS` and append the arcade encode from
[EXP-0006](../EXP-0006/README.md). The stock executable should boot and
request cue `0x12` in Gen's stage. Redirecting just the two filenames
should play the appended PCM through the same two-file stream setup.
Both runs use the same derived disc, derived-image Ryu/Gen checkpoint,
North American BIOS, and no cartridge. Neither replay gives fight input.

## Image changes

The [pinned USA Gold track set](../../../references/README.md#sega-saturn-patch-base)
has 150 zero-user-data sectors at the end of Track 1. Insert the two
streams immediately before that padding and rebuild the padding at its
shifted addresses. Keep the CUE text and Track 2 bytes from the source.
Track 1 grows by 3,396 sectors and the audio track start moves by the same
amount. Stock Mednafen reports Track 2 INDEX 01 at LBA 204470 and the
leadout at LBA 208003.

| File added | Start LBA | Bytes | SHA-256 |
| --- | ---: | ---: | --- |
| `S3D0.MUS` | 200774 | 491520 | `e8a7e03d251c101d8384d1ba30e6548186e6fcbe14be987538a68762d3820fb9` |
| `S3D1.MUS` | 201014 | 6463488 | `e4b2160697c2c61d1e14c1f68104156350ad6cd6b1b7290c9807a682c70b5e5a` |

At LBA 16 user offset 80, change the volume size from
`3f 1f 03 00 00 03 1f 3f` to `83 2c 03 00 00 03 2c 83`. At root directory
LBA 28, insert the two 44-byte records at user offsets 484 and 528 after
`S3C1.MUS;1`. They contain extent and length bytes
`46 10 03 00 00 03 10 46 00 80 07 00 00 07 80 00` and
`36 11 03 00 00 03 11 36 00 a0 62 00 00 62 a0 00` at record offsets 2–17.
Move the existing `STAGE03.BIN;1` and `STAGE03.PAK;1` records to the start
of LBA 29 and repack its remaining unchanged records at the next boundary.
The two streams occupy LBAs 200774–204169, followed by 150 padding sectors.

The independent catalog showed that all 443 original entries retained
their extents, lengths and payload digests. Before the appended streams,
only raw sectors 16, 28 and 29 differ. Two builds produced byte-identical
Track 1 files, 480,560,640 bytes with SHA-256
`e7e71ce9a0916e10fe73ed96c30a0c0489936b1ef2d6c92e4001bb0ffad30226`.
The CUE and Track 2 match the pinned source.

## Playback

Stock Mednafen 1.32.1 cold-booted the image and produced a Ryu/Gen map
checkpoint. In both trace replays the game passed stage `0x11` and music
cue `0x12` at frame 1205. The two stock file-open calls use filename
buffers `0x06062AD8` and `0x06062AEC`. The arcade trial replaces `31 32`
with `33 44` at `0x06062AD9` and `0x06062AED` after `0x0601A3E2`, before
the first file-open call. The read after the round shows `S3D0.MUS` and
`S3D1.MUS`. The executable and cue metadata are the same in both trials.

The first attempt substituted each name at its own lookup. The CD trace
started at the appended intro and later sought the stock body at FAD
`0x1823C`. Applying both replacements before the first lookup removes that
seek. The final stock run starts at FAD `0x1811C`, and the final arcade run
starts at `0x310DC`. The screenshots show the same Ryu/Gen first round.
Both files in each pair match the recorded PCM at their expected phase.

| File | Offset in file (s) | Inferred file start (s) | Left / right correlation |
| --- | ---: | ---: | ---: |
| `S120.MUS` | 2.25 | 20.41525 | 0.797 / 0.795 |
| `S121.MUS` | 0.25 | 25.02313 | 0.944 / 0.944 |
| `S3D0.MUS` | 2.50 | 20.41200 | 0.497 / 0.487 |
| `S3D1.MUS` | 1.75 | 24.25137 | 0.555 / 0.590 |

The matched replay verifies both intros and body handoffs on one image.
The game-side choice and matched loop, pause, exit, voice and effect
checks remain open. The longer track layout awaits the grouped hardware
test.

## Reproduction

Use the [EXP-0006 tool versions and provenance](../EXP-0006/README.md#inputs-and-tools)
and the same [EXP-0005 Mednafen agent and client](../EXP-0005/README.md#inputs-and-tools).
Run from the repository root:

```sh
disc='Street Fighter Collection (USA) (Disc 2)'
build=build/EXP-0007/dual
evidence=local/evidence/EXP-0007
exp=research/experiments/EXP-0007
mkdir -p "$evidence"
./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 \
  python -B -m research.experiments.EXP-0007.build_pair \
  local/disc_images/saturn_gold_us local/evidence/EXP-0005/final-isolated/run.wav \
  "$build" --sector-tool ../sor_collection_saturn/tools/disc/iso_to_bin.py
./invenv.sh python -B ../night_warriors_deluxe/tools/disc/iso9660.py \
  "$build/$disc (Track 1).bin" --check > "$evidence/track1-files.json"
old_exp=research/experiments/EXP-0006
bash "$old_exp/capture.sh" "$build/$disc.cue" "$old_exp/charlie-map.keys" 42 dual
slot="$disc.591d5b00e8377cd6f8a7c63cd75f7c76.mc0"
checkpoint="$PWD/local/evidence/EXP-0006/dual.NwWhPr/profile/mcs/$slot"
bash "$exp/trace_pair.sh" saturn "$build/$disc.cue" "$checkpoint"
bash "$exp/trace_pair.sh" arcade "$build/$disc.cue" "$checkpoint"
```

Use the retained checkpoint for the exact fixture. When acquiring a new
checkpoint, inspect the map screenshot since the opening opponent can
vary. Verify the stereo matches in the retained WAVs with 0.50-second
excerpts and a ±9 ms search about their expected positions:

```sh
./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 python -B - <<'PY'
from importlib import import_module
from pathlib import Path

import numpy as np
from scipy.io import wavfile

probe = import_module('research.experiments.EXP-0004.compare_stream')
root = Path('local/evidence/EXP-0007')
rate = probe.ANALYSIS_RATE
count = rate // 2
for run, file, origin, offset in (
    ('saturn.u3xXw2', 'S120.MUS', 20.4154, 2.25),
    ('saturn.u3xXw2', 'S121.MUS', 25.0230, 0.25),
    ('arcade.kWz8o7', 'S3D0.MUS', 20.4154, 2.50),
    ('arcade.kWz8o7', 'S3D1.MUS', 24.2554, 1.75),
):
    wav_rate, wav = wavfile.read(root / run / 'run.wav')
    recording = probe.resample(wav.astype(float), wav_rate)
    music = probe.resample(probe.read_music(root / 'track1-files.json', file), 32000)
    sample = round(offset * rate)
    start = round((origin + offset - 0.009) * rate)
    end = round((origin + offset + 0.009) * rate)
    scores = np.stack([
        probe.correlation(recording[start:end + count, ch], music[sample:sample + count, ch])
        for ch in range(2)
    ])
    peak = scores.mean(axis=0).argmax()
    left, right = scores[:, peak]
    print(file, f'{(start + peak - sample) / rate:.5f}', f'{left:.3f} / {right:.3f}')
PY
```

## Private evidence

Paths are relative to `local/evidence/`.

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `EXP-0006/dual.NwWhPr/profile/mcs/…591d5b00e8377cd6f8a7c63cd75f7c76.mc0` | 2006685 | `b286364415c126f0d9b930720f5cfffabc26f50b57d2a3128c3e1409dbd62798` |
| `EXP-0007/saturn.u3xXw2/run.wav` | 6145748 | `a42cdd4bea8590ce392ecea55e49fdc088f56fb7f01256be9ac39d0d54d00259` |
| `EXP-0007/saturn.u3xXw2/agent/events.log` | 10652 | `b7f3d67698f2dc77d0a498879dc46f9790151b65c966737ed0f16e1c09c7f0b2` |
| `EXP-0007/saturn.u3xXw2/match.png` | 25097 | `5384fd86f2dddd9ddf6630b169627705bc0a4aa47685e2d73716fa64648ee513` |
| `EXP-0007/arcade.kWz8o7/run.wav` | 6152172 | `fb9db61f8b75a265a342922abb510d42b33ea21a5e16396da09f4d0131586223` |
| `EXP-0007/arcade.kWz8o7/agent/events.log` | 10770 | `4aee813efaaba509f1200b66d2e353de9628cdad8f23cbeeba6a299d1ad964b6` |
| `EXP-0007/arcade.kWz8o7/match.png` | 25136 | `9b5d47c93a00526aabb24a4da24cf48052510221ab83a3776b87ca1edad2b015` |
| `EXP-0007/arcade.I7ZT22/agent/events.log` | 11398 | `a73ad07020a8e2e422919298c49eafcb19aea298e6f3f2319f4d7c6e81fb69a8` |
