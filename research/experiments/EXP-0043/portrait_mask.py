"""Compare the human portrait across demo shots taken on different stages.

usage: portrait_mask.py REF-A REF-B DIR-A DIR-B LABEL

The mask is the set of pixels in the human area (x < 80, y 16..112, as in
EXP-0042 cmp.py) that are equal in REF-A and REF-B, two shots of the same
portrait over different stages; those pixels are the opaque portrait. For
K = 1..5 it prints how many mask pixels differ between DIR-A/LABEL-m0K.png
and DIR-B/LABEL-m0K.png. Run from the repository root (EXP-0043 Part 3).
"""

import sys
from pathlib import Path

sys.path.insert(0, "research/experiments/EXP-0041")
from text_extent import read_png

AREA = [(x, y) for y in range(16, 112) for x in range(80)]


def pixels(path):
    _, _, bpp, rows = read_png(path)
    return lambda x, y: bytes(rows[y][x * bpp : x * bpp + 3])


ref_a, ref_b = pixels(sys.argv[1]), pixels(sys.argv[2])
mask = [p for p in AREA if ref_a(*p) == ref_b(*p)]
print(f"mask {len(mask)} of {len(AREA)}")
a, b, label = Path(sys.argv[3]), Path(sys.argv[4]), sys.argv[5]
for k in range(1, 6):
    pa, pb = pixels(a / f"{label}-m0{k}.png"), pixels(b / f"{label}-m0{k}.png")
    print(f"m0{k}: {sum(pa(*p) != pb(*p) for p in mask)}")
