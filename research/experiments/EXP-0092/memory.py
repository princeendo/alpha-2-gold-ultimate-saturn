"""Show what saved states say about the work RAM a third fighter could use.

usage: memory.py FOLDER...

Each folder holds the .mc0 states of one run. Prints the most drawing commands
the stock list has ever held (it is never cleared), whether low RAM's end is
ever used, and which parts of the logo movie's leftovers change during a run.
"""

import gzip
import struct
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

LIST, LIST_END, COMMAND = 0x56038, 0x5E000, 32  # offsets in high work RAM
MOVIE, MOVIE_END = 0x9F000, 0xA2C00
LOW, LOW_END = 0xF8000, 0xFA000  # EXP-0089's log, in low work RAM
SIZE = 0x100000


def ram(data: bytes, name: bytes) -> bytes:
    key = bytes([len(name)]) + name + struct.pack("<I", SIZE)
    at = data.index(key) + len(key)
    return data[at : at + SIZE]


def scan(folder: Path) -> tuple[int, int, bool, bytes]:
    states, longest, low, first, changed = 0, 0, False, None, 0
    for path in sorted(folder.glob("*.mc0")):
        data = gzip.decompress(path.read_bytes())
        high = ram(data, b"WorkRAMH")
        used = len(high[LIST:LIST_END].rstrip(b"\0"))
        longest = max(longest, -(-used // COMMAND))
        low |= any(ram(data, b"WorkRAML")[LOW:LOW_END])
        movie = int.from_bytes(high[MOVIE:MOVIE_END], "big")
        first = movie if first is None else first
        changed |= movie ^ first
        states += 1
    return states, longest, low, changed.to_bytes(MOVIE_END - MOVIE, "big")


def main() -> None:
    with ProcessPoolExecutor(4) as pool:
        rows = list(pool.map(scan, map(Path, sys.argv[1:])))
    print(sum(r[0] for r in rows), "states in", len(rows), "folders")
    print("longest drawing list:", max(r[1] for r in rows), "commands")
    print("low work RAM log area used:", any(r[2] for r in rows))
    still = [not any(column) for column in zip(*(r[3] for r in rows), strict=True)]
    start = 0
    for at in range(1, len(still) + 1):
        if at == len(still) or still[at] != still[start]:
            if still[start] and at - start >= 0x100:
                base = 0x06000000 + MOVIE
                print(f"never changes: 0x{base + start:08X}-0x{base + at:08X}")
            start = at


if __name__ == "__main__":
    main()
