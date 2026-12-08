"""Synthetic checks of the EXP-0042 (CAM-008) demo data builder."""

import struct
from importlib import import_module

import pytest

data = import_module("research.experiments.EXP-0042.demo_data")
constants = import_module("research.experiments.EXP-0042.constants")

# The supplied Bison exchange (docs/cammy_arcade_scripts.md), one per turn.
SUPPLIED = (
    "Impressive!  Most impressive!! "
    "But it's just too annoying to see a mere copy of myself.",
    "A copy?!  Am I...  A copy... of Master Bison...?!",
    "That's right.  We have the same DNA.  You're only a copy of me.",
    "!!",
    "But, you are a worthless defect!  And now I will break you!",
)

SAMPLE = data.Layout(
    count=11,
    runs=((1, 0, 5), (7, 1, 4)),
    first=(16, 0, 2),
    rows=((-48, 3), (-48, 3)),
)
ADDRESS = 0x06070000


def u32(blob: bytes, offset: int) -> int:
    return struct.unpack_from(">I", blob, offset)[0]


def string_at(blob: bytes, address: int) -> str:
    at = address - ADDRESS
    return blob[at : blob.index(b"\0", at)].decode("ascii")


def test_turns_keep_the_supplied_wording() -> None:
    assert len(data.TURNS) == len(SUPPLIED)
    for (_, lines), text in zip(data.TURNS, SUPPLIED, strict=True):
        assert " ".join(lines).split() == text.split()
        assert len(lines) <= 3
        assert all(len(line) <= 32 for line in lines)
    assert tuple(speaker for speaker, _ in data.TURNS) == (1, 0, 1, 0, 1)
    assert data.SPEAKERS == bytes.fromhex("0100010001FF") == constants.SPEAKERS


def test_blob_layout() -> None:
    d = data.demo_data(ADDRESS, SAMPLE)
    blob = d.blob
    assert d.records == ADDRESS
    assert d.speakers == ADDRESS + 0x14
    assert blob[0x14:0x1C] == bytes.fromhex("0100010001FF0000")
    assert blob[0x1C:0x20] == bytes(4)
    blank = ADDRESS + 0x1C
    for k, (_, lines) in enumerate(data.TURNS):
        record = u32(blob, 4 * k)
        assert record == ADDRESS + 0x20 + 20 * k
        at = record - ADDRESS
        assert blob[at] == len(lines)
        assert blob[at + 1 : at + 8] == bytes(7)
        pointers = [u32(blob, at + 8 + 4 * j) for j in range(3)]
        for j, pointer in enumerate(pointers):
            if j < len(lines):
                assert string_at(blob, pointer) == lines[j]
                assert pointer % 4 == 0
            else:
                assert pointer == blank
    assert [blob[0x20 + 20 * k] for k in range(5)] == [3, 2, 2, 1, 2]
    assert d.layout % 4 == 0
    assert data.decode_layout(blob, ADDRESS, d.layout) == SAMPLE
    assert len(blob) <= 0x1000


def test_layout_round_trip() -> None:
    a = 0x06070400
    encoded = data.encode_layout(SAMPLE, a)
    assert data.decode_layout(encoded, a, a) == SAMPLE
    assert u32(encoded, 4) == a + 8 + 6 * len(SAMPLE.runs) + 2
    assert encoded[:4] == bytes.fromhex("000B0006")


def test_decode_stock_style_record() -> None:
    # Bison's stock entry shape, placement stored away from the header.
    base = 0x06072110
    memory = bytearray(0x200)
    memory[0:0x28] = bytes.fromhex(
        "001d 0006 06072294 0001 0001 0008 000a 0000 0009"
        "0014 0002 0001 0016 0000 0002 0019 0002 0004 ffff"
    )
    memory[0x184 : 0x184 + 26] = bytes.fromhex("0010 0000 0003" + " ffc0 0404" * 5)
    layout = data.decode_layout(bytes(memory), base, base)
    assert layout.count == 29
    assert layout.runs[0] == (1, 1, 8)
    assert layout.first == (16, 0, 3)
    assert layout.rows == ((-64, 4),) * 5


def test_limits() -> None:
    long_line = ((1, ("x" * 33,)),)
    with pytest.raises(ValueError):
        data.demo_data(ADDRESS, SAMPLE, long_line)
    four_lines = ((0, ("a", "b", "c", "d")),)
    with pytest.raises(ValueError):
        data.demo_data(ADDRESS, SAMPLE, four_lines)
    huge = tuple((0, ("y" * 32,) * 3) for _ in range(40))
    with pytest.raises(ValueError):
        data.demo_data(ADDRESS, SAMPLE, huge)
