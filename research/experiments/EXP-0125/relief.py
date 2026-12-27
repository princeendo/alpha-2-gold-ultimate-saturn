"""Mock up "ULTIMATE" in the stone of the loading screen (ULT-002).

usage: uv run --no-project --with pillow python relief.py FILES OUT.png

FILES has the stock NOWLOAD.DOT, .MAP and .COL. Only a picture is made (stock, bare,
new); no disc byte is changed. What "GOLD" covers is taken from the same stone: the bars
of the "2" from further left on the same line, the rest mirrored from the left side.
"""

import struct
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0123"))
import badge

FIRST, WIDTH = 0x3768, 64
MIRROR = 346
# fmt: off
UNDER = [
    (178, 172), (178, 158), (196, 145), (212, 141), (212, 134), (222, 131),
    (244, 131), (244, 149), (224, 161), (208, 168), (197, 178), (182, 178),
]
# fmt: on
WORD = (17, 0.34, 0.14, 0.2, 168, 169)  # as badge.VARIANTS
BARS, END_OF_2 = range(151, 163), 200
SIZE = (352, 224)
SIDES = ((1, 0), (-1, 0), (0, 1), (0, -1))


def picture(folder: Path) -> tuple[list[list[int]], list[tuple[int, int, int]]]:
    """Colour numbers by line and column; the second palette's are 16 higher."""
    dots, names = ((folder / f"NOWLOAD.{e}").read_bytes() for e in ("DOT", "MAP"))
    words = struct.unpack(">32H", (folder / "NOWLOAD.COL").read_bytes())
    out = [[0] * SIZE[0] for _ in range(SIZE[1])]
    for y in range(SIZE[1]):
        for x in range(SIZE[0]):
            at = (y // 8 * WIDTH + x // 8) * 4
            (name,) = struct.unpack_from(">I", names, at)
            column, line = x % 8 ^ 7 * (name >> 30 & 1), y % 8 ^ 7 * (name >> 31)
            tile = (name & 0x7FFF) - FIRST
            pair = dots[tile * 32 + line * 4 + column // 2]
            out[y][x] = (pair & 15 if column % 2 else pair >> 4) + (name >> 12 & 16)
    return out, [badge.rgb(word) for word in words]


def bare(stock: list[list[int]]) -> list[list[int]]:
    """The relief without its "GOLD"."""
    mask = Image.new("1", SIZE)
    ImageDraw.Draw(mask).polygon(UNDER, fill=1)
    out = [line[:] for line in stock]
    for y in range(SIZE[1]):
        for x in range(SIZE[0]):
            if not mask.getpixel((x, y)):
                continue
            if y in BARS and x <= END_OF_2:
                out[y][x] = stock[y][x - 24]
            else:
                out[y][x] = stock[y][MIRROR - x]
    return out


def carve(stone: list[list[int]]) -> list[list[int]]:
    badge.VARIANTS["relief"] = WORD
    cells = badge.badge("ULTIMATE", "relief")
    body = {(int(x), int(y)) for (x, y), n in cells.items() if n != badge.PURPLE}
    # Without the badge's outline, which would close the gaps at this size.
    ink = {(x, y) for x, y in body if all((x + a, y + b) in body for a, b in SIDES)}
    out = [line[:] for line in stone]
    around = {(x + a, y + b) for x, y in ink for a, b in SIDES}
    shadow = {(x + d, y + e) for x, y in ink for d, e in ((1, 1), (2, 1), (2, 2))}
    for x, y in around | shadow:
        out[y][x] = (12 if (x, y) in shadow else 9) + stone[y][x] % 3
    for x, y in ink:
        lit = (x - 1, y) not in ink or (x, y - 1) not in ink
        out[y][x] = 1 if lit else 2 + stone[y][x] % 3
    return out


def main() -> None:
    stock, colours = picture(Path(sys.argv[1]))
    empty = bare(stock)
    big = Image.new("RGB", (SIZE[0] * 3, SIZE[1] * 1))
    for number, lines in enumerate((stock, empty, carve(empty))):
        view = Image.new("RGB", SIZE)
        view.putdata([colours[n] for line in lines for n in line])
        big.paste(view, (SIZE[0] * number, 0))
    big.save(sys.argv[2])


if __name__ == "__main__":
    main()
