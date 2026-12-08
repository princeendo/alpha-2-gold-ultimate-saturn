"""Report whether two pictures of the same size have outlines in the same place.

An edge pixel differs from its left or upper neighbour by more than the
threshold in some channel. The report allows one pixel of slack.
"""

import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter


def edges(path: Path, threshold: int) -> np.ndarray:
    pixels = np.asarray(Image.open(path).convert("RGB")).astype(float)
    step = np.zeros(pixels.shape[:2])
    across = np.abs(pixels[:, 1:] - pixels[:, :-1]).max(2)
    down = np.abs(pixels[1:, :] - pixels[:-1, :]).max(2)
    step[:, 1:] = np.maximum(step[:, 1:], across)
    step[1:, :] = np.maximum(step[1:, :], down)
    return step > threshold


def grow(mask: np.ndarray) -> np.ndarray:
    image = Image.fromarray((mask * 255).astype(np.uint8))
    return np.asarray(image.filter(ImageFilter.MaxFilter(3))) > 0


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("--threshold", type=int, default=20)
    args = parser.parse_args()
    before = edges(args.before, args.threshold)
    after = edges(args.after, args.threshold)
    kept = 100 * (before & grow(after)).sum() / before.sum()
    old = 100 * (after & grow(before)).sum() / after.sum()
    print(f"{args.before.name}: {kept:.2f}% of its edge pixels are still on an edge")
    print(f"{args.after.name}: {old:.2f}% of its edge pixels were on an edge before")


if __name__ == "__main__":
    main()
