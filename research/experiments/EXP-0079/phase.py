import csv
import sys

import numpy as np
from dense import base, code, out, rgb, sat
from PIL import Image


def run(game, i):
    d = out / f"{game}-{i}-dense"
    rows = [r for r in csv.reader((d / "stats").open()) if int(r[6])]
    if not rows:
        return
    refs = {}
    for _, name, _t, x, y, _size, _n, _k in rows:
        a = code(rgb(Image.open(sat / "stills" / name)))
        refs[name] = a, int(x), int(y), np.zeros_like(a, bool), []
    for f in sorted((base / d.name).glob("*.png")):
        frame = rgb(Image.open(f))
        b = code(frame)
        for name, (a, x, y, ever, steps) in refs.items():
            h, w = a.shape
            c = b[y : y + h, x : x + w]
            match = a == c
            if match.sum() >= a.size * 0.5:
                ever |= match
                steps.append(int(f.stem))
            if name == "09-Rose-01.png" and int(f.stem) == 2420:
                print(
                    name,
                    "offset residual",
                    np.count_nonzero(
                        a != code(np.maximum(frame[y : y + h, x : x + w], 1) - 1)
                    ),
                )
    with (d / "phase").open("w") as log:
        for name, (a, _x, _y, ever, steps) in refs.items():
            print(
                name,
                len(steps),
                min(steps, default=0),
                max(steps, default=0),
                a.size - ever.sum(),
                sep=",",
                file=log,
            )
            np.save(d / (name + ".never"), ~ever)


if __name__ == "__main__":
    run(sys.argv[1], int(sys.argv[2]))
