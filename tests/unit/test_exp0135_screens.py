"""Synthetic checks of Linn's screens and story (EXP-0135)."""

import struct
from collections import Counter
from importlib import import_module

import pytest

from tools.linn_addon import pictures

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
    assert out[2] == 0x8000 | int(31 * pictures.DIM[0])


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


def test_hud_face_faces_right_and_clears_timer() -> None:
    from unittest.mock import patch

    _colours, *lines = m.HUD.read_text().splitlines()
    fake_row = struct.pack(">16H", 0x8000, *range(0x8001, 0x8010))
    with patch.object(m.linn, "colours", return_value=fake_row):
        data = m.face(b"")
    assert len(data) == 48 * 33 // 2
    # Rightmost HUD_SHIFT columns must be transparent (0) on every row.
    for y in range(33):
        row_nibbles = [v for b in data[y * 24 : (y + 1) * 24] for v in (b >> 4, b & 15)]
        assert row_nibbles[48 - m.HUD_SHIFT :] == [0] * m.HUD_SHIFT
        # Non-zero pixel positions match mirrored A.txt shifted left by HUD_SHIFT.
        expected_nz = [
            x
            for x, ch in enumerate(lines[y][::-1][m.HUD_SHIFT :] + "0" * m.HUD_SHIFT)
            if ch != "0"
        ]
        actual_nz = [x for x, v in enumerate(row_nibbles) if v != 0]
        assert actual_nz == expected_nz
    # rank_face uses mirrored slice [12:44] with the two cut corners intact.
    _, cells = m.rank_face()
    top_right_row0 = [
        v for b in cells[128 : 128 + 8] for v in (b >> 4, b & 15)
    ]  # x=16..31, y=0
    mirrored = [int(ch, 16) for ch in lines[0][::-1][12:44]]
    assert top_right_row0 == mirrored[16:32]


def test_dialogue_portrait_crops_roster_d() -> None:
    roster_rows, _ = m.roster()
    rows, cells = story.portrait()
    assert rows == roster_rows
    assert len(rows) == 96 and all(rows[n : n + 2] == b"\0\0" for n in (0, 32, 64))
    assert len(cells) == 30
    positions = [(x, y) for x, y, *_ in cells]
    assert positions == [(x * 16, y * 16) for y in range(6) for x in range(5)]
    assert all(bank in (0, 1, 2) and len(tile) == 128 for _, _, bank, tile in cells)
    everyone = m.costumes(rows)
    sets = [everyone[n : n + 96] for n in range(0, len(everyone), 96)]
    assert len(set(sets)) == 6


def test_rows_replaces_charlie_with_gen_and_keeps_ryu_and_bison() -> None:
    base_rows = bytes(
        [
            0x01, 0x0E, 0x09, 0x10, 0x0B, 0x0F, 0x00, 0x0A,
            0x03, 0x0F, 0x08, 0x0D, 0x05, 0x0E, 0x00, 0x0A,
        ]
        * 8
    )  # fmt: skip
    fake = bytearray(0x50000)
    off = story.ROWS - story.BASE
    fake[off : off + 0x80] = base_rows
    stock, hers = story.rows(bytes(fake))
    assert stock == base_rows
    assert len(hers) == 0x80
    for i in range(0, 0x80, 8):
        row = hers[i : i + 8]
        assert story.CHARLIE not in row
        assert row[6:] == bytes([story.RYU, story.BISON])
        assert len(set(row)) == 8
    assert story.GEN in hers[8:16]

    bad_gen = bytearray(fake)
    bad_gen[off] = story.GEN
    with pytest.raises(ValueError):
        story.rows(bytes(bad_gen))

    bad_tail = bytearray(fake)
    bad_tail[off + 6] = story.CHARLIE
    with pytest.raises(ValueError):
        story.rows(bytes(bad_tail))


def test_decide_rival_only_sets_rival_entry() -> None:
    code_cls = import_module("research.experiments.EXP-0130.kit").Code
    a = code_cls(0x02700000)
    story.decide_rival(a, m.hers)
    code = bytes(a.finish())
    assert bytes((0xE0, story.GEN)) in code  # mov #0x11,r0
    assert bytes((0xE0, story.CHARLIE)) in code  # mov #0x03,r0
    # Must not spoof LOST (0xD3), FINISHES (0xE4), or CONTINUES (0x1C)
    assert bytes((0xE1, 5)) not in code  # mov #5,r1
    assert struct.pack(">I", story.RIVAL_ENTRY) in code


def test_choose_first_course_hook_and_constants() -> None:
    assert story.FIRST_COURSE_CALL == 0x06014B44
    assert story.SELECT_COURSE_CALL == 0x060669F0
    assert story.FIRST_COURSE_TARGET == 0x060231C6
    assert story.CALLS["first course"] == story.FIRST_COURSE_CALL
    code_cls = import_module("research.experiments.EXP-0130.kit").Code
    a = code_cls(0x02700000)
    story.choose_course(a, m.hers)
    a.flush()
    story.choose_first_course(a, m.hers)
    a.flush()
    a.label("stock rows")
    a.data(bytes(0x80))
    a.label("her rows")
    a.data(bytes(0x80))
    code = bytes(a.finish())
    assert "first course" in a.labels and "first course was" in a.labels
    assert struct.pack(">I", story.ROWS) in code
