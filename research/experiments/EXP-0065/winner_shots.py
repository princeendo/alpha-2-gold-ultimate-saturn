"""Score every WINNER screen of cammy_checks.sh runs (CAM-027, EXP-0065).

usage: winner_shots.py RUN-DIR LOG [RUN-DIR LOG ...]

For each state change to 1.2.3.5 (WINNER) in LOG it reads the matching
``clear-NNN.png`` and counts, in the portrait's beret box (40..100, 20..60)
pure-red pixels (R >= 150, G and B < 70), and in the sweater box
(40..150, 100..160) green-dominant (G > R and G > B + 20) and
blue-dominant (B > G + 20) pixels. Prints one line per shot.
"""

import re
import sys
from pathlib import Path

from PIL import Image

BERET, SWEATER = (40, 20, 100, 60), (40, 100, 150, 160)


def count(image: Image.Image, box: tuple[int, int, int, int], test) -> int:
    return sum(1 for p in image.crop(box).get_flattened_data() if test(*p[:3]))


def main() -> None:
    args = sys.argv[1:]
    for run, log in zip(args[::2], args[1::2], strict=True):
        text = Path(log).read_text()
        for n in re.findall(r"state (\d+) .*'main': \(1, 2, 3, 5\)", text):
            image = Image.open(Path(run) / f"clear-{int(n):03d}.png").convert("RGB")
            red = count(image, BERET, lambda r, g, b: r >= 150 and g < 70 and b < 70)
            green = count(image, SWEATER, lambda r, g, b: g > r and g > b + 20)
            blue = count(image, SWEATER, lambda r, g, b: b > g + 20)
            print(
                f"{Path(run).name} clear-{int(n):03d}",
                f"red {red} green {green} blue {blue}",
            )


if __name__ == "__main__":
    main()
