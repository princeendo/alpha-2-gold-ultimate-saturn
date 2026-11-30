"""Verify loaded fighter banks and the China street stream against Track 1."""

import argparse
import hashlib
import json
import struct
from pathlib import Path

BANK_TABLE = 0x500
BANK_RECORD = struct.Struct(">4I")
ADDRESS_MASK = 0xFFFFF
BGM_START = 0x78000
BGM_BLOCK = 0x1000


def disc_files(catalog_path, names):
    catalog = json.loads(catalog_path.read_text())
    files = {}
    with Path(catalog["track"]).open("rb") as track:
        for entry in catalog["files"]:
            name = entry["path"].split(";")[0]
            if name not in names:
                continue
            size = entry["size_bytes"]
            start = entry["lsn"]
            data = bytearray()
            for lba in range(start, start + (size + 2047) // 2048):
                track.seek(lba * 2352 + 16)
                data.extend(track.read(2048))
            payload = bytes(data[:size])
            if hashlib.sha256(payload).hexdigest() != entry["sha256"]:
                raise ValueError(f"disc file differs from catalog: {name}")
            files[name] = payload
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", type=Path)
    parser.add_argument("dump", type=Path)
    parser.add_argument(
        "banks", nargs="+", choices=("PL090.SET", "PL091.SET", "PL100.SET")
    )
    args = parser.parse_args()
    ram = args.dump.read_bytes()
    if len(ram) != 0x80000:
        raise ValueError("expected a full 512 KiB sound-RAM dump")
    files = disc_files(args.catalog, {*args.banks, "S051.MUS"})
    entries = ("common", *args.banks)
    for index, name in enumerate(entries):
        raw = BANK_RECORD.unpack_from(ram, BANK_TABLE + index * BANK_RECORD.size)
        base, tone_bytes, sequence, sequence_bytes = (
            word & ADDRESS_MASK for word in raw
        )
        end = sequence + sequence_bytes
        if base + tone_bytes != sequence or end > BGM_START:
            raise ValueError(f"unexpected bank bounds for {name}")
        if index and ram[base:end] != files[name][: end - base]:
            raise ValueError(f"sound-RAM bank does not match Track 1: {name}")
        print(
            f"{name:10} {base:#07x}..{end:#07x} tone={tone_bytes} seq={sequence_bytes}"
        )

    music = files["S051.MUS"]
    for address in range(BGM_START, len(ram), BGM_BLOCK):
        offset = music.find(ram[address : address + BGM_BLOCK])
        if offset < 0 or offset % BGM_BLOCK:
            raise ValueError(f"BGM block at {address:#07x} did not match S051.MUS")
        print(f"{address:#07x} S051.MUS + {offset:#x}")


if __name__ == "__main__":
    main()
