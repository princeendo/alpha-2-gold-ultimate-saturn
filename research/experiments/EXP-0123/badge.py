"""Draw "ULTIMATE" in the manner of the title's "GOLD" badge (ULT-001).

usage: uv run --no-project --with pillow python badge.py EVIDENCE [VARIANT ...]

EVIDENCE holds the title without its badge on three backdrops (plate-*.png), and gets
a mock-up of each variant on each. The badge is drawn from the outlines below, in the
colours of the stock badge's palette 76F, of which only the numbers are used here.
"""

import sys
from pathlib import Path

from PIL import Image, ImageDraw

Point = tuple[float, float]
# Colour numbers of palette 76F: the fill from the top down, then edges and shadow.
WHITE, PALE, DARK, BLACK, PURPLE = 15, 7, 9, 8, 12
BANDS = (
    (0.31, WHITE),
    (0.38, PALE),
    (0.48, 6),
    (0.58, 5),
    (0.66, 4),
    (0.74, 3),
    (0.86, 2),
)
LAST, WARM, WARMER = 1, 2, 1
RGB = {  # from the palette's words, 5 bits each
    1: 0x019A, 2: 0x021A, 3: 0x029C, 4: 0x02DC, 5: 0x035E, 6: 0x03DE, 7: 0x3BDE,
    8: 0x0842, 9: 0x18C6, 10: 0x294A, 12: 0x58CE, 15: 0x7BDE,
}  # fmt: skip

# Each letter: how wide it is, and its outlines in a box one high. An outline may have
# holes, cut out of all the ones before it. y runs down.
LETTERS: dict[str, tuple[float, list[list[Point]], list[list[Point]]]] = {
    "U": (0.74, [[(0, .04), (.30, 0), (.27, .62), (.33, .74), (.42, .74), (.48, .62),
                  (.50, .03), (.76, 0), (.74, .70), (.62, .90), (.42, 1), (.18, .98),
                  (.03, .84), (0, .66)]], []),
    "L": (0.64, [[(.02, .05), (.32, 0), (.27, .70), (.62, .62), (.66, .84), (.30, .96),
                  (0, 1)]], []),
    "T": (0.68, [[(-.04, .07), (.72, 0), (.70, .25), (.49, .27), (.45, .97), (.17, 1),
                  (.21, .29), (-.05, .31)]], []),
    "I": (0.32, [[(.03, .03), (.32, 0), (.29, .97), (0, 1)]], []),
    "M": (0.98, [[(.03, .04), (.33, 0), (.50, .42), (.70, .02), (.99, 0), (.96, .97),
                  (.69, 1), (.71, .50), (.54, .82), (.42, .83), (.28, .52), (.26, .98),
                  (0, 1)]], []),
    "A": (0.80, [[(.28, .03), (.58, 0), (.82, .96), (.55, 1), (.50, .80), (.29, .82),
                  (.24, .98), (-.03, 1)]], [[(.335, .62), (.47, .60), (.415, .30)]]),
    "E": (0.62, [[(.02, .05), (.64, 0), (.62, .23), (.29, .26), (.285, .39), (.54, .37),
                  (.52, .58), (.275, .60), (.27, .74), (.62, .71), (.60, .95), (0, 1)]],
          []),
}  # fmt: skip
VARIANTS = {  # height, slope up to the right, lean, gap, left, bottom of the first
    "a": (24, 0.42, 0.14, 0.12, 172, 204),
    "b": (22, 0.56, 0.14, 0.13, 184, 206),
    "c": (21, 0.34, 0.14, 0.13, 182, 196),
}
FINE = 8


def badge(word: str, variant: str) -> dict[Point, int]:
    """Colour numbers by screen position."""
    height, slope, lean, gap, left, bottom = VARIANTS[variant]
    out: dict[tuple[int, int], int] = {}
    shade: set[tuple[int, int]] = set()
    x0 = float(left)
    for letter in word:
        width, outlines, holes = LETTERS[letter]
        base = bottom - slope * (x0 - left)

        def place(point: Point, x0: float = x0, base: float = base) -> Point:
            u, v = point
            dx = u * height + lean * (1 - v) * height
            return (x0 + dx) * FINE, (
                base - (1 - v) * height - slope * u * height
            ) * FINE

        big = Image.new("1", (352 * FINE, 224 * FINE))
        draw = ImageDraw.Draw(big)
        for fill, shapes in ((1, outlines), (0, holes)):
            for shape in shapes:
                draw.polygon([place(p) for p in shape], fill=fill)
        small = big.convert("L").resize((352, 224), Image.Resampling.BOX)
        pixels = small.load()
        ink = {(x, y) for x in range(352) for y in range(224) if pixels[x, y] >= 128}
        edge: dict[tuple[int, int], int] = {}
        for x, y in ink:
            v = 1 - (base - slope * (x - x0 - lean * height / 2) - y) / height
            for dx, dy in ((-1, 0), (0, -1)):
                if (x + dx, y + dy) not in ink:
                    edge[x + dx, y + dy] = WARM if v < 0.35 else WARMER
        for x, y in ink:
            for dx, dy in ((1, 0), (0, 1)):
                if (x + dx, y + dy) not in ink:
                    edge[x + dx, y + dy] = BLACK if (x + y) % 5 == 0 else DARK
        for x, y in ink | set(edge):
            shade |= {(x + d, y + d) for d in (1, 2)} | {(x + 3, y + 2)}
        out |= edge
        for x, y in ink:
            v = 1 - (base - slope * (x - x0 - lean * height / 2) - y) / height
            out[x, y] = next((c for limit, c in BANDS if v < limit), LAST)
            if (x - 1, y) not in ink and 0.35 < v < 0.85:
                out[x, y] = WHITE  # the glint along a left edge
        x0 += (width + gap) * height
    return {p: PURPLE for p in shade} | out


def rgb(word: int) -> tuple[int, int, int]:
    r, g, b = (((word >> s & 31) * 255 + 15) // 31 for s in (0, 5, 10))
    return r, g, b


def main() -> None:
    folder = Path(sys.argv[1])
    for name in sys.argv[2:] or VARIANTS:
        cells = badge("ULTIMATE", name)
        xs, ys = zip(*cells, strict=True)
        tiles = {(int(x) // 16, int(y) // 16) for x, y in cells}
        print(name, "box", min(xs), min(ys), max(xs), max(ys), len(tiles), "tiles")
        for tag in ("sky0", "sky2", "fire0"):
            plate = Image.open(folder / f"plate-{tag}.png").convert("RGB")
            picture = plate.copy()
            for (x, y), n in cells.items():  # a snapshot has 8 lines more above
                r, g, b = plate.getpixel((int(x), int(y) + 8))
                text = tag != "fire0" and y > 190 and (r > g > b or g + 20 < r < 100)
                if not text:  # the copyright lines are in front
                    picture.putpixel((int(x), int(y) + 8), rgb(RGB[n]))
            picture.save(folder / f"mock-{name}-{tag}.png")


if __name__ == "__main__":
    main()
