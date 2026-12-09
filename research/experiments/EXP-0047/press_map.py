"""Print the SELECT.Z roster grids and each cell's Start-press cycle.

usage: press_map.py --select SELECT.Z

CAM-014 Task 1 (EXP-0047). SELECT.Z loads raw at 0x06066000. The chooser
0x06068F9A returns ``grid[state+0x64]*20 + row[state+0x61]*5 +
column[state+0x60]`` from one of two tables of six 20-byte grids: the stock
table 0x06082900 and Cammy's table 0x06082978 (chosen when the unlock byte
0x0600CC3A is set). ``state+0x64`` is the Start-press count, so the bytes of
one cell across grids 0-5 are its cycle.
"""

import sys
from pathlib import Path

BASE = 0x06066000
TABLES = {"stock": 0x06082900, "cammy": 0x06082978}
GRIDS = 6
CELLS = 20  # Four rows of five columns.


def grids(select: bytes, table: int) -> list[bytes]:
    """The six 20-byte grids of the table at runtime address TABLE."""
    start = table - BASE
    return [select[start + CELLS * g : start + CELLS * (g + 1)] for g in range(GRIDS)]


def cell_cycle(select: bytes, table: int, cell: int) -> list[int]:
    """The fighter byte of CELL in grids 0-5 (press counts 0-5)."""
    return [grid[cell] for grid in grids(select, table)]


def main() -> None:
    args = sys.argv[1:]
    if len(args) != 2 or args[0] != "--select":
        raise SystemExit(__doc__.split("\n\n")[1])
    data = Path(args[1]).read_bytes()
    for name, table in TABLES.items():
        print(f"table {name} 0x{table:08X}")
        for g, grid in enumerate(grids(data, table)):
            print(f"  grid {g} {grid.hex(' ')}")
        for cell in range(CELLS):
            cycle = cell_cycle(data, table, cell)
            row, column = divmod(cell, 5)
            mark = "" if len(set(cycle)) == 1 else "  forms"
            hexes = " ".join(f"{v:02x}" for v in cycle)
            print(f"  cell {cell:2d} (row {row} col {column}) {hexes}{mark}")


if __name__ == "__main__":
    main()
