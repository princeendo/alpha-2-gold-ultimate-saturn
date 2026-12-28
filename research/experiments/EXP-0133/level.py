"""Where a tune plays in a recorded fight, how loud, and on which sides.

usage: level.py CAPTURE.wav FOLDER INTRO BODY    e.g. level.py l5.wav files S3F0 S3F1

For excerpts of the body every 8 s: when it was heard, the time its pass began (the
same in a pass without a break), the fit at 8 kHz, and the game's gain, K-weighted.
Then how well each side of the capture fits each channel of the file.
"""

import sys
from importlib import import_module
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io import wavfile

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
loud = import_module("research.experiments.EXP-0033.loudness")
find = import_module("research.experiments.EXP-0058.find_streams")
RATE, DISC, LOW, SPAN = 48000, 32000, find.RATE, 5


def power(sound: np.ndarray) -> float:
    for stage in (loud.SHELF, loud.HIGHPASS):
        sound = signal.lfilter(*stage, sound, axis=0)
    return float((sound[RATE // 10 :] ** 2).sum(1).mean())


def main() -> None:
    _, capture = wavfile.read(sys.argv[1])
    peak = np.abs(capture.astype(int)).max()
    print(f"{len(capture) / RATE:.1f} s, peak {peak} (the limit is 32767)")
    low = find.mono8k(capture, RATE)
    # A little noise, or silence would fit anything.
    low = low + np.random.default_rng(0).normal(0, 20, len(low))
    intro, body = (
        find.read_mus(Path(sys.argv[2]) / f"{name}.MUS") for name in sys.argv[3:5]
    )
    level = loud.integrated(body / 32768, DISC)
    print(
        f"intro {len(intro) / DISC:.3f} s, body {len(body) / DISC:.3f} s, {level:.2f}"
    )
    at, fit = find.best_two(low, find.mono8k(intro, DISC)[: SPAN * LOW])[0]
    print(f"intro at {at:.3f} fit {fit:.3f}")
    body = loud.to_rate(body, DISC)
    small, best = find.mono8k(body, RATE), (0.0, 0.0, 0)
    for t in range(1, len(body) // RATE - SPAN, 8):
        for at, fit in find.best_two(low, small[t * LOW : (t + SPAN) * LOW]):
            if fit > 0.5:
                heard = capture[int(at * RATE) :][: SPAN * RATE]
                gain = power(heard) / power(body[t * RATE :][: SPAN * RATE])
                gain = 10 * np.log10(gain)
                place = f"{t:4} at {at:.3f} from {at - t:.3f}"
                print(f"{place} fit {fit:.3f} {gain:+.2f} dB")
                best = max(best, (fit, at, t))
    _, at, t = best
    file = body[t * RATE :][:RATE]
    heard = capture[int((at - 0.1) * RATE) :][: RATE * 6 // 5].astype(float)
    for i, side in enumerate(("left", "right")):
        window = np.ones(len(file))
        energy = signal.fftconvolve(heard[:, i] ** 2, window, "valid")
        for j in range(2):
            match = signal.fftconvolve(heard[:, i], file[::-1, j], "valid")
            fit = (match / np.sqrt(energy * (file[:, j] @ file[:, j]))).max()
            print(f"{side} and channel {j}: {fit:.3f}")


if __name__ == "__main__":
    main()
