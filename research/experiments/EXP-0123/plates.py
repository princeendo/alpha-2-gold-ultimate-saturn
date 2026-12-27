"""Rebuild the title without its badge (ULT-001).

usage: uv run --no-project --with pillow python plates.py RUN EVIDENCE

RUN holds the pictures of title.py. Every pixel stays stock but those under the badge:
there the rim of the circle comes from ellipses fitted to its left side, and the bars of
the "2" run on to the right. Writes EVIDENCE/plate-NAME.png.
"""

import struct
import sys
from pathlib import Path

from PIL import Image

Colour = tuple[int, int, int]
Ellipse = tuple[float, float, float]  # centre y, half axes
RED, WHITE, BLACK = (240, 32, 48), (240, 240, 240), (16, 16, 16)
TOP = 8  # a snapshot has 8 lines more above
END_OF_2 = 223


def covered(vram: bytes) -> set[tuple[int, int]]:
    out, at = set(), 0x2A0
    while at < 0x520:
        ctrl, _, _, _, source, _, x, y = struct.unpack_from(">6H2h", vram, at)
        at += 32
        for i in range(256):
            pair = vram[source * 8 + i // 2]
            if pair & 15 if i % 2 else pair >> 4:
                dx, dy = i % 16, i // 16
                dx, dy = 15 - dx if ctrl & 16 else dx, 15 - dy if ctrl & 32 else dy
                out.add((x + dx, y + dy + TOP))
    return out


def fit(points: list[tuple[int, int]], axis: float) -> Ellipse:
    best: tuple[float, Ellipse] | None = None
    for cy in (n / 2 for n in range(260, 290)):
        for b in (n / 2 for n in range(120, 170)):
            squares = [1 - ((y - cy) / b) ** 2 for _, y in points]
            if min(squares) <= 0:
                continue
            roots = [s**0.5 for s in squares]
            reach = [axis - x for x, _ in points]
            a = sum(r * d for r, d in zip(roots, reach, strict=True)) / sum(squares)
            error = sum((a * r - d) ** 2 for r, d in zip(roots, reach, strict=True))
            if best is None or error < best[0]:
                best = error, (cy, a, b)
    if best is None:
        raise SystemExit("no ellipse fits the rim")
    return best[1]


def main() -> None:
    run, out = Path(sys.argv[1]), Path(sys.argv[2])
    mask = covered((run / "sprites.bin").read_bytes())
    clean = Image.open(run / "sky0.png").convert("RGB")
    dark = [
        [max(clean.getpixel((x, y))) <= 20 for x in range(280)]
        for y in range(clean.height)
    ]
    across = [x for x in range(94, 276) if dark[134][x]]
    axis = (across[0] + across[-1]) / 2
    outer, inner = [], []
    for y in range(155, 199):
        x = next(x for x in range(94, 184) if dark[y][x])
        outer.append((x, y))
        inner.append((next(x for x in range(x, 280) if not dark[y][x]), y))
    rims = fit(outer, axis), fit(inner, axis)

    def inside(rim: Ellipse, x: int, y: int) -> bool:
        cy, a, b = rim
        return ((x - axis) / a) ** 2 + ((y - cy) / b) ** 2 <= 1

    def rebuilt(x: int, y: int, back: Colour) -> Colour:
        if not inside(rims[0], x, y):
            return back
        if not inside(rims[1], x, y):
            return BLACK
        if y < 176 or x > END_OF_2:
            return WHITE
        red, green, _ = clean.getpixel((180 if y >= 184 else 191, y))
        return RED if red > 200 and green < 90 else WHITE

    for name in ("sky0", "sky2", "fire0"):
        plate = Image.open(run / f"s-{name}.png").convert("RGB")
        behind = Image.open(run / f"{name}.png").convert("RGB")
        for x, y in mask:
            r, g, b = back = behind.getpixel((x, y))
            text = y >= 199 and name != "fire0" and (r > g > b or g + 20 < r < 100)
            plate.putpixel((x, y), back if text else rebuilt(x, y, back))
        plate.save(out / f"plate-{name}.png")


if __name__ == "__main__":
    main()
