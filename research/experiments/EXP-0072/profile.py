"""Measure the art style of the stock ending stills (EXP-0072).

Reads build/endings/stills/*.png (EXP-0063 stills.py), writes
build/endings/style.csv and prints a summary. Needs Pillow and NumPy.
"""

import csv
import sys
from pathlib import Path

import numpy as np
from PIL import Image

OUT = Path("build/endings")


def banks(tiles):
    # shortcut: greedy first-fit, an estimate of the 15-colour banks a picture
    # needs, not the pack's real count; read the layout records for that.
    made = []
    for tile in sorted(tiles, key=len, reverse=True):
        for bank in made:
            if len(bank | tile) <= 15:
                bank |= tile
                break
        else:
            made.append(set(tile))
    return len(made)


def measure(rgb):
    h, w, _ = rgb.shape
    v = (rgb[..., 0].astype(np.int32) << 16) | (rgb[..., 1].astype(np.int32) << 8)
    v |= rgb[..., 2]
    tiles = [
        frozenset(np.unique(v[y : y + 16, x : x + 16]).tolist())
        for y in range(0, h, 16)
        for x in range(0, w, 16)
    ]
    sizes = [len(t) for t in tiles]
    luma = rgb @ np.array([0.299, 0.587, 0.114])
    top = rgb.max(2).astype(float)
    sat = (top - rgb.min(2)) / np.maximum(top, 1)
    a, b, c, d = v[:-1, :-1], v[:-1, 1:], v[1:, :-1], v[1:, 1:]
    return {
        "colours": len(np.unique(v)),
        "levels": len(np.unique(rgb)),
        "nibble_pct": round(100 * (rgb % 16 == 0).all(2).mean(), 1),
        "tile_max": max(sizes),
        "tile_median": float(np.median(sizes)),
        "tiles_over_15": sum(n > 15 for n in sizes),
        "banks_greedy": banks(tiles),
        "run_mean": round(w * h / ((v[:, 1:] != v[:, :-1]).sum() + h), 2),
        "flat_pct": round(100 * ((a == b) & (a == c) & (a == d)).mean(), 1),
        "checker_pct": round(100 * ((a == d) & (b == c) & (a != b)).mean(), 1),
        "dark_pct": round(100 * (luma < 32).mean(), 1),
        "black_pct": round(100 * (v == 0).mean(), 1),
        "luma_min": int(luma.min()),
        "luma_max": int(luma.max()),
        "luma_mean": round(float(luma.mean()), 1),
        "sat_mean": round(float(sat.mean()), 2),
    }


def check():
    board = np.indices((32, 32)).sum(0) % 2
    m = measure(np.stack([board * 255] * 3, -1).astype(np.uint8))
    assert (m["colours"], m["checker_pct"], m["flat_pct"]) == (2, 100.0, 0.0), m
    assert (m["tile_max"], m["banks_greedy"], m["run_mean"]) == (2, 1, 1.0), m
    flat = measure(np.full((32, 48, 3), 8, np.uint8))
    assert (flat["flat_pct"], flat["dark_pct"], flat["run_mean"]) == (100.0, 100.0, 48)


if __name__ == "__main__":
    check()
    rows = []
    for path in sorted((OUT / "stills").glob("*.png")):
        rgb = np.asarray(Image.open(path).convert("RGB"))
        rows.append({"file": path.name, "width": rgb.shape[1], "height": rgb.shape[0]})
        rows[-1].update(measure(rgb))
    if not rows:
        sys.exit("no stills: run EXP-0063 stills.py first")
    with (OUT / "style.csv").open("w", newline="") as stream:
        out = csv.DictWriter(stream, rows[0].keys())
        out.writeheader()
        out.writerows(rows)
    print(len(rows), "stills")
    for key in list(rows[0])[3:]:
        col = np.array([r[key] for r in rows], float)
        mid = np.median(col)
        print(f"{key:14} min {col.min():g}  median {mid:g}  max {col.max():g}")
