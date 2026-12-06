"""ITU-R BS.1770-4 loudness, RMS and peak levels for stereo PCM.

Samples are floats in full-scale units (int16 / 32768). Loudness uses the
published 48 kHz K-weighting coefficients, so other rates are resampled to
48 kHz first. Integrated loudness gates 400 ms blocks (75 % overlap) at
-70 LKFS absolute and -10 LU relative.
"""

import math

import numpy as np
from scipy import signal

RATE = 48_000
SHELF = (
    [1.53512485958697, -2.69169618940638, 1.19839281085285],
    [1.0, -1.69065929318241, 0.73248077421585],
)
HIGHPASS = ([1.0, -2.0, 1.0], [1.0, -1.99004745483398, 0.99007225036621])


def to_rate(samples: np.ndarray, rate: int, target: int = RATE) -> np.ndarray:
    if rate == target:
        return np.asarray(samples, dtype=np.float64)
    divisor = math.gcd(rate, target)
    return signal.resample_poly(samples, target // divisor, rate // divisor, axis=0)


def block_powers(samples: np.ndarray, rate: int) -> np.ndarray:
    """Mean K-weighted power (summed over channels) of each gating block."""
    audio = to_rate(samples, rate)
    weighted = signal.lfilter(*SHELF, audio, axis=0)
    weighted = signal.lfilter(*HIGHPASS, weighted, axis=0)
    squares = np.r_[0.0, np.cumsum((weighted**2).sum(axis=1))]
    size, step = RATE * 4 // 10, RATE // 10
    starts = np.arange(0, len(weighted) - size + 1, step)
    if not len(starts):
        raise ValueError("need at least 400 ms of audio")
    return (squares[starts + size] - squares[starts]) / size


def lkfs(power: float) -> float:
    return -0.691 + 10 * math.log10(power) if power > 0 else -math.inf


def integrated(samples: np.ndarray, rate: int) -> float:
    powers = block_powers(samples, rate)
    powers = powers[powers > 10 ** ((-70 + 0.691) / 10)]
    if not len(powers):
        return -math.inf
    gate = lkfs(powers.mean()) - 10
    return lkfs(powers[powers > 10 ** ((gate + 0.691) / 10)].mean())


def rms_db(samples: np.ndarray) -> float:
    return 10 * math.log10(np.mean(np.asarray(samples, dtype=np.float64) ** 2))


def peak_db(samples: np.ndarray) -> float:
    return 20 * math.log10(np.abs(samples).max())


def true_peak_db(samples: np.ndarray, rate: int) -> float:
    """Peak of the signal oversampled to at least 192 kHz (BS.1770 Annex 2)."""
    factor = max(1, math.ceil(192_000 / rate))
    return peak_db(signal.resample_poly(samples, factor, 1, axis=0))
