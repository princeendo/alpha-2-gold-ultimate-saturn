"""List big-endian 32-bit literals near the unlock byte in Track 1 files.

usage: scan_literals.py TRACK1.BIN FILES.JSON [--all]

FILES.JSON is an ISO listing with ``files`` entries of ``path``, ``lsn``
and ``size_bytes`` (the EXP-0027 ``image-files.json``). Without ``--all``
the scan repeats the EXP-0029 choice: files under 2 MB, not ``.MUS`` or
``.SET``. Each hit prints the file, the file offset, whether the offset is
4-byte aligned (SH-2 literal pools are), and the value. Values in
``0x0600CC30..0x0600CC3F`` are direct addresses of the unlock byte's
neighbours. Values in ``0x0600CC00..0x0600CC2F`` are printed as bases that
could reach ``0x0600CC3A`` with a displacement or index, which a direct
scan cannot see.
"""

import json
import sys
from pathlib import Path

RAW = 2352
DATA = 16  # Mode 1 user data offset in a raw sector.
BLOCK = 2048
DIRECT = range(0x0600CC30, 0x0600CC40)
BASES = range(0x0600CC00, 0x0600CC30)


def read_file(track: bytes, lsn: int, size: int) -> bytes:
    out = bytearray()
    for n in range((size + BLOCK - 1) // BLOCK):
        start = (lsn + n) * RAW + DATA
        out += track[start : start + BLOCK]
    return bytes(out[:size])


def scan(data: bytes) -> list[tuple[int, int]]:
    hits = []
    for offset in range(len(data) - 3):
        if (
            data[offset] == 0x06
            and data[offset + 1] == 0x00
            and data[offset + 2] == 0xCC
        ):
            value = int.from_bytes(data[offset : offset + 4], "big")
            if value in DIRECT or value in BASES:
                hits.append((offset, value))
    return hits


def main() -> None:
    track = Path(sys.argv[1]).read_bytes()
    files = json.loads(Path(sys.argv[2]).read_text())["files"]
    every = "--all" in sys.argv[3:]
    scanned = 0
    for entry in files:
        name = entry["path"].split(";")[0]
        if entry.get("flags", 0) & 2:  # Directory.
            continue
        if not every and (
            entry["size_bytes"] >= 2_000_000 or name.endswith((".MUS", ".SET"))
        ):
            continue
        scanned += 1
        data = read_file(track, entry["lsn"], entry["size_bytes"])
        for offset, value in scan(data):
            kind = "direct" if value in DIRECT else "base"
            aligned = "aligned" if offset % 4 == 0 else "unaligned"
            print(f"{name} 0x{offset:06X} {aligned} {kind} 0x{value:08X}")
    print(f"scanned {scanned} files")


if __name__ == "__main__":
    main()
