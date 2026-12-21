"""List the byte runs that differ between two extracted disc trees (EXP-0067).

usage: changes.py CONTROL-FILES IMAGE-FILES
"""

import sys
from pathlib import Path


def main() -> None:
    old, new = (Path(p) for p in sys.argv[1:3])
    for path in sorted(p.relative_to(new) for p in new.rglob("*") if p.is_file()):
        a, b = (old / path).read_bytes(), (new / path).read_bytes()
        if len(a) != len(b):
            raise SystemExit(f"{path}: {len(a)} and {len(b)} bytes")
        at = [i for i in range(len(a)) if a[i] != b[i]] if a != b else []
        # Runs with gaps under 8 bytes are joined.
        runs: list[list[int]] = []
        for i in at:
            if runs and i - runs[-1][1] < 8:
                runs[-1][1] = i
            else:
                runs.append([i, i])
        for lo, hi in runs:
            print(
                f"{path} {lo:#07x}..{hi:#07x} {a[lo : hi + 1][:16].hex()} -> "
                f"{b[lo : hi + 1][:16].hex()}{'...' if hi - lo > 15 else ''}"
            )


if __name__ == "__main__":
    main()
