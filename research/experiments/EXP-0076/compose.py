"""Draw every ending still from disc art and the game's state (EXP-0076).

usage: compose.py DISC-FILES-DIR RAM-DIR STILLS-DIR INDEX-CSV OUT-DIR [ID...]

For each still of INDEX-CSV (EXP-0072), taken at frame F, reads high work RAM
saved by EXP-0074 trace.py (RAM-DIR/ram-<ID>-<frame>.bin) and draws the
screen from the ending's pack and layout records:

  frame F-2: VDP2 register shadow 0x060539C0 (layers on, maps, character and
    plane sizes, scrolls, priorities, colour offsets) and the 40 object slots
    at 0x0604FD84 (origin, layout record, colour word, flips, palette bytes,
    layer)
  frame F-1: palette buffer 0x06053C0C

Art comes only from the disc; positions and colours from RAM. Compares the
picture window with the still pixel for pixel and writes OUT-DIR/state.csv,
drawn/ and differ/ (unequal pixels magenta). Rules are those of EXP-0074 and
EXP-0075.
"""

import csv
import struct
import sys
from functools import cache
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0073"))
import decode

RAM = 0x06000000
SHADOW, CRAM = 0x539C0, 0x53C0C
SLOTS, SLOT, COUNT = 0x4FD84, 0x90, 40  # pool set up at 0.BIN 0x0601BBD2
FOLLOW = {1: 0x534B8, 2: 0x53538, 3: 0x535B8}  # 0x06046580[layer byte]
HEIGHT, WIDTH, Y_BASE = 224, 352, 784


@cache
def page(pack: decode.Pack, address: int, size: int) -> np.ndarray:
    """One 512x512 pattern page at a VDP2 VRAM address, as bank*16 + nibble."""
    out = np.zeros((512, 512), np.int32)
    side = 512 // size
    names = np.frombuffer(pack.vram, ">u2", 2 * side * side, address)
    for n in range(side * side):
        word0, cell = int(names[2 * n]), int(names[2 * n + 1]) & 0x7FFF
        if cell + 3 >= len(pack.cells):
            continue
        if size == 8:
            char = pack.cells[cell].astype(np.int32)
        else:
            c = pack.cells[cell : cell + 4]
            char = np.block([[c[0], c[1]], [c[2], c[3]]]).astype(np.int32)
        if word0 & 0x4000:
            char = char[:, ::-1]
        if word0 & 0x8000:
            char = char[::-1]
        y, x = (n // side) * size, (n % side) * size
        out[y : y + size, x : x + size] = np.where(char, (word0 & 0x7F) * 16 + char, 0)
    return out


def background(pack: decode.Pack, reg, n: int) -> np.ndarray:
    """NBG n on the screen as CRAM indices, from the register shadow."""
    big = reg(0x28 if n < 2 else 0x2A) >> ((0, 8, 0, 4)[n]) & 1
    size, bytes_ = (16, 0x1000) if big else (8, 0x4000)
    wide, high = {0: (1, 1), 1: (2, 1), 3: (2, 2)}[reg(0x3A) >> 2 * n & 3]
    maps = [reg(0x40 + 4 * n) & 0x3F, reg(0x40 + 4 * n) >> 8 & 0x3F]
    maps += [reg(0x42 + 4 * n) & 0x3F, reg(0x42 + 4 * n) >> 8 & 0x3F]

    def plane(number: int) -> np.ndarray:
        first = (number & ~(wide * high - 1)) * bytes_
        rows = [
            [page(pack, first + (r * wide + c) * bytes_, size) for c in range(wide)]
            for r in range(high)
        ]
        return np.block(rows)

    full = np.block(
        [[plane(maps[0]), plane(maps[1])], [plane(maps[2]), plane(maps[3])]]
    )
    x, y = ((0x70, 0x74), (0x80, 0x84), (0x90, 0x92), (0x94, 0x96))[n]
    # The row is 784 - y in 16.16, so a fraction of y takes one more row off.
    down = Y_BASE - reg(y) - (n < 2 and reg(y + 2) > 0)
    rows, cols = np.mgrid[0:HEIGHT, 0:WIDTH]
    return full[(down + rows) % full.shape[0], (reg(x) + cols) % full.shape[1]]


def objects(ram: bytes) -> list[dict]:
    """Drawn objects in drawing order, with screen origin and record offset."""
    out = []
    for at in range(SLOTS, SLOTS + SLOT * COUNT, SLOT):
        o = ram[at : at + SLOT]
        # Byte 1 is set when the object is first queued for drawing (0.BIN
        # 0x0601B964); in state 2 its handler only frees it (0x0601C18C).
        if not (o[0] and o[1]) or o[4] == 2:
            continue
        # shortcut: only what the 86 stills show is drawn; add the rest
        # (other kinds, vertical flip, other palette modes) when a dump has it.
        assert o[8] == 3 and o[11] < 2 and o[12] in (0, 0xFF), o[:16].hex()
        x, y = (
            struct.unpack(">i", o[0x10:0x14])[0],
            struct.unpack(">h", o[0x14:0x16])[0],
        )
        if o[14]:  # follows a scroll layer (0.BIN 0x0601381C)
            base = FOLLOW[o[14]]
            x -= struct.unpack(">i", ram[base + 0x10 : base + 0x14])[0]
            y += struct.unpack(">h", ram[base + 0x14 : base + 0x16])[0]
        out.append(
            {
                "type": o[2],
                "number": o[3],
                "list": o[9],
                "layer": o[14],
                "flip": o[11],
                "palette": o[13] if o[12] else 0,
                "x": (x >> 16) - 16,
                "y": y - 16,
                "record": struct.unpack(">H", o[0x7C:0x7E])[0],  # 0x0601BA04
                "colour": struct.unpack(">H", o[0x1C:0x1E])[0],
            }
        )
    return sorted(out, key=lambda item: -item["list"])  # list 7 first (measured)


def sprites(
    pack: decode.Pack, data: bytes, block: int, items: list[dict]
) -> np.ndarray:
    """The VDP1 frame: colour word per pixel (0 = nothing)."""
    out = np.zeros((HEIGHT, WIDTH), np.int32)
    for item in items:
        if item["record"] == 0xFFFF:
            continue
        at = block + item["record"]
        tiles = decode.record(data, at)
        places = decode.placement(data, at, len(tiles))
        for (cell, palette, flips), (tx, ty) in zip(tiles, places, strict=True):
            if cell >= len(pack.tiles):
                continue
            tile = pack.tiles[cell].astype(np.int32)
            if (flips ^ item["flip"]) & 1:
                tile = tile[:, ::-1]
            if flips & 2:
                tile = tile[::-1]
            # A flipped object mirrors its tiles about its origin.
            left = item["x"] - 16 - tx if item["flip"] else item["x"] + tx
            top = item["y"] + ty
            row, col = max(top, 0), max(left, 0)
            part = tile[row - top : HEIGHT - top, col - left : WIDTH - left]
            if row >= HEIGHT or col >= WIDTH or not part.size:
                continue
            box = out[row : row + part.shape[0], col : col + part.shape[1]]
            bank = (palette + item["palette"]) & 31
            word = (item["colour"] + 0x600 + bank * 16) & 0xFFF0
            box[:] = np.where(part, word + part, box)
    return out


def screen(
    pack: decode.Pack, data: bytes, block: int, ram: bytes, colours: bytes
) -> tuple:
    """(RGB screen, CRAM index per pixel, objects, notes); colours: later RAM."""

    def reg(offset: int) -> int:
        return struct.unpack(">H", ram[SHADOW + offset : SHADOW + offset + 2])[0]

    items = objects(ram)
    vdp1 = sprites(pack, data, block, items)
    sprite_rank = np.array(
        [reg(0xF0 + 2 * (k // 2)) >> 8 * (k % 2) & 7 for k in range(8)]
    )[vdp1 >> 12 & 7]
    # Highest priority wins; at a tie sprites, then NBG0, NBG1, NBG2, NBG3.
    index = np.zeros((HEIGHT, WIDTH), np.int32)
    best = np.zeros((HEIGHT, WIDTH), np.int32)
    source = np.full((HEIGHT, WIDTH), 5)  # 5 = back screen
    for n in (3, 2, 1, 0):
        if not reg(0x20) >> n & 1:
            continue
        rank = reg(0xF8 + 2 * (n // 2)) >> 8 * (n % 2) & 7
        pixels = background(pack, reg, n)
        take = (pixels > 0) & (rank >= best) & (rank > 0)
        index, best = np.where(take, pixels, index), np.where(take, rank, best)
        source = np.where(take, n, source)
    take = (vdp1 > 0) & (sprite_rank >= best) & (sprite_rank > 0)
    index, source = np.where(take, vdp1 & 0x7FF, index), np.where(take, 6, source)
    cram = np.frombuffer(colours, ">u2", 0x800, CRAM).astype(np.int32)[index]
    rgb = np.stack([(cram >> (5 * k) & 31) << 3 for k in range(3)], -1)
    rgb[source == 5] = 0  # the back screen, black in the captures
    notes = []
    for bit in range(7):  # colour offset: NBG0-3, RBG0, back, sprites
        if reg(0x110) >> bit & 1:
            which = 0x11A if reg(0x112) >> bit & 1 else 0x114
            offset = [reg(which + 2 * k) & 0x1FF for k in range(3)]
            offset = [v - 0x200 if v & 0x100 else v for v in offset]
            if any(offset):
                mask = source == bit
                rgb[mask] = np.clip(rgb[mask] + offset, 0, 255)
                notes.append(f"offset{bit}={'/'.join(map(str, offset))}")
    if reg(0x9A):
        notes.append(f"line-scroll={reg(0x9A):04X}")
    if reg(0xEC) & 0x7F:
        notes.append(f"blend={reg(0xEC):04X}")
    if reg(0xE4) or reg(0xE6):
        notes.append(f"cram-offset={reg(0xE4):04X}/{reg(0xE6):04X}")
    return rgb.astype(np.uint8), index, items, notes


def check() -> None:
    """Synthetic slots: one drawn, one never queued, one being freed, one on a layer."""
    ram = bytearray(0x54000)
    for n, (head, layer) in enumerate(((1, 0), (0, 0), (1, 0), (1, 2))):
        o = bytearray(SLOT)
        o[0:4] = 1, head, 0x63, n
        o[4], o[8], o[9], o[14] = 2 if n == 2 else 1, 3, 7 - n, layer
        o[0x10:0x16] = struct.pack(">h2xh", 0xB0, 0x90)
        o[0x1C:0x1E], o[0x7C:0x7E] = b"\x40\x00", b"\x01\x14"
        ram[SLOTS + SLOT * n : SLOTS + SLOT * (n + 1)] = o
    ram[FOLLOW[2] + 0x10 : FOLLOW[2] + 0x16] = struct.pack(">h2xh", 0x10, 0x20)
    drawn = [(i["number"], i["x"], i["y"], i["record"]) for i in objects(bytes(ram))]
    assert drawn == [(0, 0xA0, 0x80, 0x114), (3, 0x90, 0xA0, 0x114)], drawn


def main() -> None:
    check()
    disc, dumps, stills, out = (Path(sys.argv[k]) for k in (1, 2, 3, 5))
    only = {int(a, 16) for a in sys.argv[6:]}
    data = (disc / "ENDING.Z").read_bytes()
    program = (disc / "0.BIN").read_bytes()
    for folder in ("drawn", "differ"):
        (out / folder).mkdir(parents=True, exist_ok=True)
    with open(sys.argv[4], newline="") as stream:
        index = [r for r in csv.DictReader(stream)]
    rows = []
    for row in index:
        fighter = int(row["ending"], 16)
        if only and fighter not in only:
            continue
        pack = PACKS.setdefault(fighter, decode.Pack(disc, fighter))
        at = decode.LAYOUTS - decode.PROGRAM_BASE + 4 * fighter
        (block,) = struct.unpack(">I", program[at : at + 4])
        left, top, wide, high = (
            int(row[k]) for k in ("left", "top", "width", "height")
        )
        top -= 8  # the captured frame has 8 blank lines above the screen
        still = np.asarray(Image.open(stills / row["file"]).convert("RGB"))
        frame = int(row["frame"]) - 2
        ram = (dumps / f"ram-{fighter:02X}-{frame:05}.bin").read_bytes()
        late = (dumps / f"ram-{fighter:02X}-{frame + 1:05}.bin").read_bytes()
        rgb, cram, items, notes = screen(pack, data, block, ram, late)
        same = (rgb[top : top + high, left : left + wide] == still).all(-1)
        Image.fromarray(rgb).save(out / "drawn" / row["file"])
        differ = still.copy()
        differ[~same] = (255, 0, 255)
        Image.fromarray(differ).save(out / "differ" / row["file"])
        banks = np.unique(cram[top : top + high, left : left + wide] >> 4)
        table = np.frombuffer(late, ">u2", 0x800, CRAM).reshape(128, 16)
        stock = pack.palette.reshape(128, 16)
        changed = [b for b in banks if (table[b] != stock[b]).any()]
        reg = struct.unpack(">144H", ram[SHADOW : SHADOW + 288])
        scroll = " ".join(
            f"N{n}:{reg[x // 2]:X},{reg[y // 2]:X}"
            for n, (x, y) in enumerate(((0x70, 0x74), (0x80, 0x84), (0x90, 0x92)))
            if reg[0x10] >> n & 1
        )
        things = " ".join(
            f"{i['type']:02X}.{i['number']}@{i['x']},{i['y']}:{i['record']:04X}"
            f":{i['colour']:04X}:L{i['layer']}:{i['list']}" + "f" * i["flip"]
            for i in items
        )
        gone = " ".join(f"{b:02X}" for b in changed)
        share = round(100 * same.mean(), 1)
        rows.append(
            [
                row["file"],
                share,
                frame,
                scroll,
                len(items),
                things,
                gone,
                " ".join(notes),
            ]
        )
        print(*rows[-1][:5], rows[-1][7], flush=True)
    with (out / "state.csv").open("w", newline="") as stream:
        sheet = csv.writer(stream)
        sheet.writerow(HEADER)
        sheet.writerows(rows)
    shares = [r[1] for r in rows]
    print(len(rows), "stills; equal 100%:", sum(s == 100 for s in shares))
    print("99% or more:", sum(s >= 99 for s in shares), "min", min(shares))


PACKS: dict = {}
HEADER = ["file", "equal_pct", "frame", "scroll", "objects", "object_list"]
HEADER += ["banks_not_pack", "notes"]
if __name__ == "__main__":
    main()
