"""Synthetic checks for the EXP-0049 VDP1 frame-part helpers (CAM-016)."""

import struct
from importlib import import_module

import pytest

fp = import_module("research.experiments.EXP-0049.frame_parts")

# Parts are draws() tuples: (kind, pmod, colr, src, width, height, xy).
SRC4, SRC8, LUT_AT, SRC_LUT = 0x1000, 0x2000, 0x3000, 0x4000


def vram() -> bytes:
    data = bytearray(0x8000)
    # 4bpp 16x2: row 0 = 0..F, row 1 = 8 x8 then 0 x8.
    data[SRC4 : SRC4 + 8] = bytes.fromhex("0123456789ABCDEF")
    data[SRC4 + 8 : SRC4 + 16] = bytes.fromhex("8888888800000000")
    # 8bpp 8x1.
    data[SRC8 : SRC8 + 8] = bytes([0, 1, 8, 9, 12, 13, 0x40, 0])
    # Lookup table: entry n -> colour 0x700 + n, except entry 2 -> RGB (bit 15).
    table = [0x700 + n for n in range(16)]
    table[2] = 0x801F
    data[LUT_AT : LUT_AT + 32] = struct.pack(">16H", *table)
    data[SRC_LUT : SRC_LUT + 8] = bytes.fromhex("0289ABC000000000")
    return bytes(data)


BANK4 = (0, 0x0000, 0x0705, SRC4, 16, 2, (0, 0))  # mode 0; bank bits 0x700
BANK8 = (0, 0x0020, 0x0700, SRC8, 8, 1, (0, 0))  # mode 4: pmod bits 3-5 = 4
LUT = (0, 0x0008, LUT_AT // 8, SRC_LUT, 16, 1, (0, 0))  # mode 1
RGB = (0, 0x0028, 0, 0, 8, 1, (0, 0))  # mode 5 (16bpp)


def test_pixels_4bpp_row_major() -> None:
    got = fp.pixels(vram(), BANK4)
    assert got[:16] == list(range(16))
    assert got[16:] == [8] * 8 + [0] * 8


def test_pixels_8bpp() -> None:
    assert fp.pixels(vram(), BANK8) == [0, 1, 8, 9, 12, 13, 0x40, 0]


def test_unsupported_mode_is_refused() -> None:
    with pytest.raises(ValueError, match="mode 5"):
        fp.pixels(vram(), RGB)


def test_bank_of_each_mode() -> None:
    assert fp.bank_of(BANK4) == 0x700
    assert fp.bank_of(BANK8) == 0x700
    assert fp.bank_of(LUT) == -1


def test_colours_follow_the_mode() -> None:
    v = vram()
    assert fp.colours(v, BANK4)[:3] == [None, 0x701, 0x702]  # 0 is transparent
    assert fp.colours(v, LUT)[:4] == [None, None, 0x708, 0x709]  # RGB entry: None


def test_census_counts_body_pixels_and_rows() -> None:
    v = vram()
    rows = fp.census(v, [BANK4, RGB, LUT, BANK8], 0x700)
    assert [r["index"] for r in rows] == [0, 2, 3]  # RGB part has no bank colour
    first = rows[0]
    assert (first["src"], first["size"], first["mode"], first["colr"]) == (
        SRC4,
        (16, 2),
        0,
        0x0705,
    )
    assert first["body"] == 5 + 8  # row 0: 8..C; row 1: eight 8s
    assert first["rows"] == (0, 1)
    assert rows[1]["body"] == 5  # LUT entries 8..C
    assert rows[2]["body"] == 3  # 8bpp: 8, 9, 12
    assert rows[2]["rows"] == (0, 0)


def test_census_rows_none_without_body_pixels() -> None:
    plain = (0, 0x0000, 0x0700, SRC4 + 8, 16, 1, (0, 0))  # row of 8 then 0
    other = (0, 0x0000, 0x0700, SRC4, 2, 1, (0, 0))  # pixels 0, 1
    rows = fp.census(vram(), [plain, other], 0x700)
    assert rows[1]["body"] == 0 and rows[1]["rows"] is None


def test_render_places_bank_colours() -> None:
    cram = [0] * 2048
    cram[0x701] = 0x801F  # red (R=31)
    cram[0x708] = 0xFC00  # blue (B=31)
    part = (0, 0x0000, 0x0700, SRC4, 16, 2, (3, 4))
    rgb = fp.render(vram(), [part], cram, (20, 10), (1, 2))

    def px(x: int, y: int) -> bytes:
        start = (y * 20 + x) * 3
        return bytes(rgb[start : start + 3])

    assert px(4 + 1, 6) == bytes([248, 0, 0])  # pixel 1 at (3+1+1, 4+2)
    assert px(4 + 8, 6) == bytes([0, 0, 248])  # pixel 8
    assert px(4, 6) == bytes(3)  # pixel 0 transparent: background stays black


def cmd(ctrl: int, link: int = 0) -> bytes:
    words = (ctrl, link, 0x80, 0x700, 0x200, 0x0210, 4, 5, 0, 0, 0, 0, 0, 0)
    return struct.pack(">14H", *words)


def command_list() -> bytes:
    data = bytearray(0x400)
    data[0:28] = cmd(0x000A)  # local coordinates: not drawn
    data[32:60] = cmd(0x0010)  # normal sprite, H flip
    data[64:92] = cmd(0x1000, 0x100 // 8)  # jump to 0x100 (assign), not drawn? kind 0
    data[0x100:0x11C] = cmd(0x0020)  # normal sprite, V flip
    data[0x120:0x122] = b"\x80\x00"  # end
    return bytes(data)


def test_walk_matches_draws_order_and_gives_flips() -> None:
    draws = import_module("research.experiments.EXP-0040.trace_scene").draws
    data = command_list()
    found = fp.walk(data)
    assert len(found) == len(draws(data))
    assert [ctrl >> 4 & 3 for _address, ctrl in found] == [1, 0, 2]
    assert [address for address, _ctrl in found] == [32, 64, 0x100]


def test_render_flips_horizontally() -> None:
    cram = [0] * 2048
    cram[0x701] = 0x801F
    part = (0, 0x0000, 0x0700, SRC4, 16, 1, (0, 0))
    rgb = fp.render(vram(), [part], cram, (16, 1), flips=[1])
    assert rgb[14 * 3 : 15 * 3] == bytes([248, 0, 0])  # pixel 1 mirrored to x=14


def body_vram() -> bytes:
    data = bytearray(0x8000)
    # Tile A (16x2 at y 0): pixels 8 at x 0-1 row 0 (a "beret" blob).
    data[0x1000:0x1001] = b"\x88"
    # Tile B (16x2 at y 2): row 0 pixel 8 at x 0 (touches A's blob below) and
    # x 10 (a separate blob); row 1 pixel 9 at x 10.
    data[0x1010:0x1011] = b"\x80"
    data[0x1015:0x1016] = b"\x80"
    data[0x101D:0x101E] = b"\x90"
    return bytes(data)


TILE_A = (0, 0, 0x0700, 0x1000, 16, 2, (0, 0))
TILE_B = (0, 0, 0x0700, 0x1010, 16, 2, (0, 1))


def test_body_map_gives_owner_tiles() -> None:
    got = fp.body_map(body_vram(), [TILE_A, TILE_B], 0x700)
    assert got == {(0, 0): 0, (1, 0): 0, (0, 1): 1, (10, 1): 1, (10, 2): 1}


def test_components_are_4_connected() -> None:
    comps = fp.components({(0, 0), (1, 0), (0, 1), (10, 1), (10, 2), (2, 2)})
    assert sorted(sorted(c) for c in comps) == [
        [(0, 0), (0, 1), (1, 0)],
        [(2, 2)],
        [(10, 1), (10, 2)],
    ]


def test_mixed_tiles() -> None:
    owners = fp.body_map(body_vram(), [TILE_A, TILE_B], 0x700)
    beret = {(0, 0), (1, 0), (0, 1)}
    assert fp.tiles_of(owners, beret) == {0, 1}
    assert fp.mixed_tiles(owners, beret) == {1}


cha = import_module("research.experiments.EXP-0049.cha_codec")


def test_decode_cell_literal_zero_and_copy() -> None:
    # 2 literal words, 61 zero words, then a copy of 1 word from the stream
    # itself: control byte at 6 minus distance 5 = byte 1, the literal AABB.
    stream = bytes([0x01, 0xAA, 0xBB, 0xCC, 0xDD, 0x40 + 60, 0x80, 0x05])
    out = cha.decode_cell(stream, 0)
    assert len(out) == 128
    assert out[:4] == bytes.fromhex("AABBCCDD")
    assert out[4:126] == bytes(122)
    assert out[126:] == bytes.fromhex("AABB")


def test_decode_copy_length_from_bits_5_6() -> None:
    # 0xE0: count (0x60 >> 5) + 1 = 4 words, from control byte 10 minus 9.
    head = bytes([0x03]) + bytes.fromhex("0102030405060708")
    stream = head + bytes([0x40 + 55, 0xE0, 0x09])
    out = cha.decode_cell(stream, 0)
    assert out[:8] == bytes.fromhex("0102030405060708")
    assert out[120:] == bytes.fromhex("0102030405060708")


def test_cell_offsets_are_24_bit_big_endian() -> None:
    table = bytes.fromhex("000000 000102 0A0B0C")
    assert cha.cell_offsets(table, 3) == [0, 0x102, 0x0A0B0C]


def test_banks_used_span_8bpp_and_lookup_entries() -> None:
    v = vram()
    # BANK4 uses 0x700 (indices 1-F); BANK8 (256-colour: 0x700 + up to 0x40)
    # reaches 0x740; the LUT part maps into 0x700 (entries 8-C).
    assert fp.banks_used(v, [BANK4]) == {0x700}
    assert fp.banks_used(v, [BANK8]) == {0x700, 0x740}
    assert fp.banks_used(v, [LUT, RGB]) == {0x700}


def test_encode_cell_round_trips_and_is_self_contained() -> None:
    tile = bytes(range(1, 9)) + bytes(102) + bytes.fromhex("ABCD") * 9
    stream = cha.encode_cell(tile)
    assert cha.decode_cell(b"\x77" * 5 + stream, 5) == tile  # no bytes before it used
    assert all(c < 0x80 for c in cha.controls(stream))  # no back-copies


def test_encode_cell_zero_tile_is_one_run() -> None:
    assert cha.encode_cell(bytes(128)) == bytes([0x40 + 63])
