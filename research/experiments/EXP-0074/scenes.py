"""Draw Dan's three ending scenes from disc data alone (EXP-0074).

usage: scenes.py DISC-FILES-DIR OUT-DIR [STILLS-DIR INDEX-CSV]

Reads 0.BIN, ENDING.Z and ENDING0C.PAK. Checks that the instruction words
and literals of Dan's scene routine (0x0606A09C) still say what FACTS says,
decodes the picture object table (0x0607D674, 85 entries) to
OUT-DIR/objects.csv, and writes each scene's screen (352x224, no text) to
OUT-DIR/0C-Dan-0N.png. With STILLS-DIR and INDEX-CSV (EXP-0072) it compares
the picture window with the captured still, pixel for pixel.

Model (read from the code, constants measured in EXP-0074):
  NBG0  page 4, 16x16 characters, priority 3
  NBG1  pages 2 and 3 side by side, priority 2
  NBG2  pages 0 and 1 side by side, 8x8 cells, priority 4 (frame and box)
  sprites of colour word 5xxx: priority 3, above NBG0
  a layer shows plane row (784 - y scroll + screen row), column (x scroll +
  screen column); a picture object draws its record's tiles at
  (X - 32 + tile x, 256 - Y + tile y).
"""

import csv
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0073"))
import decode

Z = decode.ENDING_BASE
OBJECTS, ANIMATIONS, COUNT = 0x0607D674, 0x0607DA70, 85
PRIORITIES = 0x0604EAD0  # NBG0-NBG3 bytes per fighter ID (D-070)
DAN = 0x0C
HEIGHT, WIDTH, Y_BASE = 224, 352, 784

# Address in ENDING.Z, the bytes there, and what they say.
FACTS = [
    (0x0606A0C6, "E210", "init: r2 = 0x10"),
    (0x0606A1AC, "00900100", "init: NBG2 scroll shadow +0x90 = r2, +0x92 = 0x100"),
    (0x0606A0D6, "4228", "init: r2 <<= 16, NBG0 x scroll long = 0x00100000"),
    (0x0606A1C4, "03000000", "init: NBG0 y scroll long (+0x74)"),
    (0x0606A0E6, "E30F", "init: +0x20 (layers on) = 15"),
    (0x0606A10E, "E005", "init: object 5"),
    (0x0606A122, "E006", "init: object 6"),
    (0x0606A136, "E007", "init: object 7"),
    (0x0606A14A, "E008", "init: object 8"),
    (0x0606A300, "0200000006053A34", "scene 2: 0x02000000 to shadow +0x74"),
    (0x0606A27A, "E300", "scene 3: r3 = 0 for +0x92"),
    (0x0606A324, "0010000001000000", "scene 3: NBG0 x and y scroll longs"),
    (0x0606A2A8, "E009", "scene 3: object 9"),
    (0x0606A356, "EB16", "scene 3: 22 palette banks"),
    (0x0606A360, "E502", "scene 3: bank group 2 (0x20 + n)"),
    (0x0606A3A8, "0607A194", "scene 3: palette source"),
    (0x0606D62C, "0607D674", "object handler: table"),
    (0x0606D630, "0607DA70", "object handler: animations"),
]
# (NBG0 scroll, NBG2 scroll, objects alive, palette load) per scene, from FACTS.
SCENES = [
    ((0x10, 0x300), (0x10, 0x100), (5, 6, 7, 8), None),
    ((0x10, 0x200), (0x10, 0x100), (5, 6, 7, 8), None),
    ((0x10, 0x100), (0x10, 0x000), (5, 6, 7, 8, 9), (0x0607A194, 0x20, 22)),
]


def words(data: bytes, at: int, count: int) -> tuple[int, ...]:
    return struct.unpack(f">{count}H", data[at - Z : at - Z + 2 * count])


def animation(data: bytes, at: int) -> list[tuple[int, int, int]]:
    """(frames shown, flags, record offset) up to the frame flagged 0x8000."""
    out = []
    while len(out) < 64:
        out.append(words(data, at + 12 * len(out), 3))
        if out[-1][1] & 0x8000:
            break
    return out


def objects(data: bytes) -> list[dict]:
    """The picture object table: entry = x, y, animation, word 3, colour, word 5."""
    out = []
    for n in range(COUNT):
        x, y, anim, w3, colour, w5 = words(data, OBJECTS + 12 * n, 6)
        (start,) = struct.unpack(">I", data[ANIMATIONS + 4 * anim - Z :][:4])
        out.append(
            {
                "object": n,
                "x": decode.signed(x),
                "y": decode.signed(y),
                "animation": f"{start:08X}",
                "frames": animation(data, start),
                "layer": w3 >> 8,
                "list": w3 & 0xFF,
                "colour": colour,
                "word5": w5,
            }
        )
    return out


def layer(plane: np.ndarray, scroll: tuple[int, int]) -> np.ndarray:
    rows, cols = np.mgrid[0:HEIGHT, 0:WIDTH]
    high, wide = plane.shape
    return plane[(Y_BASE - scroll[1] + rows) % high, (scroll[0] + cols) % wide]


def compose(pack: decode.Pack, data: bytes, table: list[dict], scene: tuple) -> tuple:
    """(RGB screen, picture window as left, top, width, height)."""
    scroll0, scroll2, alive, load = scene
    palette = pack.palette.copy()
    if load:
        source, bank, count = load
        palette[bank * 16 : (bank + count) * 16] = words(data, source, count * 16)
    (block,) = struct.unpack(
        ">I",
        (DISC / "0.BIN").read_bytes()[decode.LAYOUTS - decode.PROGRAM_BASE + 4 * DAN :][
            :4
        ],
    )
    screen = layer(np.hstack([pack.plane(2), pack.plane(3)]), (0, 0))
    over = layer(pack.plane(4), scroll0)
    screen = np.where(over, over, screen)
    for n in alive:
        record = table[n]["frames"][-1][2]  # the frame an animation rests on
        if record == 0xFFFF:
            continue
        tiles = decode.record(data, block + record)
        sprite, x0, y0 = decode.draw(
            pack, tiles, decode.placement(data, block + record, len(tiles))
        )
        bank = (table[n]["colour"] + 0x600 & 0x7FF) // 16 - decode.SPRITE_BANK
        sprite = np.where(sprite, sprite + bank * 16, 0)
        left, top = table[n]["x"] - 32 + x0, 256 - table[n]["y"] + y0
        y, x = max(top, 0), max(left, 0)
        part = sprite[y - top : HEIGHT - top, x - left : WIDTH - left]
        box = screen[y : y + part.shape[0], x : x + part.shape[1]]
        box[:] = np.where(part, part, box)
    frame = layer(np.hstack([pack.plane(0, 8), pack.plane(1, 8)]), scroll2)
    hole = np.argwhere(frame == 0)
    (top, left), (bottom, right) = hole.min(0), hole.max(0) + 1
    assert len(hole) == (bottom - top) * (right - left), (
        "the window is not one rectangle"
    )
    screen = np.where(frame, frame, screen)
    colour = palette[screen & 0x7FF]
    rgb = np.stack([(colour >> (5 * k) & 31) << 3 for k in range(3)], -1).astype(
        np.uint8
    )
    return rgb, (int(left), int(top), int(right - left), int(bottom - top))


def check() -> None:
    """A synthetic table entry, animation and scrolled layer."""
    data = bytearray(0x18000)
    at = OBJECTS - Z
    data[at : at + 12] = struct.pack(">HHHHHH", 0xC0, 0xFFF0, 0, 0x0207, 0x5000, 0)
    data[ANIMATIONS - Z : ANIMATIONS - Z + 4] = struct.pack(">I", Z + 0x100)
    data[0x100:0x118] = struct.pack(
        ">6H6H", 2, 0, 0x30, 0, 0, 0, 9, 0x8000, 0xFFFF, 0, 0, 0
    )
    first = objects(bytes(data))[0]
    assert (first["x"], first["y"], first["layer"], first["list"]) == (0xC0, -16, 2, 7)
    assert first["frames"] == [(2, 0, 0x30), (9, 0x8000, 0xFFFF)], first["frames"]
    plane = np.arange(1024 * 1024).reshape(1024, 1024)
    assert layer(plane, (0x10, 0x300))[16, 80] == 32 * 1024 + 96


def main() -> None:
    check()
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    data = (DISC / "ENDING.Z").read_bytes()
    for at, expected, meaning in FACTS:
        found = data[at - Z : at - Z + len(expected) // 2].hex().upper()
        assert found == expected, f"{at:08X}: {found}, not {expected} ({meaning})"
    program = (DISC / "0.BIN").read_bytes()
    priorities = program[PRIORITIES - decode.PROGRAM_BASE + 4 * DAN :][:4]
    assert priorities == bytes([3, 2, 4, 7]), priorities.hex()
    table = objects(data)
    with (out / "objects.csv").open("w", newline="") as stream:
        sheet = csv.writer(stream)
        sheet.writerow(
            [
                "object",
                "x",
                "y",
                "layer",
                "list",
                "colour",
                "word5",
                "animation",
                "frames",
            ]
        )
        for row in table:
            frames = " ".join(f"{d}:{f:04X}:{r:04X}" for d, f, r in row["frames"])
            head = [row[k] for k in ("object", "x", "y", "layer", "list")]
            tail = [f"{row['colour']:04X}", f"{row['word5']:04X}", row["animation"]]
            sheet.writerow([*head, *tail, frames])
    print(len(table), "objects;", sum(len(r["frames"]) > 1 for r in table), "animated")
    pack = decode.Pack(DISC, DAN)
    stills = {}
    if len(sys.argv) > 4:
        with open(sys.argv[4], newline="") as stream:
            stills = {r["file"]: r for r in csv.DictReader(stream)}
    for n, scene in enumerate(SCENES, 1):
        name = f"0C-Dan-{n:02}.png"
        rgb, window = compose(pack, data, table, scene)
        Image.fromarray(rgb).save(out / name)
        line = f"{name} window {window}"
        if name in stills:
            row = stills[name]
            # The captured frame has 8 blank lines above the 224 of the screen.
            crop = tuple(int(row[k]) for k in ("left", "top", "width", "height"))
            assert (window[0], window[1] + 8, *window[2:]) == crop, (window, crop)
            still = np.asarray(Image.open(Path(sys.argv[3]) / name).convert("RGB"))
            left, top, wide, high = window
            same = (rgb[top : top + high, left : left + wide] == still).all(-1)
            line += f" equal {same.sum()} of {same.size} ({100 * same.mean():.1f}%)"
        print(line)


if __name__ == "__main__":
    DISC = Path(sys.argv[1])
    main()
