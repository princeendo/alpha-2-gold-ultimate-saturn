"""Print the dialogue record addresses and lines in BDMUS1E.PAK's chunk 4.

usage: records.py BDMUS1E.PAK

Chunk 4 starts at file offset 0x7000 and loads at LAYOUT_BASE (0x06071000).
The record array is the 5 words before the speaker string 01 00 01 00 01 FF.
Gate input check (EXP-0042 Part 3); its output does not depend on the lint
and format changes from the run copy.
"""

import struct
import sys
from pathlib import Path

pack = Path(sys.argv[1]).read_bytes()
chunk4 = pack[0x7000 : 0x7000 + 0x20C0]
base = 0x06071000
spk = chunk4.find(bytes.fromhex("0100010001FF0000"))
records = base + spk - 20
entries = struct.unpack_from(">5I", chunk4, spk - 20)
print(f"chunk4 at 0x7000, speakers {base + spk:08X}, record array {records:08X}")


def s(a):
    o = a - base
    return chunk4[o : chunk4.index(b"\0", o)].decode()


for k, e in enumerate(entries):
    r = chunk4[e - base : e - base + 20]
    ptrs = struct.unpack_from(">3I", r, 8)
    print(
        f"m{k + 1:02d} record {e:08X} count {r[0]} | "
        + " / ".join(s(p) for p in ptrs[: r[0]])
    )
