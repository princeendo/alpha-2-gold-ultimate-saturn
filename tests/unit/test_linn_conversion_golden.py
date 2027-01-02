"""Linn's clips and pictures are the same bytes on each system (LIN-022, EXP-0169).

Made-up input only. ``math`` may differ in its last bit between systems, which shows
only in a value that is about to be rounded the other way.
"""

import builtins
import hashlib
import math
import random
from importlib import import_module
from types import SimpleNamespace

import pytest

sounds = import_module("research.experiments.EXP-0133.sounds")
option_a2 = import_module("research.experiments.EXP-0127.option_a2")

GOLDEN = "bdb6314798caaa252042f976520826e9d6af45210eef45ab70037b10afa6b985"


def converted() -> str:
    made = random.Random(1)
    digest = hashlib.sha256()
    for i in range(64):
        loud = made.randint(4, 127)
        wave = [made.randint(-loud, loud) & 0xFF for _ in range(made.randint(500, 999))]
        # Steps and lone samples, as where a real clip starts: these give ties.
        wave[:200] = [(i - 32) & 0xFF] * 100 + [0] * 49 + [0xFF] + [0] * 50
        half = sounds.half(bytes(wave))
        digest.update(half + sounds.louder(half, made.choice((27, 36))))
        digest.update(bytes(sounds.tuning(0x3C + i % 16, made.uniform(9000, 30000))))
    for i in range(64):
        rows = [[made.randrange(16) for _ in range(48)] for _ in range(48)]
        ops = ("", "h", "v", "r", "d", "s3", "h,d", "r,d")[i % 8]
        corner = made.randint(-60, 0), made.randint(-90, 0)
        x, y, out = option_a2.convert(*corner, rows, ops, body=i % 3 > 0)
        digest.update(f"{x} {y} {len(out)}".encode() + b"".join(map(bytes, out)))
    return digest.hexdigest()


def test_conversion_is_the_same_on_each_system() -> None:
    assert converted() == GOLDEN


@pytest.mark.parametrize("seed", range(4))
def test_a_last_bit_in_math_changes_nothing(
    monkeypatch: pytest.MonkeyPatch, seed: int
) -> None:
    other = random.Random(seed)

    def nudged(name: str):
        def call(value: float) -> float:
            result = getattr(math, name)(value)
            return math.nextafter(result, other.choice((-9, 9)))

        return call

    fake = {n: nudged(n) for n in ("sin", "cos", "tanh", "log2")}
    monkeypatch.setattr(sounds, "math", SimpleNamespace(**{**vars(math), **fake}))
    assert converted() == GOLDEN


def test_no_loudness_step_is_near_a_tie(monkeypatch: pytest.MonkeyPatch) -> None:
    """All 256 samples at each gain, and the filter's weights"""
    close, seen = [], []

    def watched(value: float) -> int:
        seen.append(value)
        if 0 < abs(value % 1 - 0.5) < 1e-9:
            close.append(value)
        return builtins.round(value)

    monkeypatch.setattr(sounds, "round", watched, raising=False)
    sounds.louder(bytes(range(256)), 999)
    sounds.half(bytes(2))
    assert len(seen) > 60 * 256
    assert close == []
