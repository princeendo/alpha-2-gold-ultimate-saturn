# Across the Gate

The tune of Linn's ending (LIN-012, [EXP-0147](../../../research/experiments/EXP-0147/README.md)),
composed for this project. `across_the_gate.wav` is 50.0 s of 48 kHz stereo PCM16, -16.0 LKFS,
SHA-256 `d6d4a687e11d5d180c82dd14765ba23365b1344055c3c96c6b71cfd23122f5da`. The builder takes it with
`--linn-ending-wav assets/linn_ending/music/across_the_gate.wav`.

| File | |
|---|---|
| `compose_candidates.py` | Every note of the tune (`build_04_across_the_gate`) and of the three that were not chosen |
| `render_midi_events.swift` | Plays the notes with macOS's own instruments, for the first versions |
| `studio_master.py` | Mix, room, loudness and limiter |
| `open_banks.py` | Plays and mixes the tune with a SoundFont, through FluidSynth |
| `verify_candidates.py` | Measures the results |
| `analyze_stock_endings.py` | Measures the game's own endings on your own disc, for loudness and length. It writes only under `local/` |

No sound or melody of the game is in the tune. Its key and tempo at the end lead into the staff
roll.

**Instruments:** [GeneralUser GS 2.0.3](https://github.com/mrbumpy409/GeneralUser-GS) by
S. Christian Collins, played with FluidSynth. Colin chose it on 2026-12-31 (LIN-014). Its
[licence](https://github.com/mrbumpy409/GeneralUser-GS/blob/684543d5e5efaef08d02be50dcda8d552478fa60/documentation/LICENSE.txt)
allows any music, private or commercial; the author is not sure of every sample's origin. The
SoundFont is not in the repository: revision `684543d`, 32,319,396 bytes, SHA-256
`9575028c7a1f589f5770fccc8cff2734566af40cd26ed836944e9a5152688cfe`.

## Render it again

From the repository root, with FluidSynth (2.6.4 here, from Homebrew). The result is the file
here, byte for byte.

```bash
./invenv.sh python assets/linn_ending/music/open_banks.py GeneralUser-GS.sf2 build/across_the_gate.wav
```

## The versions not chosen

The same notes, mix, length and loudness.

| Instruments | Result's SHA-256 |
|---|---|
| macOS's `gs_instruments.dls`, the tune until 2026-12-31 (commit `8eace10`) | `ae763d04cc05e8fde2d3163e734850b98f03b0c33aa8b130e96997345ab2b3b5` |
| [MuseScore_General 0.2](https://ftp.osuosl.org/pub/musescore/soundfont/MuseScore_General/), MIT, 215,614,036 bytes, `ee51d2c4b1525e70f19a45909c4fd7a2e26d91d115fa89dbf5a6bc413d8b9bf3` | `818e330da9f1b9ef9a55293a069e257a0ba6383d9964faa80384e43a1945c8af` |

The second is made as above. The first is the fourth of these, on a Mac with Xcode's tools:

```bash
mkdir -p build/linn-ending-music
swiftc -O assets/linn_ending/music/render_midi_events.swift \
    -o build/linn-ending-music/render_midi_events
./invenv.sh python assets/linn_ending/music/compose_candidates.py
```
