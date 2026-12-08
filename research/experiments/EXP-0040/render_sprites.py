"""Render the textured VDP1 commands of a dump with an ending pack's palette.

usage: render_sprites.py DISC-FILES-DIR FIGHTER-ID VDP1-DUMP OUT.png

Draws 4bpp colour-bank sprites (colour 0 transparent) on black at 352x240.
The palette is the pack's 2,048-colour chunk indexed by the low 11 bits of
the command's colour word plus the pixel.
"""

import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0039"))
from ending_pack import split, write_png
from trace_scene import draws

disc, fighter = Path(sys.argv[1]), int(sys.argv[2], 16)
vram = Path(sys.argv[3]).read_bytes()
_, parts = split(disc, fighter)
chunk = next(data for dest, data in parts if dest >> 24 == 0x06)
palette = struct.unpack(f">{len(chunk) // 2}H", chunk)
rgb = bytearray(352 * 240 * 3)
count = 0
for kind, pmod, colr, src, width, height, xy in draws(vram):
    if kind != 0 or pmod >> 3 & 7 or width != 16:
        continue
    count += 1
    for y in range(height):
        for x in range(width):
            byte = vram[src + (y * width + x) // 2]
            pixel = byte >> 4 if x % 2 == 0 else byte & 15
            px, py = xy[0] + x, xy[1] + y
            if pixel and 0 <= px < 352 and 0 <= py < 240:
                colour = palette[(colr & 0x7F0) + pixel & 0x7FF]
                at = (py * 352 + px) * 3
                rgb[at] = (colour & 31) * 255 // 31
                rgb[at + 1] = (colour >> 5 & 31) * 255 // 31
                rgb[at + 2] = (colour >> 10 & 31) * 255 // 31
write_png(Path(sys.argv[4]), 352, 240, bytes(rgb))
print(count, "sprites")
