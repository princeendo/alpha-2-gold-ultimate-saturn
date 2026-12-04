"""Rasterize VDP1 portrait sprites into palette-indexed pixel maps.

A map is {(x, y): (bank, index)} for opaque pixels of the 4bpp colour-bank
sprites whose characters lie in the given source ranges and whose colour
banks are in the given set.
"""

from render_vdp1 import commands


def raster(vram: bytes, sources, banks) -> dict:
    pixels = {}
    for _, src, w, h, colr, pmod, x0, y0 in commands(vram):
        bank = colr & 0x7F0
        if (pmod >> 3) & 7 or bank not in banks:
            continue
        if not any(lo <= src < hi for lo, hi in sources):
            continue
        for y in range(h):
            for x in range(w):
                byte = vram[src + (y * w + x) // 2]
                pixel = byte >> 4 if x % 2 == 0 else byte & 15
                if pixel:
                    pixels[(x0 + x, y0 + y)] = (bank, pixel)
    return pixels


def best_offset(source: dict, target: dict, span: int = 96):
    """Translation (dx, dy) of source onto target with the most equal pixels."""
    source_colours = {}
    for (x, y), (_, index) in source.items():
        source_colours[(x, y)] = index
    best = (0, 0, 0)
    sample = list(target.items())[::7]
    for dy in range(-span, span + 1):
        for dx in range(-span, span + 1):
            hits = sum(
                1
                for (x, y), (_, index) in sample
                if source_colours.get((x - dx, y - dy)) == index
            )
            if hits > best[0]:
                best = (hits, dx, dy)
    return best
