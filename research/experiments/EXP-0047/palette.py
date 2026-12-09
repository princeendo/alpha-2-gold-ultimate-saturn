"""Saturn RGB555 palette blocks: read, recolour, render swatches (EXP-0047 Part 3).

usage: palette.py swatch FILE OFFSET COUNT OUT.png [INDEX=WORD ...]
       palette.py find NEEDLE-FILE NEEDLE-OFFSET LENGTH FILE...

``swatch`` reads COUNT big-endian colour words at OFFSET (hex) in FILE,
applies the optional INDEX=WORD replacements (hex), prints the words and
writes a swatch PNG: one 16x16 square per index, 16 per row, with the
index changed by a mapping marked by a white bar under it.

``find`` reads LENGTH bytes at NEEDLE-OFFSET (hex) in NEEDLE-FILE and
prints every offset of those bytes in each FILE.

A Saturn colour word is ``0x8000 | B << 10 | G << 5 | R`` (5 bits each,
blue high). Bit 15 is set in the words this game stores.
"""

import struct
import sys
import zlib
from pathlib import Path


def rgb555(word: int) -> tuple[int, int, int]:
    """Return the 5-bit (R, G, B) levels of a Saturn colour word."""
    return word & 0x1F, word >> 5 & 0x1F, word >> 10 & 0x1F


def word555(rgb: tuple[int, int, int]) -> int:
    """Return the Saturn colour word for 5-bit (R, G, B), with bit 15 set."""
    r, g, b = rgb
    if not all(0 <= v < 32 for v in rgb):
        raise ValueError(f"levels must be 0-31: {rgb}")
    return 0x8000 | b << 10 | g << 5 | r


def words(block: bytes) -> list[int]:
    return list(struct.unpack(f">{len(block) // 2}H", block))


def recolour(block: bytes, mapping: dict[int, int]) -> bytes:
    """Return a copy of BLOCK with word INDEX replaced for each INDEX: WORD."""
    out = words(block)
    for index, word in mapping.items():
        out[index] = word
    return struct.pack(f">{len(out)}H", *out)


def rgb888(word: int) -> tuple[int, int, int]:
    """8-bit levels as Mednafen 1.32.1 screenshots show them (level << 3)."""
    return tuple(v << 3 for v in rgb555(word))


def png(path: Path, width: int, height: int, rows: list[bytes]) -> None:
    def chunk(kind: bytes, body: bytes) -> bytes:
        return (
            struct.pack(">I", len(body))
            + kind
            + body
            + struct.pack(">I", zlib.crc32(kind + body))
        )

    raw = b"".join(b"\0" + row for row in rows)
    path.write_bytes(
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw, 9))
        + chunk(b"IEND", b"")
    )


def swatch(path: Path, block: bytes, marked: frozenset[int] = frozenset()) -> None:
    """Write 16x16 squares, 16 per row; MARKED indices get a white bar."""
    colours = [rgb888(w) for w in words(block)]
    columns = min(16, len(colours))
    lines = (len(colours) + 15) // 16
    rows = []
    for line in range(lines):
        for y in range(20):
            row = bytearray()
            for column in range(columns):
                index = line * 16 + column
                if index >= len(colours):
                    pixel = (0, 0, 0)
                elif y < 16:
                    pixel = colours[index] if 1 <= y <= 14 else (0, 0, 0)
                else:
                    pixel = (255, 255, 255) if index in marked and y < 18 else (0, 0, 0)
                row += bytes(pixel) * 16
            rows.append(bytes(row))
    png(path, columns * 16, lines * 20, rows)


def main() -> None:
    if len(sys.argv) >= 6 and sys.argv[1] == "swatch":
        data = Path(sys.argv[2]).read_bytes()
        offset, count = int(sys.argv[3], 16), int(sys.argv[4])
        block = data[offset : offset + 2 * count]
        mapping = {}
        for item in sys.argv[6:]:
            index, word = item.split("=")
            mapping[int(index, 16)] = int(word, 16)
        block = recolour(block, mapping)
        for index, word in enumerate(words(block)):
            mark = "*" if index in mapping else " "
            print(f"{index:02X}{mark} {word:04X} rgb555 {rgb555(word)}")
        swatch(Path(sys.argv[5]), block, frozenset(mapping))
    elif len(sys.argv) >= 6 and sys.argv[1] == "find":
        source = Path(sys.argv[2]).read_bytes()
        start, length = int(sys.argv[3], 16), int(sys.argv[4])
        needle = source[start : start + length]
        for name in sys.argv[5:]:
            data = Path(name).read_bytes()
            hits, at = [], data.find(needle)
            while at >= 0:
                hits.append(f"0x{at:X}")
                at = data.find(needle, at + 1)
            print(f"{name} {' '.join(hits) or '-'}")
    else:
        raise SystemExit(__doc__.split("\n\n")[0])


if __name__ == "__main__":
    main()
