"""Mock up classic Cammy's select-screen colours (CAM-018, EXP-0056).

usage: mock_colours.py RUN-DIR

RUN-DIR holds ``cammy-p2.mc0`` (the Arcade roster, P1 on Cammy). Saves
``mock-stock.png`` and ``mock-classic.png`` from the same frame:

- Portrait (in the emulator): run 0 of Cammy's record (the beret and the
  hair above it) moves to field ``0x1C`` (bank ``0x7C``), filled with a copy
  of bank ``0x63`` whose 9-15 are R2; the sweater (bank ``0x62`` 10-15) and
  the collar (bank ``0x63`` 9-15) take SUIT greens.
- Small sprite: bank ``0x60`` 8-12 take SUIT in the emulator; its beret
  (indices 8-12 in its 17 beret cells, by record cell number, EXP-0056) is painted R2 on
  the screenshot where those pixels are visible, as the type-6 records and
  bank ``0x7E`` will draw it.

Shades: SUIT and R2 (EXP-0049 ``mockup.py``) are five colours. A stock set
of n shades, ordered by brightness, maps onto the ramp by linear
interpolation; the sprite's five map one to one.
"""

import struct
import sys
from importlib import import_module
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "EXP-0028"))
sys.path.insert(0, str(HERE / "EXP-0025"))
import pads  # noqa: E402
import render_vdp1  # noqa: E402

mockup = import_module("research.experiments.EXP-0049.mockup")
SHADOWS = (0x53C0C, 0x54C0C)
UPLOAD = 0x53C07
RUN0_FIELD = 0x0607B318 + 2
# Her beret's cells by record cell number: each frame's top row (EXP-0056).
BERET_CELLS = {
    0x19CF,
    0x19D0,
    0x19E4,
    0x19E5,
    0x19F9,
    0x19FA,
    0x1A0D,
    0x1A0E,
    0x1A0F,
    0x1A24,
    0x1A25,
    0x1A26,
    0x1A3C,
    0x1A3D,
    0x1A46,
    0x1A47,
    0x1A4F,
}
BUILDER = 0x0601193C  # 0.BIN object builder entry; R4 = the record
SCREEN_DY = 8  # VDP1 y + 8 = screenshot y (all 2,227 sprite pixels match)
SUIT, R2 = mockup.SUIT, mockup.R2  # brightest first


def rgb(word: int) -> tuple[int, int, int]:
    return word & 31, word >> 5 & 31, word >> 10 & 31


def word(r: float, g: float, b: float) -> int:
    return 0x8000 | round(b) << 10 | round(g) << 5 | round(r)


def ramp_map(stock: list[int], ramp: tuple[int, ...]) -> list[int]:
    """Map stock shades onto RAMP (brightest first) by brightness rank."""
    dark_first = [rgb(w) for w in reversed(ramp)]
    order = sorted(range(len(stock)), key=lambda i: sum(rgb(stock[i])))
    out = list(stock)
    for rank, i in enumerate(order):
        t = rank / (len(stock) - 1) * (len(dark_first) - 1) if len(stock) > 1 else 0
        lo = min(int(t), len(dark_first) - 2)
        f = t - lo
        a, b = dark_first[lo], dark_first[lo + 1]
        out[i] = word(*(a[c] + (b[c] - a[c]) * f for c in range(3)))
    return out


def bank(agent, n: int) -> list[int]:
    return list(struct.unpack(">16H", agent.read("workramh", SHADOWS[0] + n * 32, 32)))


def put(agent, n: int, words: list[int]) -> None:
    data = struct.pack(">16H", *words)
    for offset in SHADOWS:
        agent.write("workramh", offset + n * 32, data)


def cell_numbers(agent, record: int) -> list[int]:
    """Cell numbers of a type-4 record, in draw order (header at record - 2)."""
    count = struct.unpack(">H", agent.bus_read(record - 2, 2))[0]
    raw = agent.bus_read(record + 6, 4 * count)
    numbers, offset = [], 0
    while len(numbers) < count:
        first, extra = struct.unpack_from(">HH", raw, offset)
        offset += 4
        numbers += range(first, first + extra + 1)
    return numbers


def to8(word: int) -> tuple[int, int, int]:
    return tuple(c << 3 for c in rgb(word))


def main() -> None:
    run = Path(sys.argv[1]).resolve()
    pad = pads.Pad(run)
    agent = pad.agent
    agent.run()
    agent.command(f"loadstate {run / 'cammy-p2.mc0'}", "pause")
    pad.advance(7)
    agent.screenshot(run / "mock-stock.png")

    b60, b62, b63 = bank(agent, 0x60), bank(agent, 0x62), bank(agent, 0x63)
    sprite = b60[:8] + list(SUIT) + b60[13:]
    sprite_beret = b60[:8] + list(R2) + b60[13:]
    sweater = b62[:10] + ramp_map(b62[10:16], SUIT)
    collar = b63[:9] + ramp_map(b63[9:16], SUIT)
    beret = b63[:9] + ramp_map(b63[9:16], R2)
    for name, words in (
        ("sprite", sprite),
        ("sprite beret", sprite_beret),
        ("sweater", sweater),
        ("collar", collar),
        ("beret", beret),
    ):
        print(f"{name:12} " + " ".join(f"{w:04X}" for w in words))

    agent.bus_write(RUN0_FIELD, (0x1C).to_bytes(2, "big"))
    for n, words in ((0x60, sprite), (0x62, sweater), (0x63, collar), (0x7C, beret)):
        put(agent, n, words)
    agent.write("workramh", UPLOAD, b"\x01")
    pad.advance(5)
    agent.command("bpmode log", f"bp pc {BUILDER:08X}-{BUILDER:08X}")
    record, previous = None, -1
    while record != previous:  # same frame built twice: the screen shows it next
        previous = record
        agent.clear_events()
        pad.advance(1)
        record = next(
            r
            for r in (
                int(dict(i.split("=", 1) for i in e.split() if "=" in i)["R4"], 16)
                for e in agent.events()
            )
            if 0x0607C000 <= r < 0x0607D100
        )
    numbers = cell_numbers(agent, record)
    vram = agent.read("vdp1vram", 0, 0x80000)
    pad.advance(1)  # VDP1 shows the list one frame later
    path = run / "mock-classic-raw.png"
    agent.screenshot(path)
    found = [c for c in render_vdp1.commands(vram) if (c[4] & 0x7F0) == 0x600]
    beret = [c for c, n in zip(found, numbers, strict=True) if n in BERET_CELLS]
    image = Image.open(path).convert("RGB")
    painted = 0
    for addr, src, _, _, _, _, x, y in beret:
        flip = struct.unpack_from(">H", vram, addr)[0] & 0x10  # horizontal flip
        for py in range(16):
            for px in range(16):
                sx = 15 - px if flip else px
                byte = vram[src + py * 8 + sx // 2]
                p = byte >> 4 if sx % 2 == 0 else byte & 15
                X, Y = x + px, y + py + SCREEN_DY
                if 8 <= p <= 12 and 0 <= X < image.width and 0 <= Y < image.height:
                    seen = image.getpixel((X, Y))
                    want = to8(sprite[p])
                    if max(abs(seen[c] - want[c]) for c in range(3)) <= 8:
                        image.putpixel((X, Y), to8(sprite_beret[p]))
                        painted += 1
    image.save(run / "mock-classic.png")
    print("sprite beret pixels painted", painted)


if __name__ == "__main__":
    main()
