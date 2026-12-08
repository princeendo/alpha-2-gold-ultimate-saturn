"""Print the dialogue record addresses and lines in BDMUS1E.PAK's chunk 4.

Both exchanges print: the Bison final (m01..) and the Dhalsim rival (r01..).

usage: records.py BDMUS1E.PAK

Chunk 4 starts at file offset 0x7000 and loads at LAYOUT_BASE (0x06071000).
Each record array is the n words before its speaker string (final 01 00 01
00 01 FF, rival 00 00 01 01 00 FF); the rival array follows the final's text.
Gate input check (EXP-0042 Part 3); its output does not depend on the lint
and format changes from the run copy.
"""

import struct
import sys
from pathlib import Path

pack = Path(sys.argv[1]).read_bytes()
chunk4 = pack[0x7000 : 0x7000 + 0x20C0]
base = 0x06071000


def s(a):
    o = a - base
    return chunk4[o : chunk4.index(b"\0", o)].decode()


for tag, speakers in (("m", "0100010001FF0000"), ("r", "0000010100FF0000")):
    spk = chunk4.find(bytes.fromhex(speakers))
    if spk < 0:
        sys.exit(f"speaker string {speakers} not found")
    n = speakers.index("FF") // 2
    records = base + spk - 4 * n
    entries = struct.unpack_from(f">{n}I", chunk4, spk - 4 * n)
    print(f"{tag}: speakers {base + spk:08X}, record array {records:08X}")
    for k, e in enumerate(entries):
        r = chunk4[e - base : e - base + 20]
        ptrs = struct.unpack_from(">3I", r, 8)
        print(
            f"{tag}{k + 1:02d} record {e:08X} count {r[0]} | "
            + " / ".join(s(p) for p in ptrs[: r[0]])
        )
