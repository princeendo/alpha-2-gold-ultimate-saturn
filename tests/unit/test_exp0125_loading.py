"""ULTIMATE on the loading screen, on synthetic stone (ULT-002)."""

import struct
from importlib import import_module

import pytest

loading = import_module("research.experiments.EXP-0125.loading")


def stock() -> dict[str, bytes]:
    """Stone of 387 different tiles, of which the screen shows each but the last 19."""
    dots = b"".join(
        bytes(
            (tile >> 4 * (i % 3) & 15) << 4 | tile >> 4 * (i % 3) & 15
            for i in range(32)
        )
        for tile in range(loading.TILES)
    )
    names = [loading.FIRST + at % 368 for at in range(2048)]
    return {loading.DOTS: dots, loading.NAMES: struct.pack(">2048I", *names)}


def screen(files: dict[str, bytes]) -> dict[int, list[int]]:
    names = struct.unpack(">2048I", files[loading.NAMES])
    return {at: loading.cell(files[loading.DOTS], n) for at, n in enumerate(names)}


def lone_word() -> dict[str, bytes]:
    """As stock, but with the tiles under the word shown nowhere else."""
    files = stock()
    under, word = loading.art()
    cells = sorted({y // 8 * loading.WIDTH + x // 8 for x, y in under | word})
    names = [loading.FIRST] * 2048
    for number, at in enumerate(cells):
        names[at] = loading.FIRST + 1 + number
    return files | {loading.NAMES: struct.pack(">2048I", *names)}


def test_the_word_is_shown_and_nothing_else_changes() -> None:
    before = lone_word()
    after = loading.build(before)
    assert {n: len(d) for n, d in after.items()} == {
        n: len(d) for n, d in before.items()
    }
    under, word = loading.art()
    old, new = screen(before), screen(after)
    for at in range(2048):
        for i in range(64):
            place = at % 64 * 8 + i % 8, at // 64 * 8 + i // 8
            how = word.get(place)
            if how == "1":
                assert new[at][i] == loading.LIT
            elif how:
                assert 0 <= new[at][i] - loading.SHADES[how] < 3
            elif place not in under:
                assert new[at][i] == old[at][i]


def test_a_screen_without_room_is_refused() -> None:
    with pytest.raises(ValueError, match="do not fit"):
        loading.build(stock())


def test_other_tiles_than_stock_are_refused() -> None:
    files = stock()
    with pytest.raises(ValueError, match="not stock"):
        loading.build(files | {loading.DOTS: files[loading.DOTS][:-32]})
