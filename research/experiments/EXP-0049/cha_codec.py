"""Decode Cammy's ``PL1E_CHA.BIN`` cells (CAM-016, EXP-0049).

A Python reading of the stock decoder ``0x06013B4A`` (0.BIN): a cell is a
16x16 4bpp tile, 64 big-endian words. Its stream starts at the 24-bit
big-endian offset in the move code's cell table (``PL1E0.Z`` file offset
``0x101F8``, entry ``3 * n``). Control byte ``c``:

- ``c < 0x40``: ``c + 1`` literal words follow;
- ``0x40 <= c < 0x80``: ``(c & 63) + 1`` zero words;
- ``c >= 0x80``: ``((c & 0x70) >> 5) + 1`` words copied from the compressed
  stream itself, starting ``((c & 31) << 8) + next byte`` bytes before ``c``.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from tools.linn_addon.pictures import encode_cell  # noqa: F401

WORDS = 64
TABLE_OFFSET = 0x101F8  # in PL1E0.Z / PL1E1.Z


def cell_offsets(table: bytes, count: int) -> list[int]:
    return [int.from_bytes(table[3 * n : 3 * n + 3], "big") for n in range(count)]


def decode_cell(data: bytes, at: int) -> bytes:
    out, left = bytearray(), WORDS
    while left > 0:
        c = data[at]
        at += 1
        if c < 0x40:
            n = c + 1
            out += data[at : at + 2 * n]
            at += 2 * n
        elif c < 0x80:
            n = (c & 63) + 1
            out += bytes(2 * n)
        else:
            n = ((c & 0x70) >> 5) + 1
            src = at - 1 - ((c & 31) << 8) - data[at]
            at += 1
            out += data[src : src + 2 * n]
        left -= n
    return bytes(out)


def controls(stream: bytes) -> list[int]:
    """The control bytes of one cell's stream, in order."""
    out, at, left = [], 0, WORDS
    while left > 0:
        c = stream[at]
        out.append(c)
        at += 1
        if c < 0x40:
            at += 2 * (c + 1)
            left -= c + 1
        elif c < 0x80:
            left -= (c & 63) + 1
        else:
            at += 1
            left -= ((c & 0x70) >> 5) + 1
    return out
