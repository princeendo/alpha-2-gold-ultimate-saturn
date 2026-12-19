"""Count the differing bytes in each 2,352-byte sector of two raw tracks (EXP-0065).

usage: sectors.py CONTROL-TRACK1.bin IMAGE-TRACK1.bin

Prints ``sector N: D data bytes, R raw bytes`` for each sector that differs
(data: the Mode 1 user data at 16..2063; raw: the whole sector, including
the EDC/ECC that follow from the data), then a total line. Exits 1 if the
tracks differ in length.
"""

import sys
from pathlib import Path
from typing import BinaryIO

SECTOR = 2352
DATA = slice(16, 16 + 2048)


def count(x: bytes, y: bytes) -> int:
    return sum(p != q for p, q in zip(x, y, strict=True))


def differing(a: BinaryIO, b: BinaryIO) -> dict[int, tuple[int, int]]:
    """Sector number -> (differing data bytes, differing raw bytes)."""
    out = {}
    sector = 0
    while True:
        x, y = a.read(SECTOR), b.read(SECTOR)
        if len(x) != len(y):
            raise ValueError(f"tracks differ in length at sector {sector}")
        if not x:
            return out
        if x != y:
            out[sector] = (count(x[DATA], y[DATA]), count(x, y))
        sector += 1


def main() -> None:
    control, image = (Path(p) for p in sys.argv[1:3])
    with control.open("rb") as a, image.open("rb") as b:
        try:
            diff = differing(a, b)
        except ValueError as error:
            raise SystemExit(str(error)) from None
    for sector, (data, raw) in diff.items():
        print(f"sector {sector}: {data} data bytes, {raw} raw bytes")
    print(f"{len(diff)} sectors, {sum(d for d, _ in diff.values())} data bytes")


if __name__ == "__main__":
    main()
