"""Synthetic checks for the EXP-0127 AvP sprite decoder (LIN-001)."""

import struct
from importlib import import_module

ad = import_module("research.experiments.EXP-0127.avsp_decode")


def test_remap_cps_to_saturn_transparency_and_outline() -> None:
    assert ad.remap_cps_to_saturn(15) == 0
    assert ad.remap_cps_to_saturn(0) == 1
    assert [ad.remap_cps_to_saturn(i) for i in range(1, 15)] == list(range(2, 16))
    assert sorted(map(ad.remap_cps_to_saturn, range(16))) == list(range(16))


def test_cps_word_to_saturn555_sets_alpha_and_scales_channels() -> None:
    assert ad.cps_word_to_saturn555(0x0000) == 0x8000
    assert ad.cps_word_to_saturn555(0x0FFF) == 0xFFFF
    assert ad.cps_word_to_saturn555(0x0F00) == 0x801F
    assert ad.cps_word_to_saturn555(0x000F) == 0xFC00


def test_unshuffle_quarter_splits_even_odd_qwords() -> None:
    size = ad.QUARTER
    roms = [bytearray(size) for _ in range(4)]
    for q in range(size // 2):  # one 16-bit word per ROM makes one qword
        for r in roms:
            r[2 * q : 2 * q + 2] = struct.pack(">H", q & 0xFFFF)
    out = ad.unshuffle_quarter([bytes(r) for r in roms], 0)
    assert len(out) == 4 * size
    qwords = [out[8 * i : 8 * i + 2] for i in range(3)]
    assert qwords == [struct.pack(">H", n) for n in (0, 2, 4)]
    half = len(out) // 2
    assert out[half : half + 2] == struct.pack(">H", 1)


def gfx_with(tile: int, rows: list[bytes]) -> bytes:
    gfx = bytearray(b"\xff" * (128 * (tile + 0x12)))
    gfx[128 * tile : 128 * tile + 8 * len(rows)] = b"".join(rows)
    return bytes(gfx)


def test_tile_planes_are_low_bit_first() -> None:
    # Left 8 pixels: plane 0 set at x=0, plane 3 at x=1. Right 8: all clear.
    px = ad.tile(gfx_with(0, [bytes([0x80, 0, 0, 0x40, 0, 0, 0, 0])]), 0)
    assert px[0][:3] == [1, 8, 0]
    assert px[1][0] == 15


def offsets(rom: bytearray, selector: int, values: list[int]) -> None:
    at = 0x100 + 0x40 * selector
    struct.pack_into(">H", rom, ad.OFFSETS + 2 * selector, at)
    struct.pack_into(f">{len(values)}h", rom, ad.OFFSETS + at, *values)


def test_decode_0002_and_000a_synthetic_tile() -> None:
    rom = bytearray(0x200000)
    offsets(rom, 3, [-8, -80])
    # tag, budget, attr (2x3 blocks), selector, origin x, origin y, code
    struct.pack_into(">4H2hH", rom, 0x1000, 2, 6, 0x2103, 3, 4, -5, 0x2000)
    frame, end = ad.assembly(rom, 0x1000)
    assert end == 0x100E
    assert frame == [ad.Part(-12, -75, 0x2000, 0x2103)]
    # tag, budget, count, pad, origin, then code, attr, dx, dy
    struct.pack_into(">4H2h", rom, 0x2000, 0xA, 2, 2, 0, 1, 2)
    struct.pack_into(">2H2h2H2h", rom, 0x200C, 5, 9, 10, 20, 6, 0x29, -3, 0)
    frame, end = ad.assembly(rom, 0x2000)
    assert end == 0x201C
    assert frame == [ad.Part(9, 18, 5, 9), ad.Part(-4, -2, 6, 0x29)]


def test_decode_0006_walks_the_placement_table() -> None:
    rom = bytearray(0x200000)
    # the second part's place comes after a signed step from the first
    offsets(rom, 1, [-16, -64, 99, 99, 0, -32])
    struct.pack_into(">4H2h", rom, 0x3000, 6, 2, 2, 1, 0, 0)
    struct.pack_into(">2Hh2Hh", rom, 0x300C, 0x2100, 3, 4, 0x2200, 3, 0)
    frame, end = ad.assembly(rom, 0x3000)
    assert end == 0x3018
    assert [(p.x, p.y) for p in frame] == [(-16, -64), (0, -32)]


def test_000c_joins_two_records_and_garbage_is_refused() -> None:
    rom = bytearray(0x200000)
    offsets(rom, 0, [0, 0])
    one = struct.pack(">4H2hH", 2, 1, 3, 0, 0, 0, 0x2000)
    rom[0x1000:0x1002] = b"\0\x0c"
    rom[0x1002:0x101E] = one + one
    frame, end = ad.assembly(rom, 0x1000)
    assert (len(frame), end) == (2, 0x101E)
    assert ad.assembly(rom, 0x5000) is None


def test_draw_flips_the_whole_block() -> None:
    gfx = gfx_with(0, [bytes([0x80, 0, 0, 0, 0, 0, 0, 0])])
    x0, y0, rows = ad.draw([ad.Part(0, 0, 0, 0x0120)], gfx)  # 2x1, H flip
    assert (x0, y0) == (0, 0)
    assert len(rows[0]) == 32 and rows[0][31] == (0, 1)


def test_script_follows_the_jump_and_stops() -> None:
    rom = bytearray(0x200000)
    offsets(rom, 0, [0, 0])
    struct.pack_into(">4H2hH", rom, 0x1000, 2, 1, 3, 0, 0, 0, 0x2000)
    struct.pack_into(">HHI8x", rom, 0x4000, 5, 0x0100, 0x1000)
    struct.pack_into(">HHI8xI", rom, 0x4010, 3, 0x8000, 0x1000, 0x4000)
    poses = ad.script(rom, 0x4000)
    assert [(p.at, p.ticks, p.frame) for p in poses] == [
        (0x4000, 5, 0x1000),
        (0x4010, 3, 0x1000),
    ]
