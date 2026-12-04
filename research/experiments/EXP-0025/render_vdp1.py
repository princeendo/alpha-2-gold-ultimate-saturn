"""Render the normal 4bpp colour-bank sprites in a VDP1 VRAM dump.

usage: render_vdp1.py VDP1-DUMP CRAM-DUMP OUT.ppm [MIN-SRC MAX-SRC]

Walks the command chain from address 0 (skip, jump, call, and return),
draws each normal sprite whose 4bpp characters lie in the optional source
range, and writes a 352x240 PPM. Colour index = (colour bank & 0x7F0) +
pixel; CRAM is read as 2048 RGB555 words. Pixel 0 is transparent.
"""

import struct
import sys
from pathlib import Path


def commands(vram: bytes):
    address, stack = 0, []
    for _ in range(4096):
        ctrl, link, pmod, colr, srca, size, xa, ya = struct.unpack_from(
            ">8H", vram, address
        )
        if ctrl & 0x8000:
            return
        jump = (ctrl >> 12) & 7
        if not jump & 4 and ctrl & 0xF == 0:
            width, height = ((size >> 8) & 0x3F) * 8, size & 0xFF
            signed = lambda v: v - 0x10000 if v & 0x8000 else v  # noqa: E731
            yield address, srca * 8, width, height, colr, pmod, signed(xa), signed(ya)
        if jump & 3 == 0:
            address += 32
        elif jump & 3 == 1:
            address = link * 8
        elif jump & 3 == 2:
            stack.append(address + 32)
            address = link * 8
        else:
            address = stack.pop()


def main() -> None:
    vram = Path(sys.argv[1]).read_bytes()
    cram = Path(sys.argv[2]).read_bytes()
    low, high = (
        (int(v, 0) for v in sys.argv[4:6]) if len(sys.argv) > 4 else (0, 1 << 20)
    )
    width, height = 352, 240
    image = bytearray(width * height * 3)
    for _, src, w, h, colr, pmod, x0, y0 in commands(vram):
        if not low <= src < high or (pmod >> 3) & 7:
            continue
        for y in range(h):
            for x in range(w):
                byte = vram[src + (y * w + x) // 2]
                pixel = byte >> 4 if x % 2 == 0 else byte & 15
                px, py = x0 + x, y0 + y
                if pixel == 0 or not (0 <= px < width and 0 <= py < height):
                    continue
                if any(cram):
                    index = ((colr & 0x7F0) + pixel) * 2
                    (rgb,) = struct.unpack_from(">H", cram, index)
                    rgb_bytes = (
                        (rgb & 31) * 8,
                        (rgb >> 5 & 31) * 8,
                        (rgb >> 10 & 31) * 8,
                    )
                else:  # No CRAM: grey by pixel index.
                    rgb_bytes = (pixel * 17,) * 3
                offset = (py * width + px) * 3
                image[offset : offset + 3] = bytes(rgb_bytes)
    Path(sys.argv[3]).write_bytes(b"P6 352 240 255\n" + bytes(image))


if __name__ == "__main__":
    main()
