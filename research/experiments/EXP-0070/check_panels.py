"""Find each look's ending panels in a run's screenshots, pixel by pixel.

usage: check_panels.py RUN-DIR PLAIN-DIR CLASSIC-DIR

PLAIN-DIR and CLASSIC-DIR hold offline.py's panel-N.ppm for IDs 1E and 1F.
For each panel of each look, prints the screenshot in RUN-DIR (clear-*.png)
with the most equal pixels in the ending's picture window, and how many of
its 21,504 pixels are equal. Colours compare as RGB555.
"""

import sys
from pathlib import Path

import numpy as np
from PIL import Image

LEFT, TOP = 80, 24  # the window's corner in a 352x240 screenshot


def rgb555(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("RGB")) >> 3


def main() -> None:
    run, *looks = (Path(a) for a in sys.argv[1:4])
    shots = {p.name: rgb555(p) for p in sorted(run.glob("clear-*.png"))}
    shots = {n: s for n, s in shots.items() if s.shape == (240, 352, 3)}
    for look, folder in zip(("plain", "classic"), looks, strict=True):
        for n in (1, 2, 3):
            want = rgb555(folder / f"panel-{n}.ppm")
            h, w = want.shape[:2]
            equal = {
                name: int((s[TOP : TOP + h, LEFT : LEFT + w] == want).all(2).sum())
                for name, s in shots.items()
            }
            best = max(equal, key=lambda name: equal[name])
            print(f"{look} panel {n}: {best} {equal[best]} of {w * h} pixels equal")


if __name__ == "__main__":
    main()
