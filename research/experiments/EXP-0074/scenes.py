"""Draw ending scenes from disc data alone (EXP-0074: Dan; EXP-0075: Ken).

usage: scenes.py DISC-FILES-DIR OUT-DIR [STILLS-DIR INDEX-CSV]

Reads 0.BIN, ENDING.Z and the ending's pack. Checks that the instruction
words and literals of each scene routine still say what ENDINGS says,
decodes the picture object table (0x0607D674, 85 entries) to
OUT-DIR/objects.csv, and writes each scene's screen (352x224, no text) to
OUT-DIR/<ID>-<name>-scene<N>.png. With STILLS-DIR and INDEX-CSV (EXP-0072)
it compares the picture window with the scene's captured still, pixel for
pixel.

Model (read from the code; 784 measured in EXP-0074):
  NBG0  page 4, 16x16 characters, priority 3
  NBG1  pages 2 and 3 side by side, priority 2
  NBG2  pages 0 and 1 side by side, 8x8 cells, priority 4 (frame and box)
  sprites of colour word 4xxx or 5xxx: priority 3, above NBG0
  where no layer draws, the back screen shows (black in the captures)
  a layer shows plane row (784 - y scroll + screen row), column (x scroll +
  screen column); a picture object's origin is (X - 16, 240 - Y)
  (0.BIN 0x0601391C; the handlers store y as 0x100 - Y).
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
HEIGHT, WIDTH, Y_BASE = 224, 352, 784

# Per ending: facts = (address in ENDING.Z, the bytes there, what they say);
# scenes = what the routine has set when each scene shows. "objects" are
# numbers in the type-63 table; "sprites" are (x, Y, record, colour word) of
# objects whose own handler places them.
ENDINGS = {
    0x0C: {
        "name": "Dan",
        "facts": [
            (0x0606A0C6, "E210", "init: r2 = 0x10"),
            (0x0606A1AC, "00900100", "init: NBG2 scroll +0x90 = r2, +0x92 = 0x100"),
            (0x0606A0D6, "4228", "init: r2 <<= 16, NBG0 x scroll long = 0x00100000"),
            (0x0606A1C4, "03000000", "init: NBG0 y scroll long (+0x74)"),
            (0x0606A0E6, "E30F", "init: +0x20 (layers on) = 15"),
            (0x0606A10E, "E005", "init: object 5"),
            (0x0606A122, "E006", "init: object 6"),
            (0x0606A136, "E007", "init: object 7"),
            (0x0606A14A, "E008", "init: object 8"),
            (0x0606A2FC, "0601BE86", "scenes 2 and 3: free all objects"),
            (0x0606A300, "0200000006053A34", "scene 2: 0x02000000 to +0x74"),
            (0x0606A27A, "E300", "scene 3: r3 = 0 for +0x92"),
            (0x0606A324, "0010000001000000", "scene 3: NBG0 x and y longs"),
            (0x0606A2A8, "E009", "scene 3: object 9"),
            (0x0606A356, "EB16", "scene 3: 22 palette banks"),
            (0x0606A360, "E502", "scene 3: bank group 2 (0x20 + n)"),
            (0x0606A3A8, "0607A194", "scene 3: palette source"),
        ],
        "scenes": [
            {"nbg0": (0x10, 0x300), "nbg2": (0x10, 0x100), "objects": (5, 6, 7, 8)},
            {"nbg0": (0x10, 0x200), "nbg2": (0x10, 0x100)},
            {
                "nbg0": (0x10, 0x100),
                "nbg2": (0x10, 0),
                "objects": (9,),
                "load": (0x0607A194, 0x20, 22),
            },
        ],
        "stills": (1, 2, 3),
    },
    0x01: {
        "name": "Ken",
        "facts": [
            (0x060665BE, "E310", "init: r3 = 0x10 to +0x90"),
            (0x0606668C, "0100", "init: +0x92"),
            (0x060666A0, "0010000003000000", "init: NBG0 and NBG1 x, y longs"),
            (0x060665DA, "E070", "init: r5 to +0x70"),
            (0x060665E4, "700C", "init: +0x80 next"),
            (0x06066604, "E00A", "init: object 10"),
            (0x060667EC, "0601BE86", "scenes 2 and 3: free all objects"),
            (0x060666F6, "E200", "scene 2: r2 = 0 to +0x92"),
            (0x060667F4, "0020000002000000", "scene 2: NBG0 x, y longs"),
            (0x0606672C, "E00B", "scene 2: object 11"),
            (0x06066818, "0010000001000000", "scene 3: NBG0 x, y longs"),
            (0x06066798, "D317", "scene 3: r3 = 0x02000000 (0x060667F8), to +0x84"),
            (0x060667BE, "E024", "scene 3: object type 36"),
            (0x0606683A, "E048", "scene 4: byte 0xFF to the type-36 object +72"),
            (0x0606695C, "0601BE86", "scenes 5 and 6: free all objects"),
            (0x0606689E, "E500", "scene 5: 0 to +0x70, +0x74, +0x80, +0x84"),
            (0x06066968, "0210000002F00000", "scene 6: NBG0 x, y longs"),
            (0x0606EB0C, "902D", "type 36: colour word 0x4000 (0x0606EB6A)"),
            (0x0606EB6A, "400000C0", "type 36: colour word; x 0xC0"),
            (0x0606EB2C, "70D0", "type 36: y = x - 48"),
            (0x0606EB74, "0607D338", "type 36: first animation pointer"),
            (0x0606EB7C, "0607D33C", "type 36: animation once +72 is set"),
            (0x0607D338, "0607C6B80607C6C4", "the two animations"),
            (0x0607C6B8, "0FFF80000114", "rests on record 0114"),
            (0x0607C6C4, "0FFF80000178", "rests on record 0178"),
        ],
        "scenes": [
            {
                "nbg0": (0x10, 0x300),
                "nbg1": (0x10, 0x300),
                "nbg2": (0x10, 0x100),
                "objects": (10,),
            },
            {
                "nbg0": (0x20, 0x200),
                "nbg1": (0x10, 0x300),
                "nbg2": (0x10, 0),
                "objects": (11,),
            },
            {
                "nbg0": (0x10, 0x100),
                "nbg1": (0x10, 0x200),
                "nbg2": (0x10, 0),
                "sprites": ((0xC0, 0x70, 0x0114, 0x4000),),
            },
            {
                "nbg0": (0x10, 0x100),
                "nbg1": (0x10, 0x200),
                "nbg2": (0x10, 0),
                "sprites": ((0xC0, 0x70, 0x0178, 0x4000),),
            },
            {"nbg2": (0x10, 0)},
            {"nbg0": (0x210, 0x2F0), "nbg2": (0x10, 0)},
        ],
        "stills": (1, 2, 3, 4, None, 5),
    },
}
HANDLER = [
    (0x0606D62C, "0607D674", "object handler: table"),
    (0x0606D630, "0607DA70", "object handler: animations"),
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


def compose(
    pack: decode.Pack, data: bytes, block: int, table: list[dict], scene: dict
) -> tuple:
    """(RGB screen, picture window as left, top, width, height)."""
    palette = pack.palette.copy()
    if "load" in scene:
        source, bank, count = scene["load"]
        palette[bank * 16 : (bank + count) * 16] = words(data, source, count * 16)
    screen = layer(np.hstack([pack.plane(2), pack.plane(3)]), scene.get("nbg1", (0, 0)))
    over = layer(pack.plane(4), scene.get("nbg0", (0, 0)))
    screen = np.where(over, over, screen)
    sprites = list(scene.get("sprites", ()))
    for n in scene.get("objects", ()):
        assert table[n]["layer"] == 0, "an object that follows a layer"
        # The frame an animation rests on.
        sprites.append(
            (
                table[n]["x"],
                table[n]["y"],
                table[n]["frames"][-1][2],
                table[n]["colour"],
            )
        )
    for x, y, record, colour in sprites:
        if record == 0xFFFF:
            continue
        tiles = decode.record(data, block + record)
        sprite, x0, y0 = decode.draw(
            pack, tiles, decode.placement(data, block + record, len(tiles))
        )
        bank = (colour + 0x600 & 0x7FF) // 16 - decode.SPRITE_BANK
        sprite = np.where(sprite, sprite + bank * 16, 0)
        left, top = x - 16 + x0, 240 - y + y0
        row, col = max(top, 0), max(left, 0)
        part = sprite[row - top : HEIGHT - top, col - left : WIDTH - left]
        box = screen[row : row + part.shape[0], col : col + part.shape[1]]
        box[:] = np.where(part, part, box)
    frame = layer(np.hstack([pack.plane(0, 8), pack.plane(1, 8)]), scene["nbg2"])
    hole = np.argwhere(frame == 0)
    (top, left), (bottom, right) = hole.min(0), hole.max(0) + 1
    assert len(hole) == (bottom - top) * (right - left), "window not one rectangle"
    screen = np.where(frame, frame, screen)
    colour = palette[screen & 0x7FF]
    rgb = np.stack([(colour >> (5 * k) & 31) << 3 for k in range(3)], -1)
    rgb[screen == 0] = 0  # nothing drawn: the back screen, black in the captures
    window = (int(left), int(top), int(right - left), int(bottom - top))
    return rgb.astype(np.uint8), window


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
    disc, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    data = (disc / "ENDING.Z").read_bytes()
    program = (disc / "0.BIN").read_bytes()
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
    stills = {}
    if len(sys.argv) > 4:
        with open(sys.argv[4], newline="") as stream:
            stills = {r["file"]: r for r in csv.DictReader(stream)}
    for fighter, ending in ENDINGS.items():
        for at, expected, meaning in [*HANDLER, *ending["facts"]]:
            found = data[at - Z : at - Z + len(expected) // 2].hex().upper()
            assert found == expected, f"{at:08X}: {found}, not {expected} ({meaning})"
        at = PRIORITIES - decode.PROGRAM_BASE + 4 * fighter
        assert program[at : at + 4] == bytes([3, 2, 4, 7]), program[at : at + 4].hex()
        at = decode.LAYOUTS - decode.PROGRAM_BASE + 4 * fighter
        (block,) = struct.unpack(">I", program[at : at + 4])
        pack = decode.Pack(disc, fighter)
        tag = f"{fighter:02X}-{ending['name']}"
        for n, scene in enumerate(ending["scenes"]):
            rgb, window = compose(pack, data, block, table, scene)
            Image.fromarray(rgb).save(out / f"{tag}-scene{n + 1}.png")
            line = f"{tag} scene {n + 1} window {window}"
            name = f"{tag}-{ending['stills'][n] or 0:02}.png"
            if name in stills:
                row = stills[name]
                # The captured frame has 8 blank lines above the screen's 224.
                crop = tuple(int(row[k]) for k in ("left", "top", "width", "height"))
                assert (window[0], window[1] + 8, *window[2:]) == crop, (window, crop)
                still = np.asarray(Image.open(Path(sys.argv[3]) / name).convert("RGB"))
                left, top, wide, high = window
                same = (rgb[top : top + high, left : left + wide] == still).all(-1)
                line += f" {name} equal {same.sum()} of {same.size}"
                line += f" ({100 * same.mean():.1f}%)"
            print(line)


if __name__ == "__main__":
    main()
