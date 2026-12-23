"""Static survey of the two-fighter engine for DRA-001.

usage: survey.py STOCK-FILES [STATE.mc0 ...]

STOCK-FILES holds the files of the untouched Track 1. Prints, for each fighter,
the one constant between its P1 and P2 code files; how often code follows the
opponent pointer (slot +0x40) or loads a slot address; and, over the save
states, the 1 KiB blocks of work RAM that are zero in all of them.
"""

import gzip
import struct
import sys
from collections import Counter
from pathlib import Path

P1, P2 = 0x0604F584, 0x0604F984
FIGHTERS = [*range(0x12), 0x1E]


def deltas(first: bytes, second: bytes) -> Counter[int]:
    pairs = zip(
        struct.iter_unpack(">I", first[: len(first) & ~3]),
        struct.iter_unpack(">I", second[: len(second) & ~3]),
        strict=True,
    )
    return Counter(b - a for (a,), (b,) in pairs if a != b)


def references(data: bytes) -> Counter[str]:
    words = struct.unpack(f">{len(data) // 2}H", data[: len(data) & ~1])
    found: Counter[str] = Counter()
    for i, word in enumerate(words):
        if word >> 12 == 0xD:  # mov.l @(disp,PC),Rn
            at = (i * 2 & ~3) + 4 + (word & 0xFF) * 4
            if at + 4 <= len(data):
                value = struct.unpack_from(">I", data, at)[0]
                found["P1"] += value == P1
                found["P2"] += value == P2
        elif word == 0xE040:  # mov #0x40,r0, then mov.l @(r0,Rm),Rn
            found["opponent"] += any(w & 0xF00F == 0x000E for w in words[i + 1 : i + 6])
    return found


def ram(state: Path, name: bytes) -> bytes:
    data = gzip.decompress(state.read_bytes())
    marker = bytes([len(name)]) + name + struct.pack("<I", 0x100000)
    at = data.index(marker) + len(marker)
    raw = bytearray(data[at : at + 0x100000])
    raw[0::2], raw[1::2] = raw[1::2], raw[0::2]
    return bytes(raw)


def main() -> None:
    files = Path(sys.argv[1])
    moves: Counter[str] = Counter()
    for fighter in FIGHTERS:
        first, second = (
            (files / f"PL{fighter:02X}{side}.Z").read_bytes() for side in (0, 1)
        )
        moves += references(first)
        cells = (files / f"PL{fighter:02X}_CHA.BIN").stat().st_size
        change = {hex(k): v for k, v in deltas(first, second).items()}
        print(f"{fighter:02X} code {len(first)} cells {cells} moves by {change}")
    print("fighter files", dict(moves))
    for name in ("0.BIN", "PLAYER.Z"):
        print(name, dict(references((files / name).read_bytes())))
    for bank in (b"WorkRAMH", b"WorkRAML"):
        dumps = [ram(Path(state), bank) for state in sys.argv[2:]]
        free = [
            i
            for i in range(1024)
            if not any(any(d[i << 10 : i + 1 << 10]) for d in dumps)
        ]
        run = best = start = 0
        for i in range(1024):
            run = run + 1 if i in free else 0
            if run > best:
                best, start = run, i - run + 1
        if dumps:
            print(f"{bank.decode()} zero KiB {len(free)}, longest {best} at {start:#x}")


if __name__ == "__main__":
    main()
