"""Synthetic checks for the EXP-0049 hook-space scan (CAM-016)."""

from importlib import import_module

hs = import_module("research.experiments.EXP-0049.hook_space")


def test_runs_of_fill_bytes() -> None:
    data = b"\x12\x34" + b"\xff" * 70 + b"\x00\x09" + b"\x00" * 64 + b"\x01"
    assert hs.runs(data, 64) == [(2, 72, 0xFF), (74, 138, 0x00)]


def test_runs_ignore_short_fills() -> None:
    assert hs.runs(b"\xff" * 63, 64) == []


def test_references_find_branches_and_literals_into_a_run() -> None:
    base = 0x06000000
    data = bytearray(b"\x00" * 0x100)
    data[0x00:0x02] = (0xA000 | 0x3E).to_bytes(2, "big")  # bra 0x06000080
    data[0x10:0x14] = (base + 0x90).to_bytes(4, "big")  # literal into the run
    data[0x20:0x22] = (0xA000 | 0x10).to_bytes(2, "big")  # bra 0x06000044: outside
    got = hs.references(bytes(data), base, 0x80, 0xA0)
    assert got == [
        ("branch", 0x06000000, 0x06000080),
        ("literal", 0x06000010, 0x06000090),
    ]
