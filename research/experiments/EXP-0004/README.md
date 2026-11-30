# EXP-0004 — Stock stage music streams

- Task `BGM-001`
- Status `DONE`
- Confidence `CONFIRMED` for the two Saturn cue sources and the tested street-stage loop.

## Hypothesis and controls

Gold streams stage music from Track 1 `.MUS` files. The predicted evidence
is a read of the candidate extent during the fight and matching audio in a
recording. For the loop, a second read from the start of the same extent
should agree with the recurrence of several excerpts in the recording.

The Zangief/Rose `STAGE04` checkpoint from [EXP-0003](../EXP-0003/README.md)
and the Ryu/Gen Arcade checkpoint from [EXP-0001](../EXP-0001/README.md) are
both set in China. Their screenshots distinguish the outdoor street from
Gen's alley. Compare the recordings separately and use the other stage's
music as a control for the waveform comparison.

## Inputs and tools

- [Pinned USA Gold disc](../../../references/README.md#sega-saturn-patch-base),
  `T-1222H V1.000`. Rechecked the CUE and both track SHA-256 values after
  the runs. All three matched.
- Stock Mednafen 1.32.1, North American BIOS and region, no cartridge,
  isolated profile per replay. `-sound 1 -sound.volume 0 -soundrecord`
  recorded 48 kHz stereo PCM while keeping speaker output muted.
- Reused the [EXP-0003 disc-read interposer](../EXP-0003/disc_reads.c)
  unchanged. Apple clang 21.0.0. The shim records host read offsets and
  counts, including read-ahead. It forwards the original calls. Stock
  screenshots match the locations in the uninstrumented EXP-0001 and
  EXP-0003 runs. The new traces cover their stage data files.
- Reused the EXP-0003 ISO catalog and its recorded [tool provenance](../EXP-0003/README.md#inputs-and-tools).
  [compare_stream.py](compare_stream.py) checks each extracted extent
  against the catalog digest before running the offline comparison.
  Python 3.13.13, NumPy 2.5.5, SciPy 1.18.1. FFmpeg 9.0.1 verified the WAVs.

## Disc mapping

Track 1 has 105 `.MUS` files. The two pairs below contain signed 16-bit
big-endian PCM. Each 8,192-byte block places 2,048 samples of one channel
before the 2,048 samples of the other. Among the tested arrangements, this
layout preserved waveform continuity at block boundaries and matched the
same-channel waveforms in the recording. The comparison uses a nominal
32 kHz file rate. The `.MUS` extents and matched samples establish Track 1
streaming for these cues.

| Stage and use | File | Start LBA | Bytes | SHA-256 |
| --- | --- | ---: | ---: | --- |
| `STAGE04`, first segment | `S050.MUS` | 40758 | 237568 | `3e064874ffc951a936b47e0dfde23de35bc3cce36dc441afaf294ae4d573c0d2` |
| `STAGE04`, repeating segment | `S051.MUS` | 40874 | 7610368 | `29bdf16d4dba3f42c1e396175f15bfa713b29fb022bcc42aaf2cf242a185e433` |
| `STAGE11`, first segment | `S120.MUS` | 98438 | 589824 | `582bdc74b182bea29b3de7da9dbaea0f1f886c9519fc0e9963042c65add6346b` |
| `STAGE11`, following segment | `S121.MUS` | 98726 | 6651904 | `a4a37f83b48d0b015e1c96a4c5329d536d66fd1df3a079747319d1374097d846` |

## Observed results

**`STAGE04.PAK`, Zangief versus Rose.** At the start of the music, the
trace covers all 116 sectors of `S050.MUS` and proceeds into `S051.MUS`.
It reaches the end of `S051.MUS` and reads from the start of that file
again. At the 0.35-second offset in each file, the strongest aligned
stereo waveform matches place the starts at 38.674 seconds for `S050.MUS`
and 40.529 and 99.981 seconds for `S051.MUS` in the recording. The initial
gap of 1.856 seconds agrees with the length of `S050.MUS`. The two
`S051.MUS` passes are about 59.45 seconds apart, including the matches
at offsets 5, 25, and 37 seconds. The nominal size-based length is
59.456 seconds. A weaker recurrence of `S050.MUS` material near the
loop seam also occurs. The read sequence and the period support a
restart at the beginning of `S051.MUS` for this loop.

Both fighters stayed idle. The third screenshot shows a reset timer
after the first timeout. The 37-second excerpt from the second pass
still matches at the expected phase after the timeout. The trace has
no restart of the opening segment at that transition.

**`STAGE11.PAK`, Arcade Ryu versus Gen.** The trace reads the full
288-sector `S120.MUS` and begins `S121.MUS`. The waveform matches place
their starts at 41.911 and 46.519 seconds. The gap agrees with the
nominal 4.608-second length of `S120.MUS`. Excerpts 5 and 25 seconds
into `S121.MUS` independently align to the same start. The recording
ends during the first pass of `S121.MUS`.

The body excerpts match in both channels. For example, the 5-second
street excerpt scored 0.765 and 0.759 in the two channels on its first
pass. The same excerpt scored at most 0.221 on average in the Gen
recording. The first Gen trace stayed on the speed selection panel.
Extra confirm inputs produced the verified replay above.

## Reproduction

From the repository root, make a fresh copy of the isolated EXP-0001
profile for each replay. Put the corresponding save in the copy's
`mcs/` slot 0. For Versus use the EXP-0003 roster checkpoint. For
Arcade use EXP-0001 `match/ryu-select.mc0`.

```sh
evidence="$PWD/local/evidence/EXP-0004"
cue="$PWD/local/disc_images/saturn_gold_us/Street Fighter Collection (USA) (Disc 2).cue"
clang -Wall -Wextra -Werror -dynamiclib -O2 \
  -o "$evidence/disc_reads.dylib" research/experiments/EXP-0003/disc_reads.c

run="$evidence/china-versus"
MEDNAFEN_HOME="$run/profile" DYLD_INSERT_LIBRARIES="$evidence/disc_reads.dylib" \
  mednafen -force_module ss -sound 1 -sound.volume 0 \
  -ss.region_autodetect 0 -ss.region_default na -ss.cart none \
  -ss.input.port1.gamepad.a 'keyboard 0x0 13' \
  -ss.input.port2.gamepad.a 'keyboard 0x0 14' \
  -ss.input.port2.gamepad.up 'keyboard 0x0 82' \
  -soundrecord "$run/run.wav" "$cue" > "$run/mednafen.log" 2>&1
```

In Versus, press F7 and choose Zangief versus Rose using the EXP-0003
sequence. Start the fight and leave both controllers idle through the
first timeout. Take F9 screenshots during the first round and after the
timer resets. The captured replay lasted 143 seconds from launch. For
Arcade, set `run` to `"$evidence/ryu-gen-retry"` and use its profile.
Press F7 to restore the roster, Return to select Ryu, then J for Manual
and at the speed panel. Check that the speed panel closes. Record until
at least 25 seconds after the match music starts. The captured replay
lasted 82 seconds from launch.

Intersect each `DISC_READ` half-open byte interval with the file's
raw extent `[LBA * 2352, (LBA + bytes / 2048) * 2352)`. Keep read order
to distinguish a second pass from a contiguous read. The `S051.MUS`
intervals formed two runs relative to its raw start, `[0, 8740032)`
and `[0, 6692864)`.

```sh
catalog=local/evidence/EXP-0003/track1-files.json
probe=research/experiments/EXP-0004/compare_stream.py
./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 \
  python "$probe" "$catalog" "$evidence/china-versus/run.wav" S051.MUS 5 0.75
./invenv.sh --with numpy==2.5.5 --with scipy==1.18.1 \
  python "$probe" "$catalog" "$evidence/ryu-gen-retry/run.wav" S121.MUS 25 0.75
```

The tool prints same-channel normalized correlations and estimates the
position of the start of the `.MUS` file by subtracting the excerpt start
from the match position. Use multiple windows and the read trace to
distinguish repeats in the same file from a new pass.

## Private evidence

Paths are relative to `local/evidence/EXP-0004/`. Screenshot basenames
begin with the stock disc title and end with the listed suffix.

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `china-versus/run.wav` | 27262952 | `f20d68b030fab64f20cbd17676df10b79fc49fbcad9d0db953a6be96bbb5f3b3` |
| `china-versus/mednafen.log` | 145663 | `20e9e4f444f3f9e1a76e276d2d8aa52742307fc2f77aae722a62da4a72718652` |
| `china-versus-inputs.log` | 599 | `41d24e9896fc48f175d5034fa983135787fcfc0d8438adddf7f17b777f396a0a` |
| `china-versus/profile/snaps/…-0000.png` | 25322 | `a1e72b2d3570a55c79fa3a6edeca925ad7e0d36061a14f37d8f539d320c4d3d0` |
| `china-versus/profile/snaps/…-0001.png` | 25470 | `7014e604a6a00bf01b37e139bf0de308354213a193e94c9f1df880b82aaf7dc6` |
| `china-versus/profile/snaps/…-0002.png` | 25306 | `ed1172a4673bf97c8e15614b1961d54711a6ca0b5b108e051aba69def256d087` |
| `ryu-gen-retry/run.wav` | 15629228 | `81bb8263425874f9990141f9aa156547372600fd00c2986871dcab5aad6f87cd` |
| `ryu-gen-retry/mednafen.log` | 89577 | `629c5f442e0c90be46685fd85bddff28e264d67687842d57149820db52e5ad53` |
| `ryu-gen-retry-inputs.log` | 281 | `11b64a4b704f88a86c6ef5f873db03b93b28c18a570c81623ad633cd135b2c87` |
| `ryu-gen-retry/profile/snaps/…-0000.png` | 25886 | `fc256958196ac098a7db5e6b719539d4ee527e1e04412dd3d974f377fa0519cb` |

## Remaining BGM-001 work

Locate the Saturn music request and its stream setup. Trace the remainder
of the Gen cue or compare the observed street-stage loop with a matched
`sfz2al` fight. A muted MAME 0.289 replay reached P2 fighter selection
and produced a non-silent WAV. The matched arcade match capture, cue
ID, and transition comparison remain open. Physical Saturn behavior is
untested.
