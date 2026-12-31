# Across the Gate

The tune of Linn's ending (LIN-012, [EXP-0147](../../../research/experiments/EXP-0147/README.md)),
composed for this project. `across_the_gate.wav` is 50.0 s of 48 kHz stereo PCM16, -16.0 LKFS,
SHA-256 `ae763d04cc05e8fde2d3163e734850b98f03b0c33aa8b130e96997345ab2b3b5`. The builder takes it with
`--linn-ending-wav assets/linn_ending/music/across_the_gate.wav`.

| File | |
|---|---|
| `compose_candidates.py` | Every note of the tune (`build_04_across_the_gate`) and of the three that were not chosen |
| `render_midi_events.swift` | Plays the notes with a sound bank, through macOS's own synthesizer |
| `studio_master.py` | Mix, room, loudness and limiter |
| `open_banks.py` | Plays the tune with a SoundFont instead, through FluidSynth |
| `verify_candidates.py` | Measures the results |
| `analyze_stock_endings.py` | Measures the game's own endings on your own disc, for loudness and length. It writes only under `local/` |

No sound or melody of the game is in the tune. Its key and tempo at the end lead into the staff
roll. The instruments are those of macOS, `gs_instruments.dls`, which is not included. Two
versions with openly licensed instruments are below.

## Render it again

On a Mac with Xcode's tools, from the repository root. The four results go to
`build/linn-ending-music/`; the fourth is the file here, byte for byte.

```bash
mkdir -p build/linn-ending-music
swiftc -O assets/linn_ending/music/render_midi_events.swift \
    -o build/linn-ending-music/render_midi_events
./invenv.sh python assets/linn_ending/music/compose_candidates.py
```

## With openly licensed instruments (LIN-014)

The same notes and mix, with each part at the loudness it has above. Both have all twelve
instruments, last 50.0 s at -16.0 LKFS, and render the same every time. Neither the SoundFonts nor
these two results are in the repository.

| SoundFont | Licence | Bytes and SHA-256 | Result's SHA-256 |
|---|---|---|---|
| [MuseScore_General 0.2](https://ftp.osuosl.org/pub/musescore/soundfont/MuseScore_General/) | MIT; Frank Wen, Michael Cowgill, S. Christian Collins and others | 215,614,036, `ee51d2c4b1525e70f19a45909c4fd7a2e26d91d115fa89dbf5a6bc413d8b9bf3` | `818e330da9f1b9ef9a55293a069e257a0ba6383d9964faa80384e43a1945c8af` |
| [GeneralUser GS 2.0.3](https://github.com/mrbumpy409/GeneralUser-GS), revision `684543d` | its own: any music, private or commercial; the author is not sure of every sample's origin | 32,319,396, `9575028c7a1f589f5770fccc8cff2734566af40cd26ed836944e9a5152688cfe` | `d6d4a687e11d5d180c82dd14765ba23365b1344055c3c96c6b71cfd23122f5da` |

```bash
./invenv.sh python assets/linn_ending/music/open_banks.py BANK.sf2 build/linn-ending-music/NAME.wav
```

Needs FluidSynth (2.6.4 here, from Homebrew). macOS's synthesizer is not fit for SoundFonts.
