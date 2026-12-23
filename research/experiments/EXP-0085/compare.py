"""Compare two confirm_run.py runs shot by shot. usage: compare.py RUN-A RUN-B

Prints the differing pixels and their box for each shot, then the total."""

import sys
from pathlib import Path

from PIL import Image, ImageChops


def main() -> None:
    a, b = (Path(p) for p in sys.argv[1:3])
    names = sorted(p.name for p in a.glob("*.png"))
    if not names or names != sorted(p.name for p in b.glob("*.png")):
        raise SystemExit("the runs hold different shots")
    total = 0
    for name in names:
        one, two = (Image.open(run / name).convert("RGB") for run in (a, b))
        diff = ImageChops.difference(one, two)
        count = sum(p != (0, 0, 0) for p in diff.get_flattened_data())
        total += count
        print(f"{name:18} {count:6} {diff.getbbox()}")
    print("shots", len(names), "differing pixels", total)


if __name__ == "__main__":
    main()
