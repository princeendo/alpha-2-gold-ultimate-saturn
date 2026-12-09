"""Read a GIF's colour table and pixels (CAM-016 R2 source, EXP-0049).

usage: gif_palette.py FILE.gif [ROWS]

Prints the global colour table, then for the first ROWS rows (default 16)
each row's pixel indices, so the beret's entries can be read by position.
Single-image GIFs only; enough for the zytor sprite thumbnails.
"""

import struct
import sys
from pathlib import Path


def lzw(data: bytes, min_size: int) -> list[int]:
    clear, end = 1 << min_size, (1 << min_size) + 1
    size, table, out, prev = min_size + 1, None, [], None
    bits = bitpos = 0
    pos = 0

    def reset():
        return [[i] for i in range(clear)] + [[], []]

    table = reset()
    while True:
        while bitpos < size:
            if pos >= len(data):
                return out
            bits |= data[pos] << bitpos
            pos += 1
            bitpos += 8
        code = bits & ((1 << size) - 1)
        bits >>= size
        bitpos -= size
        if code == clear:
            table, size, prev = reset(), min_size + 1, None
            continue
        if code == end:
            return out
        if code < len(table):
            entry = table[code]
            if prev is not None:
                table.append(prev + entry[:1])
        else:
            entry = prev + prev[:1]
            table.append(entry)
        out += entry
        prev = entry
        if len(table) == 1 << size and size < 12:
            size += 1


def read(path: str) -> tuple[int, int, list[bytes], list[int]]:
    d = Path(path).read_bytes()
    w, h, flags = struct.unpack_from("<HHB", d, 6)
    n = 2 << (flags & 7) if flags & 0x80 else 0
    palette = [d[13 + 3 * i : 16 + 3 * i] for i in range(n)]
    at = 13 + 3 * n
    while d[at] == 0x21:  # extension blocks
        at += 2
        while d[at]:
            at += d[at] + 1
        at += 1
    assert d[at] == 0x2C, "image descriptor"
    iflags = d[at + 9]
    assert not iflags & 0xC0, "local table or interlace not handled"
    at += 10
    min_size, at, data = d[at], at + 1, bytearray()
    while d[at]:
        data += d[at + 1 : at + 1 + d[at]]
        at += d[at] + 1
    return w, h, palette, lzw(bytes(data), min_size)[: w * h]


def main() -> None:
    w, h, palette, pix = read(sys.argv[1])
    rows = int(sys.argv[2]) if len(sys.argv) > 2 else 16
    print(f"size {w}x{h}")
    for i, c in enumerate(palette):
        print(f"entry {i:2} {c.hex()} pixels {pix.count(i)}")
    for y in range(rows):
        print(f"{y:2} " + "".join(f"{p:x}" for p in pix[y * w : (y + 1) * w]))


if __name__ == "__main__":
    main()
