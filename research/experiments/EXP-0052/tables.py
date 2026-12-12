"""Show what the per-fighter ending tables hold at Cammy's ID 1E.

usage: python3 -I tables.py FILES-DIR

FILES-DIR holds the stock 0.BIN (base 0x06008000) and ENDING.Z (base
0x06066000). For each table it prints entry 1E and the address it reads,
then lists every 0.BIN/ENDING.Z ``mov.l @(disp,PC)`` that loads a table
address. Asserts the facts EXP-0052 records.
"""

import sys
from pathlib import Path

files = Path(sys.argv[1])
IMAGES = (
    (0x06008000, (files / "0.BIN").read_bytes(), "0.BIN"),
    (0x06066000, (files / "ENDING.Z").read_bytes(), "ENDING.Z"),
)
# address, entry size, use
TABLES = {
    0x060461B4: (4, "pack loader, first argument"),
    0x06045CB0: (4, "pack transfer list"),
    0x0604622C: (4, "pack loader, stored at 0x0605E058"),
    0x0604EBF4: (4, "scene routine"),
    0x0604EC6C: (2, "ending sound"),
}


def read(address: int, size: int) -> int:
    for base, data, _ in IMAGES:
        offset = address - base
        if 0 <= offset <= len(data) - size:
            return int.from_bytes(data[offset : offset + size], "big")
    raise ValueError(hex(address))


def readers(table: int) -> list[str]:
    found = []
    for base, data, name in IMAGES:
        for offset in range(0, len(data) - 1, 2):
            op = int.from_bytes(data[offset : offset + 2], "big")
            if op >> 12 != 0xD:
                continue
            pc = base + offset
            literal = (pc & ~3) + 4 + (op & 0xFF) * 4
            if literal - base + 4 <= len(data) and read(literal, 4) == table:
                found.append(f"{name} {pc:08X}")
    return found


ends = sorted(TABLES)
for table, (size, use) in TABLES.items():
    entry = table + 0x1E * size
    following = [t for t in ends if table < t <= entry]
    print(
        f"{table:08X} x{size} {use}: [1E] at {entry:08X} = "
        f"{read(entry, size):0{size * 2}X}"
        + (f" (start of table {following[0]:08X})" if following else "")
    )
    print("    loaded by " + ", ".join(readers(table)))

assert read(0x0604EBF4 + 0x78, 4) == 0x00200022  # routine[1E] = sound[0..1]
assert read(0x060461B4 + 0x78, 4) == read(0x0604622C, 4)
assert readers(0x0604EBF4) == ["0.BIN 0602F9B4"]
assert readers(0x0604EC6C) == ["0.BIN 0602F980", "0.BIN 0602FC68"]
