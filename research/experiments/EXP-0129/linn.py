"""Linn's fighter file, colours and art on Chun-Li's code (LIN-003, EXP-0129).

Every stock frame entry keeps its place, so no animation record needs to change:
a picture's cells follow each other in the art file, and an entry is then 12 bytes,
the least a stock entry has. Layouts and the cell table go where the stock ones were.
"""

from __future__ import annotations

import struct
import sys
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT.parent / "night_warriors_deluxe/tools/sh2"))
m = import_module("research.experiments.EXP-0127.chunli_manifest")
overlay = import_module("research.experiments.EXP-0128.linn_overlay")
codec, avsp, a2 = m.cha_codec, m.avsp, m.a2
Code = import_module("research.experiments.EXP-0093.dramatic").Code

CELL_TABLE, CELL_TABLE_END = 0x120F4, 0x15517
SIDE, COSTUME = 0xA1, 0xCC  # a slot's
COLOURS = 0x06053C0C  # the game's copy of colour memory
ROWS = {0: 0x70, 1: 0x6B}  # a side's first of five rows
# Arcade palette -> which of the five rows, as an entry's flag word has it.
ROW = {3: 0, 12: 1, 15: 2}
FIVE = (3, 12, 15, 15, 12)  # what the five rows hold


def rgb555(rgb: bytes) -> int:
    r, g, b = (round(c * 31 / 255) for c in rgb)
    return 0x8000 | b << 10 | g << 5 | r


def colours(rom: bytes) -> bytes:
    """Five rows of 16; the arcade's pen 15 is clear, and pen 0 is our 1."""
    table = avsp.palettes(rom)
    out = b""
    for row in FIVE:
        out += struct.pack(">16H", 0, *(rgb555(c) for c in table[row][:15]))
    return out


class Art:
    """The cells of each picture, once, and where its layout and entry are."""

    def __init__(self, rom: bytes, gfx: bytes) -> None:
        self.rom, self.gfx = rom, gfx
        self.data = bytearray(codec.encode_cell(bytes(128)))
        self.offsets = [0]  # cell 0 is clear
        self.pictures: dict[tuple[int | None, str], tuple[int, int, int, bytes]] = {}

    def picture(self, frame: int | None, ops: str) -> tuple[int, int, int, bytes]:
        """(first cell, cells, row, layout)"""
        key = (frame, ops)
        if key not in self.pictures:
            self.pictures[key] = self.draw(frame, ops)
        return self.pictures[key]

    def draw(self, frame: int | None, ops: str) -> tuple[int, int, int, bytes]:
        if frame is None:
            return 0, 1, 0, struct.pack(">3h", 0, 0, 0)
        x, y, pixels = avsp.draw(avsp.assembly(self.rom, frame)[0], self.gfx)
        rows = {ROW[p] for line in pixels for p, pen in line if pen != avsp.CLEAR}
        (row,) = rows
        parts = a2.cells(*a2.convert(*a2.edit(x, y, a2.pens(pixels), ops)))
        first = len(self.offsets)
        for _, _, tile in parts:
            self.offsets.append(len(self.data))
            self.data += codec.encode_cell(tile)
        place = m.hooks.encode_layout([(x, y) for x, y, _ in parts])
        return first, len(parts), row, place

    def table(self) -> bytes:
        ends = [*self.offsets, len(self.data)]
        return b"".join(n.to_bytes(3, "big") for n in ends)


def draw_frames(o: overlay.Overlay, art: Art) -> None:
    """Replace every frame entry, the layouts, the cell table and six animations."""
    stock = bytes(o.data)
    entries = m.hooks.parse_entries(stock, (m.FRAME_BASE, m.FRAMES_END))
    new = m.mapping()
    assert set(new) == set(entries)
    walks = {
        at: [(int(f, 16), "") for f in text.split()] for at, text in m.SEQUENCES.items()
    }
    o.write(m.FRAMES_END, bytes(CELL_TABLE_END - m.FRAMES_END))
    free = m.FRAMES_END

    def put(blob: bytes, links: tuple[int, ...] = ()) -> int:
        nonlocal free
        at, free = free, free + len(blob) + -len(blob) % 4
        if free > CELL_TABLE:
            raise ValueError("the layouts do not fit")
        o.write(at, blob, links)
        return at

    layouts: dict[bytes, int] = {}

    def entry(key: tuple[int | None, str]) -> bytes:
        first, count, row, place = art.picture(*key)
        if place not in layouts:
            layouts[place] = put(place)
        at = o.address(layouts[place])
        return struct.pack(">HHIHH", count, row << 8 | 4, at, first, count - 1)

    at_of: dict[tuple[int | None, str], int] = {}
    for at, key in new.items():
        o.write(at, entry(key), [4])
        at_of.setdefault(key, at)
    for start, keys in walks.items():
        for i, key in enumerate(keys):
            if key not in at_of:
                at_of[key] = put(entry(key), (4,))
            record = start + 12 * i
            offset = struct.pack(">h", at_of[key] - m.FRAME_BASE)
            o.patch(record + 4, stock[record + 4 : record + 6], offset)
    table = art.table()
    if len(table) > CELL_TABLE_END - CELL_TABLE:
        raise ValueError("the cell table does not fit")
    o.write(CELL_TABLE, table)


def paint(o: overlay.Overlay, rows: bytes) -> None:
    """Put her colours in the side's five rows as a round is set up. The game loads
    Chun-Li's before that, and keeps its own copy of three rows after it."""
    a = Code(o.address(-(-len(o.data) // 4) * 4))
    a.get("b", SIDE, 4, 1)
    a.const(COLOURS + 32 * ROWS[0], 2)
    a.tst(1, 1)
    a.branch("bt", "side")
    a.const(COLOURS + 32 * ROWS[1], 2)
    a.label("side")
    a.const("rows", 1)
    a.mov_imm(len(rows) // 4, 3)
    a.label("copy")
    a.mov_l_load(1, 0, post=True)
    a.mov_l_store(0, 2)
    a.dt(3)
    a.branch("bf/s", "copy")
    a.add_imm(4, 2)
    # The set-up's first 12 bytes, which jump here.
    a.push(14)
    a.mov(4, 14)
    a.const(SIDE, 0)
    a.push(13)
    a.push_pr()
    a.op(0x03EC)  # mov.b @(r0,r14),r3
    a.const(o.address(12), 1)
    a.op(0x412B)  # jmp @r1
    a.nop()
    a.align4()
    a.label("rows")
    a.data(rows)
    code = a.finish()
    links = [
        i
        for i in range(0, len(code), 4)
        if o.address(0) <= int.from_bytes(code[i : i + 4], "big") < o.address(0x1D000)
    ]
    assert len(links) == 2, links  # "rows" and the way back
    at = o.append(code, links)
    assert o.address(at) == a.origin
    first = bytes.fromhex("2FE66E43907E2FD64F2203EC")
    # mov.l @(4,pc),r0; jmp @r0; nop; nop
    o.patch(0, first, bytes.fromhex("D001402B00090009") + struct.pack(">I", a.origin))
    o.pointers.add(8)


def build(files: dict[str, bytes], arcade: Path) -> tuple[bytes, bytes, bytes, Art]:
    """(P1's file, P2's file, art file, the art)"""
    o = overlay.Overlay(files["PL040.Z"], files["PL041.Z"])
    rom, gfx = avsp.load(arcade)
    art = Art(rom, gfx)
    draw_frames(o, art)
    paint(o, colours(rom))
    # The Kikouken's loops of life by strength; the game removes one off screen.
    o.patch(0xE850, bytes((4, 5, 6)), b"\x7f" * 3)
    one, two = (o.image(base) for base in overlay.BASES)
    return one, two, bytes(art.data), art


def main() -> None:
    disc, out = Path(sys.argv[1]), Path(sys.argv[3])
    files = {n: (disc / n).read_bytes() for n in ("PL040.Z", "PL041.Z")}
    one, two, cha, art = build(files, Path(sys.argv[2]))
    out.mkdir(parents=True, exist_ok=True)
    for name, data in (("P1.Z", one), ("P2.Z", two), ("CHA.BIN", cha)):
        (out / name).write_bytes(data)
        print(name, len(data))
    print(
        len(art.pictures),
        "pictures,",
        len(art.offsets),
        "cells, at most",
        max(p[1] for p in art.pictures.values()),
    )


if __name__ == "__main__":
    main()
