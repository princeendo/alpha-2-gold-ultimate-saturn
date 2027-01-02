"""Decode Lt. Linn Kurosawa's sprites from the arcade set (LIN-001, EXP-0127).

The program image is ``avpe.03d``, ``avpe.04d``, ``avp.05d``, ``avp.06``, each with
its byte pairs swapped. The data this module reads is not encrypted. The add-on tool
has what reads a frame (``tools/linn_addon/arcade.py``).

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
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tools.linn_addon.arcade import (  # noqa: E402, F401
    CLEAR,
    GRAPHICS,
    OFFSETS,
    PALETTES,
    PROGRAM,
    QUARTER,
    Part,
    Pixels,
    assembly,
    draw,
    images,
    palettes,
    record,
    tile,
    unshuffle_quarter,
)

FIRST, LAST = 0x2000, 0x2FFF  # her tiles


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


def load(path: Path) -> tuple[bytes, bytes]:
    """The program image and the graphics of all sprite tiles."""
    with zipfile.ZipFile(path) as z:
        return images({name: z.read(name) for name in (*PROGRAM, *GRAPHICS)})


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
