"""Split every stock BDMUSxx.PAK by its 0.BIN transfer list.

usage: split_packs.py DISC-FILES-DIR OUT-DIR

For fighter IDs 00..1D, 0x0600E2B4 loads the pack named at
0x06046064[ID] with the (size, destination) list at 0x060458D8[ID]; bit 31
of a destination marks the last chunk, and each chunk starts on a
2,048-byte boundary in the file. The script writes NAME-N-DEST.bin for each
pack once and prints the chunk SHA-256 prefixes, so shared chunks show.
"""

import hashlib
import struct
import sys
from pathlib import Path

PROGRAM = 0x06008000
NAMES, TRANSFERS = 0x06046064, 0x060458D8


def main() -> None:
    files, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    program = (files / "0.BIN").read_bytes()
    u32 = lambda a: struct.unpack_from(">I", program, a - PROGRAM)[0]  # noqa: E731
    seen: dict[str, int] = {}
    for fid in range(0x1E):
        at = u32(NAMES + 4 * fid) - PROGRAM
        name = program[at : program.index(b"\0", at)].decode("ascii")
        if name in seen:
            print(f"{fid:02X} {name} (same as {seen[name]:02X})")
            continue
        seen[name] = fid
        chunks, at = [], u32(TRANSFERS + 4 * fid)
        while True:
            size, dest = u32(at), u32(at + 4)
            chunks.append((size, dest & 0x7FFFFFFF))
            at += 8
            if dest & 0x80000000:
                break
        pack = (files / name).read_bytes()
        offset, row = 0, []
        for index, (size, dest) in enumerate(chunks, 1):
            data = pack[offset : offset + size]
            (out / f"{name[:-4]}-{index}-{dest:08X}.bin").write_bytes(data)
            row.append(
                f"{size:#06x}->{dest:08X} {hashlib.sha256(data).hexdigest()[:8]}"
            )
            offset += (size + 0x7FF) & ~0x7FF
        if offset != len(pack):
            raise SystemExit(
                f"{name}: chunks end at {offset:#x}, file is {len(pack):#x}"
            )
        print(f"{fid:02X} {name} " + " | ".join(row))


if __name__ == "__main__":
    main()
