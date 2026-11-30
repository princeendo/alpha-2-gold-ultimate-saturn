# EXP-0006 — Gen's arcade cue in the Saturn stream driver

- Task `BGM-002`
- Status `DONE`
- Confidence `CONFIRMED` for playback through the Saturn stream driver
  with a temporary cue override in Mednafen.

## Observation and hypothesis

[EXP-0005](../EXP-0005/README.md) mapped Saturn cue `0x12` to CPS-II cue
`0x10` for Ryu versus Gen. The Saturn driver queues an opening `.MUS` file
and a repeating `.MUS` file. A block-aligned encode of the isolated CPS-II
recording should play through the same path if the two files contain valid
Saturn PCM and the directory records give their correct lengths.

## Controlled change and prediction

Change only the two cue payloads and their lengths in a derived image. The
derived WAV should match those payloads at cue start and across a body
repeat. This experiment tests the media and playback path before wiring up
the soundtrack option. EXP-0005 supplies the stock Gen cue reference.

## Inputs and tools

- [Pinned USA Disc 2](../../../references/README.md#sega-saturn-patch-base),
  `T-1222H V1.000`, and [EXP-0005's isolated CPS-II capture](../EXP-0005/README.md),
  `final-isolated/run.wav`, 29,568,048 bytes. The builder checks the WAV and all
  three disc components against their recorded SHA-256 digests.
- Python 3.13.13, NumPy 2.5.5, and SciPy 1.18.1. The unchanged MIT-licensed
  `tools/disc/iso_to_bin.py` from `sor_collection_saturn` at
  `93aaf27961af24ae97e0e94b821fdc9809c7d51d` provides Mode 1 sector encoding
  and verification. It reproduces the original directory sector byte for
  byte before the builder uses it, and verifies each rewritten sector.
- The unchanged MIT-licensed `night_warriors_deluxe/tools/disc/iso9660.py`
  at `876cd71192cd0c6e6df979bf402169d14db3471d` independently checks the
  resulting Track 1 and extracts the catalog. Its stock validation is in
  [EXP-0003](../EXP-0003/README.md#inputs-and-tools).
- Stock Mednafen 1.32.1, Apple clang 21.0.0, and SDL 2.32.74. The capture
  uses the North American BIOS from [EXP-0001](../EXP-0001/README.md), an
  isolated profile, no cartridge, and a 48 kHz stereo WAV. Reuse the
  [EXP-0005 input shim](../EXP-0005/sdl_replay.c) unchanged with SDL dummy
  video and `-sound.volume 0`.
- The read/write probe uses the same instrumented Mednafen 1.32.1 binary
  and client as [EXP-0005](../EXP-0005/README.md#inputs-and-tools). The
  binary SHA-256 is `2fc3d547354b4506c59da282d0aeedda63ac02b515d9c5150648ed738b0aeaaf`.
  EXP-0005 validated the binary's stock PCM capture against stock Mednafen.

## Encode and disc verification

Start at frame 805,200 of the 48 kHz WAV, just before cue onset. At the
chosen split (source frame 989,520), a 125 ms stereo excerpt correlates
0.9555 with the next pass at a lag of 2,422,273 frames, or 50.46402 seconds.
This is an audible repeat measured at the split. The sequencer's exact
loop command is still unknown.

Resample to 32 kHz and encode the Saturn format described in
[EXP-0004](../EXP-0004/README.md#disc-mapping). The intro is 60 blocks
(3.840 seconds). Stretch the body by about 32 ms to fit 789 whole blocks
(50.496 seconds). Blend the last 10 ms into the lead-in immediately before
the split. In the encoded PCM, the last-to-first body sample step is the
same as the intro-to-body step in each channel.

| File | LBA | Old bytes | New bytes | New payload SHA-256 |
| --- | ---: | ---: | ---: | --- |
| `S120.MUS` | 98438 | 589824 | 491520 | `e8a7e03d251c101d8384d1ba30e6548186e6fcbe14be987538a68762d3820fb9` |
| `S121.MUS` | 98726 | 6651904 | 6463488 | `e4b2160697c2c61d1e14c1f68104156350ad6cd6b1b7290c9807a682c70b5e5a` |

The payloads replace the starts of their original extents. A raw-sector
comparison identifies changes at LBA 26, 98438–98677, and 98726–101881.
At directory LBA 26, only the size fields change in user data.

| LBA 26 user offset | Original bytes | Replacement bytes |
| ---: | --- | --- |
| 1418 | `00 00 09 00 00 09 00 00` | `00 80 07 00 00 07 80 00` |
| 1462 | `00 80 65 00 00 65 80 00` | `00 a0 62 00 00 62 a0 00` |

The independent catalog reports 200,924 Mode 1 sectors with zero sync,
mode, or address mismatches. Of 443 ISO entries, only these two streams
have different lengths or digests. Track 1 retains its 472,573,248-byte
length and has SHA-256
`065b26077e24857024f2d649c0ece7aecef267a702a269b853c4695767f8be06`.
The CUE and Track 2 match the pinned base.

## Playback result

The first cold input schedule stayed in the opening sequence. Revised
schedules reached Arcade and drew several opponents, including Charlie.
Use the derived-image Ryu/Charlie map checkpoint and change one SH-2
instruction in live RAM after loading it. At `0x0601F8EE`, replace
`65 5c` (`extu.b r5,r5`) with `e5 12` (`mov #0x12,r5`). The override
selects Gen's cue while the normal match, stage and sound driver run. The
executable on the disc is byte-identical to stock. This fixture verifies
the stream independently of the opening opponent draw.

The breakpoint at `0x0601F8F2` shows cue `0x12` once at frame 1170. The
same frame enters the naming routine for variants 0 and 1. The CD play
calls use FAD `0x1811C` for the intro at frame 1172 and `0x1823C` for the
body at frame 1279. The driver returns to `0x1823C` at frame 4243. These
are the two original file starts plus the 150-sector FAD offset. The
separate CD call at the first body handoff agrees with the new gap
between the shortened intro and the body extent.

Offline stereo matches place the intro at 19.8295 seconds and the body
at 23.6700 and 74.1624 seconds. The **50.492-second** repeat is within
four milliseconds of the 50.496-second nominal encode. At the same phase
the body still matches near the end of the first pass, including round
two. The late screenshot shows Charlie's win marker and a reset timer,
and the trace contains no second cue request.

| Segment | Offset into file (s) | WAV match (s) | Left / right correlation |
| --- | ---: | ---: | ---: |
| Intro | 2.150 | 21.9795 | 0.563 / 0.538 |
| First body pass | 0.580 | 24.2500 | 0.613 / 0.634 |
| First body pass, round two | 40.580 | 64.2479 | 0.483 / 0.443 |
| First body pass, near wrap | 50.100 | 73.7673 | 0.508 / 0.463 |
| Second body pass | 0.580 | 74.7424 | 0.449 / 0.684 |

The playback trial used Ryu versus CPU Charlie and a debugger-selected
cue. Native Ryu/Gen playback on the derived build, a player-facing
selector, pause and match exit, matched voices and sound effects, and
physical hardware remain open under `BGM-002`.

## Reproduction

From the repository root, run:

```sh
disc='Street Fighter Collection (USA) (Disc 2)'
src=local/disc_images/saturn_gold_us
build=build/EXP-0006/arcade
wav=local/evidence/EXP-0005/final-isolated/run.wav
evidence=local/evidence/EXP-0006
mkdir -p "$evidence"
./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 \
  python -B -m research.experiments.EXP-0006.build_cue "$src" "$wav" "$build" \
  --sector-tool ../sor_collection_saturn/tools/disc/iso_to_bin.py
./invenv.sh python -B ../night_warriors_deluxe/tools/disc/iso9660.py \
  "$build/$disc (Track 1).bin" --check > "$evidence/arcade-files.json"
shasum -a 256 "$build/"*
```

To acquire a map checkpoint from the derived image, use the muted stock
Mednafen replay below. Check the map screenshot and use a Ryu/Charlie
checkpoint for the same fixture. The opening opponent can vary with
the cold start. The retained checkpoint gives a repeatable trace.

```sh
exp=research/experiments/EXP-0006
bash "$exp/capture.sh" "$build/$disc.cue" "$exp/charlie-map.keys" 42 charlie-map
slot="$disc.17625c9a0028f5e7c5ce52e488ca5867.mc0"
checkpoint="$PWD/$evidence/cold-18.6TqWlA/profile/mcs/$slot"
bash "$exp/trace_route.sh" "$build/$disc.cue" "$checkpoint"
```

Verify the table on the retained capture with 250 ms excerpts and a
search within 3 ms of the expected recording positions. The traced CD
play calls distinguish the second file pass from close matches elsewhere
in the music.

```sh
./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 python -B - <<'PY'
from importlib import import_module
from pathlib import Path

import numpy as np
from scipy.io import wavfile

probe = import_module('research.experiments.EXP-0004.compare_stream')
root = Path('local/evidence/EXP-0006')
rate, wav = wavfile.read(root / 'agent-route.csJ0mF/run.wav')
recording = probe.resample(wav.astype(float), rate)
rate = probe.ANALYSIS_RATE
count = rate // 4
for filename, origin, offsets in (
    ('S120.MUS', 19.8295, (2.15,)),
    ('S121.MUS', 23.6700, (0.58, 40.58, 50.10)),
    ('S121.MUS', 74.1624, (0.58,)),
):
    music = probe.resample(probe.read_music(root / 'arcade-files.json', filename), 32000)
    for offset in offsets:
        sample = round(offset * rate)
        start = round((origin + offset - 0.003) * rate)
        end = round((origin + offset + 0.003) * rate)
        scores = np.stack([
            probe.correlation(recording[start:end + count, ch], music[sample:sample + count, ch])
            for ch in range(2)
        ])
        peak = scores.mean(axis=0).argmax()
        left, right = scores[:, peak]
        print(filename, offset, f'{(start + peak) / rate:.5f}', f'{left:.3f} / {right:.3f}')
PY
```

## Private evidence

Paths are relative to `local/evidence/EXP-0006/`.

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `cold-18.6TqWlA/profile/mcs/…17625c9a0028f5e7c5ce52e488ca5867.mc0` | 1954047 | `56d32ddbd3a40a4a57503ac9924962fec8acc6c6a0c35e93608359fad0d4c695` |
| `agent-route.csJ0mF/run.wav` | 14505976 | `fc6ab5a0343b96e50efd24d5a18f44b1862fc239199a626e55170dee5386389f` |
| `agent-route.csJ0mF/agent/events.log` | 12535 | `153406f879c43ded11ba6a1a40178d0d6cf50eabd78b7fcdb6a06bec52be2259` |
| `agent-route.csJ0mF/mednafen.log` | 3748 | `e9b361c008867b592aebb8a19996af623808e04220f57a52869f77dd0194f912` |
| `agent-route.csJ0mF/round-1.png` | 25563 | `78fdac22cb18a24ff97995c3a8968584ca7d0b1674c747cf98dc83ac06a2ce2f` |
| `agent-route.csJ0mF/late.png` | 23469 | `413cf4da354f3cab1fa59e2c1674bf210d02df9f270a5d38208a2ced60dce85b` |
| `agent-route.csJ0mF/end.png` | 23629 | `fbb250126bc29f19a3a92b98b01a8a502d45bfd62ae9c67eafa874050e83648f` |
