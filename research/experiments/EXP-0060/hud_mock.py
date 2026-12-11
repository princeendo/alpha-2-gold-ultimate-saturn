"""Offline mock-ups of classic Cammy's HUD face beret (CAM-020).

usage: hud_mock.py RUN-DIR OUT.png

RUN-DIR holds ``vdp1vram.bin``, ``workramh.bin`` and ``hud.png`` from the
classic ``fight1-active.mc0`` (EXP-0055). The P1 face is the 48x33 4bpp
sprite at VDP1 ``0x42F68`` in bank ``0x70`` (COLR ``0x1700``); its beret is
the 8-C pixels of rows 2-11. Variants, drawn over the screenshot:

- stock: the face as the game draws it (checks the placement);
- A (split): rows 0-11 take 8-C from bank ``0x51`` (R2), the rest bank ``0x70``;
- B (repaint): beret pixels 8-A become index D (``0x815E``, the gauntlet
  red) and B-C index 7 (``0x808A``), all from bank ``0x70``.
"""

import sys
from pathlib import Path

from PIL import Image

SRC, W, H, BERET_ROWS = 0x42F68, 48, 33, 12
SHADOW = 0x53C0C


def rgb(word: int) -> tuple[int, int, int]:
    return tuple(((word >> s) & 31) * 255 // 31 for s in (0, 5, 10))


def bank(ram: bytes, number: int) -> list[int]:
    at = SHADOW + number * 32
    return [int.from_bytes(ram[at + 2 * i : at + 2 * i + 2], "big") for i in range(16)]


def main() -> None:
    run, out = Path(sys.argv[1]), Path(sys.argv[2])
    vram = (run / "vdp1vram.bin").read_bytes()
    ram = (run / "workramh.bin").read_bytes()
    base, red = bank(ram, 0x70), bank(ram, 0x51)
    shot = Image.open(run / "hud.png").convert("RGB")

    def pixel(x: int, y: int) -> int:
        byte = vram[SRC + y * W // 2 + x // 2]
        return byte >> 4 if x % 2 == 0 else byte & 15

    def colour(variant: str, x: int, y: int, p: int) -> int:
        beret = y < BERET_ROWS and 8 <= p <= 12
        if variant == "A" and beret:
            return red[p]
        if variant == "B" and beret:
            return base[13 if p <= 10 else 7]
        return base[p]

    # Placement: VDP1 (128, 0) lands at screenshot (x0, y0); found by matching stock.
    best = None
    for y0 in range(0, 16):
        for x0 in range(120, 160):
            miss = sum(
                sum(
                    map(
                        abs,
                        (
                            a - b
                            for a, b in zip(
                                shot.getpixel((x0 + x, y0 + y)),
                                rgb(base[p]),
                                strict=True,
                            )
                        ),
                    )
                )
                > 24
                for y in range(BERET_ROWS, H, 3)
                for x in range(0, W, 3)
                if (p := pixel(x, y))
            )
            if best is None or miss < best[0]:
                best = (miss, x0, y0)
    miss, x0, y0 = best
    print("placement", x0, y0, "mismatched samples", miss)
    tiles = []
    for variant in ("stock", "A", "B"):
        image = shot.copy()
        for y in range(H):
            for x in range(W):
                if p := pixel(x, y):
                    image.putpixel((x0 + x, y0 + y), rgb(colour(variant, x, y, p)))
        tiles.append(image.crop((x0 - 8, 0, x0 + W + 40, y0 + H + 10)))
    w, h = tiles[0].size
    sheet = Image.new("RGB", (3 * w * 6, h * 6), "white")
    for i, tile in enumerate(tiles):
        sheet.paste(tile.resize((w * 6, h * 6), Image.NEAREST), (i * w * 6, 0))
    sheet.save(out)


if __name__ == "__main__":
    main()
