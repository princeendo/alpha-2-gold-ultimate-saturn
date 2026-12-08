"""Synthetic checks of the EXP-0042 (CAM-008) Cammy pack and layout block."""

import struct
from importlib import import_module

import pytest

data = import_module("research.experiments.EXP-0042.demo_data")
pack = import_module("research.experiments.EXP-0042.demo_pack")
constants = import_module("research.experiments.EXP-0042.constants")

ADDRESS = constants.LAYOUT_BASE
CELL = 128


def roster(missing=()):
    """A synthetic 10x10 roster grid in portrait_cells form (palettes 2/3/4).

    Cell (col, row) sits at (16*col + 31, 16*row + 17), as Cammy's does, and
    its bytes are filled with 1 + 10*row + col. Cells in ``missing`` are left
    out. The palette is 2 + (col + row) % 3.
    """
    return [
        (
            16 * col + 31,
            16 * row + 17,
            2 + (col + row) % 3,
            bytes([1 + 10 * row + col]) * CELL,
        )
        for row in range(10)
        for col in range(10)
        if (col, row) not in missing
    ]


def test_crop_is_30_cells_in_a_5x6_grid() -> None:
    out = pack.crop(roster(), (2, 1))
    assert len(out) == 30
    assert [(x, y) for x, y, _, _ in out] == [
        (16 * c, 16 * r) for r in range(6) for c in range(5)
    ]
    for (_, _, palette, cell), (c, r) in zip(
        out, [(2 + c, 1 + r) for r in range(6) for c in range(5)], strict=True
    ):
        assert cell == bytes([1 + 10 * r + c]) * CELL
        assert palette == (c + r) % 3  # Banks 0x620/0x630/0x640 -> 0/1/2.


def test_missing_cells_are_blank_and_keep_the_run() -> None:
    gaps = {(2, 1), (3, 1), (4, 2)}
    out = pack.crop(roster(missing=gaps), (2, 1))
    assert len(out) == 30
    for index in (0, 1, 7):  # Window cells (0,0), (1,0) and (2,1).
        _, _, palette, cell = out[index]
        assert cell == bytes(CELL)
        assert palette == (out[index - 1][2] if index else 0)
    assert out[2][3] != bytes(CELL)


def test_own_layout_numbers_cells_from_96() -> None:
    cropped = pack.crop(roster(), (1, 0))
    layout = pack.own_layout(cropped)
    assert layout.count == 30
    assert layout.first == (0, 0, 4)
    assert layout.rows == ((-64, 4),) * 5
    # Runs cover cells 96..125 in order and follow the palettes.
    cell, palettes = 96, []
    for first, palette, extra in layout.runs:
        assert first == cell
        palettes += [palette] * (extra + 1)
        cell += extra + 1
    assert cell == 126
    assert palettes == [p for _, _, p, _ in cropped]
    assert pack.own_layout(cropped, first_cell=1).runs[0][0] == 1


def test_every_button_colour_uses_the_roster_palette() -> None:
    palette = bytes(range(96))
    block = pack.human_block(palette)
    assert len(block) == 0x240
    assert [block[0x60 * k : 0x60 * (k + 1)] for k in range(6)] == [palette] * 6
    with pytest.raises(ValueError):
        pack.human_block(bytes(95))


BISON = data.Layout(29, ((28, 1, 8), (37, 0, 19)), (16, 0, 3), ((-64, 4),) * 5)
RIVAL = data.Layout(30, ((57, 0, 29),), (0, 0, 4), ((-64, 4),) * 5)
SHIN = data.Layout(12, ((90, 2, 11),), (0, 0, 3), ((-48, 3), (-48, 3)))
BOX = data.CellBlock(0x1D00, tuple(range(8)), (0, 0, 3), ((-48, 16, 3),))


def own():
    return pack.own_layout(pack.crop(roster(), (1, 0)))


def build(shin=SHIN):
    return pack.layout_block(ADDRESS, own(), BISON, RIVAL, shin, BOX)


def u16(blob, address):
    return struct.unpack_from(">H", blob, address - ADDRESS)[0]


def u32(blob, address):
    return struct.unpack_from(">I", blob, address - ADDRESS)[0]


def test_layout_block() -> None:
    block, a = build()
    assert isinstance(a, data.DemoAddresses)
    assert a.layout == ADDRESS
    assert len(block) <= 0x20C0
    assert data.decode_layout(block, ADDRESS, a.layout) == own()
    frames = struct.unpack_from(">4H", block, a.frames - ADDRESS)
    assert frames[0] == 0
    bison, rival, shin = (ADDRESS + f for f in frames[1:])
    assert data.decode_layout(block, ADDRESS, bison) == BISON
    assert data.decode_layout(block, ADDRESS, rival) == RIVAL
    assert data.decode_layout(block, ADDRESS, shin) == SHIN
    assert len({a.layout, bison, rival, shin}) == 4
    assert data.decode_block(block, ADDRESS, ADDRESS + a.box_offset) == BOX
    # Every record and offset is even; the long reads inside them stay 4-aligned.
    for address in (a.layout, bison, rival, shin, ADDRESS + a.box_offset, a.frames):
        assert address % 2 == 0
    assert all(f % 2 == 0 for f in frames) and a.box_offset % 2 == 0
    for address in (a.layout, bison, rival, shin, ADDRESS + a.box_offset):
        assert address % 4 == 0
    # Dialogue: the record array, then records with counts 3, 2, 2, 1, 2.
    assert a.records % 4 == 0
    counts, lines = [], []
    for k in range(5):
        record = u32(block, a.records + 4 * k)
        counts.append(block[record - ADDRESS])
        lines.append(
            [
                block[
                    u32(block, record + 8 + 4 * j) - ADDRESS : block.index(
                        b"\0", u32(block, record + 8 + 4 * j) - ADDRESS
                    )
                ].decode("ascii")
                for j in range(counts[-1])
            ]
        )
    assert counts == [3, 2, 2, 1, 2]
    assert lines == [list(text) for _, text in data.TURNS]
    at = a.speakers - ADDRESS
    assert block[at : at + 6] == bytes.fromhex("0100010001FF")


def test_shin_reuses_the_rival_record_when_equal() -> None:
    block, a = build(shin=RIVAL)
    frames = struct.unpack_from(">4H", block, a.frames - ADDRESS)
    assert frames[3] == frames[2]
    shared, _ = build()
    assert len(block) < len(shared)


def test_block_too_big_is_refused() -> None:
    huge = data.CellBlock(0x1D00, tuple(range(4096)), (0, 0, 63), ((0, 16, 63),) * 63)
    with pytest.raises(ValueError):
        pack.layout_block(ADDRESS, own(), BISON, RIVAL, SHIN, huge)


ROSE_SIZES = (0x1820, 0x3000, 0x900, 0x20C0)


def rose_pack() -> bytes:
    out = b""
    for k, size in enumerate(ROSE_SIZES):
        out += bytes([0x10 + k]) * size
        out += bytes(-size % 2048)
    return out


def test_pack_chunks() -> None:
    rose = rose_pack()
    assert len(rose) == 0x8800
    cells = b"".join(bytes([0xA0 + k]) * CELL for k in range(30))
    palette = bytes(range(96))
    block, _ = build()
    out = pack.build_demo_pack(rose, cells, palette, block)
    assert len(out) == 0x9800
    assert out[:0x2000] == rose[:0x2000]  # Chunk 1: Rose's font.
    chunk2 = out[0x2000:0x6000]
    assert chunk2[:0x3000] == rose[0x2000:0x5000]
    assert chunk2[0x3000 : 0x3000 + 30 * CELL] == cells
    assert chunk2[0x3000 + 30 * CELL :] == bytes(0x1000 - 30 * CELL)
    chunk3 = out[0x6000:0x7000]
    assert chunk3[:0x240] == pack.human_block(palette)
    assert chunk3[0x240:0x900] == rose[0x5000 + 0x240 : 0x5000 + 0x900]
    assert chunk3[0x900:] == bytes(0x700)
    chunk4 = out[0x7000:]
    assert chunk4 == block.ljust(0x2800, b"\0")


def test_pack_refuses_wrong_sizes() -> None:
    block, _ = build()
    with pytest.raises(ValueError):
        pack.build_demo_pack(bytes(10), bytes(30 * CELL), bytes(96), block)
    with pytest.raises(ValueError):
        pack.build_demo_pack(rose_pack(), bytes(29 * CELL), bytes(96), block)


def synthetic_program(**words: tuple[int, int, int]) -> bytearray:
    """A zeroed 0.BIN with Rose's chunk sizes and the given (address, size,
    value) words, where size is 2 or 4 bytes."""
    program = bytearray(0x50000)

    def put(address: int, size: int, value: int) -> None:
        offset = address - constants.PROGRAM
        program[offset : offset + size] = value.to_bytes(size, "big")

    for k, (_, size) in enumerate(pack.ROSE_CHUNKS):
        put(pack.ROSE_XFER + 8 * k, 4, size)
    put(pack.TABLE_LAYOUTS + 4 * pack.ROSE, 4, pack.ROSE_LAYOUT)
    for k, value in enumerate(pack.ROSE_FRAMES):
        put(constants.FRAMES + 8 * pack.ROSE + 2 * k, 2, value)
    put(constants.OFFSETS + 2 * pack.ROSE, 2, pack.ROSE_BOX)
    for k, (size, address) in enumerate(constants.CAMMY_XFER_LIST):
        put(constants.CAMMY_XFER + 8 * k, 4, size)
        put(constants.CAMMY_XFER + 8 * k + 4, 4, address)
    for address, size, value in words.values():
        put(address, size, value)
    return program


@pytest.mark.parametrize(
    ("patch", "rose_size", "message"),
    [
        ({}, 0x8000, "BDMUS09.PAK size"),  # Everything else is right.
        (
            {"layout": (pack.TABLE_LAYOUTS + 4 * pack.ROSE, 4, 0x06071F88)},
            0x8800,
            "Rose layout pointer",
        ),
        (
            {"bison": (constants.CAMMY_XFER + 8, 4, 0x3000)},
            0x8800,
            "Bison transfer list",
        ),
    ],
)
def test_stock_inputs_raise_value_error_on_a_wrong_stock_value(
    patch, rose_size, message
) -> None:
    files = {
        "0.BIN": bytes(synthetic_program(**patch)),
        "BDMUS09.PAK": bytes(rose_size),
        "BDMUS0A.PAK": bytes(0x8800),
    }
    with pytest.raises(ValueError, match=message):
        pack.stock_inputs(files)
