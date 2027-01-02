# EXP-0171 — Linn's theme from the player's own MAME

Task: LIN-024, Task 6 of the [Linn add-on plan](../../../docs/superpowers/plans/2027-01-01-linn-addon.md).
Status: DONE. Not released, and not yet run in Mednafen or on a physical Saturn.
Superseded: the hashes of the discs with Linn here. They changed with a fix in [EXP-0172](../EXP-0172/README.md).
Confidence: CONFIRMED: the same recording on macOS (ARM) and Linux (x86-64), and the tool's disc is
our own build, byte for byte. Windows is not tested.

## Question

Does MAME 0.289 make the same recording of her theme on each system, so that one hash can be
published for the disc?

## The recording

| Rate | macOS, ARM (Homebrew 0.289) | Linux, x86-64 (Debian 0.289+dfsg1-1) |
|---|---|---|
| 48,000 Hz, 260 s (EXP-0133) | `49e4b496…1811`, four times | `a05b330c…9bbc` |
| 24,038 Hz, 260 s | `3e2736a1…c587`, twice | the same |
| 24,038 Hz, 140 s, as the tool does | `b65abc9a…803f` | the same |

So **no** at 48 kHz, and **yes** at 24,038 Hz. That is the rate of the sound chip
(60 MHz / 2 / 1248). At another rate MAME resamples in floating point (`resampler.cpp`), which an
ARM and an x86 processor round differently. At the chip's rate it has nothing to resample,
and each sample stays the chip's own whole number.

Linux was Debian `sid-slim` for `linux/amd64` in Docker on this Mac, with no network while it ran.
The container and image were removed afterwards.

## The step

```bash
python3 add_linn.pyz "patched disc.cue" avsp.zip --mame PATH_OF_MAME --out "disc with Linn"
```

The tool runs the player's MAME itself, with no window or sound, on a copy of the set, and cuts what
it records ([theme.py](../../../tools/linn_addon/theme.py), [theme.lua](../../../tools/linn_addon/theme.lua)).
`qsound_hle.zip` must be beside the set. This takes the place of the plan's recorder scripts for each
system and its `--theme WAV`: it is one command, and one code for the three systems.

The cut is in whole numbers, with the standard library only. Our builder uses the same code, so
`--linn-wav` now needs the recording at 24,038 Hz.

## Results

| Check | Result |
|---|---|
| The tool with this Mac's recording, against our build with Linux's | The same Track 1, `f7df3c3a4ec780c8c030d7a5f40cb95c93ecda662cdfd09b8c4f2c3b612657f2` |
| The same tool without `--mame` | `a9f71b95…4130`, as before |
| Our build against the full disc of EXP-0169 | One range of sectors differs: her two music files |
| Time on this Mac | 37 s |
| No `qsound_hle.zip` | One message that asks for it, and no disc |
| Search of each file in the `.pyz` for bytes of the set | None |
| The cut with the last bits of `sin` and `cos` moved | No change |
| The unit tests, with made-up sound, on Windows, macOS and Linux | [Pass](https://github.com/princeendo/alpha-2-gold-ultimate-saturn/actions/runs/53312877928), commit `2be10ed` |

## The sound is a little different

| | Before | Now |
|---|---|---|
| Loudness of the loop | -13.72 LKFS | -13.72 LKFS |
| Level at 4 to 8 kHz, and at 10 to 11.9 kHz | | about 0.5 dB and 5 dB higher |
| Fit below 4 kHz: before the loop, the loop | | 0.99999, 0.9999 |
| Fit of everything | | 0.9993, 0.998 |

MAME's own resampler had turned down the top and added faint sounds above 12 kHz that the chip does
not make. The plan asked for a fit of 0.9999 over everything, and this is not that: it is
nearer to the chip, not to the old file. Two 45 s samples are in `build/EXP-0171/` to compare by ear.

## Not covered

- MAME on Windows. Nothing in the recording's path depends on the system any more, but it was not
  run there.
- The disc in Mednafen or on a Saturn (LIN-025).
