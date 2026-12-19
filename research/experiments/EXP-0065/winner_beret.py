"""Classic Cammy's green suit and red beret on the WINNER screen (CAM-027).

usage: winner_beret.py           print the two new 0.BIN blocks as a listing

``build(program)`` is the builder step (``build_combined --winner-beret on``):
it rewrites two ranges of the WINNER portrait palette loader in a built
``0.BIN`` and refuses any other bytes there. ``winner_cells`` and
``patch_pack`` change Cammy's own ``CDMWUS1E.PAK`` (EXP-0025) to match.

Stock (EXP-0065): the loader copies three 32-byte colour blocks through
``0x0601B500`` (r4 source, r5 group ``6``, r6 bank, r12 = ``0xB``) into banks
``0x6B``-``0x6D``, the portrait's victory palettes 2-4 (P1; for P2, group
``7`` and r12 = 0 give ``0x70``-``0x72``). For IDs >= ``0x18``
the source is ``0x060437A0`` + the per-ID word at ``0x0604F1AC`` + colour
variant (``+0xCC``) * ``0x60``; Cammy's (``1E``) is ``0x06043DA0`` + v * ``0x60``.
Two copies of that address code exist (``0x0602A9F4`` for the VRAM-resource
mode, ``0x0602AA78`` for the RAM-resource mode); they differ only in the
base used for IDs < ``0x18``.

New: both entries share one copy of the address code (block A), which frees
block B. For ID ``1E`` only, before the stock copies, the hook writes bank
``0x6F`` (palette 6; P2 ``0x74``) with her bank-1 colours and bank ``0x6E``
(palette 5; P2 ``0x73``)
with her bank-1 colours, or, when the human's classic mark (``+0x11F``,
EXP-0051) is 1, with the classic beret block; classic also takes its three
stock-copied banks from the classic block (green sweater and collar). The
classic block lives in ``CDMWUS1E.PAK``'s data chunk at ``0x002EBEC0``, traced
loaded on the RAM-mode (human winner) path (a CPU winner's victory loader
loads a ``CDMLUSxx.PAK`` pack instead in EXP-0056 (kept) and EXP-0026
(archived) runs; which
loader entry those took is not traced), so the hook keeps the entry
base r1 on the stack and takes the classic path only when it is
``LONG_RAM``'s ``0x002F1A4C``; on the VRAM-mode (CPU winner, ``0x0604630D``
non-zero, or challenger) entry, classic Cammy keeps her stock colours. Her
WINNER layout puts the beret cells on palette 5 and the eye cell that shares
bank 1's indices 9-15 on palette 6, so plain Cammy should draw as before
(inferred: her new banks hold her ``0x6C`` colours; not compared by shot).
On the EXP-0061 control image (no hook), banks ``0x6E``/``0x6F`` were free of
plainly drawn users (no pixel turned the pure paint colour) at one sampled
frame each of the P1 WINNER and map screens (EXP-0065 ``bank_paint.py``),
and ``0x73``/``0x74`` at one sampled frame of a P2
WINNER screen.
"""

import hashlib
import struct
import sys
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT.parent / "night_warriors_deluxe/tools/sh2"))
Assembler = import_module("asm").Assembler
select = import_module("research.experiments.EXP-0056.select_cue")

PROGRAM_BASE = 0x06008000  # 0.BIN load address
A = (0x0602A9F4, 0x0602AA42)  # VRAM-mode code; bf 0x0602A9E2/EA, fall-through F2
B = (0x0602AA78, 0x0602AAC4)  # RAM-mode address code; entry from 0x0602A9F2
# Pinned stock bytes: the loader to 0x0602AB33 (entries, A, B, the pool after
# A, the copies and epilogue from RESUME and the head of its last pool,
# 0x0602AB28..33, which holds LONG_RAM; the rest of that pool, 0x0602AB34..4B,
# is not pinned and the hook reads none of it), Cammy's two colour variants
# and her offset word, which DELTA and the classic blob assume.
LOADER = (0x0602A934, 0x0602AB34)
PINNED = (LOADER, (0x06043DA0, 0x06043E60), (0x0604F1E8, 0x0604F1EA))
STOCK_SHA256 = "a0a511a8615cc395f65fd052f1af722d46a6f1c69bb1e8735c30d10b456dff8e"
RESUME = 0x0602AAC4  # the three stock bank copies from r9
COMMON = A[0] + 2  # block A after its base load
CAMMY = B[0] + 6  # the hook, after block B's base load, branch and nop
# Existing literals the new code reads (pools left unchanged).
WORD_A2, WORD_CC = 0x0602AA4A, 0x0602AA4C  # 0x00A2 (ID), 0x00CC (variant)
LONG_VRAM, LONG_RAM = 0x0602AA74, 0x0602AB30  # 0x05C74F84, 0x002F1A4C
CAMMY_ID, MARK = 0x1E, 0x011F
STOCK_TABLE = 0x06043DA0  # Cammy's two 0x60-byte variants
VARIANTS = 2

# Pack data chunk (EXP-0025 build_arcade: loaded to 0x002EB800, 0x800 bytes).
DATA, DATA_SIZE = 0x002EB800, 0x800
BLOB_OFFSET = 0x6C0  # zero in the built chunk (checked)
BLOB = DATA + BLOB_OFFSET
BERET_BLOCK = 0xC0  # beret bank of variant v at BLOB + v * 0x60 + 0xC0
BLOB_SIZE = 0x140
DELTA = (BLOB - STOCK_TABLE) & 0xFFFFFFFF  # stock source -> classic source

# WINNER layout cells (cammy_portrait_layout.json order) on victory palette 3
# (grouping by eye from cell positions and shots):
BERET_CELLS = (0, 1, 3, 4, 5, 9, 10)  # indices 9-15 are the beret
EYE_CELLS = (12,)  # indices 9-15 are her right eye (stays blue)
BERET_PALETTE, EYE_PALETTE = 5, 6  # banks 0x6E, 0x6F


def _r(op: int, n: int = 0, m: int = 0) -> int:
    return op | n << 8 | m << 4


def block_a() -> bytes:
    """Shared address code: r1 = base for IDs < 0x18, result in r9."""
    a = Assembler(A[0])
    a.labels.update(VRAM=LONG_VRAM, A2=WORD_A2, CC=WORD_CC, RESUME=RESUME, CAMMY=CAMMY)
    a.mov_l_label("VRAM", 1)
    a.mov_w_label("A2", 0)  # COMMON
    a.op(_r(0x000C, 2, 13))  # mov.b @(r0,r13),r2   ID
    a.extu_b(2, 2)
    a.mov_w_label("CC", 0)
    a.op(_r(0x000C, 3, 13))  # mov.b @(r0,r13),r3   variant
    a.mov(3, 0)
    a.shll(3)
    a.add(0, 3)  # 3v
    a.op(_r(0x4008, 3))  # shll2 r3
    a.op(_r(0x4008, 3))  # shll2 r3 -> 48v (signed, as stock)
    a.mov_imm(24, 0)
    a.op(_r(0x3003, 2, 0))  # cmp/ge r0,r2
    a.branch("bf", "low")
    a.shll(3)  # 96v
    a.mov(2, 0)
    a.shll(0)
    a.mov_w_index(6, 5)  # mov.w @(r0,r6),r5   per-ID offset
    a.add(3, 5)
    a.op(_r(0x600D, 5, 5))  # extu.w r5,r5
    a.op(_r(0x4001, 5))  # shlr r5
    a.shll(5)
    a.mov(4, 9)  # r4 = 0x060437A0 (set before both entries)
    a.add(5, 9)
    a.mov(2, 0)
    a.op(0x8800 | CAMMY_ID)  # cmp/eq #0x1E,r0
    a.branch("bt", "CAMMY")
    a.branch("bra", "RESUME")
    a.nop()
    a.label("low")
    a.add(3, 5)  # r5 = ID * 0x120 (computed before both entries) + 48v
    a.op(_r(0x600D, 9, 5))  # extu.w r5,r9
    a.shll(9)
    a.branch("bra", "RESUME")
    a.add(1, 9)
    code = a.assemble()
    assert len(code) <= A[1] - A[0], len(code)
    return code + b"\x00\x09" * ((A[1] - A[0] - len(code)) // 2)  # nop fill


def block_b() -> bytes:
    """RAM-mode entry, then the Cammy hook (r9 = her stock source)."""
    a = Assembler(B[0])
    a.labels.update(RAM=LONG_RAM, COMMON=COMMON, RESUME=RESUME)
    a.mov_l_label("RAM", 1)
    a.branch("bra", "COMMON")
    a.nop()
    assert a.pc == CAMMY
    a.op(_r(0x2006, 15, 1))  # mov.l r1,@-r15   entry base (RAM or VRAM mode)
    a.mov(9, 4)  # bank 0x6F <- her bank 1 (the eye cell, both forms)
    a.add_imm(32, 4)
    a.mov(12, 6)
    a.add_imm(4, 6)
    a.jsr(10)  # 0x0601B500 (r10), group r11
    a.mov(11, 5)
    a.op(_r(0x6006, 1, 15))  # mov.l @r15+,r1
    a.mov(9, 4)  # bank 0x6E <- her bank 1, or the classic beret block
    a.add_imm(32, 4)
    a.mov_w_label("mark", 0)
    a.op(_r(0x000C, 0, 13))  # mov.b @(r0,r13),r0   classic mark
    a.op(0x8801)  # cmp/eq #1,r0
    a.branch("bf", "fourth")
    a.mov_l_label("RAM", 0)  # Blob traced loaded only on the RAM entry.
    a.op(_r(0x3000, 0, 1))  # cmp/eq r1,r0
    a.branch("bf", "fourth")
    a.mov_l_label("delta", 0)
    a.add(0, 9)  # classic source: BLOB + v * 0x60
    a.mov(9, 4)
    a.add_imm(96, 4)
    a.add_imm(96, 4)  # + 0xC0: classic beret block
    a.label("fourth")
    a.mov(12, 6)
    a.add_imm(3, 6)
    a.jsr(10)
    a.mov(11, 5)
    a.branch("bra", "RESUME")
    a.nop()
    a.label("mark")
    a.word(MARK)
    a.align4()
    a.label("delta")
    a.long(DELTA)
    code = a.assemble()
    assert len(code) <= B[1] - B[0], len(code)
    return code + b"\x00\x09" * ((B[1] - B[0] - len(code)) // 2)  # nop fill


def blocks() -> list[tuple[int, bytes]]:
    return [(A[0], block_a()), (B[0], block_b())]


def stock_digest(program: bytes) -> str:
    digest = hashlib.sha256()
    for lo, hi in PINNED:
        digest.update(program[lo - PROGRAM_BASE : hi - PROGRAM_BASE])
    return digest.hexdigest()


def build(program: bytes) -> bytes:
    if stock_digest(program) != STOCK_SHA256:
        raise ValueError("WINNER loader or Cammy colour bytes are not stock")
    out = bytearray(program)
    for lo, new in blocks():
        out[lo - PROGRAM_BASE : lo - PROGRAM_BASE + len(new)] = new
    return bytes(out)


def winner_cells(cells: list) -> list:
    """The victory cells with the beret and eye cells moved to their banks."""
    out = list(cells)
    for indices, palette in ((BERET_CELLS, BERET_PALETTE), (EYE_CELLS, EYE_PALETTE)):
        for i in indices:
            x, y, old, cell = out[i]
            if old != 3:
                raise ValueError(f"cell {i} is on palette {old}, not 3")
            out[i] = (x, y, palette, cell)
    return out


def classic_blob(program: bytes) -> bytes:
    """Classic colours per variant: three banks, then the beret banks."""
    blob = bytearray(BLOB_SIZE)
    for v in range(VARIANTS):
        at = STOCK_TABLE - PROGRAM_BASE + v * 0x60
        words = list(struct.unpack_from(">48H", program, at))
        bank1 = words[16:32]
        words[10:16] = select.SWEATER
        words[16 + 9 : 32] = select.COLLAR
        struct.pack_into(">48H", blob, v * 0x60, *words)
        beret = bank1[:9] + list(select.BERET)
        struct.pack_into(">16H", blob, v * 0x60 + BERET_BLOCK, *beret)
    return bytes(blob)


def patch_pack(pack: bytes, program: bytes) -> bytes:
    """Put the classic colours in the pack's data chunk (its last sector)."""
    out = bytearray(pack)
    at = len(out) - DATA_SIZE + BLOB_OFFSET
    if any(out[at : at + BLOB_SIZE]):
        raise ValueError("the data chunk is not free at the classic colours")
    out[at : at + BLOB_SIZE] = classic_blob(program)
    return bytes(out)


def main() -> None:
    decode = import_module("disasm").decode
    image = bytearray(0x200)
    for lo, new in blocks():
        image[lo - A[0] : lo - A[0] + len(new)] = new
    for address, fmt, value in (  # the stock literals the new code reads
        (WORD_A2, ">H", 0xA2),
        (WORD_CC, ">H", 0xCC),
        (LONG_VRAM, ">I", 0x05C74F84),
        (LONG_RAM, ">I", 0x002F1A4C),
    ):
        struct.pack_into(fmt, image, address - A[0], value)
    longs = {  # mov.l literals: the decoder marks only their first halfword
        int(text.split("@(")[1].split(")")[0], 16)
        for lo, new in blocks()
        for pc in range(lo, lo + len(new), 2)
        if (text := decode(bytes(image), A[0], pc)[1]).startswith("mov.l @(")
    }
    for lo, new in blocks():
        print(f"block {lo:08X} {len(new)} bytes {new.hex()}")
        for pc in range(lo, lo + len(new), 2):
            if pc - 2 in longs:
                continue
            if pc in longs:
                value = struct.unpack_from(">I", image, pc - A[0])[0]
                print(f"  {pc:08X} .long 0x{value:08X}")
                continue
            print(f"  {pc:08X} {decode(bytes(image), A[0], pc)[1]}")


if __name__ == "__main__":
    main()
