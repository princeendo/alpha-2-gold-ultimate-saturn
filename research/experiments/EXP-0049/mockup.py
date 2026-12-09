"""Red-ramp swatches and red-beret mock-ups (CAM-016 Task 2, branch B).

usage: mockup.py FILES-DIR OUT-DIR

Mock-ups are recoloured renders of walked frames (``set_census``), not game
screenshots. Body colours: the stock bank (``PL1E0.Z`` 0x5B2C, Alpha
variant 0) and the classic bank (stock with G2 in 8-C). Looks:

- ``control``: classic, beret unchanged (G2 green);
- ``copy-to-D``: classic, beret pixels drawn with index D (gauntlet red);
- ``repaint-in-place``: Alpha variant 0 with the same D beret (the side
  effect of repainting the stock cells);
- ``second-sprite``: classic, beret pixels shaded with R1 (a bank with red in
  8-C); ``second-sprite-R2``: the same with R2.

Poses: idle, crouch, stand-x (layouts 0xDC88, 0xDD16, 0xF6E6), 3x scale.
"""

import sys
from importlib import import_module
from pathlib import Path

sc = import_module("research.experiments.EXP-0049.set_census")
pal = import_module("research.experiments.EXP-0047.palette")
mcs = import_module("research.experiments.EXP-0047.palette_live").mcs

G2 = (0xAB08, 0xA286, 0x9A04, 0x9182, 0x8900)  # Colin's G2, colours 8-C
# R1: red at D's hue (gauntlets 815E = 30,10,0), lightness stepped like G2.
R1 = (0x98DF, 0x909B, 0x88B6, 0x8471, 0x802C)
# R2: the SSF2T beret red, CPS word 0x0F52 (ssf2t.zip sfxe.04a, byte-swapped
# file offset 0x4482E, word 12; equals zytor cammy/st01.gif entry 11 f05020),
# on index 8, then darker by G2's lightness steps.
SSF2T_BERET = 0x0F52
STEPS = (1.0, 5 / 6, 2 / 3, 1 / 2, 1 / 3)  # G2's green levels 24, 20, 16, 12, 8


def cps_levels(word: int) -> tuple[int, int, int]:
    """5-bit (R, G, B) of a CPS colour word's 4-bit levels (brightness ignored)."""
    return tuple(round((word >> s & 15) * 31 / 15) for s in (8, 4, 0))


def _ramp(rgb: tuple[int, int, int]) -> tuple[int, ...]:
    return tuple(
        0x8000 | round(rgb[2] * f) << 10 | round(rgb[1] * f) << 5 | round(rgb[0] * f)
        for f in STEPS
    )


R2 = _ramp(cps_levels(SSF2T_BERET))
BODY_OFFSET, D = 0x5B2C, 13
POSES = {"idle": 0xDC88, "crouch": 0xDD16, "stand-x": 0xF6E6}
SCALE, CELL_W, CELL_H = 3, 128, 128


def recolour(pix: dict, beret: set, look: str) -> dict:
    """Beret pixels to index D (``flat-D``) or to 16 + (p - 8) (``ramp``)."""
    if look == "none":
        return dict(pix)
    return {
        q: (D if look == "flat-D" else 16 + p - 8) if q in beret else p
        for q, p in pix.items()
    }


def image(
    z, tiles, frames, bank: list[int], look: str, ramp: tuple = R1
) -> tuple[int, int, bytes]:
    words = bank + list(ramp)
    w, h = CELL_W * len(POSES) * SCALE, CELL_H * SCALE
    rgb = bytearray(w * h * 3)
    for k, layout in enumerate(POSES.values()):
        frame = next(f for f in frames if f[0] == layout)
        pix, _ = sc.frame_pixels(z, tiles, frame)
        for (x, y), p in recolour(pix, sc.beret(pix), look).items():
            colour = bytes(pal.rgb888(words[p]))
            for dy in range(SCALE):
                for dx in range(SCALE):
                    sx = (k * CELL_W + 64 + x) * SCALE + dx
                    sy = (CELL_H - 8 + y) * SCALE + dy
                    if 0 <= sx < w and 0 <= sy < h:
                        at = (sy * w + sx) * 3
                        rgb[at : at + 3] = colour
    return w, h, bytes(rgb)


def main() -> None:
    files, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    z, _cha, tiles, frames = sc.load(files)
    stock = list(pal.words(z[BODY_OFFSET : BODY_OFFSET + 32]))
    classic = stock[:8] + list(G2) + stock[13:]
    print("stock", " ".join(f"{w:04X}" for w in stock))
    print("classic", " ".join(f"{w:04X}" for w in classic))
    print("R1", " ".join(f"{w:04X} {pal.rgb555(w)}" for w in R1))
    print("R2", " ".join(f"{w:04X} {pal.rgb555(w)}" for w in R2))
    for name, bank in (("stock", stock), ("classic-G2", classic)):
        block = b"".join(w.to_bytes(2, "big") for w in bank)
        pal.swatch(out / f"swatch-{name}.png", block)
    for name, ramp in (("R1", R1), ("R2", R2)):
        red = classic[:8] + list(ramp) + classic[13:]
        pal.swatch(
            out / f"swatch-{name}.png",
            b"".join(w.to_bytes(2, "big") for w in red),
            frozenset(range(8, 13)),
        )
    looks = {
        "control": (classic, "none"),
        "copy-to-D": (classic, "flat-D"),
        "repaint-in-place": (stock, "flat-D"),
        "second-sprite": (classic, "ramp"),
        "second-sprite-R2": (classic, "ramp"),
    }
    for name, (bank, look) in looks.items():
        ramp = R2 if name.endswith("R2") else R1
        w, h, rgb = image(z, tiles, frames, bank, look, ramp)
        (out / f"mock-{name}.png").write_bytes(mcs.encode_png(w, h, rgb))
        print("wrote", out / f"mock-{name}.png")


if __name__ == "__main__":
    main()
