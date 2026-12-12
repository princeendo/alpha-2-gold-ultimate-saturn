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
    return int(struct.unpack_from(">I", blob, offset)[0])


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


# The supplied Dhalsim exchange, one message per run of same-speaker turns.
SUPPLIED_DHALSIM = (
    "Target in range...  Master of Yoga: Dhalsim...  "
    "Standing by to measure his fighting data...  Commencing...",
    "Is she an assassin of Shadaloo?  Her aura is disturbing...  "
    "Her eyes...  They are not human.   They are just like... a machine.",
    "Your words...  Useless!  And now I will extract your fighting data from you!",
)


def test_dhalsim_turns_fit() -> None:
    turns = data.DHALSIM_TURNS
    assert bytes(speaker for speaker, _ in turns) == bytes.fromhex("0000010100")
    for _, lines in turns:
        assert 1 <= len(lines) <= 3
        assert all(len(line) <= 32 for line in lines)
    runs: list[tuple[str, list[str]]] = []
    for speaker, lines in turns:
        if runs and runs[-1][0] == speaker:
            runs[-1][1].extend(lines)
        else:
            runs.append((speaker, list(lines)))
    assert len(runs) == len(SUPPLIED_DHALSIM)
    for (_, lines), text in zip(runs, SUPPLIED_DHALSIM, strict=True):
        assert " ".join(" ".join(lines).split()) == " ".join(text.split())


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


BLOCK = data.CellBlock(
    op=0x1D00,
    cells=(0x0057, 0x0058, 0x0059, 0xC059, 0xC058, 0xC057),
    first=(0, 0, 2),
    rows=((-48, 16, 2),),
)


def test_block_round_trip() -> None:
    a = 0x06070200
    encoded = data.encode_block(BLOCK, a)
    assert data.decode_block(encoded, a, a) == BLOCK
    assert encoded[:4] == bytes.fromhex("00061D00")
    assert u32(encoded, 4) == a + 8 + 2 * len(BLOCK.cells)
    stream = encoded[8 + 2 * len(BLOCK.cells) :]
    assert stream == bytes.fromhex("0000 0000 0002 ffd0 0402")


def test_decode_stock_style_block() -> None:
    # Rose's shape: 88 cells, stream stored elsewhere with an unread 4th pair.
    base = 0x06071FF4
    memory = bytearray(0x200)
    cells = [0x0057] + [0x0058] * 20 + [0x0059] + [0x005B] * 44 + [0xC058] * 22
    memory[0:8] = bytes.fromhex("0058 1D00 06072100")
    memory[8 : 8 + 176] = struct.pack(">88H", *cells)
    memory[0x10C : 0x10C + 22] = bytes.fromhex("0000 0000 0015" + " feb0 0415" * 4)
    block = data.decode_block(bytes(memory), base, base)
    assert block.op == 0x1D00
    assert block.cells == tuple(cells)
    assert block.first == (0, 0, 21)
    assert block.rows == ((-336, 16, 21),) * 3


def test_blob_carries_second_record() -> None:
    plain = data.demo_data(ADDRESS, SAMPLE)
    d = data.demo_data(ADDRESS, SAMPLE, block=BLOCK)
    assert plain.second is None and plain.offset is None
    assert d.blob[: d.layout - ADDRESS] == plain.blob[: plain.layout - ADDRESS]
    assert data.decode_layout(d.blob, ADDRESS, d.layout) == SAMPLE
    main = len(data.encode_layout(SAMPLE, d.layout))
    assert d.second == d.layout + main + (-main % 4)
    assert d.offset == d.second - d.layout
    assert d.offset % 2 == 0 and -0x8000 <= d.offset < 0x8000
    assert data.decode_block(d.blob, ADDRESS, d.second) == BLOCK
    assert len(d.blob) % 4 == 0


def test_block_limits() -> None:
    wrong_count = data.CellBlock(0x1D00, BLOCK.cells[:5], BLOCK.first, BLOCK.rows)
    with pytest.raises(ValueError):
        data.encode_block(wrong_count, ADDRESS)
    long_row = data.CellBlock(0x1D00, (0,) * 66, (0, 0, 0), ((-16, 16, 64),))
    with pytest.raises(ValueError):
        data.encode_block(long_row, ADDRESS)
    wrong_mode = data.CellBlock(0x1D06, BLOCK.cells, BLOCK.first, BLOCK.rows)
    with pytest.raises(ValueError):
        data.encode_block(wrong_mode, ADDRESS)


FINAL = data.Layout(
    count=6,
    runs=((0x1C, 1, 2), (0x25, 0, 2)),
    first=(0, 0, 2),
    rows=((-48, 2),),
)


def test_decode_record_without_terminator() -> None:
    # Rose's +0x44 shape: the runs reach the count and the next record follows
    # at once, with no FFFF.
    base = 0x06071FC8
    memory = bytearray(0x40)
    memory[0:0x14] = bytes.fromhex("0006 0006 06071FE0 001c 0001 0002 0025 0000 0002")
    memory[0x14:0x1C] = bytes.fromhex("0058 1D00 06072100")
    memory[0x18 : 0x18 + 10] = bytes.fromhex("0000 0000 0002 ffd0 0402")
    assert data.decode_layout(bytes(memory), base, base) == FINAL


def test_blob_carries_portrait_records() -> None:
    rival = data.Layout(3, ((0x39, 0, 2),), (8, 0, 2), ())
    d = data.demo_data(ADDRESS, SAMPLE, block=BLOCK, portraits=(FINAL, rival))
    plain = data.demo_data(ADDRESS, SAMPLE, block=BLOCK)
    assert plain.portraits == ()
    assert d.blob[: len(plain.blob)] == plain.blob
    final_at, rival_at = d.portraits
    assert final_at == ADDRESS + len(plain.blob)
    assert final_at % 4 == 0 and rival_at % 4 == 0 and rival_at > final_at
    assert data.decode_layout(d.blob, ADDRESS, final_at) == FINAL
    assert data.decode_layout(d.blob, ADDRESS, rival_at) == rival
    assert len(d.blob) % 4 == 0
