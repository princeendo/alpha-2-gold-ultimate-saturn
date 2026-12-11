"""Find what the fix adds to a press recording (CAM-024).

usage: onsets.py STOCK.LOG STOCK.WAV FIX.LOG FIX.WAV

Both recordings are press_sounds.py runs from the same checkpoint, so they
play the same music and the same press sounds except where the fix adds one.
The fix recording is shifted to the stock one by cross-correlation over the
first 4 s (before any press). The script prints the RMS of the difference
and of the stock signal for each press window, 0.5 s from the fix run's
request frame (frame counter and recording both start at boot). Where both
runs play the same thing, the difference stays near zero.
"""

import re
import sys
import wave

import numpy as np

FPS, WINDOW, LEAD = 59.94, 0.5, 4.0


def read(path: str) -> tuple[np.ndarray, int]:
    with wave.open(path) as w:
        rate, chans = w.getframerate(), w.getnchannels()
        pcm = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float)
    return pcm.reshape(-1, chans).mean(axis=1), rate


def frames(log: str) -> list[int]:
    with open(log) as lines:
        return [
            int(re.search(r"'(\d+):", line).group(1))
            for line in lines
            if line.startswith("press ") and not line.startswith("press 0 ")
        ]


def main() -> None:
    stock, rate = read(sys.argv[2])
    fix, _ = read(sys.argv[4])
    marks = frames(sys.argv[3])
    lead = int(LEAD * rate)
    a, b = stock[lead : 2 * lead], fix[: 3 * lead]
    corr = np.correlate(b, a, "valid")
    shift = int(np.argmax(corr)) - lead  # fix[i + shift] lines up with stock[i]
    # diff[i] = fix[i + shift] - stock[i], zero where either is missing
    lo, hi = max(0, -shift), min(len(stock), len(fix) - shift)
    diff = np.zeros(len(stock))
    diff[lo:hi] = fix[lo + shift : hi + shift] - stock[lo:hi]
    print(f"shift {shift} samples ({shift / rate * FPS:+.2f} frames)")
    print(f"lead-in difference RMS {np.sqrt(np.mean(diff[lo:lead] ** 2)):.1f}")
    win = int(WINDOW * rate)
    for i, f in enumerate(marks):
        at = int(f / FPS * rate) - shift
        d = np.sqrt(np.mean(diff[at : at + win] ** 2))
        s = np.sqrt(np.mean(stock[at : at + win] ** 2))
        print(f"press {i + 1:2d} frame {f:5d} difference {d:8.1f} stock {s:8.1f}")


if __name__ == "__main__":
    main()
