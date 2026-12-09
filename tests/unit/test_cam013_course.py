"""Synthetic checks for CAM-013: Dhalsim off Cammy's course rows (EXP-0045)."""

from importlib import import_module

import pytest

c = import_module("research.experiments.EXP-0042.constants")
course = import_module("research.experiments.EXP-0042.course")

SIZE = c.CAMMY_COURSES + c.COURSE_ROW * c.COURSE_ROWS - c.PROGRAM
BISON = 0x0A
# Stock (row offset, position) of each 0F in Cammy's rows (EXP-0044 scan).
STOCK_DHALSIM = (
    (0x00, 1), (0x08, 5), (0x18, 3), (0x20, 3), (0x28, 5),
    (0x38, 1), (0x40, 4), (0x50, 0), (0x58, 5), (0x68, 4),
)  # fmt: skip


def program() -> bytearray:
    """0xFF filler with 0F at Cammy's ten stock Dhalsim sites."""
    data = bytearray(b"\xff" * SIZE)
    for address in c.COURSE_SITES:
        data[address - c.PROGRAM] = c.DHALSIM
    return data


def apply(data: bytes, patch: list[tuple[int, int, int]]) -> bytes:
    out = bytearray(data)
    for address, old, new in patch:
        assert out[address - c.PROGRAM] == old
        out[address - c.PROGRAM] = new
    return bytes(out)


def test_course_sites_are_the_stock_dhalsim_bytes() -> None:
    stock = tuple(c.CAMMY_COURSES + o + p for o, p in STOCK_DHALSIM)
    assert stock == c.COURSE_SITES
    assert c.CAMMY_COURSES == 0x0604B2EF
    assert c.COURSE_SUBSTITUTE == 0x09


def test_patch_replaces_each_dhalsim_with_rose() -> None:
    assert course.course_patch(bytes(program())) == [
        (address, 0x0F, 0x09) for address in c.COURSE_SITES
    ]


def test_patch_refuses_row_with_rose_already() -> None:
    data = program()
    data[c.CAMMY_COURSES + 0x08 - c.PROGRAM] = c.COURSE_SUBSTITUTE
    with pytest.raises(ValueError):
        course.course_patch(bytes(data))


def test_patch_refuses_dhalsim_off_the_pinned_sites() -> None:
    data = program()
    data[c.CAMMY_COURSES + 0x10 - c.PROGRAM] = c.DHALSIM
    with pytest.raises(ValueError):
        course.course_patch(bytes(data))


def test_patch_refuses_a_missing_dhalsim() -> None:
    data = program()
    data[c.COURSE_SITES[4] - c.PROGRAM] = 0x0E
    with pytest.raises(ValueError):
        course.course_patch(bytes(data))


def test_rows_after_patch_hold_no_rival() -> None:
    data = bytes(program())
    patched = apply(data, course.course_patch(data))
    rows = course.course_rows(patched, c.CAMMY)
    assert all(c.DHALSIM not in row for row in rows)
    assert rows[0][1] == c.COURSE_SUBSTITUTE


def test_other_fighters_rows_untouched() -> None:
    data = program()
    bison_row = bytes.fromhex("020E0710040F0900")
    base = c.COURSES + 0x80 * BISON - c.PROGRAM
    data[base : base + 8] = bison_row
    patched = apply(bytes(data), course.course_patch(bytes(data)))
    assert course.course_rows(patched, BISON) == course.course_rows(bytes(data), BISON)
    assert course.course_rows(patched, BISON)[0] == bison_row


def test_course_rows_shape() -> None:
    rows = course.course_rows(bytes(program()), c.CAMMY)
    assert len(rows) == c.COURSE_ROWS
    assert all(len(row) == c.COURSE_ROW for row in rows)
    assert rows[3][3] == c.DHALSIM
