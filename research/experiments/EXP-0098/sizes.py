"""Check which fighters' files would work as a third fighter's (DRA-007).

usage: python -m research.experiments.EXP-0098.sizes FILES

FILES holds a disc's extracted files. For every fighter the game lists: the size
of the code and artwork, and whether side 2's code differs from side 1's only by
the distance between their addresses, which is what loading a partner relies on.
"""

import struct
import sys
from importlib import import_module
from pathlib import Path

mode = import_module("research.experiments.EXP-0093.dramatic")
CART_END = 0x02800000


def main() -> None:
    files = Path(sys.argv[1])
    program = (files / mode.PROGRAM).read_bytes()

    def name(table: int, fighter: int) -> str:
        at = table + 4 * fighter - mode.PROGRAM_BASE
        (text,) = struct.unpack_from(">I", program, at)
        start = text - mode.PROGRAM_BASE
        return program[start : program.index(b"\0", start)].decode()

    room, worst = mode.AREA, 0
    for fighter in range(mode.CAMMY + 1):
        if fighter in mode.SHARED_FILES:
            continue
        code = [
            (files / name(table, fighter)).read_bytes()
            for table in (mode.NAMES_P1, mode.NAMES_P2)
        ]
        cells = name(mode.NAMES_CELLS, fighter)
        size = (files / cells).stat().st_size
        whole = len(code[0]) & ~3
        pairs = zip(
            struct.iter_unpack(">I", code[0][:whole]),
            struct.iter_unpack(">I", code[1][:whole]),
            strict=True,
        )
        moves = {b - a for (a,), (b,) in pairs if a != b}
        fits = len(code[0]) == len(code[1]) <= room and moves == {mode.AREA}
        worst = max(worst, size)
        print(f"{fighter:02X} code {len(code[0]):6} cells {cells} {size:6} ok {fits}")
    end = mode.CELLS + -(-worst // 2048) * 2048
    print(f"code room {room}; artwork ends by {end:#010x} of {CART_END:#010x}")


if __name__ == "__main__":
    main()
