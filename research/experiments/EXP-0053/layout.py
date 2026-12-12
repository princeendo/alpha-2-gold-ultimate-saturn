"""Decode and encode ending picture layout records (D-056, EXP-0053).

A record at ``base + offset`` is ``count, type, placement pointer`` and a body:

- type ``0006``: runs ``(first tile, palette, extra)`` up to ``FFFF``; each run
  is tiles ``first .. first + extra``.
- type ``0002``: ``count`` pairs ``(tile | flips, palette)``.
- type ``18pp``: ``count`` tile words sharing palette ``pp & 0xFB`` ... only
  decoded far enough to count; Cammy's records use type ``0006``.

The placement table is a start ``y`` then one ``(dx, cmd)`` pair per row:
``cmd & 0x0400`` moves down 16 pixels before the row, and ``(cmd & 0xFF) + 1``
tiles follow, the first at the previous tile's ``x`` plus ``dx`` (0 plus
``dx`` for the first row), the rest 16 pixels apart. Positions are relative
to the object.

usage: python3 -I layout.py ENDING.Z BASE OFFSET VDP1.BIN OBJ-X OBJ-Y
  compares a stock record's predicted sprites with a VDP1 dump.
"""

import struct
import sys
from pathlib import Path

ENDING_BASE = 0x06066000


def word(data: bytes, address: int) -> int:
    return struct.unpack_from(">H", data, address - ENDING_BASE)[0]


def signed(value: int) -> int:
    return value - 0x10000 if value & 0x8000 else value


def tiles(data: bytes, address: int) -> list[tuple[int, int]]:
    """(tile, palette) for each tile of a type-0006 or type-0002 record."""
    count, kind = word(data, address), word(data, address + 2)
    body = address + 8
    out = []
    if kind == 0x0006:
        while word(data, body) != 0xFFFF:
            first, palette, extra = (word(data, body + 2 * i) for i in range(3))
            out += [(first + i, palette) for i in range(extra + 1)]
            body += 6
    elif kind == 0x0002:
        out = [
            (word(data, body + 4 * i), word(data, body + 4 * i + 2))
            for i in range(count)
        ]
    else:
        raise ValueError(f"record type {kind:04X} not decoded")
    if len(out) != count:
        raise ValueError(f"record {address:08X}: {len(out)} tiles, header {count}")
    return out


def placement(data: bytes, address: int, count: int) -> list[tuple[int, int]]:
    pointer = struct.unpack_from(">I", data, address + 4 - ENDING_BASE)[0]
    y, cursor, x, out = signed(word(data, pointer)), pointer + 2, 0, []
    while len(out) < count:
        dx, cmd = signed(word(data, cursor)), word(data, cursor + 2)
        if cmd & 0x0400:
            y += 16
        x += dx
        out += [(x + 16 * i, y) for i in range((cmd & 0xFF) + 1)]
        x = out[-1][0]
        cursor += 4
    if len(out) != count:
        raise ValueError(f"placement {pointer:08X} gives {len(out)} tiles")
    return out


def encode(
    base: int, tile0: int, palettes: list[int], cols: int, rows: int, x0: int, y0: int
) -> tuple[bytes, bytes]:
    """A full ``cols x rows`` type-0006 record and its placement table.

    Tile ``tile0 + i`` (row-major) uses ``palettes[i]``. Returns (record
    without the pointer's target, placement) for the caller to place; the
    record's pointer field is ``base``, which must be the placement's address.
    """
    count = cols * rows
    record = struct.pack(">HHI", count, 0x0006, base)
    for i, palette in enumerate(palettes):
        record += struct.pack(">HHH", tile0 + i, palette, 0)
    record += b"\xff\xff"
    place = struct.pack(">h", y0)
    for row in range(rows):
        dx = x0 if row == 0 else -16 * (cols - 1)
        place += struct.pack(">hH", dx, (0x0400 if row else 0) | (cols - 1))
    return record, place


def sprites(vram: bytes) -> dict[int, tuple[int, int]]:
    """Tile number -> (x, y) for 16x16 sprites from VDP1 VRAM 0x44000."""
    out, address = {}, 0
    for _ in range(4096):
        words = struct.unpack_from(">14H", vram, address)
        if words[0] & 0x8000:
            break
        if not words[0] & 0x4000 and words[0] & 0xF == 0 and words[5] == 0x0210:
            tile = (words[4] * 8 - 0x44000) // 0x80
            out[tile] = (signed(words[6]), signed(words[7]))
        address += 32
    return out


def main() -> None:
    data = Path(sys.argv[1]).read_bytes()
    address = int(sys.argv[2], 16) + int(sys.argv[3], 16)
    vram = Path(sys.argv[4]).read_bytes()
    ox, oy = int(sys.argv[5]), int(sys.argv[6])
    record = tiles(data, address)
    places = placement(data, address, len(record))
    seen = sprites(vram)
    match = sum(
        seen.get(t) == (ox + x, oy + y)
        for (t, _), (x, y) in zip(record, places, strict=False)
    )
    print(
        f"record {address:08X}: {len(record)} tiles, {match} at the predicted position"
    )


if __name__ == "__main__":
    main()
