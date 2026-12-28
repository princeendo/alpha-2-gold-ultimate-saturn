"""Draw the party guests of Ken's stage and list the two who could be Linn.

Usage: stage01_cameo.py DISC_FILES_DIR OUT_PNG
The directory needs ST01.Z, STAGE01.PAK and STAGE01.BIN.
"""

from __future__ import annotations

import struct
import sys
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
avsp = import_module("research.experiments.EXP-0127.avsp_decode")
frame_set = import_module("research.experiments.EXP-0049.frame_set")

BASE = 0x06066000  # load address of ST01.Z
CELLS = 0x52000  # 16x16 4bpp VDP1 cells in STAGE01.PAK, 0x270 of them
COLOURS = 0x3000  # 128 RGB555 banks in STAGE01.BIN
# (name, frames, colour bank). The names of the two women are not established.
GUESTS = (
    ("candidate A", range(0x23, 0x2E), 0x62),
    ("candidate B", range(0x2E, 0x37), 0x65),
)


def main() -> None:
    disc, out = Path(sys.argv[1]), Path(sys.argv[2])
    program = (disc / "ST01.Z").read_bytes()
    pack = (disc / "STAGE01.PAK").read_bytes()
    colours = (disc / "STAGE01.BIN").read_bytes()
    frames = frame_set.frames(program, BASE, 0x4000)
    sheet = avsp.Sheet(11, len(GUESTS), (100, 120))
    for row, (name, numbers, bank) in enumerate(GUESTS):
        words = struct.unpack_from(">16H", colours, COLOURS + 32 * bank)
        used = sorted({cell for n in numbers for cell, _ in frames[n][1]})
        print(
            f"{name}: frames {numbers[0]:02X}..{numbers[-1]:02X}, {len(used)} cells,"
            f" STAGE01.PAK+0x{CELLS + 128 * used[0]:X}"
            f"..0x{CELLS + 128 * (used[-1] + 1):X},"
            f" STAGE01.BIN+0x{COLOURS + 32 * bank:X}: "
            + " ".join(f"{w:04X}" for w in words)
        )
        rgb = [bytes((w >> s & 31) * 255 // 31 for s in (0, 5, 10)) for w in words]
        for column, number in enumerate(numbers):
            offset, cells = frames[number]
            left, top = column * 100, row * 120
            sheet.label(left + 2, top + 2, f"{number:02X}")
            for (x, y), (cell, flip) in zip(
                frame_set.layout(program, offset, len(cells)), cells, strict=True
            ):
                tile = pack[CELLS + 128 * cell : CELLS + 128 * cell + 128]
                for i in range(256):
                    pen = tile[i // 2] >> (0 if i & 1 else 4) & 15
                    dx = 15 - i % 16 if flip & 1 else i % 16
                    if pen:
                        sheet.dot(left + 50 + x + dx, top + 112 + y + i // 16, rgb[pen])
    avsp.png(out, *sheet.size, bytes(sheet.rgb))


if __name__ == "__main__":
    main()
