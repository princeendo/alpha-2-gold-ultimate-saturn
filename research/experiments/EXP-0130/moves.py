"""Read and draw a fighter file's animations and boxes (LIN-004, EXP-0130).

usage: moves.py FIGHTER_FILE CHA OUT.png [NUMBER ...]   attacks, in hexadecimal

``FIGHTER_FILE`` is a P1 file such as EXP-0129's ``P1.Z``. Each row of the sheet is one
animation; blue is where she can be hit, red where she hits. Printed for each: the
frames before, during and after the hit, and how far it reaches.
"""

from __future__ import annotations

import struct
import sys
from importlib import import_module
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
m = import_module("research.experiments.EXP-0127.chunli_manifest")
codec, avsp = m.cha_codec, m.avsp

BASE, TABLE = m.BASE, 0x8F14
ATTACKS, BOXES, CELLS = 0x14, 0x38, 0x6C  # in the function table
# The set-up puts these in the slot at +0x130 to +0x13C: (its literal, entry size)
HEAD, BODY, LEGS, HIT = (0x33FC, 8), (0x3504, 8), (0x35D4, 8), (0x36A4, 32)
HIT_LITERAL = 0x4890  # it moves when there are new hits


class Step(NamedTuple):
    count: int
    flags: int
    entry: int
    box: int

    @property
    def last(self) -> bool:
        return bool(self.flags & 0x8000)


class Box(NamedTuple):
    """The middle, x forward negative and y up, and half of each side."""

    x: int
    y: int
    w: int
    h: int


class Fighter:
    def __init__(self, data: bytes, rects: tuple[int, ...] | None = None) -> None:
        self.data = data
        self.rects = rects or (HEAD[0], BODY[0], LEGS[0], self.long(HIT_LITERAL) - BASE)

    def long(self, at: int) -> int:
        return int(struct.unpack_from(">I", self.data, at)[0])

    def table(self, entry: int) -> int:
        return self.long(TABLE + entry) - BASE

    def steps(self, number: int, table: int = ATTACKS) -> list[Step]:
        at = self.long(self.table(table) + 4 * number) - BASE
        out = []
        while not out or not out[-1].last:
            c, f, place, _, _, box = struct.unpack_from(">HHhHHH", self.data, at)
            out.append(Step(c, f, m.FRAME_BASE + place, box))
            at += 12
        return out

    def boxes(self, number: int) -> tuple[list[Box], Box | None]:
        """(where the fighter is hit, where it hits)"""
        record = self.data[self.table(BOXES) + 16 * number :][:16]
        out = [
            Box(*struct.unpack_from(">4h", self.data, at + size * index))
            for index, at, size in zip(record, self.rects, (8, 8, 8, 32), strict=False)
            if index
        ]
        return (out[:-1], out[-1]) if record[3] else (out, None)

    def pixels(self, cha: bytes, entry: int) -> list[tuple[int, int, int]]:
        """(x, y, pen) of a run-form entry with one picture in one run"""
        total, _, layout, first, _ = struct.unpack_from(">HHIHH", self.data, entry)
        places = m.frame_set.layout(self.data, layout - BASE, total)
        out = []
        for i in range(total):
            at = self.table(CELLS) + 3 * (first + i)
            cell = codec.decode_cell(cha, int.from_bytes(self.data[at : at + 3], "big"))
            x, y = places[i][:2]
            for n in range(256):
                if pen := cell[n // 2] >> (0 if n & 1 else 4) & 15:
                    out.append((x + n % 16, y + n // 16, pen))
        return out


def timing(steps: list[Step], hits: list[bool]) -> tuple[int, int, int]:
    """(frames before the first hit, from there to the last, after)"""
    on = [i for i, hit in enumerate(hits) if hit]
    count = [s.count for s in steps if not s.last]
    if not on:
        return sum(count), 0, 0
    return (
        sum(count[: on[0]]),
        sum(count[on[0] : on[-1] + 1]),
        sum(count[on[-1] + 1 :]),
    )


def main() -> None:
    f = Fighter(Path(sys.argv[1]).read_bytes())
    cha = Path(sys.argv[2]).read_bytes()
    numbers = [int(n, 16) for n in sys.argv[4:]] or list(range(0x18))
    moves = {n: f.steps(n) for n in numbers}
    wide, high = 200, 150
    columns = max(len(steps) for steps in moves.values())
    sheet = avsp.Sheet(columns, len(moves), (wide, high))
    for row, (number, steps) in enumerate(moves.items()):
        hits, reach = [], 0
        for column, step in enumerate(steps):
            x0, y0 = column * wide + 120, row * high + high - 15
            sheet.label(x0 - 118, y0 - high + 17, f"{number:02X}")
            sheet.label(x0 - 100, y0 - high + 17, f"{step.box:02X}")
            art = f.pixels(cha, step.entry)
            for x, y, pen in art:
                sheet.dot(x0 + x, y0 + y, bytes([30 + 14 * pen] * 3))
            hurt, hit = f.boxes(step.box)
            hits.append(hit is not None)
            for box, colour in [(b, b"\x60\x90\xff") for b in hurt] + [
                (b, b"\xff\x30\x30") for b in (hit,) if b
            ]:
                left, right = x0 + box.x - box.w, x0 + box.x + box.w
                top, bottom = y0 - box.y - box.h, y0 - box.y + box.h
                for x in range(left, right + 1):
                    sheet.dot(x, top, colour)
                    sheet.dot(x, bottom, colour)
                for y in range(top, bottom + 1):
                    sheet.dot(left, y, colour)
                    sheet.dot(right, y, colour)
            if hit:
                reach = max(reach, hit.w - hit.x)
                drawn = -min((x for x, _, _ in art), default=0)
                print(f"{number:02X} box {step.box:02X} {hit} drawn to {drawn}")
        print(f"{number:02X} before, on, after {timing(steps, hits)} reach {reach}")
    avsp.png(Path(sys.argv[3]), *sheet.size, bytes(sheet.rgb))


if __name__ == "__main__":
    main()
