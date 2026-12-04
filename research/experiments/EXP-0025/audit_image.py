"""Audit the EXP-0025 Track 1 against the pinned file catalog.

usage: audit_image.py TRACK1 CATALOG

Reads the root directory of the built track. Every stock entry must keep
its catalog LBA and size. Payloads must match the catalog except for the
files the builder patches in place. The report lists the new entries with
their extents and SHA-256 values, and the Track 1 volume size.
"""

import hashlib
import json
import sys
from pathlib import Path

USER, RAW = 2048, 2352
PVD, DIRECTORY = 16, range(20, 30)
PATCHED = {"0.BIN;1", "SELECT.Z;1", "PL1E0.Z;1", "PL1E1.Z;1"}


def read(track, lba: int, count: int = 1) -> bytes:
    data = bytearray()
    for index in range(lba, lba + count):
        track.seek(index * RAW + 16)
        data += track.read(USER)
    return bytes(data)


def main() -> None:
    catalog = json.loads(Path(sys.argv[2]).read_text())
    stock = {entry["path"]: entry for entry in catalog["files"]}
    with Path(sys.argv[1]).open("rb") as track:
        volume = read(track, PVD)
        print("volume sectors", int.from_bytes(volume[84:88], "big"))
        rows = []
        for lba in DIRECTORY:
            data = read(track, lba)
            offset = 0
            while offset < USER and data[offset]:
                rows.append(data[offset : offset + data[offset]])
                offset += data[offset]
        changed, added, same = [], [], 0
        for row in rows:
            name = row[33 : 33 + row[32]].decode("ascii", "replace")
            if row[32] == 1:  # "." and ".."
                continue
            lba = int.from_bytes(row[6:10], "big")
            size = int.from_bytes(row[14:18], "big")
            payload = read(track, lba, (size + USER - 1) // USER)[:size]
            digest = hashlib.sha256(payload).hexdigest()
            entry = stock.get(name)
            if entry is None:
                added.append((name, lba, size, digest))
                continue
            if (entry["lsn"], entry["size_bytes"]) != (lba, size):
                raise SystemExit(f"stock extent moved: {name}")
            if digest == entry["sha256"]:
                same += 1
            elif name in PATCHED:
                changed.append((name, digest))
            else:
                raise SystemExit(f"unexpected payload change: {name}")
    missing = set(stock) - {r[33 : 33 + r[32]].decode() for r in rows}
    if missing:
        raise SystemExit(f"missing stock entries: {sorted(missing)}")
    print(f"{same} stock payloads unchanged, {len(stock)} catalog entries present")
    for name, digest in changed:
        print("patched", name, digest)
    for name, lba, size, digest in added:
        print("added", name, "LBA", lba, "bytes", size, digest)


if __name__ == "__main__":
    main()
