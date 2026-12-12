"""Synthetic checks for the EXP-0033 loudness meter and Gen gain (BGM-003)."""

from importlib import import_module

import numpy as np
import pytest

loud = import_module("research.experiments.EXP-0033.loudness")
cue = import_module("research.experiments.EXP-0006.build_cue")


def sine(
    rate: int, seconds: float, freq: float = 997.0, amplitude: float = 1.0
) -> np.typing.NDArray[np.float64]:
    t = np.arange(round(rate * seconds)) / rate
    return amplitude * np.sin(2 * np.pi * freq * t)


def test_bs1770_reference_tone() -> None:
    # BS.1770-4: a 0 dBFS 997 Hz sine in one channel reads -3.01 LKFS.
    left = sine(48_000, 5)
    stereo = np.column_stack([left, np.zeros_like(left)])
    assert loud.integrated(stereo, 48_000) == pytest.approx(-3.01, abs=0.02)


def test_other_rates_resample_to_the_same_loudness() -> None:
    left = sine(32_000, 5, amplitude=0.5)
    stereo = np.column_stack([left, left])
    # -6.02 dB in each of two channels: -3.01 - 6.02 + 3.01.
    assert loud.integrated(stereo, 32_000) == pytest.approx(-6.02, abs=0.05)


def test_relative_gate_ignores_quiet_passages() -> None:
    loud_part = np.column_stack([sine(48_000, 4)] * 2)
    quiet = loud_part * 10 ** (-30 / 20)
    level = loud.integrated(np.concatenate([loud_part, quiet]), 48_000)
    # Ungated, the quiet half would lower the level by about 3 LU. Only the
    # three blocks that straddle the change pass the gate (about -0.17 LU).
    assert level == pytest.approx(loud.integrated(loud_part, 48_000) - 0.17, abs=0.05)


def test_gain_scales_and_refuses_clipping() -> None:
    part = np.array([[1000.0, -2000.0], [16000.0, -16000.0]])
    (scaled,) = cue.apply_gain([part], 20 * np.log10(2))
    assert np.allclose(scaled, part * 2)
    with pytest.raises(cue.Clipping, match="would clip 2 samples"):
        cue.apply_gain([part], 20 * np.log10(2.1))


def test_limiter_holds_the_ceiling_and_leaves_the_rest() -> None:
    part = np.full((4000, 2), 10000.0)
    part[1000, 0] = 40000.0  # one over, left channel
    (limited,) = cue.apply_gain([part], 0.0, limiter=True)
    assert np.abs(limited).max() <= cue.CEILING + 1e-6
    # Linked stereo: the right channel dips with the left.
    assert limited[1000, 1] < 10000.0
    # Gain reduction is confined to 2 * HOLD samples either side.
    reach = 2 * cue.HOLD
    assert np.array_equal(limited[: 1000 - reach], part[: 1000 - reach])
    assert np.array_equal(limited[1000 + reach + 1 :], part[1000 + reach + 1 :])
    # It rises and falls without a step.
    assert np.abs(np.diff(limited[:, 1])).max() < 600


def test_limiter_wraps_a_loop() -> None:
    part = np.full((2000, 2), 10000.0)
    part[3, :] = 40000.0  # an over right after the loop point
    (looped,) = cue.apply_gain([part], 0.0, limiter=True, loops=[True])
    (single,) = cue.apply_gain([part], 0.0, limiter=True, loops=[False])
    assert looped[-1, 0] < 10000.0  # the end of the loop already ducks
    assert single[-1, 0] == pytest.approx(10000.0)
    assert np.abs(looped).max() <= cue.CEILING + 1e-6


def test_limiter_is_a_no_op_without_overs() -> None:
    part = np.full((500, 2), 20000.0)
    (same,) = cue.apply_gain([part], 0.0, limiter=True)
    assert np.allclose(same, part)
