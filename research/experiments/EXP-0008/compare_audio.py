"""Compare two Rose replays after removing each same-state control mix."""

import argparse
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import correlate


def residual(action: Path, control: Path) -> tuple[int, np.ndarray]:
    rate, played = wavfile.read(action)
    control_rate, baseline = wavfile.read(control)
    if rate != control_rate or played.shape[1:] != (2,) or baseline.shape[1:] != (2,):
        raise ValueError("expected stereo captures with the same sample rate")
    length = min(len(played), len(baseline))
    if length < round(9.2 * rate):
        raise ValueError("capture ends before the second shot")
    difference = played[:length].astype(np.float64) - baseline[:length]
    for start, stop in ((4.25, 4.40), (6.60, 6.75), (7.50, 7.65)):
        if np.any(difference[round(start * rate) : round(stop * rate)]):
            raise ValueError(
                f"control did not cancel exactly at {start:.2f}s: {action}"
            )
    return rate, difference


def best_match(reference: np.ndarray, search: np.ndarray) -> tuple[int, float]:
    scores = correlate(search, reference, mode="valid")
    norm = np.sqrt(
        np.sum(reference**2)
        * correlate(search**2, np.ones(len(reference)), mode="valid")
    )
    scores = np.divide(scores, norm, out=np.zeros_like(scores), where=norm > 0)
    peak = int(scores.argmax())
    return peak, float(scores[peak])


def compare(
    left: np.ndarray, right: np.ndarray, rate: int, channel: int, start: float
) -> None:
    first = round(start * rate)
    count = round(0.86 * rate)
    radius = round(0.10 * rate)
    ref = left[first : first + count]
    search = right[first - radius : first + count + radius]
    peak, score = best_match(ref[:, channel], search[:, channel])
    aligned = search[peak : peak + count]
    reference_rms = np.sqrt(np.mean(ref**2, axis=0))
    aligned_rms = np.sqrt(np.mean(aligned**2, axis=0))
    gain = 20 * np.log10(aligned_rms[channel] / reference_rms[channel])
    print(
        f"{start:.2f}s  lag={peak - radius:+d} samples  correlation={score:.4f}"
        f"  near-channel gain={gain:+.2f} dB"
    )
    print(
        f"  mirror RMS L/R={reference_rms[0]:.1f}/{reference_rms[1]:.1f}"
        f"  mixed RMS L/R={aligned_rms[0]:.1f}/{aligned_rms[1]:.1f}"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("side", type=int, choices=(1, 2))
    parser.add_argument("mirror", type=Path)
    parser.add_argument("mirror_control", type=Path)
    parser.add_argument("mixed", type=Path)
    parser.add_argument("mixed_control", type=Path)
    args = parser.parse_args()
    rate, mirror = residual(args.mirror, args.mirror_control)
    mixed_rate, mixed = residual(args.mixed, args.mixed_control)
    if rate != mixed_rate:
        raise ValueError("expected the same rate across matchup replays")
    for start in (4.70, 8.20):
        compare(mirror, mixed, rate, args.side - 1, start)


if __name__ == "__main__":
    main()
