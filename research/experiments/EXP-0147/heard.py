"""Where a stretch of a .MUS file is heard in a recording, a side at a time:
heard.py CAPTURE.wav FILE.MUS [SECOND ...]"""

import sys
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io import wavfile

RATE, SPAN = 8000, 3

rate, capture = wavfile.read(sys.argv[1])
capture = signal.resample_poly(capture.astype(np.float32), 1, rate // RATE, axis=0)
blocks = np.frombuffer(Path(sys.argv[2]).read_bytes(), ">i2").reshape(-1, 2, 2048)
stereo = blocks.transpose(0, 2, 1).reshape(-1, 2)[:, ::-1]  # the right side is first
tune = signal.resample_poly(stereo.astype(np.float32), 1, 32_000 // RATE, axis=0)


def fits(sound: np.ndarray, part: np.ndarray) -> np.ndarray:
    power = signal.fftconvolve(sound**2, np.ones(len(part)), "valid")
    scale = np.sqrt(
        np.maximum(power, 100 * len(part)) * np.sum(part**2) + 1
    )  # not of silence
    return signal.fftconvolve(sound, part[::-1], "valid") / scale


for second in map(int, sys.argv[3:]):
    part = tune[second * RATE : (second + SPAN) * RATE]
    left, right = (fits(capture[:, side], part[:, side]) for side in (0, 1))
    at = int((left + right).argmax())
    here = capture[at : at + len(part)]
    crossed = float(np.mean([fits(here[:, s], part[:, 1 - s])[0] for s in (0, 1)]))
    level = 20 * np.log10(np.std(here) / max(np.std(part), 1))
    print(
        f"{second:3d} at {at / RATE:8.2f} fit {left[at]:.3f} {right[at]:.3f} "
        f"crossed {crossed:.3f} level {level:+.2f} dB"
    )
