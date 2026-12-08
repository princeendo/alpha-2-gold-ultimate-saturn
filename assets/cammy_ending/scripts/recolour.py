"""Recolour a flat-shaded picture from a table of key colours.

Each output pixel is a function of that pixel's input colour alone, so no
outline can move. A pixel takes the offset (target minus source) of its two
nearest key colours, blended by inverse distance, which keeps anti-aliased
edges smooth. Key colours the table does not name map to themselves.
"""

import argparse
import colorsys
import json
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image

CHUNK = 200_000


def load(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("RGB"))


def hex_of(rgb: np.ndarray) -> str:
    return "#{:02X}{:02X}{:02X}".format(*(int(x) for x in rgb))


def rgb_of(text: str) -> np.ndarray:
    return np.array([int(text[i : i + 2], 16) for i in (1, 3, 5)], float)


def key_colours(
    pixels: np.ndarray, radius: float = 14.0, floor: float = 0.0012
) -> list[tuple[np.ndarray, float]]:
    """Common colours after rounding to 5 bits, merged greedily by distance.

    Returns (colour, share of the picture) for every key above ``floor``.
    """
    flat = pixels.reshape(-1, 3)
    counts = Counter(map(tuple, np.round(flat / 255 * 31).astype(int)))
    found: list[list] = []
    for colour, count in counts.most_common(3000):
        rgb = np.array([round(x * 255 / 31) for x in colour], float)
        for key in found:
            gap = key[0] - rgb
            if np.abs(gap).max() <= radius and np.linalg.norm(gap) <= radius * 1.5:
                key[1] += count
                break
        else:
            found.append([rgb, count])
    return [(k[0], k[1] / len(flat)) for k in found if k[1] / len(flat) >= floor]


def recolour(pixels: np.ndarray, table: dict[str, str]) -> tuple[np.ndarray, int]:
    keys = [colour for colour, _ in key_colours(pixels)]
    names = [hex_of(colour) for colour in keys]
    unknown = sorted(set(table) - set(names))
    if unknown:
        raise SystemExit(f"not key colours of the source: {', '.join(unknown)}")
    source = np.array(keys)
    offset = np.array([rgb_of(table.get(name, name)) for name in names]) - source
    flat = pixels.reshape(-1, 3).astype(float)
    out = np.empty_like(flat)
    for start in range(0, len(flat), CHUNK):
        part = flat[start : start + CHUNK]
        dist = np.sqrt(((part[:, None] - source[None]) ** 2).sum(2))
        nearest = np.argpartition(dist, 1, axis=1)[:, :2]
        inverse = 1 / (np.take_along_axis(dist, nearest, 1) + 1e-6)
        weight = inverse / inverse.sum(1, keepdims=True)
        out[start : start + CHUNK] = part + (weight[:, :, None] * offset[nearest]).sum(
            1
        )
    changed = sum(1 for name in names if table.get(name, name) != name)
    return out.clip(0, 255).round().astype(np.uint8).reshape(pixels.shape), changed


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    show = sub.add_parser("keys", help="list a picture's key colours")
    show.add_argument("source", type=Path)
    apply = sub.add_parser("apply", help="recolour a picture from a JSON table")
    apply.add_argument("source", type=Path)
    apply.add_argument("table", type=Path, help='{"#RRGGBB": "#RRGGBB", ...}')
    apply.add_argument("output", type=Path)
    args = parser.parse_args()

    pixels = load(args.source)
    if args.command == "keys":
        rows = []
        for rgb, share in key_colours(pixels):
            hue, sat, val = colorsys.rgb_to_hsv(*(rgb / 255))
            text = f"{hex_of(rgb)} {100 * share:5.2f}%  h={hue * 360:3.0f}"
            rows.append((round(hue * 18), val, f"{text} s={sat:.2f} v={val:.2f}"))
        for _, _, line in sorted(rows):
            print(line)
        return
    raw = json.loads(args.table.read_text())
    table = {k.upper(): v.upper() for k, v in raw.items() if k.startswith("#")}
    out, changed = recolour(pixels, table)
    Image.fromarray(out).save(args.output)
    print(f"{args.source.name}: {changed} key colours remapped -> {args.output}")


if __name__ == "__main__":
    main()
