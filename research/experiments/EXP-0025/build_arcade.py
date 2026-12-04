"""Build the private Gold image that lets unlocked Cammy play Arcade.

- SELECT.Z picks Cammy's roster table in Arcade as it already does in
  Training.
- The victory screen indexes 30-entry name, transfer-list, and layout
  tables by fighter ID. Two 0.BIN hooks give ID 1E her own entries. Her
  stock portrait script reads the layout 0x198 bytes past its pointer. Her
  portrait palette (0x06043DA0) and other ID-indexed victory data are
  already stock.
- CDMWUS1E.PAK is Bison's victory pack with chunk 1 replaced by Cammy's
  roster-portrait cells. A ninth 2 KiB chunk carries her layout and win
  quotes to the unused low-RAM gap 0x002EB800..0x002EBFFF.
- PL1E0.Z and PL1E1.Z point Cammy's four win-quote records at those
  quotes. They previously repeated Bison's.

usage: build_arcade.py SOURCE OUTPUT CATALOG PORTRAIT

PORTRAIT holds the 76 decompressed roster-portrait cells written by
capture_portrait.py from a stock VDP1 dump.
"""

import argparse
import hashlib
import itertools
import json
import shutil
import struct
import sys
from importlib import import_module
from pathlib import Path

from tools.disc import build_noop

ROOT = Path(__file__).resolve().parents[3]
USER = 2048
RAW = 2352
SELECT = "SELECT.Z"
SELECT_BASE = 0x06066000
STOCK_SELECT = "9573ad6248f6adf9a99d3cdc806ae7735ba46d6ef88b179ff2cc2b2834637813"
PROGRAM = "0.BIN"
PROGRAM_BASE = 0x06008000
STOCK_PROGRAM = "01f65b36014d66db8e5eed2186ef0a98f8ec908dfe6eb7524b29acb0bf64537d"
BISON_PACK = "CDMWUS0A.PAK"
STOCK_BISON_PACK = "2c1a193cf9145744f98b1628f985bd96229984efbfb2ebc51cf17e536c0bd67b"
CAMMY_PACK = "CDMWUS1E.PAK"
OVERLAYS = {"PL1E0.Z": 0x060A2C00, "PL1E1.Z": 0x060BFC00}
PORTRAIT_SHA256 = "8cc6166c6fa0ccae50db856010f8e2d815f406ba9297f1919cf06f74d7a3105e"

# Root directory and Track 1 layout of the pinned disc (EXP-0014).
PVD = 16
DIRECTORY = range(20, 30)
TAIL = 200_774
TRACK_END = 200_924
VOLUME_END = 204_607

# Tail of the roster-table chooser, reached only with the Cammy unlock set.
# r2=0x0604F384, r4=stock table, r5=Training byte (0x0604F3B4),
# r7=Akuma byte (0x0604F3B8), r14=Survival byte (0x0604F3B7).
GATE = 0x06068FD2
STOCK_GATE = bytes.fromhex(
    "6EEE 2EE8 8B0C 655E 2558 8902 D516 A011 0009 677E 2778 A00D 6543"
    "6EEE 2EE8 8901 A003 0009 655E 2558 8901 A003 6543 677E 2778 6543"
)
ARCADE_GATE = (
    bytes.fromhex(
        "2EE8"  # 06068FD2 tst r14,r14       Survival keeps the stock table.
        "8B0A"  # 06068FD4 bf 06068FEC
        "2558"  # 06068FD6 tst r5,r5         Training keeps its stock Cammy table.
        "8B05"  # 06068FD8 bf 06068FE6
        "2778"  # 06068FDA tst r7,r7         Akuma keeps the stock table.
        "8B06"  # 06068FDC bf 06068FEC
        "E02F"  # 06068FDE mov #0x2F,r0
        "002C"  # 06068FE0 mov.b @(r0,r2),r0 Versus byte at 0x0604F3B3.
        "2008"  # 06068FE2 tst r0,r0
        "8B02"  # 06068FE4 bf 06068FEC       Versus keeps the stock table.
        "D514"  # 06068FE6 mov.l @(0x06069038),r5  Cammy table 0x06082978.
        "A00D"  # 06068FE8 bra 06069006
        "0009"  # 06068FEA nop
        "A00B"  # 06068FEC bra 06069006      Also the unlock-clear path.
        "6543"  # 06068FEE mov r4,r5
    )
    + bytes.fromhex("0009") * 11
)  # 06068FF0..06069005 unreachable.

# Victory loader 0x0600DF98, winner's portrait path.
NAME_TABLE = 0x06045F98  # CDMWUSxx.PAK filename pointers
XFER_TABLE = 0x060454B0  # transfer-list pointers
LAYOUT_TABLE = 0x06045E30  # portrait layout pointers
BISON_XFER = 0x060451F8
NAME_CALL = 0x0600E09A
STOCK_NAME_CALL = bytes.fromhex("655C D031 4508 D231 1F51 055E 54F1 342C 4C0B 6442")
HOOK_NAME_CALL = bytes.fromhex("D332 430B 0009 4C0B 0009 0009 0009 0009 0009 0009")
NAME_LITERAL = 0x0600E164  # was XFER_TABLE, used only by NAME_CALL
LAYOUT_CALL = 0x0600E0CE
STOCK_LAYOUT_CALL = bytes.fromhex("633C 4308 023E")
HOOK_LAYOUT_CALL = bytes.fromhex("400B 633C 0009")  # jsr @r0; extu.b r3,r3; nop
LAYOUT_LITERAL = 0x0600E180  # was LAYOUT_TABLE, used only by the stock lookup
CAVE = 0x0600BF40
CAVE_END = 0x0600C000  # 0x0600C000 onward is live game data.

DATA = 0x002EB800  # zero during the stock victory screen
# The portrait object script CLDEMOW.Z 0x002F1770[1E] reads its layout at
# the layout pointer plus a frame offset. Stock IDs 00..13 use offset 0.
CLDEMOW = "CLDEMOW.Z"
CLDEMOW_BASE = 0x002EC000
OBJECT_SCRIPTS = 0x002F1770
CAMMY_FRAME_OFFSET = 0x0198
DATA_SIZE = 0x800
PALETTES = {0x620: 2, 0x630: 3, 0x640: 4}  # roster bank -> victory palette
OFFSET = (32, 16)  # victory position minus roster position (Bison, EXP-0025)
ORIGIN = (112, 96)  # layout origin on the victory screen
QUOTE_RECORDS = 0x5314  # four 20-byte records in both Cammy overlays
QUOTES = (
    ("Bison and I will laugh", "about this tonight..."),
    ("Don't mess with me.", "I have Shadaloo on my side!"),
    ("I am the strongest", "bodyguard in the world!"),
    ("The plan will be", "executed soon..."),
)
QUOTE_WIDTH = 39  # stock lines are centred with spaces to this width


def replace(data: bytearray, base: int, address: int, old: bytes, new: bytes) -> None:
    offset = address - base
    if data[offset : offset + len(old)] != old or len(old) != len(new):
        raise ValueError(f"unexpected original bytes at {address:#x}")
    data[offset : offset + len(new)] = new


def check(data: bytes, digest: str, name: str) -> None:
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"{name} does not match the pinned input")


def patch_select(select: bytes) -> bytes:
    check(select, STOCK_SELECT, SELECT)
    patched = bytearray(select)
    replace(patched, SELECT_BASE, GATE, STOCK_GATE, ARCADE_GATE)
    return bytes(patched)


def victory_cave(xfer: bytes) -> tuple[bytes, int]:
    sys.path.insert(0, str(ROOT.parent / "night_warriors_deluxe/tools/sh2"))
    a = import_module("asm").Assembler(CAVE)
    # In: r5 = winner ID byte. Out: r4 = filename, r5 = transfer list.
    a.label("name")
    a.extu_b(5, 5)
    a.mov(5, 0)
    a.op(0x881E)  # cmp/eq #0x1E,r0
    a.branch("bf", "stock_name")
    a.mov_l_label("cammy_name", 4)
    a.mov_l_label("cammy_xfer", 5)
    a.rts()
    a.nop()
    a.label("stock_name")
    a.op(0x4508)  # shll2 r5
    a.mov_l_label("xfer_table", 0)
    a.mov_l_label("name_table", 4)
    a.add(5, 4)
    a.mov_l_load(4, 4)
    a.rts()
    a.op(0x055E)  # mov.l @(r0,r5),r5
    # In: r3 = winner ID. Out: r2 = portrait layout. Keeps r1.
    a.label("layout")
    a.mov(3, 0)
    a.op(0x881E)  # cmp/eq #0x1E,r0
    a.branch("bf", "stock_layout")
    a.mov_l_label("cammy_layout", 2)
    a.rts()
    a.nop()
    a.label("stock_layout")
    a.op(0x4008)  # shll2 r0
    a.mov_l_label("layout_table", 2)
    a.add(0, 2)
    a.rts()
    a.mov_l_load(2, 2)
    a.align4()
    for label, value in (
        ("xfer_table", XFER_TABLE),
        ("name_table", NAME_TABLE),
        ("layout_table", LAYOUT_TABLE),
        ("cammy_layout", DATA - CAMMY_FRAME_OFFSET),
        ("cammy_name", "name_string"),
        ("cammy_xfer", "xfer_list"),
    ):
        a.label(label)
        a.long(value)
    a.label("name_string")
    a.data(f"{CAMMY_PACK}\0".encode().ljust(16, b"\0"))
    a.label("xfer_list")
    a.data(xfer)
    code = a.assemble()
    if CAVE + len(code) > CAVE_END:
        raise ValueError("victory cave overflows the free program bytes")
    return code, a.labels["layout"]


def pack_transfers(program: bytes) -> tuple[list[tuple[int, int]], bytes]:
    """Bison's eight chunks plus Cammy's layout and quote chunk."""
    entries = []
    offset = BISON_XFER - PROGRAM_BASE
    while True:
        size, dest = struct.unpack_from(">II", program, offset)
        entries.append((size, dest & 0x7FFFFFFF))
        offset += 8
        if dest & 0x80000000:
            break
    if len(entries) != 8 or entries[1] != (0x3000, 0x05C58000):
        raise ValueError("unexpected Bison victory transfer list")
    entries.append((DATA_SIZE, DATA))
    blob = b"".join(
        struct.pack(">II", size, dest | (0x80000000 if i == len(entries) - 1 else 0))
        for i, (size, dest) in enumerate(entries)
    )
    return entries, blob


def check_frame_offset(cldemow: bytes) -> None:
    (script,) = struct.unpack_from(
        ">I", cldemow, OBJECT_SCRIPTS - CLDEMOW_BASE + 0x1E * 4
    )
    (offset,) = struct.unpack_from(">H", cldemow, script - CLDEMOW_BASE + 4)
    if offset != CAMMY_FRAME_OFFSET:
        raise ValueError(f"unexpected Cammy portrait frame offset {offset:#x}")


def patch_program(program: bytes) -> bytes:
    check(program, STOCK_PROGRAM, PROGRAM)
    patched = bytearray(program)
    _, xfer = pack_transfers(program)
    cave, layout_entry = victory_cave(xfer)
    replace(patched, PROGRAM_BASE, CAVE, b"\xff" * len(cave), cave)
    replace(patched, PROGRAM_BASE, NAME_CALL, STOCK_NAME_CALL, HOOK_NAME_CALL)
    replace(
        patched,
        PROGRAM_BASE,
        NAME_LITERAL,
        XFER_TABLE.to_bytes(4, "big"),
        CAVE.to_bytes(4, "big"),
    )
    replace(patched, PROGRAM_BASE, LAYOUT_CALL, STOCK_LAYOUT_CALL, HOOK_LAYOUT_CALL)
    replace(
        patched,
        PROGRAM_BASE,
        LAYOUT_LITERAL,
        LAYOUT_TABLE.to_bytes(4, "big"),
        layout_entry.to_bytes(4, "big"),
    )
    return bytes(patched)


def centred(line: str) -> bytes:
    if len(line) > 30:
        raise ValueError(f"quote line too long: {line!r}")
    return (" " * ((QUOTE_WIDTH - len(line)) // 2) + line).encode("ascii") + b"\0"


def portrait_cells(portrait: bytes, layout: list[list[int]]):
    """Victory cells as (x, y, palette, 128-byte cell), row-major."""
    check(portrait, PORTRAIT_SHA256, "portrait cells")
    if len(portrait) != 128 * len(layout):
        raise ValueError("portrait cells and layout disagree")
    return [
        (
            x + OFFSET[0],
            y + OFFSET[1],
            PALETTES[bank],
            portrait[i * 128 : i * 128 + 128],
        )
        for i, (x, y, bank) in enumerate(layout)
    ]


def layout_record(cells) -> bytes:
    """Stock portrait layout: cell runs, then row placement."""
    runs = []
    for index, (_, _, palette, _) in enumerate(cells, start=1):
        if runs and runs[-1][1] == palette and runs[-1][0] + runs[-1][2] + 1 == index:
            runs[-1][2] += 1
        else:
            runs.append([index, palette, 0])
    rows: list[list[tuple[int, int]]] = []
    for x, y, _, _ in cells:
        if rows and rows[-1][0][1] == y:
            if x != rows[-1][-1][0] + 16:
                raise ValueError("portrait row has a gap")
            rows[-1].append((x, y))
        else:
            if rows and y != rows[-1][0][1] + 16:
                raise ValueError("portrait rows are not consecutive")
            rows.append([(x, y)])
    placement = struct.pack(
        ">hhH", rows[0][0][0] - ORIGIN[0], rows[0][0][1] - ORIGIN[1], len(rows[0]) - 1
    )
    for previous, row in itertools.pairwise(rows):
        placement += struct.pack(">hBB", row[0][0] - previous[-1][0], 4, len(row) - 1)
    header = struct.pack(">HHI", len(cells), 6, DATA + 8 + 6 * len(runs))
    return header + b"".join(struct.pack(">HHH", *run) for run in runs) + placement


def data_chunk(cells) -> tuple[bytes, list[tuple[int, int]]]:
    """Layout record, then centred quote lines; returns line addresses."""
    blob = bytearray(layout_record(cells))
    blob += b"\0" * (-len(blob) % 4)
    empty = DATA + len(blob)
    blob += b"\0"
    lines = []
    for first, second in QUOTES:
        pair = []
        for line in (first, second):
            pair.append(DATA + len(blob))
            blob += centred(line)
        lines.append(tuple(pair))
    if len(blob) > DATA_SIZE:
        raise ValueError("layout and quotes exceed the data chunk")
    return bytes(blob.ljust(DATA_SIZE, b"\0")), [(empty, 0), *lines]


def build_pack(bison: bytes, program: bytes, cells) -> tuple[bytes, list]:
    check(bison, STOCK_BISON_PACK, BISON_PACK)
    entries, _ = pack_transfers(program)
    chunks, offset = [], 0
    for size, _ in entries[:-1]:
        chunks.append(bytearray(bison[offset : offset + size]))
        offset += -(-size // USER) * USER
    if offset != len(bison):
        raise ValueError("Bison's pack does not match its transfer list")
    portrait = chunks[1][:128] + b"".join(cell for *_, cell in cells)
    if len(portrait) > len(chunks[1]):
        raise ValueError("portrait cells exceed chunk 1")
    chunks[1] = portrait.ljust(len(chunks[1]), b"\0")
    data, lines = data_chunk(cells)
    chunks.append(bytearray(data))
    pack = b"".join(bytes(c).ljust(-(-len(c) // USER) * USER, b"\0") for c in chunks)
    return pack, lines


def patch_quotes(overlay: bytes, base: int, lines) -> bytes:
    patched = bytearray(overlay)
    stock = struct.unpack_from(">20I", overlay, QUOTE_RECORDS)
    empty = stock[4]
    expected_counts = (0x02000000, 0x02000000, 0x02000000, 0x01000000)
    for index, count in enumerate(expected_counts):
        record = stock[index * 5 : index * 5 + 5]
        if record[0] != count or record[1] != 0 or record[-1] != empty:
            raise ValueError("unexpected stock quote record")
        if not all(base <= value < base + len(overlay) for value in record[2:]):
            raise ValueError("stock quote pointer outside the overlay")
    empty_line, _ = lines[0]
    for index, (first, second) in enumerate(lines[1:]):
        struct.pack_into(
            ">5I",
            patched,
            QUOTE_RECORDS + index * 20,
            0x02000000,
            0,
            first,
            second,
            empty_line,
        )
    return bytes(patched)


def both_endian(value: int) -> bytes:
    return value.to_bytes(4, "little") + value.to_bytes(4, "big")


def directory_records(data: bytes):
    offset = 0
    while offset < USER and data[offset]:
        end = offset + data[offset]
        if end > USER or end - offset < 34:
            raise ValueError("unexpected root directory record")
        yield data[offset:end]
        offset = end


def identifier(record: bytes) -> bytes:
    return record[33 : 33 + record[32]]


class Track:
    def __init__(self, handle):
        sys.path.insert(0, str(ROOT.parent / "sor_collection_saturn/tools/disc"))
        self.sector = import_module("iso_to_bin")
        self.handle = handle

    def read(self, lba: int) -> bytes:
        self.handle.seek(lba * RAW)
        raw = self.handle.read(RAW)
        self.sector.verify_mode1_sector(raw, lba)
        return raw[16 : 16 + USER]

    def write(self, lba: int, payload: bytes) -> None:
        raw = self.sector.encode_mode1_sector(payload.ljust(USER, b"\0"), lba)
        self.sector.verify_mode1_sector(raw, lba)
        self.handle.seek(lba * RAW)
        self.handle.write(raw)

    def replace_file(self, start: int, stock: bytes, patched: bytes) -> None:
        if len(stock) != len(patched):
            raise ValueError("patched files must keep their stock extents")
        for offset in range(0, len(stock), USER):
            original = stock[offset : offset + USER]
            payload = patched[offset : offset + USER]
            if payload == original:
                continue
            lba = start + offset // USER
            current = self.read(lba)
            if current[: len(original)] != original:
                raise ValueError(f"stock track differs from the catalog at LBA {lba}")
            self.write(lba, payload + current[len(payload) :])

    def add_file(self, name: str, payload: bytes, template_name: str) -> int:
        """Append a root-directory file before the Track 1 end padding (EXP-0014)."""
        volume = bytearray(self.read(PVD))
        if volume[80:88] != both_endian(VOLUME_END):
            raise ValueError("unexpected stock volume size")
        directory = [self.read(lba) for lba in DIRECTORY]
        rows = [row for data in directory for row in directory_records(data)]
        for index, row in enumerate(rows[1:], start=1):
            if identifier(row) < identifier(rows[index - 1]):
                raise ValueError("stock root directory ordering differs")
        tail = [self.read(lba) for lba in range(TAIL, TRACK_END)]
        if any(any(data) for data in tail):
            raise ValueError("nonzero user bytes in original Track 1 padding")
        article = f"{name};1".encode()
        template = next(
            row for row in rows if identifier(row) == template_name.encode()
        )
        entry = bytearray(template)
        if len(article) != entry[32]:
            raise ValueError("template identifier length differs")
        entry[2:10] = both_endian(TAIL)
        entry[10:18] = both_endian(len(payload))
        entry[33 : 33 + len(article)] = article
        position = next(i for i, row in enumerate(rows) if identifier(row) > article)
        rows.insert(position, bytes(entry))
        lba = TAIL
        for offset in range(0, len(payload), USER):
            self.write(lba, payload[offset : offset + USER])
            lba += 1
        cursor = 0
        for index, directory_lba in enumerate(DIRECTORY):
            data = bytearray()
            while cursor < len(rows) and len(data) + len(rows[cursor]) <= USER:
                data += rows[cursor]
                cursor += 1
            padded = bytes(data.ljust(USER, b"\0"))
            if padded != directory[index]:
                self.write(directory_lba, padded)
        if cursor != len(rows):
            raise ValueError("new file exceeds the stock directory extent")
        volume[80:88] = both_endian(VOLUME_END + lba - TAIL)
        self.write(PVD, bytes(volume))
        for data in tail:
            self.write(lba, data)
            lba += 1
        return TAIL


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("catalog", type=Path)
    parser.add_argument("portrait", type=Path, help="cells from capture_portrait.py")
    args = parser.parse_args()

    reader = import_module("research.experiments.EXP-0009.analyze_residency")
    names = {SELECT, PROGRAM, BISON_PACK, CLDEMOW, *OVERLAYS}
    files = reader.disc_files(args.catalog, names)
    check_frame_offset(files[CLDEMOW])
    lbas = {
        entry["path"].split(";")[0]: entry["lsn"]
        for entry in json.loads(args.catalog.read_text())["files"]
    }
    layout = json.loads(
        (Path(__file__).with_name("cammy_portrait_layout.json")).read_text()
    )
    cells = portrait_cells(args.portrait.read_bytes(), layout)
    pack, lines = build_pack(files[BISON_PACK], files[PROGRAM], cells)
    outputs = {
        SELECT: patch_select(files[SELECT]),
        PROGRAM: patch_program(files[PROGRAM]),
    }
    for name, base in OVERLAYS.items():
        outputs[name] = patch_quotes(files[name], base, lines)

    cue = build_noop.build_noop(args.source, args.output)
    try:
        with (args.output / build_noop.COMPONENTS[0].filename).open("r+b") as handle:
            track = Track(handle)
            for name, data in outputs.items():
                track.replace_file(lbas[name], files[name], data)
            lba = track.add_file(CAMMY_PACK, pack, "CDMWUS12.PAK;1")
    except BaseException:
        shutil.rmtree(args.output)
        raise
    for name, data in (*outputs.items(), (CAMMY_PACK, pack)):
        print(f"{name} {len(data)} {hashlib.sha256(data).hexdigest()}")
    print(f"{CAMMY_PACK} LBA {lba}")
    print(cue)


if __name__ == "__main__":
    main()
