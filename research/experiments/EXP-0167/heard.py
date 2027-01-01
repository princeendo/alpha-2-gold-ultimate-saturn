"""Which name was called, and how loud, in a recording of the Versus list (LIN-018).

usage: heard.py RECORDING.wav TOTAL-FRAME AVSP_ZIP FRAME... (needs numpy)
For each call: the fit from 0 to 1 and the level of Linn's clip and of Chun-Li's.
"""

import struct
import sys
from importlib import import_module
from pathlib import Path

import numpy as np

sys.path.insert(0, ".")
at = import_module("research.experiments.EXP-0107.at")
sounds = import_module("research.experiments.EXP-0133.sounds")
FILES = Path("build/EXP-0073/files")


def wave(pcm: bytes, rate: float) -> np.ndarray:
    data = np.frombuffer(pcm, "i1").astype(float)
    places = np.arange(int(len(data) * at.RATE / rate)) * rate / at.RATE
    out = np.interp(places, np.arange(len(data)), data)
    return out - out.mean()


def chun_li() -> tuple[bytes, float]:
    """Sound 8: tone 1, key 40 of the list's common bank"""
    data = (FILES / "PLSEL.SET").read_bytes()
    voice = struct.unpack_from(">H", data, 10)[0]
    for i in range(data[voice + 2] + 1):
        layer = data[voice + 4 + 32 * i :]
        if layer[0] <= 0x40 <= layer[1]:
            start = struct.unpack_from(">I", layer, 2)[0] & 0xFFFFF
            size = struct.unpack_from(">H", layer, 8)[0]
            steps = 0x40 - layer[25] + layer[26] / 256
            return data[start : start + size], 44100 * 2 ** (steps / 12)
    raise ValueError("no such key")


def main() -> None:
    raw = Path(sys.argv[1]).read_bytes()
    raw = raw[raw.index(b"data") + 8 :]
    sound = np.frombuffer(raw[: len(raw) // 4 * 4], "<i2").reshape(-1, 2).mean(1)
    total = int(sys.argv[2])
    names = {
        "linn": wave(*sounds.clips(Path(sys.argv[3]))["win"]),
        "chun-li": wave(*chun_li()),
    }
    for frame in map(int, sys.argv[4:]):
        first = len(sound) - int((total - frame + 8) * at.FRAME)
        out = []
        for name, clip in names.items():
            part = sound[first : first + len(clip) + int(40 * at.FRAME)]
            fit, place = at.score(part, clip)
            heard = part[place : place + len(clip)]
            level = float(np.sqrt((heard * heard).mean()))
            delay = round(place / at.FRAME) - 8
            out.append(f"{name} fit {fit:.2f} at {delay:+} level {level:.0f}")
        print(frame, "; ".join(out))


if __name__ == "__main__":
    main()
