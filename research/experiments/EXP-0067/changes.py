"""List the byte runs that differ between two extracted disc trees (EXP-0067).

usage: changes.py CONTROL-FILES IMAGE-FILES
"""

import sys
from pathlib import Path


def main() -> None:
    old, new = (Path(p) for p in sys.argv[1:3])
    trees = [
        {p.relative_to(t) for p in t.rglob("*") if p.is_file()} for t in (old, new)
    ]
    if trees[0] != trees[1]:
        raise SystemExit(f"files differ: {sorted(trees[0] ^ trees[1])}")
    if not trees[0]:
        raise SystemExit("no files")
    for path in sorted(trees[1]):
        a, b = (old / path).read_bytes(), (new / path).read_bytes()
        if len(a) != len(b):
            raise SystemExit(f"{path}: {len(a)} and {len(b)} bytes")
        at = [i for i in range(len(a)) if a[i] != b[i]] if a != b else []
        # Runs with up to 6 equal bytes between them are joined.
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
