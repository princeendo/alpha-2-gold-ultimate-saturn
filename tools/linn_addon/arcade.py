"""Read pictures, colours and the table of sounds of the arcade set (LIN-001, LIN-023).

The program image is ``avpe.03d``, ``avpe.04d``, ``avp.05d``, ``avp.06``, each with
its byte pairs swapped. What is read here is not encrypted.

A frame ("assembly") is one record, or ``000C`` and two records. Positions are
relative to the actor's feet, y down, unflipped:

- ``0002``: budget, attr, selector, ox, oy, code. One block.
- ``0006``: budget, count, selector, ox, oy, then code, attr, step per block.
- ``000A``: budget, count, pad, ox, oy, then code, attr, dx, dy per block.

For the first two, dx and dy come from ``OFFSETS + word[OFFSETS + 2 * selector]``,
moving on 4 bytes and the signed step after each block. A block is at
``dx - ox, dy - oy``. ``attr`` is the CPS-2 one: height-1, width-1 (4 bits each),
then V flip, H flip, 5 bits of palette.

The layout was first described by the public port ``lamb2k/avpsaturn``
(``avsp_emit.h``). That is a lead: this is our own code, checked by eye on her contact
sheets (EXP-0127).

``avp.01`` is the plain Z80 program. At ``0x8000`` it has 8-byte sample rows: bank,
then start, loop and end as little-endian words, then a base note. The address in
``avp.11m + avp.12m`` (8-bit signed) is ``bank << 16 | word``.
"""

from __future__ import annotations

import struct
from collections.abc import Mapping, Sequence
from typing import NamedTuple

QUARTER = 0x80000
OFFSETS = 0x1FD1C8
PROGRAM = ("avpe.03d", "avpe.04d", "avp.05d", "avp.06")
GRAPHICS = ("avp.13m", "avp.15m", "avp.17m", "avp.19m")
PALETTES = 0x100000  # 32 bytes each
CLEAR = 15
RATE = 24038  # 60 MHz / 2 / 1248, the sound chip's rate at pitch 0x1000
PCM_SIZE = 0x400000

Pixels = list[list[tuple[int, int]]]  # (palette row, pen); pen 15 is clear


class Part(NamedTuple):
    x: int
    y: int
    code: int
    attr: int


def unshuffle_quarter(roms: Sequence[bytes], quarter: int) -> bytes:
    at = QUARTER * quarter
    words = [memoryview(r)[at : at + QUARTER].cast("H") for r in roms]
    joined = bytearray(4 * QUARTER)
    view = memoryview(joined).cast("H")
    for i, w in enumerate(words):
        view[i::4] = w
    qwords = memoryview(joined).cast("Q")
    return bytes(qwords[0::2]) + bytes(qwords[1::2])


def images(members: Mapping[str, bytes]) -> tuple[bytes, bytes]:
    """The program image and the graphics of all sprite tiles."""
    program = bytearray(b"".join(members[n] for n in PROGRAM))
    roms = [members[n] for n in GRAPHICS]
    program[0::2], program[1::2] = program[1::2], program[0::2]
    return bytes(program), b"".join(unshuffle_quarter(roms, q) for q in range(4))


def record(rom: bytes, at: int) -> tuple[list[Part], int] | None:
    tag = struct.unpack_from(">H", rom, at)[0]
    if tag == 2:
        attr, selector, ox, oy, code = struct.unpack_from(">2H2hH", rom, at + 4)
        blocks, end = [(code, attr, 0)], at + 14
    elif tag in (6, 10):
        count, selector, ox, oy = struct.unpack_from(">2H2h", rom, at + 4)
        if not 0 < count <= 16:
            return None
        at += 12
        end = at + count * (6 if tag == 6 else 8)
        if tag == 10:
            rows = struct.iter_unpack(">2H2h", rom[at:end])
            return [Part(x - ox, y - oy, c, a) for c, a, x, y in rows], end
        blocks = list(struct.iter_unpack(">2Hh", rom[at:end]))
    else:
        return None
    if OFFSETS + 2 * selector + 2 > len(rom):
        return None
    place = OFFSETS + struct.unpack_from(">H", rom, OFFSETS + 2 * selector)[0]
    parts = []
    for code, attr, step in blocks:
        if not 0 <= place <= len(rom) - 4:
            return None
        dx, dy = struct.unpack_from(">2h", rom, place)
        parts.append(Part(dx - ox, dy - oy, code, attr))
        place += 4 + step
    return parts, end


def assembly(rom: bytes, at: int) -> tuple[list[Part], int] | None:
    """The blocks of the frame at ``at`` and the address after it."""
    two = rom[at : at + 2] == b"\0\x0c"
    first = record(rom, at + 2 * two)
    if first is None or not two:
        return first
    second = record(rom, first[1])
    return second and (first[0] + second[0], second[1])


def tile(gfx: bytes, code: int) -> list[list[int]]:
    rows = []
    for y in range(16):
        row = []
        for at in (128 * code + 8 * y, 128 * code + 8 * y + 4):
            p = gfx[at : at + 4]
            row += [
                sum((p[i] >> b & 1) << i for i in range(4)) for b in range(7, -1, -1)
            ]
        rows.append(row)
    return rows


def draw(parts: Sequence[Part], gfx: bytes) -> tuple[int, int, Pixels]:
    """The frame's left, top and pixels. Earlier parts are in front."""
    x0, y0 = min(p.x for p in parts), min(p.y for p in parts)
    size = [((p.attr >> 8 & 15) + 1, (p.attr >> 12) + 1) for p in parts]
    pairs = list(zip(parts, size, strict=True))
    width = max(p.x + 16 * w for p, (w, _) in pairs) - x0
    height = max(p.y + 16 * h for p, (_, h) in pairs) - y0
    out: Pixels = [[(0, CLEAR)] * width for _ in range(height)]
    for p, (w, h) in reversed(pairs):
        for by in range(h):
            for bx in range(w):
                code = (p.code & ~15) + ((p.code + bx) & 15) + 16 * by
                sx = 16 * (w - 1 - bx if p.attr & 0x20 else bx) + p.x - x0
                sy = 16 * (h - 1 - by if p.attr & 0x40 else by) + p.y - y0
                for y, row in enumerate(tile(gfx, code)):
                    line = out[sy + (15 - y if p.attr & 0x40 else y)]
                    for x, pen in enumerate(row):
                        if pen != CLEAR:
                            at = sx + (15 - x if p.attr & 0x20 else x)
                            line[at] = (p.attr & 31, pen)
    return x0, y0, out


def palettes(rom: bytes) -> list[list[bytes]]:
    words = struct.unpack_from(">512H", rom, PALETTES)
    rgb = [bytes((w >> s & 15) * 17 for s in (8, 4, 0)) for w in words]
    return [rgb[16 * i : 16 * i + 16] for i in range(32)]


class QSoundSample(NamedTuple):
    index: int  # type: ignore[assignment]  # tuple has one too
    start: int
    loop: int
    end: int
    note: int


def parse_sample_table(rom: bytes, offset: int = 0x8000) -> list[QSoundSample]:
    out: list[QSoundSample] = []
    while True:
        row = struct.unpack_from("<B3HB", rom, offset + 8 * len(out))
        bank, start, loop, end, note = row
        base = bank << 16
        if base >= PCM_SIZE or not start < end or not start <= loop <= end:
            return out
        out.append(QSoundSample(len(out), base + start, base + loop, base + end, note))
