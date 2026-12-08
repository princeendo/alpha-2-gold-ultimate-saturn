"""Split a stock ENDINGxx.PAK by its 0.BIN transfer list and render its VDP2 pages.

usage: ending_pack.py DISC-FILES-DIR OUT-DIR [ID ...]

DISC-FILES-DIR holds the extracted Track 1 files (tools.disc.iso9660
--extract). ID is a fighter ID in hex (default: 00..11). For each ID the
script prints the pack name and its (size, destination) chunks, then
writes one 512x512 PNG per 64x64-cell pattern page. Pages use two-word
pattern names (palette in the high word, character number in the low
word), 4bpp 8x8 cells, and the 2,048-colour palette chunk.
"""

import struct
import sys
import zlib
from pathlib import Path

PROGRAM_BASE = 0x06008000
NAMES = 0x060461B4  # 12-byte pack names, one pointer per fighter ID.
TRANSFERS = 0x06045CB0  # (size, destination) lists; bit 31 marks the last chunk.
PAGE = 0x4000


def write_png(path: Path, width: int, height: int, rgb: bytes) -> None:
    raw = b"".join(
        b"\0" + rgb[y * width * 3 : (y + 1) * width * 3] for y in range(height)
    )

    def chunk(kind: bytes, data: bytes) -> bytes:
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body))

    header = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    path.write_bytes(
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", header)
        + chunk(b"IDAT", zlib.compress(raw, 6))
        + chunk(b"IEND", b"")
    )


def transfer_list(program: bytes, fighter: int) -> tuple[str, list[tuple[int, int]]]:
    def u32(address: int) -> int:
        return struct.unpack_from(">I", program, address - PROGRAM_BASE)[0]

    name_at = u32(NAMES + 4 * fighter) - PROGRAM_BASE
    name = program[name_at : name_at + 8].decode("ascii")
    at = u32(TRANSFERS + 4 * fighter)
    chunks = []
    while True:
        size, dest = u32(at), u32(at + 4)
        chunks.append((size, dest))
        at += 8
        if dest & 0x80000000:
            return name, chunks


def split(disc: Path, fighter: int) -> tuple[str, list[tuple[int, bytes]]]:
    program = (disc / "0.BIN").read_bytes()
    name, chunks = transfer_list(program, fighter)
    pack = (disc / f"{name}.PAK").read_bytes()
    offset = 0
    parts = []
    for size, dest in chunks:
        parts.append((dest & 0x7FFFFFFF, pack[offset : offset + size]))
        offset += (size + 0x7FF) & ~0x7FF  # Each chunk starts on a sector.
    if offset != len(pack):
        raise ValueError(f"{name}: chunks end at {offset:#x}, file is {len(pack):#x}")
    return name, parts


def render_pages(parts: list[tuple[int, bytes]]) -> list[bytes]:
    vram = bytearray(0x80000)
    palette: tuple[int, ...] = ()
    maps = b""
    for dest, data in parts:
        if dest >> 20 == 0x25E:
            vram[dest & 0x7FFFF : (dest & 0x7FFFF) + len(data)] = data
            if dest == 0x25E08000:
                maps = data
        elif dest >> 24 == 0x06:
            palette = struct.unpack(f">{len(data) // 2}H", data)
    pages = []
    for page in range(len(maps) // PAGE):
        rgb = bytearray(512 * 512 * 3)
        for cell in range(64 * 64):
            high, low = struct.unpack_from(">HH", maps, page * PAGE + cell * 4)
            cell_at = (low & 0x7FFF) * 0x20
            for y in range(8):
                source_y = 7 - y if high & 0x8000 else y
                for x in range(8):
                    source_x = 7 - x if high & 0x4000 else x
                    byte = vram[(cell_at + source_y * 4 + source_x // 2) & 0x7FFFF]
                    index = byte >> 4 if source_x % 2 == 0 else byte & 15
                    if not index:
                        continue
                    colour = palette[((high & 0x7F) * 16 + index) & 0x7FF]
                    at = ((cell // 64 * 8 + y) * 512 + cell % 64 * 8 + x) * 3
                    rgb[at] = (colour & 31) * 255 // 31
                    rgb[at + 1] = (colour >> 5 & 31) * 255 // 31
                    rgb[at + 2] = (colour >> 10 & 31) * 255 // 31
        pages.append(bytes(rgb))
    return pages


def main() -> None:
    disc, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    for fighter in [int(text, 16) for text in sys.argv[3:]] or range(0x12):
        name, parts = split(disc, fighter)
        sizes = " ".join(f"{len(data):X}>{dest:08X}" for dest, data in parts)
        print(f"{fighter:02X} {name}", sizes)
        for number, rgb in enumerate(render_pages(parts)):
            write_png(out / f"{name}-page{number}.png", 512, 512, rgb)


if __name__ == "__main__":
    main()
