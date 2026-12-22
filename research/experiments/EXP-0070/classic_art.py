"""Classic Cammy's ending panels: her Alpha panels with a red beret and green suit.

usage: classic_art.py OUT-DIR    write the three recoloured panels as PNGs

``recolour(pixels, panel)`` changes the blues of the beret, the suit and
panel 1's hair ties only. Those are the picture's one group of saturated colours
of hue 185-222; the machines are bluer or greyer and the monitor greener.
``AREAS`` says which part is beret and which is suit and keeps out panel 1's
tongue. Each blue takes the
colour of the same brightness on its new ramp; where lightning washes a blue out
towards white (panel 1), the new colour is washed out as much.

The greens and reds follow classic's sprite colours (EXP-0056 ``SUIT``, ``R2``).
Panel 1 is lit blue, so its ramps are tinted the same way.
"""

import sys
from pathlib import Path

import numpy as np

HUES = (185, 222)
# Brightness (the largest channel, 0-255) and colour, darkest first.
RED = ((60, (66, 0, 0)), (158, (148, 0, 8)), (248, (231, 24, 24)))
GREEN = ((60, (24, 41, 8)), (158, (66, 107, 33)), (248, (132, 173, 90)))
LIT_RED = ((70, (57, 0, 41)), (160, (123, 8, 74)), (244, (214, 57, 99)))
LIT_GREEN = ((70, (8, 41, 57)), (160, (24, 90, 82)), (244, (90, 181, 140)))
# Per panel: (ramp, lowest saturation, x0, y0, x1, y1), the box in shares of the
# picture, and the saturation of a blue that no light washes out.
AREAS = (
    (
        (
            (LIT_RED, 0.4, 0.36, 0.0, 0.66, 0.175),
            (LIT_RED, 0.4, 0.36, 0.175, 0.41, 0.28),
            (LIT_GREEN, 0.4, 0.26, 0.10, 0.31, 0.16),  # hair ties
            (LIT_GREEN, 0.4, 0.68, 0.10, 0.73, 0.16),
            (LIT_GREEN, 0.12, 0.18, 0.62, 0.82, 1.0),
        ),
        0.62,
    ),
    (((RED, 0.5, 0.0, 0.0, 1.0, 0.30), (GREEN, 0.5, 0.0, 0.62, 1.0, 1.0)), 0.8),
    (((RED, 0.6, 0.0, 0.20, 0.32, 0.45), (GREEN, 0.6, 0.0, 0.62, 0.45, 1.0)), 0.8),
)


def blues(pixels: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(is a blue of HUES, brightness 0-255, saturation 0-1) per pixel."""
    values = pixels.astype(float)
    top, low = values.max(2), values.min(2)
    spread = np.maximum(top - low, 1e-9)
    hue = 240 + 60 * (values[..., 0] - values[..., 1]) / spread
    is_blue = (values[..., 2] == top) & (top > low)
    return (
        is_blue & (hue > HUES[0]) & (hue < HUES[1]),
        top,
        (top - low) / np.maximum(top, 1),
    )


def recolour(pixels: np.ndarray, panel: int) -> np.ndarray:
    """An (h, w, 3) uint8 picture of panel 0-2 in classic's colours."""
    height, width = pixels.shape[:2]
    is_blue, top, saturation = blues(pixels)
    areas, full = AREAS[panel]
    out = pixels.astype(float)
    y, x = np.mgrid[0:height, 0:width]
    for ramp, least, x0, y0, x1, y1 in areas:
        here = (
            is_blue
            & (x >= x0 * width)
            & (x < x1 * width)
            & (y >= y0 * height)
            & (y < y1 * height)
            & (saturation > least)
        )
        levels = [level for level, _ in ramp]
        new = np.stack(
            [np.interp(top[here], levels, [c[k] for _, c in ramp]) for k in range(3)], 1
        )
        share = np.minimum(saturation[here] / full, 1)[:, None]
        out[here] = share * new + (1 - share) * top[here][:, None]
    return out.round().astype(np.uint8)


def panels(paths) -> list:
    """Classic's version of the three panel pictures at ``paths``."""
    from PIL import Image  # the unit tests' environment has no Pillow

    return [
        Image.fromarray(recolour(np.asarray(Image.open(p).convert("RGB")), panel))
        for panel, p in enumerate(paths)
    ]


def main() -> None:
    out = Path(sys.argv[1])
    out.mkdir(parents=True)
    art = Path(__file__).resolve().parents[3] / "assets/cammy_ending"
    for n, picture in enumerate(panels(art / f"cammy-{n}.png" for n in (1, 2, 3)), 1):
        picture.save(out / f"classic-{n}.png")


if __name__ == "__main__":
    main()
