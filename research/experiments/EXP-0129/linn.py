"""Linn's fighter file, colours and art on Chun-Li's code (LIN-003, EXP-0129).

Every stock frame entry keeps its place, so no animation record needs to change:
a picture's cells follow each other in the art file, and an entry is then 12 bytes,
the least a stock entry has. Layouts and the cell table go where the stock ones were.
"""

from __future__ import annotations

import struct
import sys
from collections.abc import Iterable
from importlib import import_module
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT.parent / "night_warriors_deluxe/tools/sh2"))
from tools.linn_addon import pictures  # noqa: E402
from tools.linn_addon.pictures import COSTUMES, FIVE, ROW, colours, rgb555  # noqa: E402, F401

m = import_module("research.experiments.EXP-0127.chunli_manifest")
overlay = import_module("research.experiments.EXP-0128.linn_overlay")
codec, avsp, a2 = m.cha_codec, m.avsp, m.a2
Code = import_module("research.experiments.EXP-0093.dramatic").Code
marks = import_module("research.experiments.EXP-0169.marks")

CELL_TABLE, CELL_TABLE_END = 0x120F4, 0x15517
SIDE, COSTUME = 0xA1, 0xCC  # a slot's
MARK = 0x11F  # 2 for her
COLOURS = 0x06053C0C  # the game's copy of colour memory
ROWS = {0: 0x70, 1: 0x6B}  # a side's first of five rows
QUOTE_LIST = 0x3260  # of 24 pointers to four records
QUOTES = (  # docs/linn_arcade_script.md
    ("At ease.", "This fight's over."),
    ("I've fought things with acid", "for blood. You're not so tough."),
    ("Don't feel bad. My sword", "was made for bigger game."),
    ("You'd make a good Marine.", "Too bad we don't exist yet."),
)
MOVES = ("EXP-0130.normals", "EXP-0131.specials")  # each has ``apply(kit, guns)``


class Art(pictures.Art):
    """And where its cells and layouts are in a pack"""

    def marks(self, name: str, at: int) -> list[Any]:
        """The cells, which start ``at`` in the pack"""
        out, offset = [], 0
        for start, size, _ in self.taken.values():
            out.append(marks.Mark(at + start, size, f"cells.{name}", offset))
            offset += size
        return out

    def place_marks(self, name: str, used: Iterable[tuple[bytes, int]]) -> list[Any]:
        """``used`` is each layout in the pack and where it is"""
        first: dict[bytes, int] = {}
        offset = 0
        for *_, layout in self.taken.values():
            first.setdefault(layout, offset)
            offset += len(layout)
        return [
            marks.Mark(at, len(layout), f"places.{name}", first[layout])
            for layout, at in used
            if layout in first
        ]

    def table(self) -> bytes:
        ends = [*self.offsets, len(self.data)]
        return b"".join(n.to_bytes(3, "big") for n in ends)


class Frames:
    """Replace every frame entry, the layouts and six animations, and then give an
    entry for any other picture. ``finish`` writes the cell table."""

    def __init__(self, o: overlay.Overlay, art: Art) -> None:
        self.o, self.art = o, art
        self.free = m.FRAMES_END
        self.layouts: dict[bytes, int] = {}
        self.at: dict[tuple[int | None, str], int] = {}
        stock = bytes(o.data)
        entries = m.hooks.parse_entries(stock, (m.FRAME_BASE, m.FRAMES_END))
        new = m.mapping()
        assert set(new) == set(entries)
        o.write(m.FRAMES_END, bytes(CELL_TABLE_END - m.FRAMES_END))
        for at, key in new.items():
            o.write(at, self.data(key), [4])
            self.at.setdefault(key, at)
        for start, text in m.SEQUENCES.items():
            for i, name in enumerate(text.split()):
                record = start + 12 * i
                self.show(record, (int(name, 16), ""))

    def put(self, blob: bytes, links: tuple[int, ...] = ()) -> int:
        at, self.free = self.free, self.free + len(blob) + -len(blob) % 4
        if self.free > CELL_TABLE:
            raise ValueError("the layouts do not fit")
        self.o.write(at, blob, links)
        return at

    def data(self, key: tuple[int | None, str]) -> bytes:
        first, count, row, place = self.art.picture(*key)
        if place not in self.layouts:
            self.layouts[place] = self.put(place)
        at = self.o.address(self.layouts[place])
        return struct.pack(">HHIHH", count, row << 8 | 4, at, first, count - 1)

    def entry(self, key: tuple[int | None, str]) -> int:
        """Where the picture's entry is, from the frame base"""
        if key not in self.at:
            self.at[key] = self.put(self.data(key), (4,))
        return self.at[key] - m.FRAME_BASE

    def show(self, record: int, key: tuple[int | None, str]) -> None:
        """Change the picture of an animation's record."""
        self.o.write(record + 4, struct.pack(">h", self.entry(key)))

    def finish(self) -> None:
        table = self.art.table()
        if len(table) > CELL_TABLE_END - CELL_TABLE:
            raise ValueError("the cell table does not fit")
        self.o.write(CELL_TABLE, table)


def paint(o: overlay.Overlay, rows: bytes) -> int:
    """Put her colours in the side's five rows as a round is set up. The game loads
    Chun-Li's before that, and keeps its own copy of three rows after it. Returns where
    the rows are in the file."""
    a = Code(o.address(-(-len(o.data) // 4) * 4))
    a.get("b", MARK, 4, 1)  # not yet there for Dramatic Battle's partner, who has
    a.tst(1, 1)  # P1's side but not those rows
    a.branch("bt", "painted")
    a.get("b", SIDE, 4, 1)
    a.const(COLOURS + 32 * ROWS[0], 2)
    a.tst(1, 1)
    a.branch("bt", "side")
    a.const(COLOURS + 32 * ROWS[1], 2)
    a.label("side")
    a.get("b", COSTUME, 4, 1)
    for _ in range(5):
        a.shll(1)
    a.const("rows", 3)
    a.add(3, 1)
    a.mov_imm(8, 3)
    a.label("body")
    a.mov_l_load(1, 0, post=True)
    a.mov_l_store(0, 2)
    a.dt(3)
    a.branch("bf/s", "body")
    a.add_imm(4, 2)
    a.const("effects", 1)
    effects = 32 * len(COSTUMES)
    a.mov_imm((len(rows) - effects) // 4, 3)
    a.label("copy")
    a.mov_l_load(1, 0, post=True)
    a.mov_l_store(0, 2)
    a.dt(3)
    a.branch("bf/s", "copy")
    a.add_imm(4, 2)
    a.label("painted")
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
    a.data(rows[:effects])
    a.label("effects")
    a.data(rows[effects:])
    code = a.finish()
    links = [
        i
        for i in range(0, len(code), 4)
        if o.address(0) <= int.from_bytes(code[i : i + 4], "big") < o.address(0x1D000)
    ]
    assert len(links) == 3, links  # both parts of the rows, and the way back
    at = o.append(code, links)
    assert o.address(at) == a.origin
    first = bytes.fromhex("2FE66E43907E2FD64F2203EC")
    # mov.l @(4,pc),r0; jmp @r0; nop; nop
    o.patch(0, first, bytes.fromhex("D001402B00090009") + struct.pack(">I", a.origin))
    o.pointers.add(8)
    return int(a.labels["rows"]) - o.address(0)


def quote(o: overlay.Overlay) -> None:
    """Her winning quotes in place of Chun-Li's"""
    for number, lines in enumerate(QUOTES):
        links = [
            o.address(o.append(b" " * ((39 - len(s)) // 2) + s.encode() + b"\0"))
            for s in lines
        ]
        at = o.long(QUOTE_LIST + 4 * number) - o.address(0)
        # a line it does not have is one empty string
        links += [o.long(at + 16)] * (3 - len(lines))
        o.write(at, bytes([len(lines)]))
        o.write(at + 8, struct.pack(">3I", *links), (0, 4, 8))


def build(
    files: dict[str, bytes], arcade: Path
) -> tuple[bytes, bytes, Art, dict[bytes, int], int]:
    """(P1's file, P2's file, the art, and in a file: where the layouts are and where
    the colours are)"""
    o = overlay.Overlay(files["PL040.Z"], files["PL041.Z"])
    rom, gfx = avsp.load(arcade)
    art = Art(rom, gfx)
    frames = Frames(o, art)
    rows = paint(o, colours(rom))
    kits = import_module("research.experiments.EXP-0130.kit")
    kit = kits.Kit(o, frames)
    guns = kits.Armoury(kit)
    for name in MOVES:
        import_module(f"research.experiments.{name}").apply(kit, guns)
    quote(o)
    kits.finish(kit, guns)
    frames.finish()
    one, two = (o.image(base) for base in overlay.BASES)
    return one, two, art, frames.layouts, rows


def main() -> None:
    disc, out = Path(sys.argv[1]), Path(sys.argv[3])
    files = {n: (disc / n).read_bytes() for n in ("PL040.Z", "PL041.Z")}
    one, two, art, *_ = build(files, Path(sys.argv[2]))
    out.mkdir(parents=True, exist_ok=True)
    for name, data in (("P1.Z", one), ("P2.Z", two), ("CHA.BIN", bytes(art.data))):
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
