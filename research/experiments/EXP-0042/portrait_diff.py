"""Compare screen regions across demo message screenshots.

usage: portrait_diff.py PNG...

For the human portrait area (x < 80, y 16..112, as in EXP-0041) and the
opponent portrait area (x >= 272, y 112..224) of 352x240 captures, prints a
SHA-256 prefix per image and the number of differing pixels against the
second image (the first one with the human portrait in Part 1b).
"""

import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0041"))
from text_extent import read_png

REGIONS = {
    "human x<80 y16..112": (0, 80, 16, 112),
    "opponent x>=272 y112..224": (272, 352, 112, 224),
}


def crop(image, x0: int, x1: int, y0: int, y1: int) -> list[bytes]:
    _, _, bpp, rows = image
    return [
        bytes(rows[y][x * bpp : x * bpp + 3])
        for y in range(y0, y1)
        for x in range(x0, x1)
    ]


def main() -> None:
    images = [read_png(name) for name in sys.argv[1:]]
    for label, box in REGIONS.items():
        crops = [crop(image, *box) for image in images]
        ref = crops[1] if len(crops) > 1 else crops[0]
        print(label, f"({len(ref)} px)")
        for name, pixels in zip(sys.argv[1:], crops, strict=True):
            digest = hashlib.sha256(b"".join(pixels)).hexdigest()[:8]
            changed = sum(a != b for a, b in zip(ref, pixels, strict=True))
            print(f"  {Path(name).name} {digest} differs {changed}")


if __name__ == "__main__":
    main()
