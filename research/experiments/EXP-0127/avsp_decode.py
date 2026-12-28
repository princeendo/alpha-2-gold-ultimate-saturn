"""Decode Lt. Linn Kurosawa's sprites from the arcade set (LIN-001, EXP-0127).

The program image is ``avpe.03d``, ``avpe.04d``, ``avp.05d``, ``avp.06``, each with
its byte pairs swapped. The data this module reads is not encrypted.

A frame ("assembly") is one record, or ``000C`` and two records. Positions are
relative to the actor's feet, y down, unflipped:

- ``0002``: budget, attr, selector, ox, oy, code. One block.
- ``0006``: budget, count, selector, ox, oy, then code, attr, step per block.
- ``000A``: budget, count, pad, ox, oy, then code, attr, dx, dy per block.

For the first two, dx and dy come from ``OFFSETS + word[OFFSETS + 2 * selector]``,
moving on 4 bytes and the signed step after each block. A block is at
``dx - ox, dy - oy``. ``attr`` is the CPS-2 one: height-1, width-1 (4 bits each),
then V flip, H flip, 5 bits of palette.

An animation script is 16-byte poses: ticks, flags, frame address, 8 more bytes.
Flag bit 15 means the long at +16 is the next pose.

The layout of both was first described by the public port ``lamb2k/avpsaturn``
(``avsp_emit.h``, ``avsp_anim_script.h``). That is a lead: this is our own code,
checked by eye on her contact sheets.

usage: avsp_decode.py AVSP_ZIP OUT_DIR
"""

import csv
import struct
import sys
import zipfile
import zlib
from collections.abc import Sequence
from pathlib import Path
from typing import NamedTuple

QUARTER = 0x80000
OFFSETS = 0x1FD1C8
PROGRAM = ("avpe.03d", "avpe.04d", "avp.05d", "avp.06")
GRAPHICS = ("avp.13m", "avp.15m", "avp.17m", "avp.19m")
PALETTES = 0x100000  # 32 bytes each
CLEAR = 15
FIRST, LAST = 0x2000, 0x2FFF  # her tiles

Pixels = list[list[tuple[int, int]]]  # (palette row, pen); pen 15 is clear


class Part(NamedTuple):
    x: int
    y: int
    code: int
    attr: int


class Pose(NamedTuple):
    at: int
    ticks: int
    flags: int
    frame: int
    tail: bytes


def remap_cps_to_saturn(index: int) -> int:
    return (index + 1) & 15


def cps_word_to_saturn555(word: int) -> int:
    r, g, b = (round((word >> s & 15) * 31 / 15) for s in (8, 4, 0))
    return 0x8000 | b << 10 | g << 5 | r


def unshuffle_quarter(roms: Sequence[bytes], quarter: int) -> bytes:
    at = QUARTER * quarter
    words = [memoryview(r)[at : at + QUARTER].cast("H") for r in roms]
    joined = bytearray(4 * QUARTER)
    view = memoryview(joined).cast("H")
    for i, w in enumerate(words):
        view[i::4] = w
    qwords = memoryview(joined).cast("Q")
    return bytes(qwords[0::2]) + bytes(qwords[1::2])


def load(path: Path) -> tuple[bytes, bytes]:
    """The program image and the graphics of all sprite tiles."""
    with zipfile.ZipFile(path) as z:
        program = bytearray(b"".join(z.read(n) for n in PROGRAM))
        roms = [z.read(n) for n in GRAPHICS]
    program[0::2], program[1::2] = program[1::2], program[0::2]
    return bytes(program), b"".join(unshuffle_quarter(roms, q) for q in range(4))


def record(rom: bytes, at: int) -> tuple[list[Part], int] | None:
    tag = struct.unpack_from(">H", rom, at)[0]
    if tag == 2:
        attr, selector, ox, oy, code = struct.unpack_from(">2H2hH", rom, at + 4)
        blocks, end = [(code, attr, 0)], at + 14
    elif tag in (6, 10):
        count, selector, ox, oy = struct.unpack_from(">2H2h", rom, at + 4)
        if not 0 < count <= 16:
            return None
        at += 12
        end = at + count * (6 if tag == 6 else 8)
        if tag == 10:
            rows = struct.iter_unpack(">2H2h", rom[at:end])
            return [Part(x - ox, y - oy, c, a) for c, a, x, y in rows], end
        blocks = list(struct.iter_unpack(">2Hh", rom[at:end]))
    else:
        return None
    if OFFSETS + 2 * selector + 2 > len(rom):
        return None
    place = OFFSETS + struct.unpack_from(">H", rom, OFFSETS + 2 * selector)[0]
    parts = []
    for code, attr, step in blocks:
        if not 0 <= place <= len(rom) - 4:
            return None
        dx, dy = struct.unpack_from(">2h", rom, place)
        parts.append(Part(dx - ox, dy - oy, code, attr))
        place += 4 + step
    return parts, end


def assembly(rom: bytes, at: int) -> tuple[list[Part], int] | None:
    """The blocks of the frame at ``at`` and the address after it."""
    two = rom[at : at + 2] == b"\0\x0c"
    first = record(rom, at + 2 * two)
    if first is None or not two:
        return first
    second = record(rom, first[1])
    return second and (first[0] + second[0], second[1])


def script(rom: bytes, at: int, limit: int = 256) -> list[Pose]:
    """The poses from ``at`` until one repeats or is not a pose."""
    out: list[Pose] = []
    seen = set()
    while at not in seen and 0 <= at <= len(rom) - 20 and len(out) < limit:
        seen.add(at)
        ticks, flags, frame = struct.unpack_from(">2HI", rom, at)
        if frame & 1 or frame > len(rom) - 64 or assembly(rom, frame) is None:
            break
        out.append(Pose(at, ticks, flags, frame, rom[at + 8 : at + 16]))
        jump = struct.unpack_from(">I", rom, at + 16)[0]
        at = jump if flags & 0x8000 else at + 16
    return out


def tile(gfx: bytes, code: int) -> list[list[int]]:
    rows = []
    for y in range(16):
        row = []
        for at in (128 * code + 8 * y, 128 * code + 8 * y + 4):
            p = gfx[at : at + 4]
            row += [
                sum((p[i] >> b & 1) << i for i in range(4)) for b in range(7, -1, -1)
            ]
        rows.append(row)
    return rows


def draw(parts: Sequence[Part], gfx: bytes) -> tuple[int, int, Pixels]:
    """The frame's left, top and pixels. Earlier parts are in front."""
    x0, y0 = min(p.x for p in parts), min(p.y for p in parts)
    size = [((p.attr >> 8 & 15) + 1, (p.attr >> 12) + 1) for p in parts]
    pairs = list(zip(parts, size, strict=True))
    width = max(p.x + 16 * w for p, (w, _) in pairs) - x0
    height = max(p.y + 16 * h for p, (_, h) in pairs) - y0
    out: Pixels = [[(0, CLEAR)] * width for _ in range(height)]
    for p, (w, h) in reversed(pairs):
        for by in range(h):
            for bx in range(w):
                code = (p.code & ~15) + ((p.code + bx) & 15) + 16 * by
                sx = 16 * (w - 1 - bx if p.attr & 0x20 else bx) + p.x - x0
                sy = 16 * (h - 1 - by if p.attr & 0x40 else by) + p.y - y0
                for y, row in enumerate(tile(gfx, code)):
                    line = out[sy + (15 - y if p.attr & 0x40 else y)]
                    for x, pen in enumerate(row):
                        if pen != CLEAR:
                            at = sx + (15 - x if p.attr & 0x20 else x)
                            line[at] = (p.attr & 31, pen)
    return x0, y0, out


def scan(rom: bytes, start: int = 0x160000, end: int = 0x180000) -> list[int]:
    """Addresses that a script may point to and whose blocks are all plausible."""
    pointed = {
        v
        for i in range(0x100000, 0x1FD000, 2)
        if start <= (v := int.from_bytes(rom[i : i + 4], "big")) < end
    }
    found = []
    for at in sorted(pointed):
        got = None if at & 1 else assembly(rom, at)
        if got and all(
            abs(p.x) < 320 and abs(p.y) < 320 and p.code < 0x10000 for p in got[0]
        ):
            found.append(at)
    return found


def png(path: Path, width: int, height: int, rgb: bytes) -> None:
    def chunk(kind: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(kind + data)
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", crc)

    raw = b"".join(
        b"\0" + rgb[3 * width * y : 3 * width * (y + 1)] for y in range(height)
    )
    head = struct.pack(">2I5B", width, height, 8, 2, 0, 0, 0)
    path.write_bytes(
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", head)
        + chunk(b"IDAT", zlib.compress(raw))
        + chunk(b"IEND", b"")
    )


GLYPHS = {
    "0": "75557", "1": "26227", "2": "71747", "3": "71717", "4": "55711",
    "5": "74717", "6": "74757", "7": "71122", "8": "75757", "9": "75717",
    "A": "75755", "B": "65656", "C": "74447", "D": "65556", "E": "74747",
    "F": "74744",
}  # fmt: skip


class Sheet:
    """A contact sheet of equal cells, each with a hexadecimal label."""

    def __init__(self, columns: int, rows: int, cell: tuple[int, int]) -> None:
        self.columns, self.cell = columns, cell
        self.size = (columns * cell[0], rows * cell[1])
        self.rgb = bytearray(b"\x50\x58\x68" * (self.size[0] * self.size[1]))

    def dot(self, x: int, y: int, colour: bytes) -> None:
        if 0 <= x < self.size[0] and 0 <= y < self.size[1]:
            at = 3 * (y * self.size[0] + x)
            self.rgb[at : at + 3] = colour

    def label(self, x: int, y: int, text: str) -> None:
        for i, ch in enumerate(text):
            for row, bits in enumerate(GLYPHS[ch]):
                for b in range(3):
                    if int(bits) >> (2 - b) & 1:
                        self.dot(x + 4 * i + b, y + row, b"\xff\xff\xff")

    def put(
        self, n: int, name: str, art: tuple[int, int, Pixels], pal: list[list[bytes]]
    ) -> None:
        cx = n % self.columns * self.cell[0]
        cy = n // self.columns * self.cell[1]
        self.label(cx + 2, cy + 2, name)
        x0, y0, rows = art
        fx, fy = cx + self.cell[0] // 2, cy + self.cell[1] - 24
        for y, row in enumerate(rows):
            for x, (p, pen) in enumerate(row):
                at = fx + x0 + x, fy + y0 + y
                inside = cx <= at[0] < cx + self.cell[0]
                if pen != CLEAR and inside and cy <= at[1] < cy + self.cell[1]:
                    self.dot(*at, pal[p][pen])


def palettes(rom: bytes) -> list[list[bytes]]:
    words = struct.unpack_from(">512H", rom, PALETTES)
    rgb = [bytes((w >> s & 15) * 17 for s in (8, 4, 0)) for w in words]
    return [rgb[16 * i : 16 * i + 16] for i in range(32)]


def main() -> None:
    rom, gfx = load(Path(sys.argv[1]))
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    pal = palettes(rom)
    frames = scan(rom)
    hers = [
        at
        for at in frames
        if any(FIRST <= p.code <= LAST for p in assembly(rom, at)[0])
    ]
    with (out / "avsp_frames.tsv").open("w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(
            [
                "frame",
                "tag",
                "blocks",
                "left",
                "top",
                "width",
                "height",
                "codes",
                "palettes",
            ]
        )
        for at in hers:
            parts = assembly(rom, at)[0]
            x0, y0, rows = draw(parts, gfx)
            w.writerow(
                [
                    f"{at:06X}",
                    rom[at + 1],
                    len(parts),
                    x0,
                    y0,
                    len(rows[0]),
                    len(rows),
                    " ".join(f"{p.code:04X}" for p in parts),
                    " ".join(sorted({f"{p.attr & 31:02X}" for p in parts})),
                ]
            )
    per = 60
    for page in range(0, len(hers), per):
        sheet = Sheet(10, 6, (160, 144))
        for n, at in enumerate(hers[page : page + per]):
            sheet.put(n, f"{at:06X}", draw(assembly(rom, at)[0], gfx), pal)
        png(out / f"frames-{page // per:02d}.png", *sheet.size, bytes(sheet.rgb))
    print(len(frames), "frames,", len(hers), "with her tiles")


if __name__ == "__main__":
    main()
