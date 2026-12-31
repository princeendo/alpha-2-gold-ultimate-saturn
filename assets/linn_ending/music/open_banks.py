"""Across the Gate with openly licensed instruments (LIN-014).

usage: open_banks.py BANK.sf2 OUT.wav [--balance]

Plays the notes of compose_candidates.py with FluidSynth and a SoundFont, and mixes them
as the tune is. GAINS brings each channel to the loudness it has with macOS's own
instruments; ``--balance`` measures them again, which needs render_midi_events.
"""

from __future__ import annotations

import hashlib
import json
import struct
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import compose_candidates as tune
import studio_master as sm

PREROLL = 24_000
Events = list[list[int]]

# SHA-256 of a bank: dB for each channel
GAINS: dict[str, dict[int, float]] = {
    # MuseScore_General.sf2
    "ee51d2c4b1525e70f19a45909c4fd7a2e26d91d115fa89dbf5a6bc413d8b9bf3": {
        0: -3.1,
        1: 4.7,
        2: 6.5,
        3: 3.1,
        4: 2.8,
        5: 8.4,
        6: 4.3,
        7: 10.3,
        8: 11.1,
        9: 4.0,
        10: 2.5,
        11: 6.2,
    },
    # GeneralUser-GS.sf2
    "9575028c7a1f589f5770fccc8cff2734566af40cd26ed836944e9a5152688cfe": {
        0: 2.0,
        1: 4.9,
        2: 8.4,
        3: 4.8,
        4: 5.8,
        5: 10.2,
        6: 5.9,
        7: 8.3,
        8: 9.7,
        9: 6.1,
        10: 8.2,
        11: 1.7,
    },
}


def midi(events: Events) -> bytes:
    """A MIDI file whose ticks are samples: 24,000 a quarter note of half a second."""

    def number(value: int) -> bytes:
        out = [value & 0x7F]
        while value := value >> 7:
            out.append(value & 0x7F | 0x80)
        return bytes(reversed(out))

    track, now = bytearray(b"\0\xff\x51\x03" + (500_000).to_bytes(3, "big")), 0
    for frame, status, *data in sorted(events, key=lambda e: e[0]):
        at = max(0, frame + PREROLL)
        track += number(at - now) + bytes([status])
        track += bytes(data[: 1 if status & 0xE0 == 0xC0 else 2])
        now = at
    track += number(PREROLL + sm.TOTAL_FRAMES - now) + b"\xff\x2f\0"
    head = struct.pack(">4sIHHH", b"MThd", 6, 0, 1, 24_000)
    return head + struct.pack(">4sI", b"MTrk", len(track)) + bytes(track)


def presets(bank: Path) -> dict[tuple[int, int], str]:
    """(bank, program): name. FluidSynth plays another sound for one that is missing."""
    data = bank.read_bytes()
    at = data.index(b"phdr", data.index(b"pdta"))
    size = int.from_bytes(data[at + 4 : at + 8], "little")
    rows = struct.iter_unpack("<20sHHHIII", data[at + 8 : at + 8 + size - 38])
    return {(b, p): n.split(b"\0")[0].decode("latin-1") for n, p, b, *_ in rows}


def by_channel(events: Events) -> dict[int, Events]:
    out: dict[int, Events] = {}
    for event in events:
        out.setdefault(event[1] & 15, []).append(event)
    return out


def play(events: Events, bank: Path) -> np.ndarray:
    with tempfile.TemporaryDirectory() as folder:
        song, sound = Path(folder) / "part.mid", Path(folder) / "part.raw"
        song.write_bytes(midi(events))
        subprocess.run(
            ["fluidsynth", "-ni", "-q", "-R", "0", "-C", "0", "-g", "0.4"]
            + ["-r", str(sm.SAMPLE_RATE), "-T", "raw", "-O", "float", "-E", "little"]
            + ["-F", str(sound), str(bank), str(song)],
            check=True,
            capture_output=True,
        )
        raw = np.fromfile(sound, "<f4").reshape(-1, 2)[PREROLL:].astype(np.float64)
    out = np.zeros((sm.TOTAL_FRAMES, 2))
    out[: len(raw)] = raw[: len(out)]
    if not out.any():
        raise RuntimeError("silence from FluidSynth")
    return out


def main() -> None:
    bank, out = Path(sys.argv[1]), Path(sys.argv[2])
    stems, cfg = tune.build_04_across_the_gate()
    parts = {c: e for s in stems.values() for c, e in by_channel(s).items()}
    names = presets(bank)
    for channel, events in sorted(parts.items()):
        program = next(e[2] for e in events if e[1] & 0xF0 == 0xC0)
        print(channel, names[128 if channel == 9 else 0, program], flush=True)

    with ThreadPoolExecutor(4) as pool:
        sounds = dict(
            zip(parts, pool.map(lambda e: play(e, bank), parts.values()), strict=True)
        )
        if "--balance" in sys.argv:
            macs = dict(
                zip(parts, pool.map(sm.render_stem, parts.values()), strict=True)
            )
            for c in sorted(parts):
                loud = [
                    sm.bs1770.integrated(s[c], sm.SAMPLE_RATE) for s in (macs, sounds)
                ]
                print(f"{c}: {loud[0] - loud[1]:.1f},", flush=True)
            return
    gains = GAINS[hashlib.sha256(bank.read_bytes()).hexdigest()]

    def render(events: Events) -> np.ndarray:
        return sum(sounds[c] * 10 ** (gains[c] / 20) for c in by_channel(events))  # type: ignore[return-value]

    print(json.dumps(sm.mix_and_master(stems, out, cfg, render), indent=1))


if __name__ == "__main__":
    main()
