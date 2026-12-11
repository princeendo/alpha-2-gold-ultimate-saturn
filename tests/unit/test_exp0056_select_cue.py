"""Synthetic checks for the CAM-018 select-screen cue records (EXP-0056)."""

import struct
from importlib import import_module
from itertools import pairwise
from pathlib import Path

import pytest

NWD = Path(__file__).resolve().parents[3] / "night_warriors_deluxe/tools/sh2/asm.py"
if not NWD.exists():
    pytest.skip("needs the NWD assembler", allow_module_level=True)
cue = import_module("research.experiments.EXP-0056.select_cue")


def test_type4_flips_move_to_the_type6_field() -> None:
    # Type 4 reads flips from cell bits 14-15, type 6 from field bits 5-6.
    assert cue.type6_cell(0x4791) == (0x0791, 0x20)
    assert cue.type6_cell(0xC791) == (0x0791, 0x60)
    assert cue.type6_cell(0x0AF3) == (0x0AF3, 0)
    assert cue.type6_cell(0x19CF) == (0x19CF, cue.SPRITE_BERET_FIELD)


def test_type6_merges_runs_of_one_field() -> None:
    cells = [(0x10, 0), (0x11, 0), (0x12, 0x1E), (0x13, 0x1E), (0x14, 0)]
    record = cue.type6(cells, 0x0607E6B4)
    assert struct.unpack_from(">HHI", record) == (5, 6, 0x0607E6B4)
    runs = [struct.unpack_from(">3H", record, 8 + 6 * i) for i in range(3)]
    assert runs == [(0x10, 0, 1), (0x12, 0x1E, 1), (0x14, 0, 0)]
    assert len(record) == 8 + 6 * 3


def test_read_record_round_trips_a_type6_record() -> None:
    cells = [(0x20, 0), (0x21, 0x40), (0x30, 0x1E)]
    data = bytearray(64)
    record = cue.type6(cells, 0x0607D412)
    data[8 : 8 + len(record)] = record
    assert cue.read_record(bytes(data), cue.BASE + 8) == (6, 0x0607D412, cells)


def test_place_keeps_blobs_even_and_apart() -> None:
    blobs = {"a": b"\1" * 10, "b": b"\2" * 6, "c": b"\3" * 3}
    at = cue.place([(0x0607D000, 12), (0x0607E000, 12)], blobs)
    assert all(address % 2 == 0 for address in at.values())
    spans = sorted((at[name], at[name] + len(blob)) for name, blob in blobs.items())
    assert all(end <= start for (_, end), (start, _) in pairwise(spans))
    with pytest.raises(ValueError):
        cue.place([(0x0607D000, 8)], {"big": b"\0" * 10})


def test_fill_desc_lists_copies_then_writes() -> None:
    desc = cue.fill_desc(cue.SPRITE_FILL)
    copies, ops = cue.SPRITE_FILL
    assert struct.unpack_from(">H", desc)[0] == len(copies)
    first = struct.unpack_from(">4H", desc, 2)
    assert first == (0x60 * 32, 0x61 * 32, 0x30 * 32, 0x31 * 32)
    at = 2 + 8 * len(copies)
    assert struct.unpack_from(">H", desc, at)[0] == len(ops)
    p1, p2, words = struct.unpack_from(">3H", desc, at + 2)
    assert (p1, p2, words) == (0x30 * 32 + 16, 0x31 * 32 + 16, len(cue.SUIT))
    assert struct.unpack_from(">5H", desc, at + 8) == cue.SUIT
