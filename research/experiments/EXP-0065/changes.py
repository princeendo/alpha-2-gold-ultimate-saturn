"""List every changed byte run between two extracted file sets (EXP-0065).

Usage: changes.py OLD_DIR NEW_DIR FILE... -- prints, per run, the file, its
offset (and the load address for 0.BIN), the length and both byte strings.
"""

import sys
from pathlib import Path

PROGRAM_BASE = 0x06008000


def runs(old: bytes, new: bytes) -> list[tuple[int, int]]:
    """Return (start, end) of each maximal run of differing bytes."""
    if len(old) != len(new):
        raise SystemExit(f"sizes differ: {len(old)} != {len(new)}")
    found: list[tuple[int, int]] = []
    start = None
    for at, (a, b) in enumerate(zip(old, new, strict=True)):
        if a != b and start is None:
            start = at
        elif a == b and start is not None:
            found.append((start, at))
            start = None
    if start is not None:
        found.append((start, len(old)))
    return found


def main() -> None:
    if len(sys.argv) < 4:
        raise SystemExit(__doc__)
    old_dir, new_dir = Path(sys.argv[1]), Path(sys.argv[2])
    for name in sys.argv[3:]:
        old, new = (old_dir / name).read_bytes(), (new_dir / name).read_bytes()
        for lo, hi in runs(old, new):
            where = f"0x{lo:06X}"
            if name == "0.BIN":
                where += f" (0x{PROGRAM_BASE + lo:08X})"
            print(f"{name} {where} {hi - lo} bytes")
            print(f"  old {old[lo:hi].hex()}")
            print(f"  new {new[lo:hi].hex()}")


if __name__ == "__main__":
    main()
