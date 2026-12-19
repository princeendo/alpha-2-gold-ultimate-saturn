"""Find every static way into the WINNER loader's address blocks (EXP-0065).

usage: entry_scan.py STOCK-0.BIN

Decodes every halfword of ``0.BIN`` (loaded at 0x06008000) as an SH-2
``bra``/``bsr`` or ``bt``/``bf``(``.s``) and prints each branch from outside a
block into block A ``0x0602A9F4..0x0602AA41`` or block B
``0x0602AA78..0x0602AAC3``, and every 4-aligned word (``mov.l`` literals,
``jsr``/``jmp`` targets, pointer tables) whose value lies in either block.
A "branch" whose halfword lies in a literal that some ``mov.l``/``mov.w
@(disp,PC)`` loads is data, not code: it is printed as ``pool`` and not
counted. The expected entries are the loader's own branches at 0x0602A9E2,
0x0602A9EA and 0x0602A9F2. Exits 1 if any other hit is found or any of
those three is missing (a wrong or empty file).
"""

import sys
from pathlib import Path

BASE = 0x06008000
BLOCKS = ((0x0602A9F4, 0x0602AA42), (0x0602AA78, 0x0602AAC4))
EXPECTED = {0x0602A9E2, 0x0602A9EA, 0x0602A9F2}


def inside(address: int) -> bool:
    return any(lo <= address < hi for lo, hi in BLOCKS)


def literals(data: bytes) -> set[int]:
    """Addresses of every byte a PC-relative mov.l or mov.w loads."""
    out = set()
    for at in range(0, len(data) - 1, 2):
        pc = BASE + at
        op = int.from_bytes(data[at : at + 2], "big")
        if op >> 12 == 0xD:  # mov.l @(disp,PC),Rn
            lit = (pc & ~3) + 4 + 4 * (op & 0xFF)
            out.update(range(lit, lit + 4))
        elif op >> 12 == 0x9:  # mov.w @(disp,PC),Rn
            lit = pc + 4 + 2 * (op & 0xFF)
            out.update(range(lit, lit + 2))
    return out


def hits(data: bytes) -> list[tuple[int, str, int]]:
    found = []
    pool = literals(data)
    for at in range(0, len(data) - 1, 2):
        pc = BASE + at
        op = int.from_bytes(data[at : at + 2], "big")
        target = None
        if op >> 12 in (0xA, 0xB):  # bra, bsr: 12-bit displacement
            disp = op & 0xFFF
            target = pc + 4 + 2 * (disp - 0x1000 if disp & 0x800 else disp)
        elif op >> 8 in (0x89, 0x8B, 0x8D, 0x8F):  # bt, bf, bt/s, bf/s
            disp = op & 0xFF
            target = pc + 4 + 2 * (disp - 0x100 if disp & 0x80 else disp)
        if target is not None and inside(target) and not inside(pc):
            found.append((pc, "pool" if pc in pool else "branch", target))
        if at % 4 == 0 and at + 4 <= len(data):
            word = int.from_bytes(data[at : at + 4], "big")
            if inside(word):
                found.append((pc, "word", word))
    return found


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    found = hits(Path(sys.argv[1]).read_bytes())
    for pc, kind, target in found:
        print(f"{pc:08X} {kind} -> {target:08X}")
    other = [pc for pc, kind, _ in found if kind != "pool" and pc not in EXPECTED]
    missing = EXPECTED - {pc for pc, kind, _ in found if kind == "branch"}
    print(f"{len(found)} hits, {len(other)} outside the loader's own entries")
    if missing:
        raise SystemExit(f"missing entries {sorted(map(hex, missing))}")
    if other:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
