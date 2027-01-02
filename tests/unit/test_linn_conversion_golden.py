"""Linn's clips, pictures, colours and places are the same bytes on each system
(LIN-022, LIN-023, EXP-0169).

Made-up input only. ``math`` may differ in its last bit between systems, which shows
only in a value that is about to be rounded the other way.
"""

import builtins
import hashlib
import math
import random
import struct
from collections.abc import Callable
from importlib import import_module
from types import SimpleNamespace

import pytest

from tools.linn_addon import arcade, clips, pictures

sounds = import_module("research.experiments.EXP-0133.sounds")

GOLDEN = "bdb6314798caaa252042f976520826e9d6af45210eef45ab70037b10afa6b985"


def converted() -> str:
    made = random.Random(1)
    digest = hashlib.sha256()
    for i in range(64):
        loud = made.randint(4, 127)
        wave = [made.randint(-loud, loud) & 0xFF for _ in range(made.randint(500, 999))]
        # Steps and lone samples, as where a real clip starts: these give ties.
        wave[:200] = [(i - 32) & 0xFF] * 100 + [0] * 49 + [0xFF] + [0] * 50
        half = clips.half(bytes(wave))
        digest.update(half + clips.louder(half, made.choice((27, 36))))
        digest.update(bytes(sounds.tuning(0x3C + i % 16, made.uniform(9000, 30000))))
    for i in range(64):
        rows = [[made.randrange(16) for _ in range(48)] for _ in range(48)]
        ops = ("", "h", "v", "r", "d", "s3", "h,d", "r,d")[i % 8]
        corner = made.randint(-60, 0), made.randint(-90, 0)
        x, y, out = pictures.convert(*corner, rows, ops, body=i % 3 > 0)
        digest.update(f"{x} {y} {len(out)}".encode() + b"".join(map(bytes, out)))
    return digest.hexdigest()


def test_conversion_is_the_same_on_each_system() -> None:
    assert converted() == GOLDEN


@pytest.mark.parametrize("seed", range(4))
def test_a_last_bit_in_math_changes_nothing(
    monkeypatch: pytest.MonkeyPatch, seed: int
) -> None:
    other = random.Random(seed)

    def nudged(name: str) -> Callable[[float], float]:
        def call(value: float) -> float:
            result = getattr(math, name)(value)
            return math.nextafter(result, other.choice((-9, 9)))

        return call

    fake = {n: nudged(n) for n in ("sin", "cos", "tanh", "log2")}
    for module in (clips, sounds):
        monkeypatch.setattr(module, "math", SimpleNamespace(**{**vars(math), **fake}))
    assert converted() == GOLDEN


def test_no_loudness_step_is_near_a_tie(monkeypatch: pytest.MonkeyPatch) -> None:
    """All 256 samples at each gain, and the filter's weights"""
    close, seen = [], []

    def watched(value: float) -> int:
        seen.append(value)
        if 0 < abs(value % 1 - 0.5) < 1e-9:
            close.append(value)
        return builtins.round(value)

    monkeypatch.setattr(clips, "round", watched, raising=False)
    clips.louder(bytes(range(256)), 999)
    clips.half(bytes(2))
    assert len(seen) > 60 * 256
    assert close == []


ART = "fddd662912f9c95917dbccd641179178cb347693f1b144c2f6f43248fad05e2f"


def test_a_made_up_sets_pictures_are_the_same_on_each_system() -> None:
    """Each kind of edit, with its cells, places and colours"""
    made = random.Random(3)
    rom = bytearray(0x200000)
    rom[arcade.PALETTES : arcade.PALETTES + 1024] = made.randbytes(1024)
    frames = {}
    for at, palette, wide in ((0x1000, 3, 2), (0x1100, 12, 2), (0x1200, 15, 2)):
        frames[palette] = at
        # tag, budget, blocks, pad, where it is from her feet
        struct.pack_into(">4H2h", rom, at, 10, 0, 6 * wide, 0, 8 * wide, 87)
        for n in range(6 * wide):  # code, attributes, x, y
            x, y = n % wide, n // wide
            block = 0x10 * y + x, (n % 4) << 5 | palette, 16 * x, 16 * y
            struct.pack_into(">2H2h", rom, at + 12 + 8 * n, *block)
    gfx = bytearray(made.randbytes(128 * 0x100))
    for at in range(0, len(gfx), 12):  # clear runs, as pictures have
        gfx[at : at + 4] = b"\xff" * 4
    art = pictures.Art(bytes(rom), bytes(gfx))
    trail = f"+{frames[12]:X}/h@20,-40"
    for ops in ("", "b1", "b2", "h", "v", "r", "d", "s3", "h,d", trail):
        art.picture(frames[3], ops)
    for palette in (12, 15):
        art.picture(frames[palette], "h")
    rows = pictures.colours(bytes(rom))
    digest = hashlib.sha256(rows + pictures.dimmed(rows))
    for data in art.parts("made").values():
        digest.update(len(data).to_bytes(4, "big") + data)
    assert digest.hexdigest() == ART
