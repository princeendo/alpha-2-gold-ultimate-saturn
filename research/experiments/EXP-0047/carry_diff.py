"""List bytes where two work RAM H dumps hold a press count, or its grid offset.

usage: carry_diff.py RAM-A COUNT-A RAM-B COUNT-B

CAM-014 Task 1 (EXP-0047). RAM-A and RAM-B are 1 MiB dumps (base
0x06000000) at the same live round, reached with the same fighter from two
press counts. A byte that holds COUNT-A in A and COUNT-B in B, or the grid
offsets 20*COUNT (the chooser's ``grid * 20``), is a candidate carry of the
count into the fight. The script prints each candidate's address.
"""

import sys
from pathlib import Path

BASE = 0x06000000


def pairs(a: bytes, b: bytes, wants) -> list[tuple[int, int, int]]:
    """Offsets where (a[i], b[i]) is one of WANTS, as (offset, a, b)."""
    wanted = set(wants)
    return [
        (i, x, y) for i, (x, y) in enumerate(zip(a, b, strict=True)) if (x, y) in wanted
    ]


def main() -> None:
    if len(sys.argv) != 5:
        raise SystemExit(__doc__.split("\n\n")[1])
    a, b = Path(sys.argv[1]).read_bytes(), Path(sys.argv[3]).read_bytes()
    ca, cb = int(sys.argv[2]), int(sys.argv[4])
    wants = ((ca, cb), (20 * ca, 20 * cb))
    differ = sum(x != y for x, y in zip(a, b, strict=True))
    print(f"bytes differing {differ}")
    for offset, x, y in pairs(a, b, wants):
        print(f"0x{BASE + offset:08X} {x:02x} {y:02x}")


if __name__ == "__main__":
    main()
