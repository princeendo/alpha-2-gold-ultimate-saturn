"""List references to code addresses in 0.BIN: long literals, the PC-relative
loads of those literals, and bsr/bra branches. CAM-011 (EXP-0044).

Usage: python3 -I xref.py 0.BIN ADDRESS...
"""

import sys

BASE = 0x06008000


def main() -> int:
    with open(sys.argv[1], "rb") as handle:
        data = handle.read()
    for target in (int(a, 16) for a in sys.argv[2:]):
        literals = {
            BASE + o
            for o in range(0, len(data) - 3, 2)
            if int.from_bytes(data[o : o + 4], "big") == target
        }
        for o in range(0, len(data) - 1, 2):
            op = int.from_bytes(data[o : o + 2], "big")
            pc = BASE + o
            if op >> 12 == 0xD and ((pc + 4) & ~3) + 4 * (op & 0xFF) in literals:
                print(f"{target:08X} mov.l-literal at {pc:08X}")
            if op >> 12 in (0xA, 0xB):
                d = op & 0xFFF
                d = d - 0x1000 if d & 0x800 else d
                if pc + 4 + 2 * d == target:
                    kind = "bra" if op >> 12 == 0xA else "bsr"
                    print(f"{target:08X} {kind} at {pc:08X}")
        for lit in sorted(literals):
            print(f"{target:08X} literal at {lit:08X}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
