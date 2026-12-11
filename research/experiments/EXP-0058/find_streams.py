"""Find excerpts of disc music streams in a Mednafen capture (CAM-023).

usage: find_streams.py CAPTURE FILES-DIR NAME@SECONDS...

Each NAME@SECONDS takes 5 s of that MUS file (FILES-DIR/NAME.MUS) from
SECONDS on and prints its two best non-overlapping matches in the capture:
capture time and normalised cross-correlation at 8 kHz (mono). A body
excerpt heard twice, one loop apart, shows the loop.
"""

import sys
from importlib import import_module
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io import wavfile

read_mus = import_module("research.experiments.EXP-0057.match_cues").read_mus
RATE, SPAN = 8000, 5.0


def mono8k(audio: np.ndarray, rate: int) -> np.ndarray:
    mono = np.asarray(audio, dtype=np.float64).mean(axis=1)
    return signal.resample_poly(mono, RATE, rate)


def best_two(capture: np.ndarray, excerpt: np.ndarray) -> list[tuple[float, float]]:
    width = len(excerpt)
    score = signal.fftconvolve(capture, excerpt[::-1], "valid")
    energy = signal.fftconvolve(capture**2, np.ones(width), "valid")
    score /= np.sqrt(np.maximum(energy, 1e-9)) * np.linalg.norm(excerpt)
    hits = []
    for index in np.argsort(score)[::-1]:
        if all(abs(index - other) > width for other, _ in hits):
            hits.append((int(index), float(score[index])))
        if len(hits) == 2:
            break
    return [(index / RATE, value) for index, value in hits]


def main() -> None:
    if len(sys.argv) < 4:
        sys.exit(__doc__.split("\n\n")[1])
    rate, audio = wavfile.read(sys.argv[1])
    capture = mono8k(audio, rate)
    for item in sys.argv[3:]:
        name, start = item.split("@")
        pcm = mono8k(read_mus(Path(sys.argv[2]) / f"{name}.MUS"), 32000)
        excerpt = pcm[int(float(start) * RATE) : int((float(start) + SPAN) * RATE)]
        found = "  ".join(f"{t:8.3f} s {v:.3f}" for t, v in best_two(capture, excerpt))
        print(f"{item:12} {found}")


if __name__ == "__main__":
    main()
