"""Synthetic checks of Linn's screens and story (EXP-0135)."""

import struct
from collections import Counter
from importlib import import_module

import pytest

m = import_module("research.experiments.EXP-0135.screens")
story = import_module("research.experiments.EXP-0135.story")


def test_the_portrait_is_whole_and_starts_with_clear_colours() -> None:
    rows, cells = m.roster()
    assert len(rows) == 96 and all(rows[n : n + 2] == b"\0\0" for n in (0, 32, 64))
    assert all(len(tile) == 128 for *_, tile in cells)
    assert len(cells) <= 95  # the winner's screen has room for 96 with her name
    assert all(0 <= x < 192 and 0 <= y < 160 for x, y, *_ in cells)
    assert not any(b & 0x21 for b in rows[1::2]) and not any(b & 4 for b in rows[::2])
    everyone = m.costumes(rows)
    sets = [everyone[n : n + 96] for n in range(0, len(everyone), 96)]
    assert sets[0] == rows and len(set(sets)) == 6
    # Skin, eyes and hair keep their colours: more red than blue, but not the collar's
    for at in range(0, 96, 2):
        r, g, b = (
            int.from_bytes(rows[at : at + 2], "big") >> s & 31 for s in (0, 5, 10)
        )
        if r > b and b <= g + 2 and not (r > 24 and b < 5):
            assert len({s[at : at + 2] for s in sets}) == 1


def test_shade_goes_from_the_ramp_to_black() -> None:
    ramp = [b"\xff\xff\xff", b"\x80\x80\x80"]
    assert m.shade(ramp, 1) & 0x7FFF == 0x7FFF
    assert m.shade(ramp, 0) & 0x7FFF == 0


def test_a_names_characters_hold_its_top_left_pixels_first() -> None:
    name = bytes(range(192))
    out = m.characters(name)
    assert len(out) == 3 * 128
    assert out[:8] == name[:4] + name[24:28]
    assert out[32:36] == name[4:8]
    assert out[64:128] == bytes(64)


def test_dimmed_colours_keep_the_top_bit_and_the_clear_one() -> None:
    out = struct.unpack(">3H", story.dimmed(struct.pack(">3H", 0, 0xFFFF, 0x801F)))
    assert out[0] == 0
    assert all(v & 0x8000 for v in out[1:])
    assert out[2] == 0x8000 | int(31 * story.DIM[0])


def test_the_loader_fits_and_a_taken_place_is_refused() -> None:
    assert len(m.stub(0x12345678)) <= m.STUB_END - m.STUB
    taken = {name: b"\1" * 0x40000 for name in m.BASES}
    with pytest.raises(ValueError):
        m.patch(taken, 0)


def test_a_colour_comes_from_the_nearest_names() -> None:
    seen = [[Counter[int]() for _ in range(48)] for _ in range(8)]
    seen[3][10][7] = 2
    assert m.colour(seen, 3, 10) == 7


def test_the_rankings_face_fits_its_row_and_shape() -> None:
    row, cells = m.rank_face()
    assert (len(row), len(cells)) == (32, 4 * 128)
    assert all(int.from_bytes(row[i : i + 2], "big") >> 15 for i in range(0, 32, 2))
    assert cells[0] >> 4 == 0 and cells[-1] & 15 == 0  # the two cut corners
