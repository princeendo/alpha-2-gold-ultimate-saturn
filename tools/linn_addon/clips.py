"""Linn's sounds: the arcade's clips at half the rate, and louder (LIN-007, LIN-023)."""

from __future__ import annotations

import math
from collections.abc import Mapping
from typing import NamedTuple

from tools.linn_addon import arcade

TAPS = 48


class Clip(NamedTuple):
    sample: int
    pitch: float = 1  # as the arcade plays it
    seconds: float = 9  # at most
    level: float = 27  # on average, about Chun-Li's


def signed(data: bytes) -> list[int]:
    return [b - 256 if b > 127 else b for b in data]


def level(data: bytes) -> float:
    return math.sqrt(sum(v * v for v in signed(data)) / len(data))


def louder(data: bytes, target: float) -> bytes:
    """Raise a clip to an average level, with its peaks rounded off"""
    gain = 1.0
    while True:
        wave = [round(127 * math.tanh(gain * v / 127)) for v in signed(data)]
        out = bytes(v & 0xFF for v in wave)
        if gain > 4 or level(out) >= target:
            return out
        gain += 0.05


def half(pcm: bytes) -> bytes:
    """Signed 8-bit sound at half the rate, without what is above the new limit"""
    middle = (TAPS - 1) / 2
    taps = []
    for i in range(TAPS):
        x = (i - middle) * 0.46
        window = 0.54 - 0.46 * math.cos(2 * math.pi * i / (TAPS - 1))
        taps.append((math.sin(math.pi * x) / (math.pi * x) if x else 1) * window)
    # Whole numbers, so that a tie is a tie on each system (EXP-0169).
    taps = [round(t * 2**24) for t in taps]
    scale = sum(taps)
    data = [*[0] * (TAPS // 2), *signed(pcm), *[0] * TAPS]
    out = bytearray()
    for at in range(0, len(pcm), 2):
        value = sum(t * data[at + i] for i, t in enumerate(taps)) / scale
        out.append(max(-128, min(127, round(value))) & 0xFF)
    return bytes(out)


def convert(
    rom: bytes, pcm: bytes, samples: Mapping[str, Clip]
) -> dict[str, tuple[bytes, float]]:
    """name: the sound and its rate. ``rom`` is ``avp.01``."""
    table = arcade.parse_sample_table(rom)
    out = {}
    for name, clip in samples.items():
        row = table[clip.sample]
        data = half(pcm[row.start : row.end])
        rate = arcade.RATE / 2 * clip.pitch
        limit = int(clip.seconds * rate)
        if len(data) > limit:
            fade = limit // 8
            wave = signed(data[:limit])
            for i in range(fade):
                wave[limit - fade + i] = round(wave[limit - fade + i] * (1 - i / fade))
            data = bytes(v & 0xFF for v in wave)
        out[name] = louder(data, clip.level), rate
    return out
