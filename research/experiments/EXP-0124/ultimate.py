"""ALPHA 2 ULTIMATE on the title and in the credits (ULT-001, ULT-003).

The title's badge is in the background tiles, and over the sky also in sprites in front
of them (EXP-0123). Both get the new word, the background also what was under the old
one. No file grows; the only change in 0.BIN is how many tiles it loads. title.json is
our own drawing, from art.py.
"""

import json
import struct
from collections.abc import Mapping
from pathlib import Path

OPENING, TILES, ENDING = "OPENING.Z", "OPENING.BIN", "ENDING.Z"
PROGRAM = "0.BIN"
BASE = 0x06068000  # OPENING.Z

# The badge's sprites: a count, format 6, a pointer to the places, then runs of tiles
# {first tile, palette, how many more}. A place is {dx, dy << 6 | how many more to the
# right}, from the sprite before; the first is three words, from ORIGIN.
LIST, LIST_END = 0x11894, 0x118F0
STOCK_LIST = bytes.fromhex("0014000606079a4a0138000f0002013b00090000")
ORIGIN = (0xB8, 0x88)
FIRST, PALETTE = 0x138, 0x0F  # palette 0x76F
ART = 0xBEC00  # tile FIRST in OPENING.BIN
OWN, FREE = 19, 5  # the badge's tiles, then five that only say NULL
NULLS = ART + OWN * 128

# The background: 8x8 tiles from 0x36B0 on, and two pages of 32x32 names.
CELLS, CELL = 0x4E000, 0x36B0
PAGES = (0x261A0, 0x271A0)
SCROLL = (72, 16)
BLANK = 0x36B0
BADGE_CELLS = range(0x3850, 0x3891)
# 0.BIN's load list has the size and address of this part of OPENING.BIN. It ends short
# of a sector, whose rest is 0xFF; video memory after it is empty on the title.
LOAD, LOADED, SECTOR_END = 0x3DD48, 0x3C20, 0x4000
# Colour words of the title's palettes, by number, as far as the logo's tiles use them.
# fmt: off
PALETTES = {
    0x00: (0, 0x3046, 0x189E, 0x315E, 0x41DE, 0x525E, 0x5ADE, 0x6B5E,
           0x0842, 0x18C6, 0x294A, 0x318C, 0x4210, 0x5294, 0x6B5A, 0x7BDE),
    0x11: (0, 0x5CCF, 0x189E, 0x315E, 0x41DE, 0x525E, 0x5ADE, 0x6B5E,
           0x05D8, 0x0639, 0x06BB, 0x18C6, 0x039E, 0x03FF, 0x3FFF, 0x7BDE),
    0x12: (0, 0x059A, 0x061B, 0x069C, 0x02FD, 0x037E, 0x03FF, 0x3FFF,
           0x0842, 0x18C6, 0x189E, 0x318C, 0x4210, 0x5ADE, 0x6B5A, 0x7BDE),
    0x13: (0, 0x059A, 0x5CCF, 0x069C, 0x02FD, 0x037E, 0x03FF, 0x3FFF,
           0x0842, 0x189E, 0x41DE, 0x318C, 0x5ADE, 0x5294, 0x6B5A, 0x7BDE),
    0x14: (0, 0x059A, 0x061B, 0x069C, 0x02FD, 0x037E, 0x03FF, 0x3FFF,
           0x0842, 0x18C6, 0x189E, 0x318C, 0x11EF, 0x5ADE, 0x5CCF, 0x7BDE),
    0x15: (0, 0x059A, 0x061B, 0x069C, 0x02FD, 0x037E, 0x03FF, 0x3FFF,
           0x0842, 0x18C6, 0x294A, 0x318C, 0x5CCF, 0x5294, 0x6B5A, 0x7BDE),
}
# fmt: on
# The badge's colour numbers as words, from palette 0x76F.
WORDS = {
    1: 0x019A,
    2: 0x021A,
    3: 0x029C,
    4: 0x02DC,
    5: 0x035E,
    6: 0x03DE,
    7: 0x3BDE,
    8: 0x0842,
    9: 0x18C6,
    12: 0x58CE,
    15: 0x7BDE,
}  # fmt: skip
RED, WHITE, BLACK = 0x189E, 0x7BDE, 0x0842
MIRROR = 367  # the circle is symmetrical: a pixel at x is the one at MIRROR - x

# The credits: {x, y, colour, 0, text}. A line clears only its own cells, so the next
# one on the same row has to be as wide.
LINES = (  # entry, its stock x, text at, stock text, new x, new text
    (0x153EC, 0x0E, 0xDB74, b" STREET FIGHTER ALPHA 2 GOLD", 0x0C,
     b"STREET FIGHTER ALPHA 2 ULTIMATE"),
    (0x154EC, 0x0E, 0xDE50, b"TAKAPON".center(28), 0x0C,
     b" " + b"TAKAPON".center(28) + b"  "),
)  # fmt: skip
SLOT = 32


def art() -> tuple[dict[tuple[int, int], str], dict[tuple[int, int], str]]:
    """title.json by screen position: the badge, and what goes behind the stock one."""
    data = json.loads(Path(__file__).with_name("title.json").read_text())
    out = []
    for part in ("badge", "behind"):
        grid = data[part]
        out.append(
            {
                (grid["left"] + x, grid["top"] + y): c
                for y, line in enumerate(grid["rows"])
                for x, c in enumerate(line)
                if c != "."
            }
        )
    return out[0], out[1]


def squares(badge: Mapping[tuple[int, int], str]) -> list[tuple[int, int]]:
    """16x16 squares over the badge in rows, for the row offset that needs fewest."""
    top, bottom = min(y for _, y in badge), max(y for _, y in badge)
    best: list[tuple[int, int]] = []
    for offset in range(16):
        out = []
        for y in range(top - offset, bottom + 1, 16):
            columns = sorted({x for x, line in badge if y <= line < y + 16})
            while columns:
                out.append((columns[0], y))
                columns = [x for x in columns if x >= out[-1][0] + 16]
        if not best or len(out) < len(best):
            best = out
    return best


def pack(pixels: list[int]) -> bytes:
    return bytes(a << 4 | b for a, b in zip(pixels[::2], pixels[1::2], strict=True))


def places(where: list[tuple[int, int]]) -> bytes:
    """The place table of sprites at these positions."""
    runs: list[list[int]] = []
    for x, y in where:
        if runs and (x, y) == (runs[-1][0] + 16 * (runs[-1][2] + 1), runs[-1][1]):
            runs[-1][2] += 1
        else:
            runs.append([x, y, 0])
    (x, y), out = ORIGIN, b""
    for number, (to_x, to_y, more) in enumerate(runs):
        dx, dy = to_x - x, to_y - y
        out += struct.pack(">2hH", dx, dy, more) if number == 0 else b""
        out += struct.pack(">2h", dx, dy << 6 | more) if number else b""
        x, y = to_x + 16 * more, to_y
    return out


def sprites(opening: bytearray, tiles: bytearray) -> None:
    badge, _ = art()
    where = squares(badge)
    null = tiles[NULLS : NULLS + 128]
    if tiles[NULLS : NULLS + FREE * 128] != null * FREE:
        raise ValueError("the tiles after the badge are not the stock placeholders")
    if opening[LIST : LIST + len(STOCK_LIST)] != STOCK_LIST:
        raise ValueError("the badge's sprite list is not stock")
    if len(where) > OWN + FREE:
        raise ValueError(f"{len(where)} tiles do not fit")
    for number, (x, y) in enumerate(where):
        pixels = [
            int(badge.get((x + i % 16, y + i // 16), "0"), 16) for i in range(256)
        ]
        tiles[ART + number * 128 : ART + (number + 1) * 128] = pack(pixels)
    at = LIST + 14
    new = struct.pack(">2HI", len(where), 6, BASE + at)
    new += struct.pack(">3H", FIRST, PALETTE, len(where) - 1) + places(where)
    if LIST + len(new) > LIST_END:
        raise ValueError("the sprite list does not fit")
    opening[LIST : LIST + len(new)] = new


def name_at(column: int, row: int) -> int:
    return PAGES[column // 32] + (row * 32 + column % 32) * 4


def cell_words(opening: bytes, tiles: bytes, at: int) -> list[int]:
    """The 64 colour words of the tile that the name at ``at`` shows; 0 is clear."""
    palette, name = struct.unpack_from(">2H", opening, at)
    start = CELLS + (name - CELL) * 32
    numbers = [n for pair in tiles[start : start + 32] for n in (pair >> 4, pair & 15)]
    words = [PALETTES[palette & 0x7F][n] if n else 0 for n in numbers]
    if palette & 0x4000:
        words = [words[i ^ 7] for i in range(64)]
    return [words[i ^ 56] for i in range(64)] if palette & 0x8000 else words


def nearest(words: list[int], palette: int) -> tuple[int, list[int]]:
    """How far off the closest colours of a palette are, and their numbers."""
    total, numbers = 0, {0: 0}
    for word in set(words) - {0}:
        far, numbers[word] = min(
            (sum(((word >> s & 31) - (own >> s & 31)) ** 2 for s in (0, 5, 10)), n)
            for n, own in enumerate(PALETTES[palette])
            if n
        )
        total += far * words.count(word)
    return total, [numbers[word] for word in words]


def background(opening: bytearray, tiles: bytearray, program: bytearray) -> None:
    badge, behind = art()

    def stock(x: int, y: int) -> int:
        x, y = x + SCROLL[0], y + SCROLL[1]
        words = cell_words(opening, tiles, name_at(x // 8, y // 8))
        return words[y % 8 * 8 + x % 8]

    screen = {}
    for (x, y), what in behind.items():
        if what == "M":
            word = stock(MIRROR - x, y)
            if word == RED:  # the left end of the "2", which has none on the right
                word = BLACK if y >= 184 else WHITE
        else:
            word = RED if what == "R" else WHITE
        screen[x, y] = word
    screen |= {place: WORDS[int(number, 16)] for place, number in badge.items()}

    cells: dict[int, dict[int, int]] = {}
    for (x, y), word in screen.items():
        x, y = x + SCROLL[0], y + SCROLL[1]
        cells.setdefault(name_at(x // 8, y // 8), {})[y % 8 * 8 + x % 8] = word
    changes = {}
    for at, pixels in cells.items():
        old = cell_words(opening, tiles, at)
        new = [pixels.get(i, word) for i, word in enumerate(old)]
        if new != old:
            changes[at] = new
    kept = {name for at, name in names(opening) if at not in changes}
    end = CELLS + LOADED
    if tiles[end : CELLS + SECTOR_END] != b"\xff" * (SECTOR_END - LOADED):
        raise ValueError("the rest of the tiles' last sector is not empty")
    if program[LOAD : LOAD + 4] != LOADED.to_bytes(4, "big"):
        raise ValueError("the size of the title's tiles is not stock")
    program[LOAD : LOAD + 4] = SECTOR_END.to_bytes(4, "big")
    free = [name for name in BADGE_CELLS if name not in kept]
    free += range(CELL + LOADED // 32, CELL + SECTOR_END // 32)
    drawn: dict[bytes, int] = {}
    for at, new in changes.items():
        if not any(new):
            struct.pack_into(">2H", opening, at, 0, BLANK)
            continue
        palette = min(PALETTES, key=lambda number: nearest(new, number)[0])
        cell = pack(nearest(new, palette)[1])
        if cell not in drawn:
            drawn[cell] = free.pop(0)
        struct.pack_into(">2H", opening, at, palette, drawn[cell])
    for cell, name in drawn.items():
        at = CELLS + (name - CELL) * 32
        tiles[at : at + 32] = cell


def names(opening: bytes | bytearray) -> list[tuple[int, int]]:
    """Every name of the title's two pages, with its place in the file."""
    return [
        (at, struct.unpack_from(">H", opening, at + 2)[0])
        for page in PAGES
        for at in range(page, page + 0x1000, 4)
    ]


def credits(ending: bytes) -> bytes:
    out = bytearray(ending)
    for entry, x, at, stock, new_x, text in LINES:
        if out[entry] != x or out[at : at + SLOT] != stock + b"\0\xff\xff\xff":
            raise ValueError(f"the credits line at {at:#x} is not stock")
        out[entry] = new_x
        out[at : at + SLOT] = text + b"\0"
    return bytes(out)


def build(files: Mapping[str, bytes]) -> dict[str, bytes]:
    opening, tiles = bytearray(files[OPENING]), bytearray(files[TILES])
    program = bytearray(files[PROGRAM])
    background(opening, tiles, program)
    sprites(opening, tiles)
    return {
        OPENING: bytes(opening),
        TILES: bytes(tiles),
        PROGRAM: bytes(program),
        ENDING: credits(files[ENDING]),
    }
