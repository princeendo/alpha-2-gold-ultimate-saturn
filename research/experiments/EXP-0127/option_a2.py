"""Option A2 art: 1.125x nearest neighbour, an edge, 16x16 cells.

Pixels here are Saturn pens: 0 is clear, 1 is the outline (LIN-001, EXP-0127). Her body
has a thin edge, her own outer pixels made dark; effects have one more pixel (EXP-0146).
"""

from __future__ import annotations

import math
from collections.abc import Sequence

Grid = list[list[int]]
OUTLINE = 1
# The dark shade of each of her body's pens: skin and hair, cloth, armour. White stays,
# or the sword would lose its shine.
DARK = (0, 1, 2, 6, 6, 7, 7, 7, 11, 11, 11, 7, 15, 15, 15, 15)
HAIR = (6, 7)
BELLY, HIP, TAIL = -61, -43, 16  # rows above her feet that show twice; where hair hangs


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


def thin(rows: Grid) -> Grid:
    """``rows`` with a clear border, and each pixel beside a clear one in its dark
    shade"""
    wide = len(rows[0]) + 2
    src = [[0] * wide, *([0, *r, 0] for r in rows), [0] * wide]
    out = [r[:] for r in src]
    for y, row in enumerate(src):
        for x, pen in enumerate(row):
            if pen and not (
                src[y - 1][x] and src[y + 1][x] and row[x - 1] and row[x + 1]
            ):
                out[y][x] = DARK[pen]
    return out


def breathe(x0: int, y0: int, rows: Grid, phase: int) -> tuple[int, int, Grid]:
    """Her stance, scaled, as she breathes out: 1 the chest sinks and the hair is late,
    2 the hips sink too. The rows that go are ones the scaling shows twice."""
    gone = (BELLY, HIP)[:phase]
    if any(rows[at - y0] != rows[at - y0 - 1] for at in gone):
        raise ValueError("not a row that shows twice")
    out = [r[:] for y, r in enumerate(rows, y0) if y not in gone]
    if phase == 1:
        for line, below in zip(out, [r[:] for r in out[1:]], strict=False):
            for x in range(TAIL - x0, len(line)):
                if not line[x] and below[x] in HAIR:
                    line[x] = below[x]
    return x0, y0 + len(gone), out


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


def convert(
    x0: int, y0: int, rows: Grid, ops: str = "", body: bool = True
) -> tuple[int, int, Grid]:
    """The frame after ``ops``, scaled and with its edge, and its new corner, relative
    to the feet. ``ops`` are ``edit``'s, or ``bN`` for a part of her breath."""
    breath = int(ops[1:]) if ops[:1] == "b" else 0
    if not breath:
        x0, y0, rows = edit(x0, y0, rows, ops)
    x0, y0, rows = x0 * 9 // 8, y0 * 9 // 8, scale(rows)
    if breath:
        x0, y0, rows = breathe(x0, y0, rows, breath)
    return x0 - 1, y0 - 1, (thin if body else outline)(rows)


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
