"""Edit a fighter file once and write it for either side (LIN-002, EXP-0128).

A fighter file is code and data for one fixed address: ``PLxx0.Z`` for P1 and
``PLxx1.Z`` for P2, ``0x1D000`` higher. The two differ only in the longs that point
into the file itself. ``Overlay`` keeps the P1 bytes and the places of those longs.

usage: linn_overlay.py DISC_FILES_DIR   (checks that PL040.Z and PL041.Z come back)
"""

from __future__ import annotations

import hashlib
import struct
import sys
from collections.abc import Iterable
from pathlib import Path

BASES = (0x060A2C00, 0x060BFC00)  # P1, P2
SLOT = BASES[1] - BASES[0]


def pointers(p1: bytes, p2: bytes) -> set[int]:
    """Offsets of the longs that differ by the distance of the two bases."""
    if len(p1) != len(p2):
        raise ValueError("the files are not a pair")
    found = {
        at
        for at in range(0, len(p1) - 3, 4)
        if struct.unpack_from(">I", p2, at)[0]
        == struct.unpack_from(">I", p1, at)[0] + SLOT
    }
    plain = bytearray(p2)
    for at in found:
        plain[at : at + 4] = p1[at : at + 4]
    if plain != p1:
        raise ValueError("the files differ in more than pointers")
    return found


class Overlay:
    def __init__(self, p1: bytes, p2: bytes) -> None:
        self.data = bytearray(p1)
        self.pointers = pointers(p1, p2)

    def address(self, at: int) -> int:
        """The P1 address of an offset."""
        return BASES[0] + at

    def long(self, at: int) -> int:
        return int(struct.unpack_from(">I", self.data, at)[0])

    def write(self, at: int, new: bytes, links: Iterable[int] = ()) -> None:
        """Replace bytes. ``links`` are offsets in ``new`` of longs with P1 addresses
        in this file; pointers that were in the replaced bytes are forgotten."""
        end = at + len(new)
        if not 0 <= at <= end <= len(self.data):
            raise ValueError(f"{at:X}..{end:X} is outside the file")
        cut = {p for p in self.pointers if p < end and p + 4 > at}
        if any(p < at or p + 4 > end for p in cut):
            raise ValueError(f"{at:X}..{end:X} cuts a pointer")
        self.data[at:end] = new
        self.pointers -= cut
        for link in links:
            if (at + link) % 4 or not 0 <= self.long(at + link) - BASES[0] < SLOT:
                raise ValueError(f"no pointer into the file at {at + link:X}")
            self.pointers.add(at + link)

    def patch(self, at: int, old: bytes, new: bytes, links: Iterable[int] = ()) -> None:
        """``write`` that first checks the bytes it replaces."""
        if len(old) != len(new) or self.data[at : at + len(old)] != old:
            raise ValueError(f"{at:X} does not hold {old.hex()}")
        self.write(at, new, links)

    def append(self, new: bytes, links: Iterable[int] = ()) -> int:
        """Add bytes at the next multiple of 4 and return their offset."""
        at = -(-len(self.data) // 4) * 4
        if at + len(new) > SLOT:
            raise ValueError(f"{at + len(new) - SLOT} bytes over the slot")
        self.data += bytes(at + len(new) - len(self.data))
        self.write(at, new, links)
        return at

    def image(self, base: int = BASES[0]) -> bytes:
        """The file for a load address."""
        out = bytearray(self.data)
        for at in self.pointers:
            struct.pack_into(">I", out, at, self.long(at) - BASES[0] + base)
        return bytes(out)


def main() -> None:
    disc = Path(sys.argv[1])
    files = [(disc / name).read_bytes() for name in ("PL040.Z", "PL041.Z")]
    overlay = Overlay(files[0], files[1])
    for base, file in zip(BASES, files, strict=True):
        if overlay.image(base) != file:
            raise SystemExit(f"{base:X} does not come back")
        print(f"{base:X}", len(file), hashlib.sha256(file).hexdigest())
    print(len(overlay.pointers), "pointers,", SLOT - len(files[0]), "bytes free")


if __name__ == "__main__":
    main()
