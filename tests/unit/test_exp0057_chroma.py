"""Synthetic check of the EXP-0057 (CAM-022) chroma matcher."""

from importlib import import_module

import numpy as np

chroma_match = import_module("research.experiments.EXP-0057.chroma_match")


def test_chroma_finds_a_transposed_phrase() -> None:
    rate = chroma_match.RATE
    t = np.arange(rate // 2) / rate
    notes = [261.63, 329.63, 392.0, 440.0, 349.23, 293.66]  # C E G A F D
    tune = np.concatenate([np.sin(2 * np.pi * f * t) for f in notes * 2])
    up_two = np.concatenate([np.sin(2 * np.pi * f * 2 ** (2 / 12) * t) for f in notes])
    target = chroma_match.chroma(tune)
    score, shift, _ = chroma_match.best(chroma_match.chroma(up_two), target)
    assert score > 0.9
    assert shift == 10  # rolling the query down two semitones matches the tune
