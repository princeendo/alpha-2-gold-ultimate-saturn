"""Classic Cammy's green suit and red beret on the VS screen and in the
Arcade pre-fight exchanges (CAM-032, CAM-028; EXP-0067).

usage: portrait_beret.py           print the two new 0.BIN blocks as a listing

Both screens draw the roster portrait's cells with three palettes of the
human's (or, on the VS screen, each side's) colour variant. Its beret shares
the second palette's indices 9-15 with the collar, so the beret cells move to
a bank of their own; the classic mark (slot ``+0x11F`` = 1, EXP-0051) picks
the classic colours (``EXP-0065/winner_beret.py`` ``classic_blob``). Plain
Cammy's new bank holds her second palette, so she draws as before.

VS screen. The object setup ``0x0602AB4C`` saves banks ``0x6B``-``0x6D`` (P2
``0x70``-``0x72``) and copies the variant's three blocks to ``0x6D``-``0x6F``
(P2 ``0x72``-``0x74``). ``VS`` rewrites its source choice in place: IDs below
``0x18`` and ``0x18``-``0x1D`` keep their stock source, and Cammy (``1E``)
first copies her beret block to ``0x6B`` (P2 ``0x70``), one of the saved
banks. ``STDEMO.PAK`` holds the cells' record: its first run (cells 0-10, the
beret and hair cells that do not use 9-15) moves from palette 3 to 0, and the
classic colours go into 336 bytes of ``FF`` padding, which VDP1 VRAM holds at
``0x05C5AEB0`` while the screen is up. The copy moves three blocks, so the
two banks after the beret's also change; the stock copies that follow
rewrite all but P2's ``0x71``, which this screen does not draw and which is
among the saved banks.

Exchanges. The setup ``0x06024528`` copies the human's three blocks from
``BDMUS1E.PAK``'s third chunk to banks ``0x75``-``0x77`` and the opponent's to
``0x78``-``0x7A`` in six written-out calls. ``DEMO`` makes them a loop and, for
Cammy, first fills bank ``0x7F`` (palette 10) for her beret cells. The pack
holds the classic colours at ``+0xC0`` of her block.

As on the select screen (EXP-0056), 8 pixels of her right eye share the
collar's palette and indices (cell 12) and take the collar's greens.
"""

import hashlib
import struct
import sys
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT.parent / "night_warriors_deluxe/tools/sh2"))
Assembler = import_module("asm").Assembler
win = import_module("research.experiments.EXP-0065.winner_beret")

PROGRAM_BASE = win.PROGRAM_BASE
CAMMY_ID, MARK = win.CAMMY_ID, win.MARK
DEMO = (0x0602486A, 0x060248B8)  # six bank copies, then bra to DEMO_END
DEMO_END = 0x060248F2
VS = (0x0602ABC8, 0x0602AC1A)  # source choice and copy, before the name palette
COPY = 0x0602A480  # r5 * 0x120 + slot variant * 0x60 + r6 -> r7, 0x60 bytes
# Pinned stock bytes: the demo copies with their pool, the VS setup with its
# pool, COPY with its tail, Cammy's two variants and her offset word.
PINNED = (
    (DEMO[0], 0x060248C0),
    (0x0602AB4C, 0x0602AC94),
    (COPY, 0x0602A4DE),
    (0x06043DA0, 0x06043E60),
    (0x0604F1E8, 0x0604F1EA),
)
STOCK_SHA256 = "98c837054513db2ff21e09882090779f6ac11e9f7bc352e48e2b645bd5b1d7e1"
# Existing literals the new code reads. LONG_BLOB held the copy routine's
# second entry, 0x0602A4B4, which only the replaced code used.
DEMO_A2, VS_A2 = 0x060248BC, 0x0602AC62  # 0x00A2 (ID)
LONG_OFFSETS, LONG_TABLE = 0x0602AC6C, 0x0602AC70  # 0x0604F1AC, 0x060437A0
LONG_BLOB, LONG_VRAM, LONG_COPY = 0x0602AC74, 0x0602AC78, 0x0602AC7C

PACK = "STDEMO.PAK"
PACK_SHA256 = "a5b53a809afe679620a43cc97161e7c7d85ce7d3c37d057ff32341b8017b3a6e"
CHUNK, CHUNK_VRAM = 0xD800, 0x05C44000  # file offset and address of chunk 4
RECORD = 0x24114  # Cammy's 76-cell record (0x05C5A914)
BLOB = 0x05C5AEB0
RUN = bytes.fromhex("06550003000a")  # first cell, palette 3, 11 cells
NEW_RUN = bytes.fromhex("06550000000a")

Cell = tuple[int, int, int, bytes]  # x, y, palette, 128 bytes
RUN_CELLS = 11  # roster cells 0-10
DEMO_PALETTE = 10  # bank 0x75 + 10
DEMO_BLOB = 0xC0  # in the human block, after her two plain variants


def demo_block() -> bytes:
    """r8 = bank copy (r4 source, r5 group, r6 bank; r4 ends 32 on), r10 / r13 =
    human / opponent source pointers, r1 = opponent source, r14 = game state."""
    a = Assembler(DEMO[0])
    a.labels.update(A2=DEMO_A2, END=DEMO_END)
    a.mov_l_store(1, 13)
    a.mov_imm(0x78, 0)
    a.op(0x01EE)  # mov.l @(r0,r14),r1   human slot
    a.mov_w_label("A2", 0)
    a.op(0x021C)  # mov.b @(r0,r1),r2   ID
    a.add_imm(MARK - 0xA2, 0)
    a.op(0x011C)  # mov.b @(r0,r1),r1   classic mark
    a.mov_l_load(10, 4)
    a.mov(2, 0)
    a.op(0x8800 | CAMMY_ID)  # cmp/eq #0x1E,r0
    a.branch("bf", "copies")
    a.mov(1, 0)
    a.op(0x8801)  # cmp/eq #1,r0
    a.branch("bf/s", "beret")
    a.mov_imm(32, 3)  # plain: her second block
    a.mov_imm(96, 3)
    a.shll(3)  # classic: + 0xC0, and its beret block is 0xC0 further
    a.add(3, 4)
    a.mov_l_store(4, 10)
    a.label("beret")
    a.add(3, 4)
    a.mov_imm(5 + DEMO_PALETTE, 6)
    a.jsr(8)
    a.mov_imm(7, 5)
    a.mov_l_load(10, 4)
    a.label("copies")
    a.mov_imm(5, 11)
    a.label("next")
    a.mov(11, 6)
    a.jsr(8)
    a.mov_imm(7, 5)
    a.add_imm(1, 11)
    a.mov(11, 0)
    a.op(0x8808)  # cmp/eq #8,r0
    a.branch("bf", "same")
    a.mov_l_load(13, 4)
    a.label("same")
    a.op(0x880B)  # cmp/eq #11,r0
    a.branch("bf", "next")
    a.branch("bra", "END")
    a.nop()
    return _fill(a.assemble(), DEMO)


def vs_block() -> bytes:
    """r13 = slot, r12 = the side's first saved bank; falls out at VS[1]."""
    a = Assembler(VS[0])
    a.labels.update(A2=VS_A2, OFFSETS=LONG_OFFSETS, TABLE=LONG_TABLE)
    a.labels.update(BLOB=LONG_BLOB, VRAM=LONG_VRAM, COPY=LONG_COPY)
    a.mov_w_label("A2", 0)
    a.op(0x05DC)  # mov.b @(r0,r13),r5   ID
    a.extu_b(5, 5)
    a.mov_l_label("VRAM", 6)
    a.mov_imm(0x18, 3)
    a.op(0x3533)  # cmp/ge r3,r5
    a.branch("bf", "copy")
    a.mov(5, 0)
    a.shll(0)
    a.mov_l_label("OFFSETS", 1)
    a.mov_w_index(1, 1)  # mov.w @(r0,r1),r1
    a.mov_l_label("TABLE", 6)
    a.add(1, 6)
    a.op(0x8800 | 2 * CAMMY_ID)  # cmp/eq #0x3C,r0
    a.branch("bf/s", "copy")
    a.mov_imm(0, 5)  # the table's blocks are not indexed by ID * 0x120
    a.mov_w_label("A2", 0)
    a.add_imm(MARK - 0xA2, 0)
    a.op(0x00DC)  # mov.b @(r0,r13),r0   classic mark
    a.op(0x8801)  # cmp/eq #1,r0
    a.branch("bf/s", "beret")
    a.mov_imm(32, 3)
    a.mov_l_label("BLOB", 6)
    a.mov_imm(96, 3)
    a.shll(3)
    a.label("beret")
    a.op(0x2F66)  # mov.l r6,@-r15
    a.add(3, 6)
    a.mov(12, 7)
    a.mov_l_label("COPY", 2)
    a.jsr(2)
    a.mov(13, 4)
    a.op(0x66F6)  # mov.l @r15+,r6
    a.mov_imm(0, 5)
    a.label("copy")
    a.mov(12, 7)
    a.mov_l_label("COPY", 2)
    a.add_imm(64, 7)
    a.jsr(2)
    a.mov(13, 4)
    return _fill(a.assemble(), VS)


def _fill(code: bytes, span: tuple[int, int]) -> bytes:
    size = span[1] - span[0]
    if len(code) > size:
        raise ValueError(f"{span[0]:08X} needs {len(code)} bytes, has {size}")
    return code + b"\x00\x09" * ((size - len(code)) // 2)


def blocks() -> list[tuple[int, bytes]]:
    return [
        (DEMO[0], demo_block()),
        (VS[0], vs_block()),
        (LONG_BLOB, struct.pack(">I", BLOB)),
    ]


def stock_digest(program: bytes) -> str:
    digest = hashlib.sha256()
    for lo, hi in PINNED:
        digest.update(program[lo - PROGRAM_BASE : hi - PROGRAM_BASE])
    return digest.hexdigest()


def build(program: bytes) -> bytes:
    if stock_digest(program) != STOCK_SHA256:
        raise ValueError("portrait palette code or Cammy colour bytes are not stock")
    out = bytearray(program)
    for lo, new in blocks():
        out[lo - PROGRAM_BASE : lo - PROGRAM_BASE + len(new)] = new
    return bytes(out)


def patch_stdemo(pack: bytes, program: bytes) -> bytes:
    """The VS record's beret run on palette 0, and the classic colours."""
    if hashlib.sha256(pack).hexdigest() != PACK_SHA256:
        raise ValueError(f"{PACK} is not stock")
    out = bytearray(pack)
    at = BLOB - CHUNK_VRAM + CHUNK
    for offset, old, new in (
        (RECORD + 8, RUN, NEW_RUN),
        (at, b"\xff" * win.BLOB_SIZE, win.classic_blob(program)),
    ):
        if out[offset : offset + len(old)] != old:
            raise ValueError(f"{PACK} differs at {offset:#x}")
        out[offset : offset + len(new)] = new
    return bytes(out)


def demo_cells(cropped: list[Cell], cells: list[Cell]) -> list[Cell]:
    """The exchange portrait's cells with the beret run on ``DEMO_PALETTE``."""
    run = {cell for *_, cell in cells[:RUN_CELLS]}
    out = []
    for x, y, palette, cell in cropped:
        if cell in run:
            if palette != 1:
                raise ValueError(f"beret cell at ({x}, {y}) is on palette {palette}")
            palette = DEMO_PALETTE
        out.append((x, y, palette, cell))
    return out


def demo_colours(pack: bytes, human: bytes, program: bytes) -> bytes:
    """BDMUS1E.PAK with the classic colours in her chunk-3 block ``human``,
    after two plain variants: hers (slot ``+0xCC``) is only 0 or 1 (EXP-0047)."""
    blob = win.classic_blob(program)
    if pack.count(human) != 1 or DEMO_BLOB + len(blob) > len(human):
        raise ValueError("Cammy's exchange palette block is not where expected")
    at = pack.index(human) + DEMO_BLOB
    return pack[:at] + blob + pack[at + len(blob) :]


def main() -> None:
    decode = import_module("disasm").decode
    for lo, new in blocks()[:2]:
        for pc in range(lo, lo + len(new), 2):
            print(
                f"{pc:08X} {new[pc - lo : pc - lo + 2].hex()} {decode(new, lo, pc)[1]}"
            )


if __name__ == "__main__":
    main()
