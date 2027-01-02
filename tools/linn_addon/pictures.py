"""Linn's pictures and colours as the Saturn has them (LIN-001, LIN-003, LIN-023).

A picture is 1.125x nearest neighbour, with an edge, in 16x16 cells. Pixels here are
Saturn pens: 0 is clear, 1 is the outline. Her body has a thin edge, her own outer
pixels made dark; effects have one more pixel (EXP-0146).
"""

from __future__ import annotations

import math
import struct
from collections.abc import Sequence
from typing import Any

from tools.linn_addon import arcade

# Arcade palette -> which of the five rows, as an entry's flag word has it.
ROW = {3: 0, 12: 1, 15: 2}
FIVE = (3, 12, 15, 15, 12)  # what the five rows hold
# Her body's colours by ``COSTUME``: buttons X, A, Y, B, Z, C. The arcade's pens 7 to 10
# are the cloth and 11 to 14 the armour; None is the arcade's own.
COSTUMES = (
    None,
    "66aaff 3377ee 2255bb 113377 eeeeff bbbbcc 778899 445566",  # cobalt, silver
    "aaaa66 888844 667733 444422 ddccaa aa9977 776655 443333",  # olive, khaki
    "ff6655 dd2222 aa1122 660011 ffee99 ddaa44 996622 553311",  # crimson, gold
    "777788 555566 333344 222233 aaffff 55ccdd 337799 224455",  # black, cyan
    "99aabb 667788 445566 223344 ee7799 cc3366 992244 661133",  # Ken's guest
)
FACE_SHIFT = 8  # shift left after mirroring so the timer never hides her face
DIM = 0.6, 0.5, 0.65  # of red, green and blue, as she waits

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


def apart(one: bytes, two: bytes) -> int:
    return sum((a - b) ** 2 for a, b in zip(one, two, strict=True))


def encode_cell(tile: bytes) -> bytes:
    """A self-contained stream for a 128-byte tile: zero runs and literal runs
    only, no copy (5,658 stock cells copy bytes from earlier cells, so a moved
    or edited cell must be re-encoded). Not as small as the stock encoder."""
    words = [tile[i : i + 2] for i in range(0, len(tile), 2)]
    out, i = bytearray(), 0
    while i < len(words):
        zero = words[i] == b"\0\0"
        j = i
        while j < len(words) and j - i < 64 and (words[j] == b"\0\0") == zero:
            j += 1
        out.append((0x40 if zero else 0) + j - i - 1)
        if not zero:
            out += b"".join(words[i:j])
        i = j
    return bytes(out)


def encode_layout(pos: list[tuple[int, int]]) -> bytes:
    """A layout (``frame_set.layout``) yielding ``pos``: rows of cells 16 px apart."""
    rows: list[list[tuple[int, int]]] = []
    for x, y in pos:
        row = rows[-1] if rows else None
        if row and len(row) < 64 and (x, y) == (row[-1][0] + 16, row[-1][1]):
            row.append((x, y))
        else:
            rows.append([(x, y)])
    (x0, y0), out = rows[0][0], b""
    last, y = (x0, y0), y0
    for i, row in enumerate(rows):
        dy, w = row[0][1] - y, len(row) - 1
        assert -512 <= dy < 512
        if i == 0:
            out += struct.pack(">3h", x0, y0, w)
        else:
            out += struct.pack(">hH", row[0][0] - last[0], (dy << 6 | w) & 0xFFFF)
        last, y = row[-1], row[0][1]
    return out


def rgb555(rgb: bytes) -> int:
    r, g, b = (round(c * 31 / 255) for c in rgb)
    return 0x8000 | b << 10 | g << 5 | r


def colours(rom: bytes) -> bytes:
    """Rows of 16, six for the body and then the four of the effects. The arcade's pen
    15 is clear, and pen 0 is our 1."""
    table = arcade.palettes(rom)
    rows = [table[FIVE[0]][:15] for _ in COSTUMES] + [table[n][:15] for n in FIVE[1:]]
    for row, costume in zip(rows, COSTUMES, strict=False):
        if costume:
            row[7:15] = [bytes.fromhex(c) for c in costume.split()]
    return b"".join(struct.pack(">16H", 0, *map(rgb555, row)) for row in rows)


def face(drawing: str, rows: bytes) -> bytes:
    """Our face A in the first seven of her colours, which it shares a row with.

    It faces left; stock HUD textures face right (VDP1 H-flips P2). Mirror and
    shift left by FACE_SHIFT so her face sits clear of the timer digits.
    """

    def distance(word: int, colour: bytes) -> int:
        hers = (word >> 5 * i & 31 for i in range(3))
        return sum((a * 255 // 31 - b) ** 2 for a, b in zip(hers, colour, strict=True))

    colours, *lines = drawing.splitlines()
    row = struct.unpack_from(">16H", rows)
    to = "0" + "".join(
        str(min(range(1, 8), key=lambda i: distance(row[i], bytes.fromhex(colour))))
        for colour in colours.split()
    )
    shifted = [line[::-1][FACE_SHIFT:] + "0" * FACE_SHIFT for line in lines]
    return bytes.fromhex("".join(to[int(v, 16)] for line in shifted for v in line))


def dimmed(rows: bytes) -> bytes:
    out = [
        sum(
            int((w >> s & 31) * part) << s
            for s, part in zip((0, 5, 10), DIM, strict=True)
        )
        | w & 0x8000
        for (w,) in struct.iter_unpack(">H", rows)
    ]
    return struct.pack(f">{len(out)}H", *out)


class Art:
    """The cells of each picture, once, and where its layout and entry are."""

    def __init__(self, rom: bytes, gfx: bytes) -> None:
        self.rom, self.gfx = rom, gfx
        self.data = bytearray(encode_cell(bytes(128)))
        self.offsets = [0]  # cell 0 is clear
        self.pictures: dict[tuple[int | None, str], tuple[int, int, int, bytes]] = {}
        # The set's own, in order: (where its cells are, their size, its layout)
        self.taken: dict[tuple[int, str], tuple[int, int, bytes]] = {}

    def picture(self, frame: int | None, ops: str) -> tuple[int, int, int, bytes]:
        """(first cell, cells, row, layout)"""
        key = (frame, ops)
        if key not in self.pictures:
            start = len(self.data)
            self.pictures[key] = self.draw(frame, ops)
            if frame is not None:
                size = len(self.data) - start
                self.taken[frame, ops] = start, size, self.pictures[key][3]
        return self.pictures[key]

    def frame(self, at: int) -> list[arcade.Part]:
        found = arcade.assembly(self.rom, at)
        if found is None:
            raise ValueError(f"no frame at {at:X}")
        return found[0]

    def draw(self, frame: int | None, ops: str) -> tuple[int, int, int, bytes]:
        if frame is None:
            return 0, 1, 0, struct.pack(">3h", 0, 0, 0)
        x, y, pixels = arcade.draw(self.frame(frame), self.gfx)
        rows = {ROW[p] for line in pixels for p, pen in line if pen != arcade.CLEAR}
        (row,) = rows
        ops, _, trail = ops.partition("+")
        image = convert(x, y, pens(pixels), ops, row == ROW[3])
        if trail:
            image = self.behind(image, trail)
        parts = cells(*image)
        first = len(self.offsets)
        for _, _, tile in parts:
            self.offsets.append(len(self.data))
            self.data += encode_cell(tile)
        place = encode_layout([(x, y) for x, y, _ in parts])
        return first, len(parts), row, place

    def behind(self, image: tuple[int, int, Any], trail: str) -> Any:
        """A body with an effect behind it, in the body's nearest colours. ``trail`` is
        FRAME/OPS@X,Y with X and Y the middle of the effect."""
        name, _, place = trail.partition("@")
        frame, _, ops = name.partition("/")
        dx, dy = map(int, place.split(","))
        found = self.frame(int(frame, 16))
        x1, y1, pixels = arcade.draw(found, self.gfx)
        (row,) = {p for line in pixels for p, pen in line if pen != arcade.CLEAR}
        x1, y1, back = convert(x1, y1, pens(pixels), ops, False)
        x1, y1 = x1 + dx, y1 + dy
        table = arcade.palettes(self.rom)
        nearest = [0] + [
            1 + min(range(15), key=lambda n: apart(table[3][n], colour))
            for colour in table[row][:15]
        ]
        x0, y0, front = image
        left, top = min(x0, x1), min(y0, y1)
        wide = max(x0 + len(front[0]), x1 + len(back[0])) - left
        high = max(y0 + len(front), y1 + len(back)) - top
        out = [[0] * wide for _ in range(high)]
        for x, y, rows, map_ in ((x1, y1, back, nearest), (x0, y0, front, range(16))):
            for j, line in enumerate(rows, y - top):
                for i, pen in enumerate(line, x - left):
                    if pen:
                        out[j][i] = map_[pen]
        return left, top, out

    def parts(self, name: str) -> dict[str, bytes]:
        """What is the set's here: all the cells, and all the layouts"""
        cells = (self.data[at : at + size] for at, size, _ in self.taken.values())
        places = (place for *_, place in self.taken.values())
        return {f"cells.{name}": b"".join(cells), f"places.{name}": b"".join(places)}
