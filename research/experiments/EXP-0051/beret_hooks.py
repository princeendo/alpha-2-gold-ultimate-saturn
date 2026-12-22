"""Classic Cammy's beret overlay: hooks and grown files (CAM-017 Task 4).

usage: beret_hooks.py IMAGE-FILES-DIR OUT-DIR

Overlays are per frame (``plan``): in ``PL1E0.Z`` and ``PL1E1.Z`` every
frame entry that an animation record reaches (run format, flag ``xx04``,
drawn by variant C; cell lists, flag ``0000``, are rewritten as runs) and
whose own beret (``beret_masks.frame_masks``) is not empty gets a relocated
copy with one extra part per part holding beret pixels, at the end, at that
part's position and flip. Each overlay is a pre-masked copy of the part's
cell (that frame's beret pixels only), appended to ``PL1E_CHA.BIN`` as cell
``FIRST_NEW`` onward; frames whose (cell, mask) agree share one.
The copies go where the cell table was (records hold signed 16-bit offsets
from the first entry, ``FRAMES``); new layouts and the grown cell table
follow, and the table descriptor (``DESCRIPTOR``, copied to ``0x0600C06C``
and ``0x0600C16C``) is repointed. The slot allocator and decode list are
sized from the entry total, so the parts are real parts of the frame.
``poses=True`` (EXP-0069) adds the 74-record array of thrown poses that the
64-record limit of ``find_records`` skips, and the ``POSE_BOX`` berets.

Per part drawn by variant C (EXP-0051 Task 1):

1. ``emit_hook`` (in place at ``0x06011E6A``, 50 bytes): the stock decode-list
   append, a call to ``dispatcher``, and the stock run and part loops,
   rewritten shorter.
2. ``dispatcher`` (``0.BIN`` cave ``0x060498DC``): returns unless the cell is
   ``FIRST_NEW`` or later, the side (from the SRCA base, ``0xB000`` P1,
   ``0xD800`` P2) is a fighter and that side's mark ``+0x11F`` is 1 (classic);
   then sets the part's COLR to bank 510 (``(stock & 0xF800) | 0x510``).
   Alpha Cammy (mark 0) draws the overlay in her own bank: the same pixels.
"""

import struct
import sys
from importlib import import_module
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT.parent / "night_warriors_deluxe/tools/sh2"))

cc = import_module("research.experiments.EXP-0049.cha_codec")
sc = import_module("research.experiments.EXP-0049.set_census")
fs = import_module("research.experiments.EXP-0049.frame_set")
f = import_module("research.experiments.EXP-0051.facts")

NCELLS = 5920
FIRST_NEW = NCELLS + 1  # entry 5920 is the stock end entry (404,000)
DISPATCH = 0x060498DC
EMIT_END = 0x06011E9C  # variant D starts here
EMIT_STOCK = bytes.fromhex(
    "85fc700181fc53f570ff600d4000303c208163f173ff2f31633f23388d027801"
    "af7a000985f420088901af660009a1040009"
)
FRAMES = (0xB640, 0xDC4C)  # Z offsets of the frame entries
RECORDS = (0x5EA0, 0xB640)  # animation records lie here
DESCRIPTOR = 0x5E98  # absolute long: the cell table
Z_BASES = (0x060A2C00, 0x060BFC00)  # PL1E0.Z (P1), PL1E1.Z (P2)
Z_ROOM = 0x1D000  # P1's Z slot: Z_BASES[1] - Z_BASES[0]
CHA_ROOM = f.P2_SLOT_END - f.CHA_P2  # a P2 CHA ends at low RAM's end
SLOT_MARK = f.P1_OBJECT + 0x11F
COLR_KEEP, COLR_BANK = 0xF800, 0x0510


def emit_hook() -> bytes:
    a = import_module("asm").Assembler(f.EMIT_HOOK)
    for name, address in (
        ("part", 0x06011D82),
        ("run", 0x06011D64),
        ("done", 0x060120A4),
    ):
        a.labels[name] = address
    a.op(0x85FC)  # mov.w @(24,r15),r0   decode count
    a.op(0x53F5)  # mov.l @(20,r15),r3   decode list
    a.op(0x300C)  # add r0,r0
    a.op(0x0385)  # mov.w r8,@(r0,r3)    list[count] = cell (stock)
    a.op(0x4001)  # shlr r0
    a.add_imm(1, 0)
    a.mov_l_label("dispatch", 1)
    a.jsr(1)
    a.op(0x81FC)  # mov.w r0,@(24,r15)   count + 1 (delay slot)
    a.op(0x63F1)  # mov.w @r15,r3        cells left in the run
    a.dt(3)
    a.op(0x2F31)  # mov.w r3,@r15
    a.branch("bt/s", "next_run")
    a.add_imm(1, 8)  # next cell (stock delay slot)
    a.branch("bra", "part")
    a.nop()
    a.label("next_run")
    a.op(0x85F4)  # mov.w @(8,r15),r0    parts left
    a.tst(0, 0)
    a.branch("bt", "end")
    a.branch("bra", "run")
    a.nop()
    a.label("end")
    a.branch("bra", "done")
    a.nop()
    a.label("dispatch")
    a.long(DISPATCH)
    code = a.assemble()
    assert a.pc == EMIT_END, hex(a.pc)
    return code


def dispatcher() -> bytes:
    """r8 = cell, r12 = the next command; uses r0-r2."""
    a = import_module("asm").Assembler(DISPATCH)
    a.mov_w_label("first", 0)
    a.op(0x3802)  # cmp/hs r0,r8
    a.branch("bf", "ret")
    a.op(0x50F4)  # mov.l @(16,r15),r0   SRCA base
    a.op(0x4019)  # shlr8 r0
    a.op(0x4009)  # shlr2 r0
    a.op(0x8800 | 0xB000 >> 10)  # cmp/eq #0x2C,r0   P1
    a.branch("bt/s", "side")
    a.mov_imm(0, 1)
    a.op(0x8800 | 0xD800 >> 10)  # cmp/eq #0x36,r0   P2
    a.branch("bf", "ret")
    a.mov_imm(4, 1)
    a.label("side")  # r1 = side * 4
    a.mov_l_label("mark", 2)
    a.mov(1, 0)
    a.shll8(0)  # side * 0x400
    a.op(0x002C)  # mov.b @(r0,r2),r0    mark
    a.op(0x8801)  # cmp/eq #1,r0
    a.branch("bf", "ret")
    a.mov(12, 2)
    a.add_imm(6 - 32, 2)  # the part's COLR
    a.op(0x6021)  # mov.w @r2,r0
    a.op(0x4019)  # shlr8 r0
    a.op(0xC900 | COLR_KEEP >> 8)  # and #0xF8,r0
    a.op(0xCB00 | COLR_BANK >> 8)  # or #0x05,r0
    a.shll8(0)
    a.op(0xCB00 | COLR_BANK & 0xFF)  # or #0x10,r0
    a.op(0x2201)  # mov.w r0,@r2
    a.label("ret")
    a.rts()
    a.nop()
    a.label("first")
    a.word(FIRST_NEW)
    a.align4()
    a.label("mark")
    a.long(SLOT_MARK)
    code = a.assemble()
    assert len(code) == 64, len(code)
    return code


def overlay_tile(tile: bytes, mask: bytes) -> bytes:
    out = bytearray(128)
    for i in range(256):
        if mask[i // 8] & 0x80 >> i % 8:
            out[i // 2] |= tile[i // 2] & (0xF0 if i % 2 == 0 else 0x0F)
    return bytes(out)


def encode_layout(pos: list[tuple[int, int]]) -> bytes:
    """A layout (``frame_set.layout``) yielding ``pos``: rows of cells 16 px apart."""
    rows: list[list[tuple[int, int]]] = []
    for x, y in pos:
        row = rows[-1] if rows else None
        if row and len(row) < 64 and (x, y) == (row[-1][0] + 16, row[-1][1]):
            row.append((x, y))
        else:
            rows.append([(x, y)])
    (x0, y0), out = rows[0][0], b""
    last, y = (x0, y0), y0
    for i, row in enumerate(rows):
        dy, w = row[0][1] - y, len(row) - 1
        assert -512 <= dy < 512
        if i == 0:
            out += struct.pack(">3h", x0, y0, w)
        else:
            out += struct.pack(">hH", row[0][0] - last[0], (dy << 6 | w) & 0xFFFF)
        last, y = row[-1], row[0][1]
    return out


class Entry(NamedTuple):
    total: int
    flag: int
    layout: int  # absolute
    cells: tuple[tuple[int, int], ...]  # (cell, flip bits 14-15)
    size: int
    body: bytes  # the bytes after the 8-byte head


def parse_entry(data: bytes, at: int) -> Entry:
    total, flag, layout = struct.unpack_from(">HHI", data, at)
    if flag & 0xFF == 4:  # runs of (first cell | flips, length - 1)
        run_at, cells = at + 8, []
        while len(cells) < total:
            w, last = struct.unpack_from(">HH", data, run_at)
            run_at += 4
            cells += [(c, w >> 14) for c in range(w & 0x3FFF, (w & 0x3FFF) + last + 1)]
        assert len(cells) == total
        return Entry(
            total, flag, layout, tuple(cells), run_at - at, data[at + 8 : run_at]
        )
    assert flag == 0, hex(flag)  # one word per cell, padded to 4 cells
    words = struct.unpack_from(f">{total}H", data, at + 8)
    cells = [(w & 0x3FFF, w >> 14) for w in words]
    size = 8 + 2 * (-(-total // 4) * 4)
    return Entry(total, flag, layout, tuple(cells), size, data[at + 8 : at + size])


def new_entry(entry: Entry, overlays: list[tuple[int, int]], layout: int) -> bytes:
    """Run-format ``entry`` plus one single-cell run per (part, overlay cell),
    at the end, with that part's flip. A cell list (flag 0000) becomes a run
    entry (flag 0004), one run per cell: the part loop's first variant and
    variant C emit the same parts from the same layout (EXP-0051 "Cell lists")."""
    extra = [(new, entry.cells[k][1]) for k, new in overlays]
    if entry.flag == 0:
        flag, cells = 4, list(entry.cells) + extra
    else:
        flag, cells = entry.flag, extra
    head = struct.pack(">HHI", entry.total + len(extra), flag, layout)
    runs = b"".join(struct.pack(">HH", flip << 14 | c, 0) for c, flip in cells)
    return head + (b"" if entry.flag == 0 else entry.body) + runs


def find_records(
    z: bytes, base: int, starts: set[int], frames: int, region, limit: int = 64
) -> list[int]:
    """Animation records: 12 bytes, ``count, flags, frame offset (signed, from
    ``frames``)``, chained until flag bit 15; arrays found from absolute longs
    into ``region`` and from the end of a found array. Arrays longer than
    ``limit`` are skipped."""
    lo, hi = region

    def walk(p):
        rows = []
        while p + 12 <= hi and len(rows) < limit:
            count, flags, offset = struct.unpack_from(">HHh", z, p)
            if not (1 <= count <= 0xFFF and frames + offset in starts):
                return None
            rows.append(p)
            if flags & 0x8000:
                return rows
            p += 12
        return None

    longs = (
        int.from_bytes(z[x : x + 4], "big") - base for x in range(0, len(z) - 3, 2)
    )
    todo = sorted({p for p in longs if lo <= p < hi and p % 4 == 0})
    arrays: dict[int, list[int]] = {}
    while todo:
        p = todo.pop()
        if p not in arrays and (rows := walk(p)):
            arrays[p] = rows
            todo.append(rows[-1] + 12)
    return sorted({r for rows in arrays.values() for r in rows})


def grow_cha(cha: bytes, tiles, keys) -> tuple[bytes, list[int]]:
    """(new CHA, stream offset per (cell, mask) key), after the stock end."""
    out, offsets = bytearray(cha), []
    for cell, mask in keys:
        offsets.append(len(out))
        out += cc.encode_cell(overlay_tile(tiles[cell], mask))
    return bytes(out), offsets


# Entries (from FRAMES' start, both Z files) drawn upside down or sideways:
# ``top_beret`` picks a suit patch there and EXP-0049's ``sc.beret`` (largest
# hair share) the beret. Checked by eye on renders of all 16 frames where the
# two rules disagree (EXP-0051 "Per-frame masks"; D2FC, a cell list, from
# "Cell lists").
# shortcut: hand lists for PL1E's frames, replace with a rule if another
# fighter's set needs this.
HAIR_SHARE = frozenset({0xBC64, 0xC608, 0xC728, 0xCC18, 0xD2FC, 0xD4F8, 0xD504, 0xD530})
# The beret is hidden (face down): both rules mark a suit strip (EXP-0051
# "Cell lists").
NO_BERET = frozenset({0xD2CC})
# Frame-space boxes (x0, y0, x1, y1, inclusive) around a beret that merges
# with the suit or misses the hair; its 8-C pixels inside are the beret.
# Drawn by eye (EXP-0051 "Hand-boxed berets").
BERET_BOX = {
    0xBE2C: (-8, -96, 1, -88),
    0xCBBC: (-47, -2, -34, 3),
    0xD16C: (6, -79, 15, -74),
    0xD4D0: (38, -90, 43, -83),
    0xD4DC: (44, -46, 52, -38),
    0xD548: (52, -22, 60, -14),
}
# EXP-0069 (``poses``): thrown and "lost" poses, and frames where EXP-0051 took
# a sleeve or the suit, or missed beret pixels, drawn by eye the same way. These
# boxes win over the lists above. A tuple of boxes follows a sleeve's edge.
POSES_LIMIT = 128  # records; the longest array has 74
POSE_BOX: dict[int, tuple] = {
    0xBE00: (-6, -97, 5, -88),
    0xBE10: (-2, -91, 2, -89),
    0xBE2C: (-8, -96, 1, -91),
    0xC0CC: (19, -97, 32, -93),
    0xC300: (21, -87, 24, -85),
    0xC310: (20, -90, 28, -83),
    0xC31C: (-14, -73, -7, -66),
    0xC344: (-7, -21, 0, -14),
    0xC590: (
        (6, -93, 7, -93),
        (5, -92, 8, -92),
        (4, -91, 8, -91),
        (3, -90, 8, -90),
        (2, -89, 8, -89),
        (0, -88, 7, -88),
        (-1, -87, 6, -86),
        (0, -85, 3, -85),
    ),
    0xC5C4: (-43, -91, -32, -84),
    0xC62C: (15, -76, 24, -69),
    0xC810: (21, -87, 24, -85),
    0xCA04: (-40, -55, -28, -49),
    0xCA78: (35, -32, 37, -30),
    0xCA84: (32, -35, 36, -27),
    0xCABC: ((37, -63, 41, -60), (39, -59, 40, -59), (40, -58, 40, -58)),
    0xCAD0: ((-18, -12, -17, -11), (-19, -10, -16, -10)),
    0xCB10: ((53, -63, 57, -60), (55, -59, 56, -59), (56, -58, 56, -58)),
    0xCB28: ((-2, -12, -1, -11), (-3, -10, 0, -10)),
    0xCC0C: (-32, -6, -30, -4),
    0xCC30: (-19, -9, -18, -6),
    0xCC58: (-2, -23, 1, -22),
    0xCE8C: (-14, -73, -7, -66),
    0xCEE4: (-24, -55, -17, -54),
    0xCF98: (-44, -6, -33, 0),
    0xD180: (6, -31, 17, -29),
    0xD1A0: ((19, -13, 21, -11), (21, -10, 21, -10)),
    0xD1BC: (-8, -2, 2, 1),
    0xD1F4: (-14, -49, -7, -47),
    0xD26C: ((-22, -8, -20, -6), (-22, -9, -22, -9)),
    0xD2CC: (29, -6, 31, -4),
    0xD32C: (17, -9, 18, -6),
    0xD39C: (-2, -23, 1, -22),
    0xD4BC: (-1, -103, 9, -97),
    0xD4D0: (35, -88, 41, -83),
    0xD5E0: (-6, -6, 5, -1),
    0xD608: (33, -21, 41, -14),
    0xD628: (44, -60, 52, -54),
    0xD6F0: (28, -50, 36, -44),
    0xD714: (50, -4, 57, 4),
    0xD75C: (39, -12, 44, -4),
    0xD794: (-9, -6, 1, -1),
    0xD7CC: (-48, -9, -40, -1),
    0xD80C: (-58, -27, -50, -20),
    0xD964: (-56, -28, -48, -21),
    0xD9A4: (-74, -10, -67, -2),
    0xD9F8: (-58, -13, -52, -5),
}


def boxed(box):
    """A beret rule: the 8-C pixels inside ``box``, one box or several."""
    boxes = box if isinstance(box[0], tuple) else (box,)
    return lambda pix: {
        (x, y)
        for (x, y), p in pix.items()
        if 8 <= p <= 12
        and any(x0 <= x <= x1 and y0 <= y <= y1 for x0, y0, x1, y1 in boxes)
    }


def plan(zs, tiles, frames=FRAMES, records=RECORDS, poses=False):
    """(overlay keys (cell, mask), per Z {entry: [(part, overlay cell)]}): each
    entry a record reaches gets its own frame's beret
    (``frame_masks``); equal (cell, mask) pairs share one overlay cell."""
    bm = import_module("research.experiments.EXP-0051.beret_masks")
    keys: dict[tuple[int, bytes], int] = {}
    out = []
    boxes = BERET_BOX | POSE_BOX if poses else BERET_BOX
    hidden = NO_BERET - set(POSE_BOX) if poses else NO_BERET
    limit = POSES_LIMIT if poses else 64
    for z, base in zs:
        entries = parse_entries(z, frames)
        recs = find_records(z, base, set(entries), frames[0], records, limit)
        reached = {frames[0] + struct.unpack_from(">h", z, r + 4)[0] for r in recs}
        plans = {}
        for a in sorted(reached - hidden):
            e = entries[a]
            pos = fs.layout(z, e.layout - base, e.total)
            rule = sc.beret if a in HAIR_SHARE else bm.top_beret
            if a in boxes:
                rule = boxed(boxes[a])
            m = bm.frame_masks(e.cells, pos, tiles, rule)
            plans[a] = [
                (k, keys.setdefault((e.cells[k][0], mask), FIRST_NEW + len(keys)))
                for k, mask in m.items()
            ]
        out.append({a: p for a, p in plans.items() if p})
    return list(keys), out


def parse_entries(z: bytes, frames=FRAMES) -> dict[int, Entry]:
    entries, at = {}, frames[0]
    while at < frames[1]:
        entries[at] = parse_entry(z, at)
        at += entries[at].size
    assert at == frames[1]
    return entries


def grow_z(
    z,
    base,
    overlays,
    cha_offsets,
    cha_len,
    *,
    frames=FRAMES,
    records=RECORDS,
    descriptor=DESCRIPTOR,
    table=cc.TABLE_OFFSET,
    ncells=NCELLS,
    poses=False,
) -> bytes:
    """Z with relocated beret entries, new layouts and the grown table (module doc)."""
    assert int.from_bytes(z[descriptor : descriptor + 4], "big") == base + table
    assert len(z) == table + 3 * (ncells + 1)
    entries = parse_entries(z, frames)
    limit = POSES_LIMIT if poses else 64
    recs = find_records(z, base, set(entries), frames[0], records, limit)
    moved = sorted(overlays)
    new_at, at = {}, table
    for a in moved:
        new_at[a] = at
        at += len(new_entry(entries[a], overlays[a], 0))
    assert at - frames[0] <= 0x7FFF, hex(at)
    layouts: dict[bytes, int] = {}
    out, tail = bytearray(z[:table]), bytearray()
    for a in moved:
        e = entries[a]
        pos = fs.layout(z, e.layout - base, e.total)
        pos += [pos[k] for k, _ in overlays[a]]
        lay = encode_layout(pos)
        if lay not in layouts:
            layouts[lay] = at + len(tail)
            tail += lay + bytes(-len(lay) % 4)
        out += new_entry(e, overlays[a], base + layouts[lay])
    assert len(out) == at
    out += tail
    new_table = len(out)
    out += z[table:]
    out += b"".join(o.to_bytes(3, "big") for o in [*cha_offsets, cha_len])
    for r in recs:
        old = frames[0] + struct.unpack_from(">h", z, r + 4)[0]
        if old in new_at:
            struct.pack_into(">h", out, r + 4, new_at[old] - frames[0])
    out[descriptor : descriptor + 4] = (base + new_table).to_bytes(4, "big")
    return bytes(out)


def room(cha: bytes, zs: list[bytes]) -> None:
    """ValueError if a grown file would overrun its RAM slot."""
    if len(cha) > CHA_ROOM or any(len(z) > Z_ROOM for z in zs):
        raise ValueError(f"CHA {len(cha)} > {CHA_ROOM} or a Z > {Z_ROOM}")


def grow(cha, zs, tiles, poses=False):
    """(new CHA, new Z files) for ``zs`` = [(data, load base)]."""
    keys, overlays = plan(zs, tiles, poses=poses)
    new_cha, offsets = grow_cha(cha, tiles, keys)
    new_zs = [
        grow_z(z, b, ov, offsets, len(new_cha), poses=poses)
        for (z, b), ov in zip(zs, overlays, strict=True)
    ]
    room(new_cha, new_zs)
    return new_cha, new_zs


def hooks() -> list[tuple[str, str, int, bytes, bytes]]:
    """(title, file, address, stock, new), as ``design_hooks.hooks``."""
    return [
        ("B1 variant C emit hook", "0.BIN", f.EMIT_HOOK, EMIT_STOCK, emit_hook()),
        ("B2 overlay dispatcher", "0.BIN", DISPATCH, bytes(64), dispatcher()),
    ]


def listing(code: bytes, address: int) -> list[str]:
    decode = import_module("disasm").decode
    return [
        decode(code, address, pc)[1] for pc in range(address, address + len(code), 2)
    ]


def main() -> None:
    files, out = (Path(p) for p in sys.argv[1:3])
    out.mkdir(parents=True, exist_ok=True)
    z, cha, tiles, _frames = sc.load(files)
    z1 = (files / "PL1E1.Z").read_bytes()
    new_cha, (new_z0, new_z1) = grow(
        cha, list(zip([z, z1], Z_BASES, strict=True)), dict(enumerate(tiles))
    )
    for name, data in (
        ("PL1E_CHA.BIN", new_cha),
        ("PL1E0.Z", new_z0),
        ("PL1E1.Z", new_z1),
    ):
        (out / name).write_bytes(data)
        print(name, len(data), "bytes")
    print("CHA tail", len(new_cha) - len(cha), "bytes")


if __name__ == "__main__":
    main()
