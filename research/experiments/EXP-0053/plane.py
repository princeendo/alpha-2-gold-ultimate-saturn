"""Read and write the ending's NBG0 picture plane (EXP-0053).

NBG0 in the stock ending (VDP2 shadow 0x060539C0): 16x16 characters (2x2
cells), 16 colours, two-word pattern names, a plane of 2x2 pages at VDP2
VRAM 0x18000 (pack chunk 2 offset 0x10000), each page 32x32 patterns, page
order top-left, top-right, bottom-left, bottom-right (0x1000 bytes each).
Word 0 of a pattern name holds the flips (bits 15, 14) and the palette
(bits 6-0, colour = palette * 16 + pixel); word 1 holds the first cell
number (cell = 32 bytes at VDP2 VRAM cell * 0x20).

usage: python3 -I plane.py VRAM.BIN CRAM.BIN X Y W H OUT.ppm
  renders plane pixels (X..X+W, Y..Y+H) from dumps as a PPM.
"""

import struct
import sys
from pathlib import Path

PLANE = 0x18000


def entry_address(px: int, py: int) -> int:
    """VRAM address of the pattern name covering plane pixel (px, py)."""
    col, row = (px % 1024) // 16, (py % 1024) // 16
    page = (row // 32) * 2 + col // 32
    return PLANE + page * 0x1000 + ((row % 32) * 32 + col % 32) * 4


def pixel(vram: bytes, px: int, py: int) -> int:
    """CRAM colour index at a plane pixel; 0 low nibble means transparent."""
    word0, word1 = struct.unpack_from(">HH", vram, entry_address(px, py))
    x, y = px % 16, py % 16
    if word0 & 0x4000:
        x = 15 - x
    if word0 & 0x8000:
        y = 15 - y
    cell = word1 + (y // 8) * 2 + x // 8
    byte = vram[cell * 0x20 + (y % 8) * 4 + (x % 8) // 2]
    nibble = byte >> 4 if x % 2 == 0 else byte & 0xF
    return (word0 & 0x7F) * 16 + nibble if nibble else 0


def rgb555(cram: bytes, index: int) -> tuple[int, int, int]:
    value = struct.unpack_from(">H", cram, index * 2)[0]
    return tuple(((value >> s) & 0x1F) * 255 // 31 for s in (0, 5, 10))


def main() -> None:
    vram, cram = Path(sys.argv[1]).read_bytes(), Path(sys.argv[2]).read_bytes()
    x0, y0, w, h = map(int, sys.argv[3:7])
    body = bytearray()
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            index = pixel(vram, x, y)
            body += bytes(rgb555(cram, index)) if index else b"\xff\x00\xff"
    with open(sys.argv[7], "wb") as out:
        out.write(b"P6 %d %d 255\n" % (w, h) + body)


if __name__ == "__main__":
    main()
