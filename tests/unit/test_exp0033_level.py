"""Synthetic checks for the EXP-0033 loudness meter and Gen gain (BGM-003)."""

from importlib import import_module

import numpy as np
import pytest

loud = import_module("research.experiments.EXP-0033.loudness")
cue = import_module("research.experiments.EXP-0006.build_cue")


def sine(rate, seconds, freq=997.0, amplitude=1.0):
    t = np.arange(round(rate * seconds)) / rate
    return amplitude * np.sin(2 * np.pi * freq * t)


def test_bs1770_reference_tone():
    # BS.1770-4: a 0 dBFS 997 Hz sine in one channel reads -3.01 LKFS.
    left = sine(48_000, 5)
    stereo = np.column_stack([left, np.zeros_like(left)])
    assert loud.integrated(stereo, 48_000) == pytest.approx(-3.01, abs=0.02)


def test_other_rates_resample_to_the_same_loudness():
    left = sine(32_000, 5, amplitude=0.5)
    stereo = np.column_stack([left, left])
    # -6.02 dB in each of two channels: -3.01 - 6.02 + 3.01.
    assert loud.integrated(stereo, 32_000) == pytest.approx(-6.02, abs=0.05)


def test_relative_gate_ignores_quiet_passages():
    loud_part = np.column_stack([sine(48_000, 4)] * 2)
    quiet = loud_part * 10 ** (-30 / 20)
    level = loud.integrated(np.concatenate([loud_part, quiet]), 48_000)
    # Ungated, the quiet half would lower the level by about 3 LU. Only the
    # three blocks that straddle the change pass the gate (about -0.17 LU).
    assert level == pytest.approx(loud.integrated(loud_part, 48_000) - 0.17, abs=0.05)


def test_gain_scales_and_refuses_clipping():
    part = np.array([[1000.0, -2000.0], [16000.0, -16000.0]])
    (scaled,) = cue.apply_gain([part], 20 * np.log10(2))
    assert np.allclose(scaled, part * 2)
    with pytest.raises(cue.Clipping, match="would clip 2 samples"):
        cue.apply_gain([part], 20 * np.log10(2.1))
