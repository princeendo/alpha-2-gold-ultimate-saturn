"""Summarise the VDP1 command list in a VDP1 VRAM dump.

usage: vdp1_list.py VDP1VRAM.bin

Walks the command table from VRAM 0 (32-byte commands; jump-next, jump-assign
and skip modes followed; end bit stops), groups normal sprites by CMDSRCA
page, CMDCOLR and CMDSIZE, and lists the sprites whose CMDSRCA falls in the
BDMUS chunk-2 area (VDP1 0x44000.., CMDSRCA 0x8800..0x8FFF). Diagnostic only
(EXP-0042 Part 1b).
"""

import collections
import struct
import sys
from pathlib import Path


def main() -> None:
    vram = Path(sys.argv[1]).read_bytes()
    commands, at, seen = [], 0, set()
    while at not in seen and at < len(vram):
        seen.add(at)
        ctrl, link, _, colr, srca, size, xa, ya = struct.unpack_from(">8H", vram, at)
        if ctrl & 0x8000:
            break
        jump = (ctrl >> 12) & 7
        if not jump & 4:
            x, y = (v - 0x10000 if v & 0x8000 else v for v in (xa, ya))
            commands.append((at, ctrl & 0xF, colr, srca, size, x, y))
        at = link * 8 if jump in (1, 2, 5, 6) else at + 32
    print("commands", len(commands))
    groups = collections.Counter(
        (srca & 0xFF00, colr & 0xFFF0, size)
        for _, comm, colr, srca, size, _, _ in commands
        if comm == 0
    )
    for (page, colr, size), count in sorted(groups.items()):
        print(f"srca {page:04X}xx colr {colr:04X} size {size:04X}: {count}")
    chunk2 = [c for c in commands if c[1] == 0 and 0x8800 <= c[3] < 0x9000]
    print("chunk2 sprites", len(chunk2))
    for at, _, colr, srca, _, x, y in chunk2:
        print(f"  {at:05X} srca {srca:04X} colr {colr:04X} x {x} y {y}")


if __name__ == "__main__":
    main()
