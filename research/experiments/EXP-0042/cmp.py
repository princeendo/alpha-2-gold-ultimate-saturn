"""Count differing pixels per screen region between two sets of message shots.

usage: cmp.py DIR-A DIR-B LABEL-A LABEL-B

Compares DIR-A/LABEL-A-m0K.png with DIR-B/LABEL-B-m0K.png for K = 1..5 in
four regions of the 352x240 captures. Run from the repository root (it
imports EXP-0041 text_extent by a relative path). Gate comparison
(EXP-0042 Part 3); its output does not depend on the lint and format
changes from the run copy.
"""

import sys
from pathlib import Path

sys.path.insert(0, "research/experiments/EXP-0041")
from text_extent import read_png

R = {
    "human x<80 y16..112": (0, 80, 16, 112),
    "opponent x>=272 y112..224": (272, 352, 112, 224),
    "upper text x80..352 y56..104": (80, 352, 56, 104),
    "lower text x0..272 y152..200": (0, 272, 152, 200),
}


def crop(img, x0, x1, y0, y1):
    _, _, bpp, rows = img
    return [
        bytes(rows[y][x * bpp : x * bpp + 3])
        for y in range(y0, y1)
        for x in range(x0, x1)
    ]


a, b = Path(sys.argv[1]), Path(sys.argv[2])
for k in range(1, 6):
    ia = read_png(a / f"{sys.argv[3]}-m0{k}.png")
    ib = read_png(b / f"{sys.argv[4]}-m0{k}.png")
    out = []
    for name, r in R.items():
        ca, cb = crop(ia, *r), crop(ib, *r)
        d = sum(x != y for x, y in zip(ca, cb, strict=True))
        out.append(f"{name.split()[0]} {d}")
    print(f"m0{k}: " + ", ".join(out))
