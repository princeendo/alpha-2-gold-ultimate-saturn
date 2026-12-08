"""Synthetic checks for CAM-013: Dhalsim off Cammy's course rows (EXP-0045)."""

from importlib import import_module

import pytest

c = import_module("research.experiments.EXP-0042.constants")
course = import_module("research.experiments.EXP-0042.course")

SIZE = c.CAMMY_COURSES + c.COURSE_ROW * c.COURSE_ROWS - c.PROGRAM
BISON = 0x0A


def program(rows: dict[int, bytes], fighter: int = c.CAMMY) -> bytearray:
    """0xFF filler with chosen course rows (row offset -> 8 bytes)."""
    data = bytearray(b"\xff" * SIZE)
    base = c.COURSES + 0x80 * fighter - c.PROGRAM
    for offset, row in rows.items():
        data[base + offset : base + offset + len(row)] = row
    return data


def apply(data: bytes, patch: list[tuple[int, int, int]]) -> bytes:
    out = bytearray(data)
    for address, old, new in patch:
        assert out[address - c.PROGRAM] == old
        out[address - c.PROGRAM] = new
    return bytes(out)


ROWS = {
    0x00: bytes.fromhex("010F080E040B030A"),
    0x10: bytes.fromhex("040C11080510030A"),
    0x18: bytes.fromhex("050D080F0711030A"),
}


def test_patch_replaces_each_dhalsim_with_rose() -> None:
    assert course.course_patch(bytes(program(ROWS))) == [
        (c.CAMMY_COURSES + 0x00 + 1, 0x0F, 0x09),
        (c.CAMMY_COURSES + 0x18 + 3, 0x0F, 0x09),
    ]


def test_patch_refuses_row_with_rose_already() -> None:
    with pytest.raises(ValueError):
        course.course_patch(bytes(program({0x08: bytes.fromhex("020E0710090F030A")})))


def test_rows_after_patch_hold_no_rival() -> None:
    data = bytes(program(ROWS))
    patched = apply(data, course.course_patch(data))
    assert all(c.DHALSIM not in row for row in course.course_rows(patched, c.CAMMY))
    assert course.course_rows(patched, c.CAMMY)[0] == bytes.fromhex("0109080E040B030A")


def test_other_fighters_rows_untouched() -> None:
    data = program(ROWS)
    bison_row = bytes.fromhex("020E0710040F0900")
    base = c.COURSES + 0x80 * BISON - c.PROGRAM
    data[base : base + 8] = bison_row
    patched = apply(bytes(data), course.course_patch(bytes(data)))
    assert course.course_rows(patched, BISON) == course.course_rows(bytes(data), BISON)
    assert course.course_rows(patched, BISON)[0] == bison_row


def test_course_rows_shape() -> None:
    rows = course.course_rows(bytes(program(ROWS)), c.CAMMY)
    assert len(rows) == c.COURSE_ROWS
    assert all(len(row) == c.COURSE_ROW for row in rows)
    assert rows[3] == ROWS[0x18]


def test_constants_match_the_survey() -> None:
    assert c.CAMMY_COURSES == 0x0604B2EF
    assert c.COURSE_SUBSTITUTE == 0x09
