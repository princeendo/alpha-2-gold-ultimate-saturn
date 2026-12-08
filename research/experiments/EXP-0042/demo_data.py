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
  next    optional second portrait record and its stream, then padding to 4
  next    optional extra layout records (4-aligned), e.g. Part 1c's
          final-opponent and rival portraits

A layout record is a header (cell count, 0x0006, placement pointer), runs
of (first cell, palette, count-1) words ended by FFFF, and a placement:
(x, y, count-1) words for the first row, then (dx word, step byte 4,
count-1 byte) per row until the cells add up to the count. The runs end
when they add up to the count; stock records usually follow them with FFFF,
but Rose's rival record (+0x44) runs straight into the next record.

The second record (EXP-0042 Part 1b) sits at the layout pointer plus the
per-ID halfword 0x0604EDF4[ID]. The interpreter at 0x06012BAC reads it in
mode 0: a cell count, an op word (low byte 0 = mode, high byte palette and
flip bits), an absolute pointer to a placement stream, then one cell word
per cell (bits 14-15 flip, bits 0-13 the cell). The stream is a first
(dx, dy, count-1) triple, then (dx, (dy << 6) | count-1) word pairs, read
only until the cells are placed. Every stock ID has 88 cells in four rows
of 22, op 0x1D00, consistent with the dialogue box frame.

Part 1c adds the per-ID halfwords 0x0604ECC0[ID][k], the portrait record
offsets from the layout pointer (k = 0 own portrait, 1 final opponent,
2 rival, 3 the +0x8B >= 0x2A scenes). For the stand-in the extra records are
copies of Rose's +0x1C and +0x44 records, appended as ``portraits``.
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
# Cammy's mid-boss exchange with Dhalsim (CAM-009): speaker (00 Cammy, 01
# Dhalsim) and lines. The wording is docs/cammy_arcade_scripts.md's, rewrapped.
DHALSIM_TURNS = (
    (0, ("Target in range...", "Master of Yoga: Dhalsim...")),
    (0, ("Standing by to measure his", "fighting data...  Commencing...")),
    (1, ("Is she an assassin of Shadaloo?", "Her aura is disturbing...")),
    (1, ("Her eyes...  They are not human.", "They are just like... a machine.")),
    (
        0,
        (
            "Your words...  Useless!",
            "And now I will extract your",
            "fighting data from you!",
        ),
    ),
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
class CellBlock:
    op: int  # Low byte 0 (mode 0); high byte palette and flip bits.
    cells: tuple[int, ...]  # One cell word per cell.
    first: tuple[int, int, int]  # (dx, dy, count-1)
    rows: tuple[tuple[int, int, int], ...]  # (dx, dy, count-1)


@dataclass(frozen=True)
class DemoData:
    blob: bytes
    records: int  # Record array address.
    speakers: int  # Speaker string address.
    layout: int  # Portrait layout record address.
    second: int | None = None  # Second portrait record address.
    offset: int | None = None  # second - layout: the 0x0604EDF4 halfword.
    portraits: tuple[int, ...] = ()  # Extra layout record addresses.


@dataclass(frozen=True)
class DemoAddresses:
    """Addresses inside Cammy's layout block (demo_pack.layout_block)."""

    layout: int  # Her own portrait record.
    frames: int  # Her 4 halfwords (table 6, k = 0..3).
    box_offset: int  # The s16 table 5 returns for her: box record - layout.
    records: int  # Final dialogue record array.
    speakers: int  # Final dialogue speaker string.
    rival_records: int  # Rival (Dhalsim) dialogue record array.
    rival_speakers: int  # Rival dialogue speaker string.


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
    runs, at, total = [], address + 8, 0
    while total < count:
        if word(at) == 0xFFFF:
            raise ValueError(f"{address:08X}: runs end before {count} cells")
        runs.append((word(at), word(at + 2), word(at + 4)))
        total += runs[-1][2] + 1
        at += 6
    if total != count:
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


def decode_block(memory: bytes, base: int, address: int) -> CellBlock:
    """Decode the mode-0 record at ``address``; ``memory[0]`` is at ``base``."""

    def word(at: int) -> int:
        return struct.unpack_from(">H", memory, at - base)[0]

    count, op = word(address), word(address + 2)
    if op & 0xFF:
        raise ValueError(f"{address:08X}: op {op:#06x} is not mode 0")
    stream = struct.unpack_from(">I", memory, address + 4 - base)[0]
    cells = tuple(word(address + 8 + 2 * k) for k in range(count))
    first = (_s16(word(stream)), _s16(word(stream + 2)), word(stream + 4))
    placed, rows, at = first[2] + 1, [], stream + 6
    while placed < count:
        packed = _s16(word(at + 2))
        rows.append((_s16(word(at)), packed >> 6, packed & 0x3F))
        placed += (packed & 0x3F) + 1
        at += 4
    if placed != count:
        raise ValueError(f"{address:08X}: placement overruns {count} cells")
    return CellBlock(op, cells, first, tuple(rows))


def encode_block(block: CellBlock, address: int) -> bytes:
    """Encode ``block`` at ``address`` with its stream right after the cells."""
    if block.op & 0xFF:
        raise ValueError(f"op {block.op:#06x} is not mode 0")
    if any(last > 0x3F for _, _, last in block.rows):
        raise ValueError("a row's count-1 does not fit in 6 bits")
    if any(not -0x200 <= dy < 0x200 for _, dy, _ in block.rows):
        raise ValueError("a row's dy does not fit in 10 bits")
    placed = block.first[2] + 1 + sum(last + 1 for _, _, last in block.rows)
    if placed != len(block.cells):
        raise ValueError(f"placement has {placed} cells, record has {len(block.cells)}")
    stream = address + 8 + 2 * len(block.cells)
    out = struct.pack(">HHI", len(block.cells), block.op, stream)
    out += struct.pack(f">{len(block.cells)}H", *block.cells)
    x, y, last = block.first
    out += struct.pack(">hhH", x, y, last)
    for dx, dy, last in block.rows:
        out += struct.pack(">hH", dx, ((dy << 6) | last) & 0xFFFF)
    return out


def dialogue(address: int, turns=TURNS) -> tuple[bytes, int]:
    """Lay out the record array, speakers, blank, records and strings.

    The record array starts at ``address``. Returns (bytes, speaker string
    address); the bytes are a multiple of 4 long.
    """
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
    return head, speakers


def demo_data(
    address: int,
    layout: Layout,
    turns=TURNS,
    block: CellBlock | None = None,
    portraits: tuple[Layout, ...] = (),
) -> DemoData:
    """Lay out the records, speakers, text and portrait layout at ``address``."""
    head, speakers = dialogue(address, turns)
    layout_at = address + len(head)
    blob = _pad4(head + encode_layout(layout, layout_at))
    second = offset = None
    if block is not None:
        second = address + len(blob)
        offset = second - layout_at
        if offset % 2 or not -0x8000 <= offset < 0x8000:
            raise ValueError(f"second record offset {offset:#x} is not a halfword")
        blob = _pad4(blob + encode_block(block, second))
    extra = []
    for record in portraits:
        extra.append(address + len(blob))
        blob = _pad4(blob + encode_layout(record, extra[-1]))
    if len(blob) > LIMIT:
        raise ValueError(f"blob is {len(blob):#x} bytes (max {LIMIT:#x})")
    return DemoData(blob, address, speakers, layout_at, second, offset, tuple(extra))
