"""Colour candidates for both Cammys on her idle frame (CAM-021).

usage: preview.py FILES-DIR ROM-DIR OUT.png

FILES-DIR holds the stock PL1E0.Z and PL1E_CHA.BIN. ROM-DIR is
local/references. Recoloured renders, not game captures: EXP-0049's frame
walker and its beret heuristic. Skin, outline and hair stay the Saturn's.
"""

import struct
import sys
import zipfile
from importlib import import_module
from pathlib import Path

from PIL import Image, ImageDraw

mock = import_module("research.experiments.EXP-0049.mockup")
SSF2 = ("ssf2/ssf2.zip", "ssfe.04", 0x15B8E, 0x22, 8)
ALPHA3 = ("arcade/sfa3.zip", "sz3.09c", 0x30814, 0xA0, 6)
LAYOUT = mock.POSES["idle"]


def palettes(roms: Path, source: tuple) -> list[tuple[int, ...]]:
    archive, member, start, stride, count = source
    data = bytearray(zipfile.ZipFile(roms / archive).read(member))
    data[0::2], data[1::2] = data[1::2], data[0::2]
    return [struct.unpack_from(">16H", data, start + i * stride) for i in range(count)]


def saturn(word: int) -> int:
    r, g, b = mock.cps_levels(word)
    return 0x8000 | b << 10 | g << 5 | r


def classic(stock: list[int], cps: tuple[int, ...]) -> tuple[list[int], tuple]:
    """Suit words 7-11 (dark first) on 8-C; word 12 colours beret and gloves."""
    suit = [saturn(w) for w in reversed(cps[7:12])]
    ramp = mock._ramp(mock.cps_levels(cps[12]))
    return stock[:8] + suit + [saturn(cps[12])] + stock[14:], ramp


def regular(stock: list[int], cps: tuple[int, ...]) -> list[int]:
    """Alpha 3 shares the Saturn's order, one index lower: suit 7-11, gloves 12."""
    return stock[:8] + [saturn(w) for w in cps[7:13]] + stock[14:]


def main() -> None:
    files, roms, out = (Path(a) for a in sys.argv[1:4])
    z, _cha, tiles, frames = mock.sc.load(files)
    body = list(mock.pal.words(z[mock.BODY_OFFSET : mock.BODY_OFFSET + 32]))
    kick = list(mock.pal.words(z[0x5C8C : 0x5C8C + 32]))
    now = body[:8] + list(mock.G2) + body[13:]
    looks = [("Regular now: punch", body, None), ("Regular now: kick", kick, None)]
    looks += [
        (f"Alpha 3 #{i + 1}", regular(body, p), None)
        for i, p in enumerate(palettes(roms, ALPHA3))
    ]
    looks += [("Classic now", now, mock.R2)]
    looks += [
        (f"SSF2 #{i + 1}", *classic(body, p))
        for i, p in enumerate(palettes(roms, SSF2))
    ]
    frame = next(f for f in frames if f[0] == LAYOUT)
    pix, _ = mock.sc.frame_pixels(z, tiles, frame)
    beret = mock.sc.beret(pix)
    left, top = min(x for x, _ in pix), min(y for _, y in pix)
    w = max(x for x, _ in pix) - left + 1
    h = max(y for _, y in pix) - top + 1
    scale, pad, cols = 2, 14, 9
    cw, ch = w * scale + pad, h * scale + 30
    rows = [looks[:8], looks[8:]]
    sheet = Image.new("RGB", (cw * cols, ch * len(rows)), (70, 74, 84))
    draw = ImageDraw.Draw(sheet)
    for r, row in enumerate(rows):
        for c, (name, bank, ramp) in enumerate(row):
            print(name, " ".join(f"{word:04X}" for word in bank))
            draw.text((c * cw + 6, r * ch + 6), name, fill=(255, 255, 255))
            words = bank + list(ramp or ())
            for (x, y), p in pix.items():
                colour = (
                    words[16 + p - 8]
                    if ramp and (x, y) in beret and p > 7
                    else words[p]
                )
                px = c * cw + pad // 2 + (x - left) * scale
                py = r * ch + 24 + (y - top) * scale
                draw.rectangle(
                    (px, py, px + scale - 1, py + scale - 1),
                    fill=mock.pal.rgb888(colour),
                )
    sheet.save(out)


if __name__ == "__main__":
    main()
