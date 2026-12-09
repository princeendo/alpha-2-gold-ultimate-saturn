"""Synthetic checks for CAM-014 palette.py (EXP-0047 Part 3)."""

import struct
from importlib import import_module

pal = import_module("research.experiments.EXP-0047.palette")


def test_rgb555_round_trip() -> None:
    for level in range(32):
        for rgb in ((level, 0, 0), (0, level, 0), (0, 0, level), (level, level, level)):
            word = pal.word555(rgb)
            assert pal.rgb555(word) == rgb
    # Blue is in the high bits: 0x8000 | B << 10 | G << 5 | R.
    assert pal.word555((1, 2, 3)) == 0x8000 | 3 << 10 | 2 << 5 | 1
    assert pal.rgb555(0xFC00) == (0, 0, 31)


def test_word555_sets_bit_15() -> None:
    for rgb in ((0, 0, 0), (31, 31, 31), (5, 17, 9)):
        assert pal.word555(rgb) & 0x8000


def test_recolour_changes_only_mapped_indices() -> None:
    words = [0x8000 + i for i in range(16)]
    block = struct.pack(">16H", *words)
    new = pal.recolour(block, {3: 0x83E0, 9: 0x8010})
    assert len(new) == len(block)
    out = struct.unpack(">16H", new)
    for index in range(16):
        expected = {3: 0x83E0, 9: 0x8010}.get(index, words[index])
        assert out[index] == expected
    assert block == struct.pack(">16H", *words)  # Input left unchanged.
