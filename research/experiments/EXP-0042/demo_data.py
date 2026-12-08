"""Build the CAM-008 demo data blob: records, speakers, text and portrait layout.

The stock pre-fight demo (EXP-0041) reads a speaker string (00 human,
01 opponent, FF end), a list of 20-byte records (line-count byte, seven
bytes the draw routine fills in, three line pointers) and a portrait
layout record from 0x0604B6B0[ID]. This module lays all three out in one
position-dependent blob:

  +0x000  record array, one u32 per turn
  +4n     speaker string, NUL padded to 4
  next    blank string (4 zero bytes); unused line pointers point here
  next    records, 20 bytes each
  next    strings in turn order, each NUL-terminated and padded to 4
  next    portrait layout record (4-aligned), then padding to 4

A layout record is a header (cell count, 0x0006, placement pointer), runs
of (first cell, palette, count-1) words ended by FFFF, and a placement:
(x, y, count-1) words for the first row, then (dx word, step byte 4,
count-1 byte) per row until the cells add up to the count.
"""

import struct
from dataclasses import dataclass

TURNS = (
    (
        1,
        (
            "Impressive!  Most impressive!!",
            "But it's just too annoying to",
            "see a mere copy of myself.",
        ),
    ),
    (0, ("A copy?!  Am I...  A copy... of", "Master Bison...?!")),
    (1, ("That's right.  We have the same", "DNA.  You're only a copy of me.")),
    (0, ("!!",)),
    (1, ("But, you are a worthless defect!", "And now I will break you!")),
)
SPEAKERS = bytes(speaker for speaker, _ in TURNS) + b"\xff"

WIDTH, LINES, LIMIT = 32, 3, 0x1000
RECORD = 20
STEP = 4


@dataclass(frozen=True)
class Layout:
    count: int
    runs: tuple[tuple[int, int, int], ...]  # (first cell, palette, count-1)
    first: tuple[int, int, int]  # (x, y, count-1)
    rows: tuple[tuple[int, int], ...]  # (dx, count-1)


@dataclass(frozen=True)
class DemoData:
    blob: bytes
    records: int  # Record array address.
    speakers: int  # Speaker string address.
    layout: int  # Portrait layout record address.


def _s16(value: int) -> int:
    return value - 0x10000 if value & 0x8000 else value


def _pad4(data: bytes) -> bytes:
    return data + bytes(-len(data) % 4)


def decode_layout(memory: bytes, base: int, address: int) -> Layout:
    """Decode the layout record at ``address``; ``memory[0]`` is at ``base``."""

    def word(at: int) -> int:
        return struct.unpack_from(">H", memory, at - base)[0]

    count, kind = word(address), word(address + 2)
    if kind != 6:
        raise ValueError(f"{address:08X}: layout kind {kind:#x}, expected 6")
    placement = struct.unpack_from(">I", memory, address + 4 - base)[0]
    runs, at = [], address + 8
    while word(at) != 0xFFFF:
        runs.append((word(at), word(at + 2), word(at + 4)))
        at += 6
    if sum(run[2] + 1 for run in runs) != count:
        raise ValueError(f"{address:08X}: runs do not add up to {count}")
    first = (_s16(word(placement)), _s16(word(placement + 2)), word(placement + 4))
    cells, rows, at = first[2] + 1, [], placement + 6
    while cells < count:
        dx, step, last = _s16(word(at)), memory[at + 2 - base], memory[at + 3 - base]
        if step != STEP:
            raise ValueError(f"{at:08X}: row step {step}, expected {STEP}")
        rows.append((dx, last))
        cells += last + 1
        at += 4
    if cells != count:
        raise ValueError(f"{address:08X}: placement rows overrun {count} cells")
    return Layout(count, tuple(runs), first, tuple(rows))


def encode_layout(layout: Layout, address: int) -> bytes:
    """Encode ``layout`` at ``address`` with its placement right after the runs."""
    if sum(run[2] + 1 for run in layout.runs) != layout.count:
        raise ValueError("runs do not add up to the count")
    if layout.first[2] + 1 + sum(row[1] + 1 for row in layout.rows) != layout.count:
        raise ValueError("placement does not add up to the count")
    placement = address + 8 + 6 * len(layout.runs) + 2
    out = struct.pack(">HHI", layout.count, 6, placement)
    for run in layout.runs:
        out += struct.pack(">HHH", *run)
    out += b"\xff\xff"
    x, y, last = layout.first
    out += struct.pack(">hhH", x, y, last)
    for dx, last in layout.rows:
        out += struct.pack(">hBB", dx, STEP, last)
    return out


def demo_data(address: int, layout: Layout, turns=TURNS) -> DemoData:
    """Lay out the records, speakers, text and portrait layout at ``address``."""
    for _, lines in turns:
        if len(lines) > LINES:
            raise ValueError(f"turn has {len(lines)} lines (max {LINES})")
        for line in lines:
            if len(line) > WIDTH:
                raise ValueError(f"{line!r} is {len(line)} characters (max {WIDTH})")
    n = len(turns)
    speakers = address + 4 * n
    speaker_bytes = _pad4(bytes(s for s, _ in turns) + b"\xff")
    blank = speakers + len(speaker_bytes)
    records = blank + 4
    text_at = records + RECORD * n
    text, record_bytes = b"", b""
    for _, lines in turns:
        pointers = []
        for line in lines:
            pointers.append(text_at + len(text))
            text += _pad4(line.encode("ascii") + b"\0")
        pointers += [blank] * (LINES - len(lines))
        record_bytes += bytes([len(lines)]) + bytes(7) + struct.pack(">3I", *pointers)
    array = b"".join(struct.pack(">I", records + RECORD * k) for k in range(n))
    head = array + speaker_bytes + bytes(4) + record_bytes + text
    layout_at = address + len(head)
    blob = _pad4(head + encode_layout(layout, layout_at))
    if len(blob) > LIMIT:
        raise ValueError(f"blob is {len(blob):#x} bytes (max {LIMIT:#x})")
    return DemoData(blob, address, speakers, layout_at)
