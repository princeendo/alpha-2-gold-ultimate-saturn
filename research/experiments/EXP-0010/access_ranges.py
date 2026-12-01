"""Report low sound-RAM accesses and intact zero ranges across stock replays."""

import argparse
from functools import reduce
from itertools import groupby
from operator import or_
from pathlib import Path

LOW_RAM_SIZE = 0xB000
ACCESS_FLAGS = (
    "CPU read",
    "CPU write",
    "SCSP DMA read",
    "SCSP DMA write",
    "DSP read",
    "DSP write",
    "PCM read",
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path, help="stock 512 KiB debugger dump")
    parser.add_argument("maps", type=Path, nargs="+")
    parser.add_argument("--minimum", type=lambda value: int(value, 0), default=256)
    args = parser.parse_args()
    stock = args.snapshot.read_bytes()[:LOW_RAM_SIZE]
    maps = [path.read_bytes() for path in args.maps]
    if len(stock) != LOW_RAM_SIZE or any(len(trace) != LOW_RAM_SIZE for trace in maps):
        raise ValueError("every input must cover addresses 0x0000 through 0xAFFF")

    combined = bytes(reduce(or_, flags) for flags in zip(*maps, strict=True))
    for bit, name in enumerate(ACCESS_FLAGS):
        count = sum(bool(flags & (1 << bit)) for flags in combined)
        print(f"{name}: {count} distinct bytes")
    print("Stock-zero ranges with no observed access, end exclusive")
    unused = (
        not (value or flags) for value, flags in zip(stock, combined, strict=True)
    )
    offset = 0
    for clear, values in groupby(unused):
        size = sum(1 for _ in values)
        if clear and size >= args.minimum:
            print(f"0x{offset:05X}..0x{offset + size:05X} {size} bytes")
        offset += size


if __name__ == "__main__":
    main()
