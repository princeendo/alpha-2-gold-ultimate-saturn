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
| `verify_candidates.py` | Measures the results |
| `analyze_stock_endings.py` | Measures the game's own endings on your own disc, for loudness and length. It writes only under `local/` |

No sound or melody of the game is in the tune. Its key and tempo at the end lead into the staff
roll. The instruments are those of macOS, `gs_instruments.dls`, which is not included. A version
with openly licensed instruments is LIN-014.

## Render it again

On a Mac with Xcode's tools, from the repository root. The four results go to
`build/linn-ending-music/`; the fourth is the file here, byte for byte.

```bash
mkdir -p build/linn-ending-music
swiftc -O assets/linn_ending/music/render_midi_events.swift \
    -o build/linn-ending-music/render_midi_events
./invenv.sh python assets/linn_ending/music/compose_candidates.py
```
