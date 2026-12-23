"""Both Cammys' chosen colour in their ending pictures (CAM-021).

usage: ending_colours.py OUT.png           preview every new colour (Pillow)

The pictures keep EXP-0083's approved tiles. Her clothes use palette entries of
their own there, so ``build`` appends to ``ENDING.Z`` a list of those entries
per look, their words for each new colour, and ``stub``. The pack loader's
literal in ``0.BIN`` then calls ``stub``: it runs the loader (through EXP-0070's
classic stub), which writes the pack's palettes to the colour shadow at
``0x06053C0C`` before the fade-in, and writes the chosen colour's words over them.

An entry is hers when most of its pixels lie where Regular's picture is a
blue and Classic's differs (Bison's picture is shared, so none of his are);
above ``COLLAR`` it is beret, below it suit. A new shade keeps the entry's
place between the darkest and brightest of that part, taken along the colour's
five shades. Panel 1 is lit blue by the
lightning, so its shades are mixed with ``LIT`` as EXP-0070 tinted its own.
"""

import colorsys
import struct
import sys
from collections import Counter
from functools import cache
from importlib import import_module

fc = import_module("research.experiments.EXP-0086.fight_colours")
pc = import_module("research.experiments.EXP-0086.portrait_colours")
ending = import_module("research.experiments.EXP-0054.ending")
four = import_module("research.experiments.EXP-0083.four")
cue, Assembler = fc.cue, fc.Assembler

SHADOW = 0x06053C0C
COLUMNS = 12 * 16
COLLAR = (48, 0, 50, 48)  # first suit row per panel
LIT, LIT_SHARE = (8, 12, 22), 0.25


def channels(word: int) -> tuple[int, ...]:
    return tuple(word >> shift & 31 for shift in (0, 5, 10))


def is_blue(word: int) -> bool:
    hue, saturation, _ = colorsys.rgb_to_hsv(*(c / 31 for c in channels(word)))
    return 185 < hue * 360 < 222 and saturation > 0.3


def raster(panel) -> list[tuple[int, int, int]]:
    """(bank, entry, word) of each pixel, row by row."""
    palettes, choice, indices = panel
    out = []
    for y in range(7 * 16):
        for x in range(COLUMNS):
            tile = y // 16 * 12 + x // 16
            bank, entry = choice[tile], indices[tile][y % 16 * 16 + x % 16]
            out.append((bank, entry, palettes[bank][entry - 1]))
    return out


@cache
def entries(classic: bool) -> list[tuple[int, int, int, bool, int]]:
    """(panel, bank, entry, is beret, word) of her clothes in one look."""
    out = []
    pairs = zip(four.panels(), four.panels(classic=True), strict=True)
    for number, (regular, green) in enumerate(pairs):
        plain, other = raster(regular), raster(green)
        clothes, beret, total = Counter(), Counter(), Counter()
        words = {}
        for i, (a, b) in enumerate(zip(plain, other, strict=True)):
            bank, entry, word = b if classic else a
            total[bank, entry] += 1
            words[bank, entry] = word
            both = zip(channels(a[2]), channels(b[2]), strict=True)
            gap = sum(abs(p - q) for p, q in both)
            if is_blue(a[2]) and gap > 3:
                clothes[bank, entry] += 1
                beret[bank, entry] += i // COLUMNS < COLLAR[number]
        for key, count in sorted(clothes.items()):
            if 2 * count > total[key]:
                out.append((number, *key, 2 * beret[key] > count, words[key]))
    return out


def shade(at: float, ramp: tuple[int, ...], panel: int) -> int:
    """The colour AT 0-1 along RAMP (bright first)."""
    at *= len(ramp) - 1
    low = min(int(at), len(ramp) - 2)
    steps = [channels(w) for w in reversed(ramp)]
    ends = zip(steps[low], steps[low + 1], strict=True)
    mixed = [a + (b - a) * (at - low) for a, b in ends]
    if panel == 0:
        mixed = [
            c * (1 - LIT_SHARE) + b * LIT_SHARE for c, b in zip(mixed, LIT, strict=True)
        ]
    return 0x8000 | sum(
        round(c) << shift for c, shift in zip(mixed, (0, 5, 10), strict=True)
    )


def recoloured(classic: bool, choice: int) -> dict[tuple[int, int, int], int]:
    suit = (fc.CLASSIC if classic else fc.REGULAR)[choice][:5]
    beret = fc.berets(choice) if classic else suit
    found = entries(classic)
    levels: dict[tuple[int, bool], list[int]] = {}
    for panel, _bank, _entry, hat, word in found:
        levels.setdefault((panel, hat), []).append(sum(channels(word)))
    out = {}
    for panel, bank, entry, hat, word in found:
        low, high = min(levels[panel, hat]), max(levels[panel, hat])
        at = (sum(channels(word)) - low) / max(high - low, 1)
        out[panel, bank, entry] = shade(at, beret if hat else suit, panel)
    return out


def stub(origin: int, loader: int) -> bytes:
    """r4 = ending ID, r14 = game state (+0x78 the human's slot)."""
    a = Assembler(origin)
    a.push_pr()
    cue.push(a, 14)
    cue.push(a, 4)
    a.mov_l_label("loader", 3)
    a.jsr(3)
    a.nop()
    cue.pop(a, 0)
    a.op(0x8800 | pc.face.CAMMY_ID)
    a.branch("bf", "out")
    a.mov_imm(0x78, 0)
    a.op(0x0EEE)  # mov.l @(r0,r14),r14
    a.mov_w_label("shown", 0)  # the colour paint showed in the last fight
    a.op(0x06EC)  # mov.b @(r0,r14),r6
    a.mov_w_label("mark", 0)
    a.op(0x07EC)  # mov.b @(r0,r14),r7
    a.tst(7, 7)
    a.branch("bt", "row")
    a.add_imm(6, 6)
    a.label("row")
    a.shll(6)
    a.shll(6)
    a.shll(6)
    a.mov_l_label("table", 1)
    a.add(6, 1)
    a.mov_l_load(1, 4)  # entries, 0 for a stock picture
    a.tst(4, 4)
    a.branch("bt", "out")
    a.op(0x5511)  # mov.l @(4,r1),r5    words
    a.mov_l_label("shadow", 6)
    a.label("next")
    a.op(0x6045)  # mov.w @r4+,r0
    a.tst(0, 0)
    a.branch("bt", "out")
    a.op(0x6255)  # mov.w @r5+,r2
    a.branch("bra", "next")
    a.op(0x0625)  # mov.w r2,@(r0,r6)
    a.label("out")
    cue.pop(a, 14)
    a.pop_pr()
    a.rts()
    a.nop()
    a.label("mark")
    a.word(fc.MARK)
    a.label("shown")
    a.word(fc.CHOICE)
    a.align4()
    for name, value in (
        ("loader", loader),
        ("shadow", SHADOW),
        ("table", "rows"),
    ):
        a.label(name)
        a.long(value)
    a.label("rows")
    places = {}
    for classic in (False, True):
        places[classic] = [
            32 * ending.FREE_BANKS[panel * (len(ending.FREE_BANKS) // 4) + bank]
            + 2 * entry
            for panel, bank, entry, *_ in entries(classic)
        ]
    for n in range(12):
        stock = n in (0, 1, 6)
        a.long(0 if stock else f"places{n > 5:d}")
        a.long(0 if stock else f"words{n}")
    for classic, offsets in places.items():
        a.label(f"places{classic:d}")
        a.data(struct.pack(f">{len(offsets) + 1}H", *offsets, 0))
    for n in range(12):
        if n not in (0, 1, 6):
            a.label(f"words{n}")
            words = recoloured(n > 5, n % 6).values()
            a.data(struct.pack(f">{len(words)}H", *words))
    code: bytes = a.assemble()
    return code


def build(files: dict[str, bytes]) -> dict[str, bytes]:
    """0.BIN and ENDING.Z of a build with both looks' four panels."""
    program, data = bytearray(files["0.BIN"]), bytearray(files["ENDING.Z"])
    at = ending.LOADER_LITERAL - pc.PROGRAM_BASE
    old = int.from_bytes(program[at : at + 4], "big")
    offset = old - ending.ENDING_BASE
    if data[offset : offset + len(ending.CLASSIC_STUB)] != ending.CLASSIC_STUB:
        raise ValueError("the ending loader is not classic's stub")
    data += bytes(-len(data) % 4)
    origin = ending.ENDING_BASE + len(data)
    data += stub(origin, old)
    program[at : at + 4] = origin.to_bytes(4, "big")
    return {"0.BIN": bytes(program), "ENDING.Z": bytes(data)}


def main() -> None:
    from PIL import Image

    looks = [(c, n) for c in (False, True) for n in range(6)]
    sheet = Image.new("RGB", (3 * COLUMNS * 2, 112 * 6))
    for classic, choice in looks:
        new = {} if choice < 2 - classic else recoloured(classic, choice)
        for column, number in enumerate((0, 2, 3)):
            pixels = [
                tuple(c * 255 // 31 for c in channels(new.get((number, b, e), w)))
                for b, e, w in raster(four.panels(classic)[number])
            ]
            image = Image.new("RGB", (COLUMNS, 112))
            image.putdata(pixels)
            sheet.paste(image, ((column + 3 * classic) * COLUMNS, choice * 112))
        print(classic, choice, len(new))
    sheet.save(sys.argv[1])


if __name__ == "__main__":
    main()
