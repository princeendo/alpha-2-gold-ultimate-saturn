"""Which fighter's clip was heard at each voice request of a recorded fight.

usage: at.py RECORDING.wav REQUESTS.txt PLnn0.SET ... (needs numpy)
Files are read from build/EXP-0073/files. For each request, the clips that fit best
within half a second: score from 0 to 1, file, key, and frames after the request.
"""

import struct
import sys
from pathlib import Path

import numpy as np

FILES = Path("build/EXP-0073/files")
RATE, FRAME = 48000, 48000 / 59.8


def clips(name: str) -> list[tuple[int, np.ndarray]]:
    """Each clip's key, and its first 3,000 samples at the recording's rate."""
    data, found = (FILES / name).read_bytes(), []
    voice = struct.unpack_from(">H", data, 8)[0]
    for i in range(data[voice + 2] + 1):
        layer = data[voice + 4 + 32 * i :]
        start = struct.unpack_from(">I", layer, 2)[0] & 0xFFFFF
        size = min(3000, struct.unpack_from(">H", layer, 8)[0])
        samples = np.frombuffer(data[start : start + size], "i1").astype(float)
        rate = 44100 * 2 ** ((layer[0] - layer[25] + layer[26] / 256) / 12)
        places = np.arange(int(size * RATE / rate)) * rate / RATE
        wave = np.interp(places, np.arange(size), samples)
        found.append((layer[0], wave - wave.mean()))
    return found


def score(sound: np.ndarray, wave: np.ndarray) -> tuple[float, int]:
    fit = np.correlate(sound, wave, "valid")
    power = np.concatenate([[0], np.cumsum(sound * sound)])
    fit /= np.sqrt((power[len(wave) :] - power[: len(fit)]) * (wave @ wave)) + 1
    return float(fit.max()), int(fit.argmax())


def main() -> None:
    raw = Path(sys.argv[1]).read_bytes()
    raw = raw[raw.index(b"data") + 8 :]
    sound = np.frombuffer(raw[: len(raw) // 4 * 4], "<i2").reshape(-1, 2).mean(1)
    lines = [line.split() for line in Path(sys.argv[2]).read_text().splitlines()]
    known = {(name, key): wave for name in sys.argv[3:] for key, wave in clips(name)}
    for frame, number in lines[:-1]:
        first = len(sound) - int((int(lines[-1][1]) - int(frame) + 8) * FRAME)
        best = []
        for (name, key), wave in known.items():
            part = sound[first : first + len(wave) + 30 * int(FRAME)]
            if len(part) > len(wave):
                value, at = score(part, wave)
                best.append((round(value, 2), name, key, int(at / FRAME) - 8))
        print(frame, number, sorted(best, reverse=True)[:4])


if __name__ == "__main__":
    main()
