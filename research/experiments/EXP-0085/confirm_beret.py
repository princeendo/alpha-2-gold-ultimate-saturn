"""Classic Cammy's confirm pose on the select screen and first map (CAM-037).

usage: confirm_beret.py SELECT.Z PACK-DIR     describe the patch for one build

``build(select, packs)`` is the builder step (``build_combined
--confirm-beret on``), applied to EXP-0056's grown ``SELECT.Z`` (with or
without EXP-0061's cue) and the two select packs.

Once a fighter is confirmed, Cammy's small figure plays five more frames and
stays on the last one until the first fight. EXP-0056 gave her eight roster
frames type-6 records but left these five as type 4, the kind EXP-0051's
dispatcher sees. EXP-0059 let the dispatcher accept SRCA base ``0x8800``,
which this figure uses too, and the select screen numbers its own cells: all
of hers are above ``FIRST_NEW``, so every part went to bank ``0x51``, which
holds no beret colours before a fight.

The five records become type 6, which never reaches the dispatcher. Their
beret shares cells with collar pixels of the same colour indices, so moving
whole cells to the red bank would stain the collar. The beret is the same in
all five frames and fits one cell: that cell replaces the top cell (which
holds only beret), drawn last, on field ``0x1E`` (EXP-0056's beret banks
``0x4E``/``0x4F``). Alpha draws the same pixels from her stock colours.

The beret cell overwrites cell ``0x1A84`` of the select screen's cells, which
no record in ``SELECT.Z`` uses (EXP-0085 README), so no file, load length or
part count grows except ``SELECT.Z``'s new row tables and ``wait_code``.

``wait_code`` fixes a second fault of the small figure, on the roster. It may
change to her own banks only once their colours are in CRAM, so EXP-0056 waited
for a clear upload flag. The background's colour cycle sets that flag every
frame before the figure is handled, so she stayed blue until the cycle
paused. ``fill`` now also sets a flag of its own, and the wait reads and
clears that one: the figure changes one frame after its colours were copied.
"""

import struct
import sys
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
cue = import_module("research.experiments.EXP-0056.select_cue")
cc = import_module("research.experiments.EXP-0049.cha_codec")
fs = import_module("research.experiments.EXP-0049.frame_set")
bh = import_module("research.experiments.EXP-0051.beret_hooks")

BASE = cue.BASE
FREE_END = 0x0608F2C0  # EXP-0056: no CPU access on the select screen below this
CELL_TABLE = 0x06072A28  # the select screen's 24-bit cell offsets
PACKS = {"SELECT.PAK": 0x8E000, "SELECT_S.PAK": 0x82800}  # where its cells start
RECORDS = (0x0607D024, 0x0607D030, 0x0607D04C, 0x0607D07C, 0x0607D0B0)
ENTRIES = tuple(0x06080B80 + 12 * i for i in range(5))  # their script entries
ROWS = (0x0607E74A, 0x0607E770, 0x0607E796)  # their row tables, in order
TOP, DONOR = 0x1A58, 0x1A84
SHARED = range(8, 13)  # colour indices of both beret and suit

# common's wait: mov.l upload_at,r1; mov.b @r1,r0; tst r0,r0; bf done
WAIT = bytes.fromhex("D113 6010 2008 8B14")
# fill's end: mov.l upload,r1; mov #1,r0; mov.b r0,@r1
FILLED = bytes.fromhex("D109 E001 2100")

Point = tuple[int, int]


def stream(select: bytes, cell: int) -> tuple[int, int]:
    """Start and end of CELL's stream in the packs' cell data."""
    at = CELL_TABLE - BASE + 3 * cell
    first, last = cc.cell_offsets(select[at : at + 6], 2)
    return first, last


def cell_pixels(select: bytes, pack: bytes, name: str, cell: int) -> dict[Point, int]:
    tile = cc.decode_cell(pack, PACKS[name] + stream(select, cell)[0])
    points = {}
    for i in range(256):
        index = tile[i // 2] >> (0 if i % 2 else 4) & 15
        if index:
            points[i % 16, i // 16] = index
    return points


def record(select: bytes, entry: int) -> tuple[int, int, list[tuple[int, int]]]:
    offset = struct.unpack_from(">h", select, entry + 4 - BASE)[0]
    return cue.read_record(select, cue.RECORD_BASE + offset)


def pixels(
    select: bytes, pack: bytes, name: str, entry: int
) -> dict[Point, tuple[int, int]]:
    """{(x, y): (colour index, field)} of one frame as drawn, unflipped."""
    _, rows, cells = record(select, entry)
    out = {}
    places = fs.layout(select, rows - BASE, len(cells))
    for (cell, field), (x, y) in zip(cells, places, strict=True):
        if cell >> 14 or (field or 0) & 0x60:
            raise ValueError(f"cell {cell:04X} is flipped")
        for (px, py), index in cell_pixels(select, pack, name, cell).items():
            out[x + px, y + py] = index, field or 0
    return out


def beret(points: dict[Point, int], top: dict[Point, int]) -> tuple[int, int, bytes]:
    """(x, y, tile) of the shared-index pixels connected to TOP's."""
    found: set[Point] = set()
    todo = [p for p in top if points[p] in SHARED]
    while todo:
        x, y = todo.pop()
        if (x, y) in found or points.get((x, y), 0) not in SHARED:
            continue
        found.add((x, y))
        todo += [(x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1)]
    x0, y0 = min(x for x, _ in found), min(y for _, y in found)
    if any(x - x0 > 15 or y - y0 > 15 for x, y in found):
        raise ValueError("the beret does not fit one cell")
    tile = bytearray(128)
    for x, y in found:
        at = (y - y0) * 16 + x - x0
        tile[at // 2] |= points[x, y] << (0 if at % 2 else 4)
    return x0, y0, bytes(tile)


def wait_code(origin: int) -> tuple[bytes, int, int]:
    """(code, offset of ``take``, offset of ``filled``) placed at ORIGIN."""
    a = cue.Assembler(origin)
    a.label("take")  # r0 = the figure's flag, which is cleared
    a.mov_l_label("own_at", 1)
    a.mov_b_load(1, 0)
    a.extu_b(0, 0)
    a.mov_imm(0, 2)
    a.rts()
    a.mov_b_store(2, 1)
    a.label("filled")
    a.mov_imm(1, 0)
    a.mov_l_label("own_at", 1)
    a.mov_b_store(0, 1)
    a.mov_l_label("upload", 1)
    a.rts()
    a.mov_b_store(0, 1)
    a.align4()
    a.label("own")
    a.data(bytes(4))
    a.label("own_at")
    a.long("own")
    a.label("upload")
    a.long(cue.UPLOAD)
    code = a.assemble()
    return code, a.labels["take"] - origin, a.labels["filled"] - origin


def own_wait(data: bytearray) -> None:
    """Point EXP-0056's upload wait at a flag that only ``fill`` sets."""
    sites = []
    for stock in (WAIT, FILLED):
        at = data.find(stock, cue.EXT - BASE)
        if at < 0 or data.count(stock) != 1 or at % 2:
            raise ValueError("EXP-0056's upload wait not found once")
        sites.append(at)
    data += bytes(-len(data) % 4)
    origin = len(data)
    code, *targets = wait_code(BASE + origin)
    data += code
    for at, target in zip(sites, targets, strict=True):
        disp = (origin + target - (at + 4)) // 2
        if not -0x800 <= disp < 0x800:
            raise ValueError("the wait code is out of reach")
        data[at : at + 4] = (0xB000 | disp & 0xFFF).to_bytes(2, "big") + b"\0\x09"
    data[sites[1] + 4 : sites[1] + 6] = b"\0\x09"  # filled stores it


def build(select: bytes, packs: dict[str, bytes]) -> tuple[bytes, dict[str, bytes]]:
    data = bytearray(select)
    tiles, new = set(), []
    for entry, header in zip(ENTRIES, RECORDS, strict=True):
        offset = struct.unpack_from(">h", select, entry + 4 - BASE)[0]
        kind, rows, cells = cue.read_record(select, header)
        numbers = [cell for cell, _ in cells]
        if offset != header - cue.RECORD_BASE or kind != 4 or rows not in ROWS:
            raise ValueError(f"confirm record {header:08X} differs from stock")
        if numbers[0] != TOP or DONOR in numbers:
            raise ValueError(f"confirm record {header:08X} has other cells")
        places = fs.layout(select, rows - BASE, len(cells))
        for name in PACKS:
            drawn = pixels(select, packs[name], name, entry)
            points = {p: index for p, (index, _) in drawn.items()}
            x, y = places[0]
            top = cell_pixels(select, packs[name], name, TOP)
            if not all(index in SHARED for index in top.values()):
                raise ValueError("the top cell holds more than the beret")
            bx, by, tile = beret(
                points, {(x + i, y + j): v for (i, j), v in top.items()}
            )
            tiles.add(tile)
        kept = [cue.type6_cell(cell) for cell in numbers[1:]]
        layout = bh.encode_layout([*places[1:], (bx, by)])
        new.append(([*kept, (DONOR, cue.SPRITE_BERET_FIELD)], layout))
    if len(tiles) != 1:
        raise ValueError("the beret differs between confirm frames")

    # The old records and row tables make room near the record base.
    rows_end = ROWS[-1] + layout_size(select, ROWS[-1] - BASE, len(cells))
    owners = {h + 4 for h in RECORDS}
    for i in range(0, len(select) - 3, 2):
        value = struct.unpack_from(">I", select, i)[0]
        if ROWS[0] <= value < rows_end and BASE + i not in owners:
            raise ValueError(f"{BASE + i:08X} also points into a confirm row table")
    end = cue.read_end(select, RECORDS[-1])
    slots = [(RECORDS[0], end - RECORDS[0]), (ROWS[0], rows_end - ROWS[0])]
    for start, size in slots:
        data[start - BASE : start - BASE + size] = bytes(size)

    tables: dict[bytes, int] = {}
    blobs = {}
    for i, (cells, layout) in enumerate(new):
        if layout not in tables:
            data += bytes(len(data) % 2)
            tables[layout] = BASE + len(data)
            data += layout
        blobs[f"frame{i}"] = cue.type6(cells, tables[layout])
    own_wait(data)
    if BASE + len(data) > FREE_END:
        raise ValueError("SELECT.Z grows past its free RAM")
    for name, at in cue.place(slots, blobs).items():
        data[at - BASE : at - BASE + len(blobs[name])] = blobs[name]
        entry = ENTRIES[int(name[-1])]
        struct.pack_into(">h", data, entry + 4 - BASE, at - cue.RECORD_BASE)

    code = cc.encode_cell(tiles.pop())
    first, last = stream(select, DONOR)
    if len(code) > last - first:
        raise ValueError("the beret cell does not fit the unused cell")
    out = {}
    for name, base in PACKS.items():
        pack = packs[name]
        out[name] = pack[: base + first] + code + pack[base + first + len(code) :]
    return bytes(data), out


def layout_size(data: bytes, at: int, count: int) -> int:
    """Bytes of the row table at AT that place COUNT cells."""
    size, left = 6, count - (struct.unpack_from(">h", data, at + 4)[0] & 0x3F) - 1
    while left > 0:
        left -= (struct.unpack_from(">h", data, at + size + 2)[0] & 0x3F) + 1
        size += 4
    return size


def main() -> None:
    select, folder = Path(sys.argv[1]).read_bytes(), Path(sys.argv[2])
    packs = {name: (folder / name).read_bytes() for name in PACKS}
    built, new = build(select, packs)
    print("SELECT.Z", len(select), "->", len(built))
    for entry in ENTRIES:
        kind, rows, cells = record(built, entry)
        print(f"entry {entry:08X} type {kind} rows {rows:08X} {len(cells)} cells")
    first, last = stream(built, DONOR)
    for name, base in PACKS.items():
        print(name, f"{base + first:#x}", new[name][base + first : base + last].hex())


if __name__ == "__main__":
    main()
