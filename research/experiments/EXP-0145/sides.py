"""Which side of a recorded fight each channel of the arcade recording is on.

usage: sides.py CAPTURE.wav ARCADE.wav {gen,cammy}

Takes the second of the arcade theme whose sides differ most, among those heard, and
prints how well each side of the capture fits each channel of the arcade recording.
"""

import sys
from importlib import import_module
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io import wavfile

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
find = import_module("research.experiments.EXP-0058.find_streams")
CUES = {
    "gen": import_module("research.experiments.EXP-0006.build_cue").GEN,
    "cammy": import_module("research.experiments.EXP-0058.cammy_cue").CUE,
}
RATE, HEARD = 48000, 25  # the captures hold more than 25 s of each theme


def main() -> None:
    _, capture = wavfile.read(sys.argv[1])
    _, arcade = wavfile.read(sys.argv[2])
    onset = CUES[sys.argv[3]][1]
    seconds = arcade[onset:][: HEARD * RATE].astype(float).reshape(HEARD, RATE, 2)
    alike = [np.corrcoef(second.T)[0, 1] for second in seconds]
    t = int(np.argmin(alike))
    low = find.mono8k(capture, RATE)
    low = low + np.random.default_rng(0).normal(0, 20, len(low))
    at, fit = find.best_two(low, find.mono8k(seconds[t], RATE))[0]
    print(
        f"second {t}, its sides alike {alike[t]:.3f}; heard at {at:.3f} fit {fit:.3f}"
    )
    heard = capture[int((at - 0.1) * RATE) :][: RATE * 6 // 5].astype(float)
    for i, side in enumerate(("left", "right")):
        energy = signal.fftconvolve(heard[:, i] ** 2, np.ones(RATE), "valid")
        fits = []
        for j in range(2):
            source = seconds[t][:, j]
            match = signal.fftconvolve(heard[:, i], source[::-1], "valid")
            fits.append((match / np.sqrt(energy * (source @ source))).max())
        print(f"{side}: arcade left {fits[0]:.3f}, arcade right {fits[1]:.3f}")


if __name__ == "__main__":
    main()
