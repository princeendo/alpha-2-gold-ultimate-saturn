"""Draw "ULTIMATE" in the stone of the loading screen (ULT-002).

usage: uv run --no-project --with pillow python relief.py FILES OUT.png

FILES has the stock NOWLOAD.DOT, .MAP and .COL. Writes loading.json, the shapes that
loading.py builds from (no pixel of the disc is in it), and a picture: stock and new.
"""

import json
import struct
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0123"))
import badge
import loading

# fmt: off
UNDER = [
    (178, 172), (178, 158), (196, 145), (212, 141), (212, 134), (222, 131),
    (244, 131), (244, 149), (224, 161), (208, 168), (197, 178), (182, 178),
]
# fmt: on
WORD = (17, 0.34, 0.14, 0.2, 168, 169)  # as badge.VARIANTS
BARS, END_OF_2 = range(151, 163), 200
SIZE = (352, 224)
SIDES = ((1, 0), (-1, 0), (0, 1), (0, -1))


def picture(files: dict[str, bytes], colours: bytes) -> Image.Image:
    palette = [badge.rgb(word) for word in struct.unpack(">32H", colours)]
    names = struct.unpack(">2048I", files[loading.NAMES])
    out = Image.new("RGB", SIZE)
    for at, name in enumerate(names):
        for i, number in enumerate(loading.cell(files[loading.DOTS], name)):
            place = at % loading.WIDTH * 8 + i % 8, at // loading.WIDTH * 8 + i // 8
            if place[0] < SIZE[0] and place[1] < SIZE[1]:
                out.putpixel(place, palette[number + (name >> 12 & 16)])
    return out


def under() -> dict[tuple[int, int], str]:
    mask = Image.new("1", SIZE)
    ImageDraw.Draw(mask).polygon(UNDER, fill=1)
    return {
        (x, y): "B" if y in BARS and x <= END_OF_2 else "M"
        for y in range(SIZE[1])
        for x in range(SIZE[0])
        if mask.getpixel((x, y))
    }


def word() -> dict[tuple[int, int], str]:
    badge.VARIANTS["relief"] = WORD
    cells = badge.badge("ULTIMATE", "relief")
    body = {(int(x), int(y)) for (x, y), n in cells.items() if n != badge.PURPLE}
    # Without the badge's outline, which would close the gaps at this size.
    ink = {(x, y) for x, y in body if all((x + a, y + b) in body for a, b in SIDES)}
    out = {(x + a, y + b): "c" for x, y in ink for a, b in SIDES}
    out |= {(x + a, y + b): "d" for x, y in ink for a, b in ((1, 1), (2, 1), (2, 2))}
    for x, y in ink:
        out[x, y] = "a" if (x - 1, y) in ink and (x, y - 1) in ink else "1"
    return out


def main() -> None:
    folder = Path(sys.argv[1])
    parts = {"under": under(), "word": word()}
    places = [place for part in parts.values() for place in part]
    left, right = min(x for x, _ in places), max(x for x, _ in places)
    top, bottom = min(y for _, y in places), max(y for _, y in places)
    data: dict[str, object] = {"left": left, "top": top}
    for name, part in parts.items():
        data[name] = [
            "".join(part.get((x, y), ".") for x in range(left, right + 1))
            for y in range(top, bottom + 1)
        ]
    target = Path(__file__).with_name("loading.json")
    target.write_text(json.dumps(data, indent=1) + "\n")

    files = {n: (folder / n).read_bytes() for n in (loading.DOTS, loading.NAMES)}
    colours = (folder / "NOWLOAD.COL").read_bytes()
    both = Image.new("RGB", (SIZE[0] * 2, SIZE[1]))
    both.paste(picture(files, colours), (0, 0))
    both.paste(picture(loading.build(files), colours), (SIZE[0], 0))
    both.save(sys.argv[2])


if __name__ == "__main__":
    main()
