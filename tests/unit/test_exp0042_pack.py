"""Synthetic checks of the EXP-0042 (CAM-008) Cammy pack and layout block."""

import struct
from collections.abc import Callable, Collection
from importlib import import_module
from typing import Any

import pytest

data = import_module("research.experiments.EXP-0042.demo_data")
pack = import_module("research.experiments.EXP-0042.demo_pack")
constants = import_module("research.experiments.EXP-0042.constants")

ADDRESS = constants.LAYOUT_BASE
CELL = 128


def roster(
    missing: Collection[tuple[int, int]] = (),
) -> list[tuple[int, int, int, bytes]]:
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


def test_own_layout_numbers_cells_from_first_cell() -> None:
    cropped = pack.crop(roster(), (1, 0))
    layout = pack.own_layout(cropped)
    assert layout.count == 30
    assert layout.first == (0, 0, 4)
    assert layout.rows == ((-64, 4),) * 5
    # Runs cover cells 1..30 in order and follow the palettes.
    cell, palettes = 1, []
    for first, palette, extra in layout.runs:
        assert first == cell
        palettes += [palette] * (extra + 1)
        cell += extra + 1
    assert cell == 31
    assert palettes == [p for _, _, p, _ in cropped]
    assert pack.own_layout(cropped, first_cell=1).runs[0][0] == 1
    assert pack.own_layout(cropped).runs[0][0] == pack.FIRST_CELL == 1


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


def own() -> Any:
    return pack.own_layout(pack.crop(roster(), (1, 0)))


def build(shin: Any = SHIN) -> tuple[bytes, Any]:
    block, addresses = pack.layout_block(ADDRESS, own(), BISON, RIVAL, shin, BOX)
    return block, addresses


def u16(blob: bytes, address: int) -> int:
    return int(struct.unpack_from(">H", blob, address - ADDRESS)[0])


def u32(blob: bytes, address: int) -> int:
    return int(struct.unpack_from(">I", blob, address - ADDRESS)[0])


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


def strings(block: bytes, base: int, records: int, n: int) -> list[list[str]]:
    out = []
    for k in range(n):
        record = u32(block, records + 4 * k)
        out.append(
            [
                block[
                    u32(block, record + 8 + 4 * j) - ADDRESS : block.index(
                        b"\0", u32(block, record + 8 + 4 * j) - ADDRESS
                    )
                ].decode("ascii")
                for j in range(block[record - ADDRESS])
            ]
        )
    return out


def test_layout_block_rival_dialogue() -> None:
    block, a = build()
    assert len(data.DHALSIM_TURNS) == 5
    assert strings(block, ADDRESS, a.records, 5) == [list(t) for _, t in data.TURNS]
    assert strings(block, ADDRESS, a.rival_records, 5) == [
        list(t) for _, t in data.DHALSIM_TURNS
    ]
    at = a.rival_speakers - ADDRESS
    assert block[at : at + 6] == bytes.fromhex("0000010100FF")
    at = a.speakers - ADDRESS
    assert block[at : at + 6] == bytes.fromhex("0100010001FF")
    # The rival dialogue follows the final's strings, 4-aligned.
    final_end = max(
        u32(block, u32(block, a.records + 4 * k) + 8 + 4 * j)
        for k in range(5)
        for j in range(3)
    )
    assert a.rival_records % 4 == 0
    assert a.rival_records > final_end
    assert a.rival_records > a.frames
    assert len(block) <= 0x20C0


def test_layout_block_takes_other_rival_turns() -> None:
    turns = ((1, ("a",)), (0, ("b", "c")))
    block, a = pack.layout_block(
        ADDRESS, own(), BISON, RIVAL, SHIN, BOX, rival_turns=turns
    )
    assert strings(block, ADDRESS, a.rival_records, 2) == [["a"], ["b", "c"]]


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


BIRDIE_SIZES = (0x1820, 0x4000, 0x900, 0x20C0)


def birdie_pack() -> bytes:
    out = b""
    for k, size in enumerate(BIRDIE_SIZES):
        out += bytes([0x10 + k]) * size
        out += bytes(-size % 2048)
    return out


def test_build_demo_pack_birdie() -> None:
    birdie = birdie_pack()
    assert len(birdie) == 0x9800
    cells = b"".join(bytes([0xA0 + k]) * CELL for k in range(30))
    palette = bytes(range(96))
    block, _ = build()
    out = pack.build_demo_pack(birdie, cells, palette, block)
    assert len(out) == 0x9800
    assert out[:0x2000] == birdie[:0x2000]  # Chunk 1: Birdie's font.
    chunk2 = out[0x2000:0x6000]
    assert chunk2[0x80:0xF80] == cells
    assert chunk2[:0x80] == birdie[0x2000:0x2080]
    assert chunk2[0xF80:] == birdie[0x2F80:0x6000]
    chunk3 = out[0x6000:0x7000]
    assert chunk3[:0x240] == pack.human_block(palette)
    assert chunk3[0x240:0x900] == birdie[0x6240:0x6900]
    assert chunk3[0x900:] == bytes(0x700)
    assert out[0x7000:] == block.ljust(0x2800, b"\0")


def test_pack_refuses_wrong_sizes() -> None:
    block, _ = build()
    with pytest.raises(ValueError):
        pack.build_demo_pack(bytes(10), bytes(30 * CELL), bytes(96), block)
    with pytest.raises(ValueError):
        pack.build_demo_pack(birdie_pack(), bytes(29 * CELL), bytes(96), block)
    with pytest.raises(ValueError):
        pack.build_demo_pack(birdie_pack()[:-1], bytes(30 * CELL), bytes(96), block)


BIRDIE_CELLS = range(1, 0x1F)  # His own 30 cells.


def synthetic_records() -> tuple[bytes, dict[str, int]]:
    """Birdie's chunk 4 as the stock_inputs check reads it: own, Bison, Dhalsim
    and Shin Akuma records and the box, built from the decisions table."""
    base = constants.LAYOUT_BASE
    own_ = data.Layout(30, ((1, 0, 29),), (0, 0, 4), ((-64, 4),) * 5)
    bison = data.Layout(29, ((0x1F, 1, 28),), (0, 0, 28), ())
    dhalsim = data.Layout(30, ((0x3C, 0, 29),), (0, 0, 4), ((-64, 4),) * 5)
    shin = data.Layout(30, ((0x5A, 0, 29),), (0, 0, 4), ((-64, 4),) * 5)
    box = data.CellBlock(
        0x1D00, tuple(0x78 + k % 5 for k in range(8)), (0, 0, 3), ((-48, 16, 3),)
    )
    layout = pack.BIRDIE_LAYOUT
    blob = bytearray(0x20C0)
    at = {}
    for name, offset, record in (
        ("own", 0, own_),
        ("bison", 0x50, bison),
        ("dhalsim", 0x78, dhalsim),
        ("shin", 0xC4, shin),
    ):
        at[name] = layout + offset
        encoded = data.encode_layout(record, at[name])
        blob[at[name] - base : at[name] - base + len(encoded)] = encoded
    at["box"] = layout + pack.BIRDIE_BOX
    encoded = data.encode_block(box, at["box"])
    blob[at["box"] - base : at["box"] - base + len(encoded)] = encoded
    return bytes(blob), at


def synthetic_birdie() -> bytes:
    chunk4, _ = synthetic_records()
    out = b""
    for k, size in enumerate(BIRDIE_SIZES):
        body = bytes([0x10 + k]) * size
        if k == 2:
            mutable = bytearray(body)
            mutable[0x240:0x480] = bytes([0x5A]) * 0x240  # Block 1: Bison's.
            mutable[0x480:0x6C0] = bytes([0x5B]) * 0x240  # Block 2: Dhalsim's.
            body = bytes(mutable)
        if k == 3:
            body = chunk4
        out += body + bytes(-size % 2048)
    return out


def synthetic_program(**words: tuple[int, int, int]) -> bytearray:
    """A zeroed 0.BIN with Birdie's stock values and the given (address, size,
    value) words, where size is 2 or 4 bytes."""
    program = bytearray(0x50000)

    def put(address: int, size: int, value: int) -> None:
        offset = address - constants.PROGRAM
        program[offset : offset + size] = value.to_bytes(size, "big")

    for k, (size, _) in enumerate(constants.CAMMY_XFER_LIST):
        put(pack.BIRDIE_XFER + 8 * k, 4, size)
        put(pack.BIRDIE_XFER + 8 * k + 4, 4, constants.CAMMY_XFER_LIST[k][1])
    for address in (constants.CAMMY_XFER, 0x06045718):
        for k, (size, target) in enumerate(constants.CAMMY_XFER_LIST):
            put(address + 8 * k, 4, size)
            put(address + 8 * k + 4, 4, target)
    put(constants.XFERS + 4 * 0x0A, 4, constants.CAMMY_XFER)
    put(constants.XFERS + 4 * 0x0F, 4, 0x06045718)
    put(pack.TABLE_LAYOUTS + 4 * pack.BIRDIE, 4, pack.BIRDIE_LAYOUT)
    for k, value in enumerate(pack.BIRDIE_FRAMES):
        put(constants.FRAMES + 8 * pack.BIRDIE + 2 * k, 2, value)
    put(constants.OFFSETS + 2 * pack.BIRDIE, 2, pack.BIRDIE_BOX)
    put(pack.RIVAL_TABLE + pack.BIRDIE, 1, 0x0F)
    put(constants.SCENES + pack.BIRDIE, 1, 0x08)
    for address, size, value in words.values():
        put(address, size, value)
    return program


def stock_files(
    program: bytes | bytearray | None = None,
    birdie: bytes | None = None,
    bison: bytes | None = None,
    dhalsim: bytes | None = None,
) -> dict[str, bytes]:
    return {
        "0.BIN": bytes(program if program is not None else synthetic_program()),
        "BDMUS08.PAK": birdie if birdie is not None else synthetic_birdie(),
        "BDMUS0A.PAK": bison if bison is not None else stock_pack(0x5A),
        "BDMUS0F.PAK": dhalsim if dhalsim is not None else stock_pack(0x5B),
    }


def stock_pack(fill: int) -> bytes:
    """A pack whose chunk 3 block 0 is ``fill`` bytes."""
    out = bytearray(0x9800)
    out[0x6000:0x6240] = bytes([fill]) * 0x240
    return bytes(out)


def test_stock_inputs_from_birdie() -> None:
    got = pack.stock_inputs(stock_files())
    assert set(got) >= {"palette96", "birdie", "own", "final", "rival", "shin", "box"}
    assert got["final"].runs[0][0] == 0x1F
    assert got["rival"].runs[0][0] == 0x3C
    assert got["shin"].runs[0][0] == 0x5A
    assert got["own"].count == 30


def corrupt(source: bytes, edits: dict[int, bytes]) -> bytes:
    out = bytearray(source)
    for at, value in edits.items():
        out[at : at + len(value)] = value
    return bytes(out)


def own_cell_clash() -> bytes:
    """Birdie's chunk 4 with the Dhalsim record moved onto cell 5."""
    chunk4, at = synthetic_records()
    base = constants.LAYOUT_BASE
    layout = data.Layout(30, ((5, 0, 29),), (0, 0, 4), ((-64, 4),) * 5)
    encoded = data.encode_layout(layout, at["dhalsim"])
    out = bytearray(chunk4)
    out[at["dhalsim"] - base : at["dhalsim"] - base + len(encoded)] = encoded
    return corrupt(synthetic_birdie(), {0x7000: bytes(out)})


@pytest.mark.parametrize(
    ("files", "message"),
    [
        (
            lambda: stock_files(birdie=bytes(0x9000)),
            "BDMUS08.PAK size",
        ),
        (
            lambda: stock_files(
                program=synthetic_program(
                    layout=(pack.TABLE_LAYOUTS + 4 * pack.BIRDIE, 4, 0x06071D94)
                )
            ),
            "Birdie layout pointer",
        ),
        (
            lambda: stock_files(
                program=synthetic_program(chunk=(pack.BIRDIE_XFER + 8, 4, 0x3000))
            ),
            "Birdie chunk list",
        ),
        (
            lambda: stock_files(
                program=synthetic_program(
                    cammy=(constants.CAMMY_XFER + 8 * 3, 4, 0x20C1)
                )
            ),
            "Cammy transfer list",
        ),
        (
            lambda: stock_files(
                program=synthetic_program(dhalsim=(0x06045718 + 4, 4, 0x0606D001))
            ),
            "Dhalsim transfer list",
        ),
        (
            lambda: stock_files(
                program=synthetic_program(
                    frame=(constants.FRAMES + 8 * pack.BIRDIE + 2, 2, 0x52)
                )
            ),
            "Birdie frame offsets",
        ),
        (
            lambda: stock_files(
                program=synthetic_program(
                    box=(constants.OFFSETS + 2 * pack.BIRDIE, 2, 0xF2)
                )
            ),
            "Birdie box offset",
        ),
        (
            lambda: stock_files(
                program=synthetic_program(
                    rival=(pack.RIVAL_TABLE + pack.BIRDIE, 1, 0x0E)
                )
            ),
            "rival table entry",
        ),
        (
            lambda: stock_files(
                program=synthetic_program(
                    scene=(constants.SCENES + pack.BIRDIE, 1, 0x09)
                )
            ),
            "final scene index",
        ),
        (
            lambda: stock_files(bison=stock_pack(0x00)),
            "Bison's own block",
        ),
        (
            lambda: stock_files(dhalsim=stock_pack(0x00)),
            "Dhalsim's own block",
        ),
        (
            lambda: stock_files(birdie=own_cell_clash()),
            "cells 0x01..0x1E",
        ),
    ],
)
def test_stock_inputs_raise_value_error_on_a_wrong_stock_value(
    files: Callable[[], dict[str, bytes]], message: str
) -> None:
    with pytest.raises(ValueError, match=message):
        pack.stock_inputs(files())
