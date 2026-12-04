"""Extract Cammy's roster portrait cells from a direct VDP1 VRAM dump.

usage: capture_portrait.py VDP1-DUMP OUT.bin

The dump comes from the stock roster with Cammy highlighted. The portrait
uses colour banks 0x620, 0x630, and 0x640 and is drawn as 16x16 4bpp
cells. The output holds the cells row by row, left to right, 128 bytes
each. The layout is printed as JSON: one [x, y, bank] per cell, in screen
coordinates.
"""

import json
import sys
from pathlib import Path

from render_vdp1 import commands

BANKS = (0x620, 0x630, 0x640)


def portrait_cells(vram: bytes) -> list[tuple[int, int, int, bytes]]:
    cells = {}
    for _, src, width, height, colr, _, x, y in commands(vram):
        if colr & 0x7F0 not in BANKS:
            continue
        if (width, height) != (16, 16) or (x, y) in cells:
            raise ValueError(f"unexpected portrait sprite at {x},{y}")
        cells[(x, y)] = (colr & 0x7F0, vram[src : src + 128])
    return [
        (x, y, *cells[(x, y)]) for (x, y) in sorted(cells, key=lambda k: (k[1], k[0]))
    ]


def main() -> None:
    cells = portrait_cells(Path(sys.argv[1]).read_bytes())
    Path(sys.argv[2]).write_bytes(b"".join(data for *_, data in cells))
    print(json.dumps([[x, y, bank] for x, y, bank, _ in cells]))


if __name__ == "__main__":
    main()
