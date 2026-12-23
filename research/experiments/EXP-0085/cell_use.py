"""Cells of the select screen that no sprite record uses (CAM-037).

usage: cell_use.py SELECT.Z

Reads every even address after the cell table as a record header (types 0,
2, 4 and 6: cell words, cell and palette, runs, runs with a field) and keeps
those that parse. False headers only add used cells, so a cell listed here is
in no record of the file. Run it on a file from before EXP-0085.
"""

import struct
import sys
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
pose = import_module("research.experiments.EXP-0085.confirm_beret")
CELLS = 0x1A8F
STEP = {0: 2, 2: 4, 4: 4, 6: 6}  # bytes a cell, pair or run


def record_cells(data: bytes, at: int) -> list[int]:
    count, kind, rows = struct.unpack_from(">HHI", data, at)
    step = STEP.get(kind & 0xFF)
    if step is None or rows % 2 or not 0x06078000 <= rows < pose.BASE + len(data):
        return []
    cells: list[int] = []
    at += 8
    while len(cells) < count and at + step <= len(data):
        first = struct.unpack_from(">H", data, at)[0] & 0x3FFF
        runs = (kind & 0xFF) >= 4
        extra = struct.unpack_from(">H", data, at + step - 2)[0] if runs else 0
        cells += range(first, first + extra + 1)
        at += step
    return cells if len(cells) == count else []


def main() -> None:
    data = Path(sys.argv[1]).read_bytes()
    start = pose.CELL_TABLE - pose.BASE + 3 * (CELLS + 1)
    used = {c for at in range(start, len(data) - 8, 2) for c in record_cells(data, at)}
    unused = [cell for cell in range(CELLS) if cell not in used]
    print(
        len(used & set(range(CELLS))), "used;", "unused", *(f"{c:04X}" for c in unused)
    )
    print("donor", f"{pose.DONOR:04X}", "unused:", pose.DONOR in unused)


if __name__ == "__main__":
    main()
