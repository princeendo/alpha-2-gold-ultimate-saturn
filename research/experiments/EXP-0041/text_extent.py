"""Report the horizontal extent of bright text pixels in rows of a screenshot.

usage: text_extent.py PNG Y0 Y1 [X0 X1]

Decodes an 8-bit RGB or RGBA PNG (no external modules) and prints, for
rows Y0..Y1-1, the first and last x whose pixel has R, G > 180 and B > 200
(the dialogue font's light-blue/white strokes), and the column count.
"""

import struct
import sys
import zlib


def read_png(path):
    with open(path, "rb") as handle:
        data = handle.read()
    pos, idat, width = 8, b"", 0
    while pos < len(data):
        size, kind = struct.unpack_from(">I4s", data, pos)
        body = data[pos + 8 : pos + 8 + size]
        if kind == b"IHDR":
            width, height, depth, colour = struct.unpack_from(">IIBB", body)
            assert depth == 8 and colour in (2, 6), (depth, colour)
            bpp = 3 if colour == 2 else 4
        elif kind == b"IDAT":
            idat += body
        pos += 12 + size
    raw = zlib.decompress(idat)
    stride = width * bpp
    rows, prev = [], bytearray(stride)
    for y in range(height):
        f, line = (
            raw[y * (stride + 1)],
            bytearray(raw[y * (stride + 1) + 1 : (y + 1) * (stride + 1)]),
        )
        for i in range(stride):
            a = line[i - bpp] if i >= bpp else 0
            b, c = prev[i], prev[i - bpp] if i >= bpp else 0
            if f == 1:
                line[i] = (line[i] + a) & 255
            elif f == 2:
                line[i] = (line[i] + b) & 255
            elif f == 3:
                line[i] = (line[i] + (a + b) // 2) & 255
            elif f == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[i] = (
                    line[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)
                ) & 255
        rows.append(bytes(line))
        prev = line
    return width, height, bpp, rows


def main():
    width, height, bpp, rows = read_png(sys.argv[1])
    y0, y1 = int(sys.argv[2]), int(sys.argv[3])
    x0 = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    x1 = int(sys.argv[5]) if len(sys.argv) > 5 else width
    xs = [
        x
        for y in range(y0, y1)
        for x in range(x0, x1)
        if rows[y][x * bpp] > 180
        and rows[y][x * bpp + 1] > 180
        and rows[y][x * bpp + 2] > 200
    ]
    print(
        f"{sys.argv[1].split('/')[-1]} {width}x{height} rows {y0}-{y1}: "
        + (f"x {min(xs)}..{max(xs)} ({len(set(xs))} columns)" if xs else "none")
    )


if __name__ == "__main__":
    main()
