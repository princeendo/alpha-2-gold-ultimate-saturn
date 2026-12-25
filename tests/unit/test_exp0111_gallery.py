"""The gallery's file picker on synthetic data (GAL-001, EXP-0111)."""

import struct
from importlib import import_module

import pytest

gallery = import_module("research.experiments.EXP-0111.gallery")


def viewer() -> bytearray:
    data = bytearray(4642)
    at = gallery.MAKE_NAME - gallery.BASE
    data[at : at + 8] = gallery.STOCK_START
    at = gallery.NAME - gallery.BASE
    data[at : at + 13] = b" " * 13
    return data


def test_only_the_name_and_its_routine_change() -> None:
    stock = bytes(viewer())
    new = gallery.patch_viewer(stock)
    assert len(new) == len(stock)
    name = gallery.NAME - gallery.BASE
    assert new[name : name + 10] == b"SS001.PAK\0"
    start, end = (
        at - gallery.BASE for at in (gallery.MAKE_NAME, gallery.MAKE_NAME_END)
    )
    changed = [i for i in range(len(new)) if new[i] != stock[i]]
    assert all(start <= i < end or name <= i < name + 14 for i in changed)


def test_the_routine_reaches_its_two_constants() -> None:
    code = gallery.ROUTINE
    for at, value in ((4, gallery.NAME_TO_ID), (20, gallery.FILES)):
        assert code[at] >> 4 == 0xD
        slot = (gallery.MAKE_NAME + at & ~3) + 4 + 4 * code[at + 1] - gallery.MAKE_NAME
        assert struct.unpack_from(">I", code, slot)[0] == value


def test_an_unknown_viewer_is_refused() -> None:
    with pytest.raises(ValueError, match="unexpected picture viewer"):
        gallery.patch_viewer(bytes(4642))
