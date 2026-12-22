"""Decode the stock ending pictures from ENDINGxx.PAK and ENDING.Z (EXP-0073).

usage: decode.py DISC-FILES-DIR OUT-DIR

For each of the 18 stock endings writes OUT-DIR/<ID>-<name>/: the five
pattern pages of pack chunk 2 as planes of 16x16 characters (D-055,
EXP-0053 plane.py), and every sprite layout record of the ending's block in
ENDING.Z drawn from the picture chunk (D-056). Pixels with nibble 0 are
transparent. Writes OUT-DIR/records.csv. Needs Pillow and NumPy.

Layout record: count, type word, placement pointer, then by the type's low
byte: 00 = count cell words; 02 = count (cell, palette) pairs; 04 = runs of
(first cell, extra); 06 = runs of (first cell, field, extra). Types 00 and 04
take the palette from the type's high byte, 06 from field bits 0-4. Flips are
cell bits 14 (H) and 15 (V), in type 06 also field bits 5-6 (D-071).
"""

import csv
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0039"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0063"))
from ending_pack import PROGRAM_BASE, split
from stills import NAMES

ENDING_BASE = 0x06066000
LAYOUTS = 0x0604622C  # one layout block pointer per fighter ID (D-069)
SPRITE_BANK = 0x60  # the ending objects' colour word 0x5600 (EXP-0040)
PAGES = 5


def nibbles(data: bytes) -> np.ndarray:
    raw = np.frombuffer(data, np.uint8)
    return np.stack([raw >> 4, raw & 15], -1).reshape(-1)


class Pack:
    def __init__(self, disc: Path, fighter: int) -> None:
        self.name, parts = split(disc, fighter)
        vram = bytearray(0x80000)
        for dest, data in parts:
            if dest >> 20 == 0x25E:
                vram[dest & 0x7FFFF : (dest & 0x7FFFF) + len(data)] = data
            elif dest >> 24 == 0x06:
                self.palette = np.frombuffer(data, ">u2").astype(np.int32)
            elif dest & 0xFFFFF == 0x44000:
                self.tiles = nibbles(data).reshape(-1, 16, 16)
        self.vram = bytes(vram)
        self.cells = nibbles(self.vram).reshape(-1, 8, 8)

    def plane(self, page: int, size: int = 16) -> np.ndarray:
        """CRAM indices (0 = transparent) of one pattern page as a plane.

        size 16: 2x2 pages of 32x32 16x16 characters (1024x1024 pixels).
        size 8: one page of 64x64 8x8 cells (512x512 pixels).
        """
        side = 64 * 8 if size == 8 else 1024
        out = np.zeros((side, side), np.int32)
        names = np.frombuffer(self.vram, ">u2", 0x2000, 0x8000 + page * 0x4000)
        for n in range(4096):
            word0, cell = int(names[2 * n]), int(names[2 * n + 1]) & 0x7FFF
            if cell + 3 >= len(self.cells):
                continue
            if size == 8:
                char = self.cells[cell].astype(np.int32)
                y, x = (n // 64) * 8, (n % 64) * 8
            else:
                c = self.cells[cell : cell + 4]
                char = np.block([[c[0], c[1]], [c[2], c[3]]]).astype(np.int32)
                quarter, at = divmod(n, 1024)
                y = (quarter // 2) * 512 + (at // 32) * 16
                x = (quarter % 2) * 512 + (at % 32) * 16
            if word0 & 0x4000:
                char = char[:, ::-1]
            if word0 & 0x8000:
                char = char[::-1]
            out[y : y + size, x : x + size] = np.where(
                char, (word0 & 0x7F) * 16 + char, 0
            )
        return out

    def rgba(self, index: np.ndarray) -> np.ndarray:
        """Indices as RGBA bytes: each 5-bit channel << 3, as the captures."""
        colour = self.palette[index & 0x7FF]
        out = np.zeros((*index.shape, 4), np.uint8)
        for k in range(3):
            out[..., k] = (colour >> (5 * k) & 31) << 3
        out[..., 3] = np.where(index, 255, 0)
        return out


def word(data: bytes, address: int) -> int:
    return struct.unpack_from(">H", data, address - ENDING_BASE)[0]


def signed(value: int) -> int:
    return value - 0x10000 if value & 0x8000 else value


def record(data: bytes, at: int) -> list[tuple[int, int, int]]:
    """(cell, palette, flips) for each tile; flips bit 0 = H, bit 1 = V."""
    count, kind = word(data, at), word(data, at + 2)
    body, out = at + 8, []

    def add(cell: int, palette: int, flips: int = 0) -> None:
        out.append((cell & 0x3FFF, palette & 0x1F, (cell >> 14) ^ flips))

    while len(out) < count:
        if kind & 0xFF == 0:
            add(word(data, body), kind >> 8)
            body += 2
        elif kind & 0xFF == 2:
            add(word(data, body), word(data, body + 2))
            body += 4
        elif kind & 0xFF == 4:
            for i in range(word(data, body + 2) + 1):
                add(word(data, body) + i, kind >> 8)
            body += 4
        elif kind & 0xFF == 6:
            field = word(data, body + 2)
            for i in range(word(data, body + 4) + 1):
                add(word(data, body) + i, field, field >> 5 & 3)
            body += 6
        else:
            raise ValueError(f"record {at:08X}: type {kind:04X}")
    if len(out) != count:
        raise ValueError(f"record {at:08X}: {len(out)} tiles, header {count}")
    return out


def placement(data: bytes, at: int, count: int) -> list[tuple[int, int]]:
    """Tile positions relative to the object's origin (0.BIN 0x06012FB6).

    The table is x, y and tiles - 1 of the first run, then (dx, cmd) per run:
    dx from the last tile, cmd >> 6 pixels down, (cmd & 0x3F) + 1 tiles.
    """
    pointer = struct.unpack_from(">I", data, at + 4 - ENDING_BASE)[0]
    x, y = signed(word(data, pointer)), signed(word(data, pointer + 2))
    cursor, run, out = pointer + 6, word(data, pointer + 4), []
    while True:
        out += [(x + 16 * i, y) for i in range(run + 1)]
        if len(out) >= count:
            break
        dx, cmd = signed(word(data, cursor)), word(data, cursor + 2)
        x, y, run = out[-1][0] + dx, y + (signed(cmd) >> 6), cmd & 0x3F
        cursor += 4
    return out[:count]


def headers(data: bytes, start: int, end: int) -> list[int]:
    """Record addresses in a block: headers whose pointer and type parse."""
    found, at = [], start
    while at < end - 8:
        kind = word(data, at + 2)
        pointer = struct.unpack_from(">I", data, at + 4 - ENDING_BASE)[0]
        if at < pointer < end and kind & 0xFF in (0, 2, 4, 6) and word(data, at):
            try:
                tiles = record(data, at)
                placement(data, at, len(tiles))
            except (ValueError, struct.error):
                at += 2
                continue
            found.append(at)
            at += 8
        else:
            at += 2
    return found


def draw(pack: Pack, tiles: list, places: list) -> tuple[np.ndarray, int, int]:
    """A record as CRAM indices on its bounding box, with the box origin."""
    x0, y0 = min(x for x, _ in places), min(y for _, y in places)
    x1, y1 = max(x for x, _ in places) + 16, max(y for _, y in places) + 16
    out = np.zeros((y1 - y0, x1 - x0), np.int32)
    for (cell, palette, flips), (x, y) in zip(tiles, places, strict=True):
        if cell >= len(pack.tiles):
            continue
        tile = pack.tiles[cell].astype(np.int32)
        if flips & 1:
            tile = tile[:, ::-1]
        if flips & 2:
            tile = tile[::-1]
        box = out[y - y0 : y - y0 + 16, x - x0 : x - x0 + 16]
        box[:] = np.where(tile, (SPRITE_BANK + palette) * 16 + tile, box)
    return out, x0, y0


def blocks(disc: Path) -> list[tuple[int, int]]:
    program = (disc / "0.BIN").read_bytes()
    starts = [
        struct.unpack_from(">I", program, LAYOUTS + 4 * i - PROGRAM_BASE)[0]
        for i in range(18)
    ]
    ends = [*sorted(starts)[1:], ENDING_BASE + len((disc / "ENDING.Z").read_bytes())]
    return [(s, ends[sorted(starts).index(s)]) for s in starts]


def check() -> None:
    """A synthetic type-06 record and its placement table."""
    at = ENDING_BASE
    data = struct.pack(">HHI", 3, 6, at + 22)
    data += struct.pack(">7H", 5, 0x21, 1, 0x4009, 2, 0, 0xFFFF)
    data += struct.pack(">hhHhH", -16, -8, 1, -16, 0x0400)
    assert record(data, at) == [(5, 1, 1), (6, 1, 1), (9, 2, 1)], record(data, at)
    assert placement(data, at, 3) == [(-16, -8), (0, -8), (-16, 8)]
    assert headers(data, at, at + len(data)) == [at]


def main() -> None:
    check()
    disc, out = Path(sys.argv[1]), Path(sys.argv[2])
    ending = (disc / "ENDING.Z").read_bytes()
    rows = []
    for fighter, (start, end) in enumerate(blocks(disc)):
        pack = Pack(disc, fighter)
        folder = out / f"{fighter:02X}-{NAMES[fighter]}"
        folder.mkdir(parents=True, exist_ok=True)
        for page in range(PAGES):
            Image.fromarray(pack.rgba(pack.plane(page))).save(
                folder / f"plane{page}.png"
            )
        found = headers(ending, start, end)
        for at in found:
            tiles = record(ending, at)
            index, x0, y0 = draw(pack, tiles, placement(ending, at, len(tiles)))
            name = f"record-{at - start:04X}.png"
            Image.fromarray(pack.rgba(index)).save(folder / name)
            banks = sorted({p for _, p, _ in tiles})
            rows.append(
                [
                    f"{fighter:02X}",
                    f"{at - start:04X}",
                    f"{word(ending, at + 2):04X}",
                    len(tiles),
                    x0,
                    y0,
                    *index.shape[::-1],
                    len(banks),
                    " ".join(f"{b:02X}" for b in banks),
                ]
            )
        print(f"{fighter:02X} {pack.name} {len(pack.tiles)} tiles {len(found)} records")
    with (out / "records.csv").open("w", newline="") as stream:
        sheet = csv.writer(stream)
        sheet.writerow(
            [
                "ending",
                "record",
                "type",
                "tiles",
                "x",
                "y",
                "width",
                "height",
                "banks",
                "bank_list",
            ]
        )
        sheet.writerows(rows)


if __name__ == "__main__":
    main()
