"""ALPHA 2 ULTIMATE in the stone of the loading screen (ULT-002).

loading.json is our own drawing, from relief.py: which pixels the stock word covers and
which the new one takes. Every shade comes from the disc's own stone. No file grows: the
new tiles go where the old word's were and into tiles that the screen never shows.
"""

import json
import struct
from collections.abc import Mapping
from pathlib import Path

DOTS, NAMES = "NOWLOAD.DOT", "NOWLOAD.MAP"
FIRST, TILES, WIDTH = 0x3768, 387, 64  # 4-bit 8x8 tiles; names of 32 bits, 64x32
MIRROR = 346  # the circle is symmetrical: a pixel at x is the one at MIRROR - x
BAR = 24  # how far left the bars of the "2" are copied from
# The word: the darkest of three shades, by how light the stone is there.
SHADES = {"a": 2, "c": 9, "d": 12}
LIT = 1
Place = tuple[int, int]


def art() -> tuple[dict[Place, str], dict[Place, str]]:
    """What is under the stock word, "M" mirrored or "B" bars, and the new word."""
    data = json.loads(Path(__file__).with_name("loading.json").read_text())
    under, word = (
        {
            (data["left"] + x, data["top"] + y): c
            for y, line in enumerate(data[part])
            for x, c in enumerate(line)
            if c != "."
        }
        for part in ("under", "word")
    )
    return under, word


def cell(dots: bytes, name: int) -> list[int]:
    """The 64 colour numbers that a name shows."""
    start = ((name & 0x7FFF) - FIRST) * 32
    flip = 7 * (name >> 30 & 1) | 56 * (name >> 31)
    numbers = [n for pair in dots[start : start + 32] for n in (pair >> 4, pair & 15)]
    return [numbers[i ^ flip] for i in range(64)]


def build(files: Mapping[str, bytes]) -> dict[str, bytes]:
    stock, names = files[DOTS], list(struct.unpack(">2048I", files[NAMES]))
    if len(stock) != TILES * 32:
        raise ValueError("the loading screen's tiles are not stock")

    def pixel(x: int, y: int) -> int:
        return cell(stock, names[y // 8 * WIDTH + x // 8])[y % 8 * 8 + x % 8]

    under, word = art()
    stone = {
        (x, y): pixel(MIRROR - x if how == "M" else x - BAR, y)
        for (x, y), how in under.items()
    }
    drawn = dict(stone)
    for place, how in word.items():
        speckle = (stone[place] if place in stone else pixel(*place)) % 3
        drawn[place] = LIT if how == "1" else SHADES[how] + speckle

    changes: dict[int, list[int]] = {}
    for x, y in drawn:
        at = y // 8 * WIDTH + x // 8
        if at not in changes:
            left, top = x // 8 * 8, y // 8 * 8
            old = cell(stock, names[at])
            new = [
                drawn.get((left + i % 8, top + i // 8), was)
                for i, was in enumerate(old)
            ]
            if new != old:
                changes[at] = new
    if any(names[at] & 0x3FFF8000 for at in changes):
        raise ValueError("the loading screen's names are not stock")
    kept = {name & 0x7FFF for at, name in enumerate(names) if at not in changes}
    free = [name for name in range(FIRST, FIRST + TILES) if name not in kept]

    # Too few tiles: the bare stone repeats, so the cells closest to a tile that stays
    # use that one.
    written = {place[1] // 8 * WIDTH + place[0] // 8 for place in word}
    near = []
    shown = {name: cell(stock, name) for name in kept}
    for at in changes.keys() - written:
        off, name = min(
            (sum((a - b) ** 2 for a, b in zip(changes[at], old, strict=True)), name)
            for name, old in shown.items()
        )
        near.append((off, at, name))
    dots = bytearray(stock)
    for _, at, name in sorted(near)[: max(0, len(changes) - len(free))]:
        names[at] = name
        del changes[at]
    if len(changes) > len(free):
        raise ValueError("the loading screen's new tiles do not fit")
    for (at, new), name in zip(sorted(changes.items()), free, strict=False):
        names[at] = name
        start = (name - FIRST) * 32
        dots[start : start + 32] = bytes(
            a << 4 | b for a, b in zip(new[::2], new[1::2], strict=True)
        )
    return {DOTS: bytes(dots), NAMES: struct.pack(">2048I", *names)}
