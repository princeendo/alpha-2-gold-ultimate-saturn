"""Synthetic checks of the EXP-0044 (CAM-011) +0xE4 access scanner."""

from importlib import import_module

scan_e4 = import_module("research.experiments.EXP-0044.scan_e4")
BASE = scan_e4.BASE


def program(words: dict[int, int], size: int = 0x40) -> bytes:
    """A blank 0.BIN image with 16-bit words at BASE-relative offsets."""
    data = bytearray(size)
    for offset, value in words.items():
        data[offset : offset + 2] = value.to_bytes(2, "big")
    return bytes(data)


def test_word_literal_load_of_e4_is_found() -> None:
    # 0x00: mov.w @(disp=4,PC),r0 -> literal at 0x00 + 4 + 8 = 0x0C.
    data = program({0x00: 0x9004, 0x0C: 0x00E4})
    assert scan_e4.scan(data) == [(BASE, 0, BASE + 0x0C, 2, 0xE4)]


def test_long_literal_of_absolute_counter_is_found() -> None:
    # 0x02: mov.l @(disp=1,PC),r3 -> literal at ((0x02 + 4) & ~3) + 4 = 0x08.
    data = program({0x02: 0xD301, 0x08: 0x0604, 0x0A: 0xFA68})
    assert scan_e4.scan(data) == [(BASE + 2, 3, BASE + 0x08, 4, 0x0604FA68)]


def test_other_offset_needs_the_option() -> None:
    data = program({0x00: 0x9004, 0x0C: 0x00D3})
    assert scan_e4.scan(data) == []
    assert scan_e4.scan(data, 0xD3) == [(BASE, 0, BASE + 0x0C, 2, 0xD3)]
