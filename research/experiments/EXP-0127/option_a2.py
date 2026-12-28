"""Option A2 art: 1.125x nearest neighbour, one pixel of outline, 16x16 cells.

Pixels here are Saturn pens: 0 is clear, 1 is the outline (LIN-001, EXP-0127).
"""

from __future__ import annotations

import math
from collections.abc import Sequence

Grid = list[list[int]]
OUTLINE = 1


def scale(rows: Grid) -> Grid:
    """9 pixels for 8. Every eighth source row and column shows twice."""
    height, width = len(rows) * 9 // 8, len(rows[0]) * 9 // 8
    return [[rows[y * 8 // 9][x * 8 // 9] for x in range(width)] for y in range(height)]


def outline(rows: Grid) -> Grid:
    """``rows`` with a border of 1 around it, and pen 1 beside each solid pixel."""
    wide = len(rows[0]) + 2
    src = [[0] * wide, *([0, *r, 0] for r in rows), [0] * wide]
    out = [r[:] for r in src]
    for y, row in enumerate(src):
        for x, pen in enumerate(row):
            if pen:
                continue
            around = (
                (y and src[y - 1][x])
                or (y + 1 < len(src) and src[y + 1][x])
                or (x and row[x - 1])
                or (x + 1 < wide and row[x + 1])
            )
            if around:
                out[y][x] = OUTLINE
    return out


def edit(x0: int, y0: int, rows: Grid, ops: str) -> tuple[int, int, Grid]:
    """Apply ``h`` and ``v`` flips, ``r`` (quarter turn clockwise) about the
    figure's middle, ``d`` (half of that), or ``sN`` (drop N rows a third up from
    the feet: a bend of the knees). Ops are separated by commas."""
    for op in filter(None, ops.split(",")):
        height, width = len(rows), len(rows[0])
        if op == "h":
            x0, rows = -x0 - width, [r[::-1] for r in rows]
        elif op == "v":
            rows = rows[::-1]
        elif op == "r":
            rows = [list(r) for r in zip(*rows[::-1], strict=True)]
            x0 += (width - height) // 2
            y0 += (height - width) // 2
        elif op == "d":
            size, k = int((height + width) * 0.71) + 1, 0.5**0.5
            turned = []
            for y in range(size):
                line = []
                for x in range(size):
                    u, v = x + 0.5 - size / 2, y + 0.5 - size / 2
                    sx = math.floor((u + v) * k + width / 2)
                    sy = math.floor((v - u) * k + height / 2)
                    inside = 0 <= sx < width and 0 <= sy < height
                    line.append(rows[sy][sx] if inside else 0)
                turned.append(line)
            x0, y0 = x0 + (width - size) // 2, y0 + (height - size) // 2
            rows = turned
        elif op[0] == "s":
            n = int(op[1:])
            at = height * 2 // 3
            rows, y0 = rows[:at] + rows[at + n :], y0 + n
        else:
            raise ValueError(op)
    return x0, y0, rows


def convert(x0: int, y0: int, rows: Grid) -> tuple[int, int, Grid]:
    """The scaled and outlined frame and its new corner, relative to the feet."""
    return x0 * 9 // 8 - 1, y0 * 9 // 8 - 1, outline(scale(rows))


def cells(x0: int, y0: int, rows: Grid) -> list[tuple[int, int, bytes]]:
    """``(x, y, 128-byte tile)`` for each cell that is not clear, on the grid
    offset that needs the fewest."""
    solid = [(x, y) for y, r in enumerate(rows) for x, pen in enumerate(r) if pen]
    if not solid:
        return []
    ox, oy = min(
        ((a, b) for a in range(16) for b in range(16)),
        key=lambda o: len({((x + o[0]) >> 4, (y + o[1]) >> 4) for x, y in solid}),
    )
    tiles: dict[tuple[int, int], bytearray] = {}
    for x, y in solid:
        gx, gy = x + ox, y + oy
        tile = tiles.setdefault((gy >> 4, gx >> 4), bytearray(128))
        at = 8 * (gy & 15) + (gx & 15) // 2
        tile[at] |= rows[y][x] << (0 if gx & 1 else 4)
    return [
        (x0 + 16 * cx - ox, y0 + 16 * cy - oy, bytes(t))
        for (cy, cx), t in sorted(tiles.items())
    ]


def pens(pixels: Sequence[Sequence[tuple[int, int]]]) -> Grid:
    """Arcade ``(palette, pen)`` pixels as Saturn pens (15 clear -> 0)."""
    return [[(pen + 1) & 15 for _, pen in row] for row in pixels]
