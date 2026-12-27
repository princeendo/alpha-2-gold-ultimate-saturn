"""ULTIMATE on the title and in the credits, on synthetic files (ULT-001, ULT-003)."""

import struct
from importlib import import_module

import pytest

ultimate = import_module("research.experiments.EXP-0124.ultimate")


def stock() -> dict[str, bytes]:
    """Files that are empty but for what the change checks or reads."""
    opening = bytearray(0x291A0)
    for at, _ in ultimate.names(opening):
        struct.pack_into(">2H", opening, at, 0, ultimate.BLANK)
    opening[ultimate.LIST : ultimate.LIST + 20] = ultimate.STOCK_LIST
    tiles = bytearray(ultimate.NULLS + ultimate.FREE * 128)
    pad = ultimate.CELLS + ultimate.LOADED, ultimate.CELLS + ultimate.SECTOR_END
    tiles[slice(*pad)] = b"\xff" * (pad[1] - pad[0])
    program = bytearray(ultimate.LOAD + 4)
    struct.pack_into(">I", program, ultimate.LOAD, ultimate.LOADED)
    ending = bytearray(0x15500)
    for entry, x, at, text, _, _ in ultimate.LINES:
        ending[entry] = x
        ending[at : at + ultimate.SLOT] = text + b"\0\xff\xff\xff"
    return {
        ultimate.OPENING: bytes(opening),
        ultimate.TILES: bytes(tiles),
        ultimate.PROGRAM: bytes(program),
        ultimate.ENDING: bytes(ending),
    }


def shown_sprites(files: dict[str, bytes]) -> dict[tuple[int, int], int]:
    """The badge as the game's sprite routine (0x06012BAC) places it."""
    opening, tiles = files[ultimate.OPENING], files[ultimate.TILES]
    count, kind, pointer = struct.unpack_from(">2HI", opening, ultimate.LIST)
    first, _, more = struct.unpack_from(">3H", opening, ultimate.LIST + 8)
    assert (kind, more + 1) == (6, count)
    at, (x, y), left, out = pointer - ultimate.BASE, ultimate.ORIGIN, -1, {}
    for number in range(count):
        if left > 0:
            x, left = x + 16, left - 1
        else:
            dx, dy = struct.unpack_from(">2h", opening, at)
            if left < 0:
                (left,) = struct.unpack_from(">H", opening, at + 4)
                at += 6
            else:
                dy, left = dy >> 6, dy & 63
                at += 4
            x, y = x + dx, y + dy
        start = ultimate.ART + (first - ultimate.FIRST + number) * 128
        for i, pair in enumerate(tiles[start : start + 128]):
            for half, colour in enumerate((pair >> 4, pair & 15)):
                if colour:
                    out[x + i % 8 * 2 + half, y + i // 8] = colour
    return out


def test_the_sprites_show_the_badge() -> None:
    badge, _ = ultimate.art()
    shown = shown_sprites(ultimate.build(stock()))
    assert shown == {place: int(number, 16) for place, number in badge.items()}


def test_the_background_shows_the_same_word() -> None:
    badge, _ = ultimate.art()
    files = ultimate.build(stock())
    for (x, y), number in badge.items():
        x, y = x + ultimate.SCROLL[0], y + ultimate.SCROLL[1]
        words = ultimate.cell_words(
            files[ultimate.OPENING],
            files[ultimate.TILES],
            ultimate.name_at(x // 8, y // 8),
        )
        want, got = ultimate.WORDS[int(number, 16)], words[y % 8 * 8 + x % 8]
        assert all(abs((want >> s & 31) - (got >> s & 31)) <= 4 for s in (0, 5, 10))


def test_no_file_grows_and_the_credits_lines_are_as_wide_as_each_other() -> None:
    before = stock()
    after = ultimate.build(before)
    assert {n: len(d) for n, d in after.items()} == {
        n: len(d) for n, d in before.items()
    }
    lines = []
    for entry, _, at, *_ in ultimate.LINES:
        lines.append(after[ultimate.ENDING][at : at + ultimate.SLOT].index(0))
        assert after[ultimate.ENDING][entry] == 0x0C
    assert lines == [31, 31]


@pytest.mark.parametrize(
    ("name", "at"),
    [
        (ultimate.OPENING, ultimate.LIST),
        (ultimate.TILES, ultimate.NULLS),
        (ultimate.TILES, ultimate.CELLS + ultimate.LOADED),
        (ultimate.PROGRAM, ultimate.LOAD),
        (ultimate.ENDING, 0xDB74),
    ],
)
def test_other_bytes_than_stock_are_refused(name: str, at: int) -> None:
    files = stock()
    data = bytearray(files[name])
    data[at] ^= 1
    with pytest.raises(ValueError, match="not"):
        ultimate.build(files | {name: bytes(data)})
