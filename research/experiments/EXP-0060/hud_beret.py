"""Classic Cammy's red beret in the timer portrait (CAM-020, option A).

usage: hud_beret.py           print the three new blocks and their listing

``build(program)`` is the builder step (``build_combined --hud-beret on``):
it replaces three ranges of the fight HUD block in a built ``0.BIN`` and
refuses any other bytes there.

Stock (EXP-0060 Task 1): ``0x060106F2..0x060107FF`` emits eight HUD sprites
through the one-sprite emitter ``0x06010AB0`` (r4 CMDCTRL, r5 COLR, r6 SRCA,
r7 size, then x and y pushed as longs), every value a literal. The P1 face
is COLR ``0x1700``, SRCA ``0x85ED``, size ``0x0621`` at (128, 0); P2's is
``0x16B0``/``0x868D``, flipped, at (176, 0).

New: the same eight sprites in the same order from a table (``SPRITES``),
which frees room for ``hook``. After each face (size ``0x0621``) the hook
tests the side's classic mark (``0x0604F6A3`` + side * ``0x400``, as
EXP-0051) and, for classic, draws the face's rows 0-11 again in VDP1
look-up-table mode (PMOD ``0x0088``): the side's 16-entry table at VDP1
``0x432C0`` + side * 32 maps 8-C to bank ``0x51`` (R2, codes
``0x1518..0x151C``) and every other index to the stock code (COLR + i).
Only the beret uses 8-C in rows 0-11, so only the beret changes.

The tables lie in ``0x432C0..0x432FF``, between P1's chin image and P2's
face block (zero in the EXP-0060 fight dumps, read by no fight sprite); the
hook rewrites its side's table every frame it draws. The
emitter's PMOD is a literal (``0x0080``), so the hook enters the emitter
after that load (``0x06010ABE``) with r2 = ``0x0088``, having done its
first six instructions itself.

Space: block A ``0x060106F2..0x0601078B`` (loop, table, hook part 1),
block B ``0x0601078E..0x0601079F`` (A's literals, keeping the stock
``0x1690`` and ``0x0621`` words where they were, and the hook's ``rts``),
block C ``0x060107D4..0x060107FF`` (hook part 2 and its words; formerly
literals and the eighth sprite call). The stock words at ``0x0601078C``
(``0x00B0``) and ``0x060107A2..0x060107D3`` are still read by code before
the block, and stay.
"""

import hashlib
import sys
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT.parent / "night_warriors_deluxe/tools/sh2"))
Assembler = import_module("asm").Assembler

PROGRAM_BASE = 0x06008000  # 0.BIN load address
EMIT = 0x06010AB0  # one-sprite emitter
EMIT_AFTER_PMOD = 0x06010ABE  # emitter after its PMOD load into r2
COUNT, LIST = 0x06010B18, 0x06010B1C  # emitter literals: command count, list
RESUME = 0x06010800  # stock code after the eighth sprite
SLOT_MARK = 0x0604F6A3  # classic mark, + side * 0x400 (EXP-0051)
LUT_VRAM = 0x05C432C0  # VDP1 VRAM through the cached window
FACE_SIZE, ROWS_SIZE = 0x0621, 0x060C  # 48x33, and its rows 0-11 (48x12)
LUT_PMOD = 0x0088  # ECD off, colour mode 1 (look-up table)
RED = 0x1518  # bank 0x51 index 8, with the HUD's priority bits 0x1000

A = (0x060106F2, 0x0601078C)  # loop, table, hook part 1
B = (0x0601078E, 0x060107A2)  # literals for A, and the hook's rts
C = (0x060107D4, 0x06010800)  # hook part 2 and its words
WORD_1690, LUT_LONG, MARK_LONG = 0x0601078E, 0x06010790, 0x06010794
WORD_060C, WORD_0621, RET = 0x06010798, 0x0601079A, 0x0601079C

# (x, y, COLR, SRCA, size) in stock order; CMDCTRL is x & 0x10 (P2's flip)
SPRITES = (
    (0x80, 5, 0x1690, 0x8000, 0x0C20),
    (0xA0, 37, 0x1690, 0x80C0, 0x0405),
    (0x80, 0, 0x1700, 0x85ED, FACE_SIZE),
    (0xA0, 33, 0x1700, 0x8650, 0x0208),
    (0xB0, 0, 0x16B0, 0x868D, FACE_SIZE),
    (0xB0, 33, 0x16B0, 0x86F0, 0x0208),
    (100, 36, 0x17B0, 0x8560, 0x0608),
    (0xCC, 36, 0x17B0, 0x8590, 0x0608),
)
CTRL = (0, 0, 0, 0, 0x10, 0x10, 0, 0)  # stock r4 for each call


def _abs(a: Assembler, kind: str, target: int, n: int = 0) -> None:
    """bsr/bra/bf to an absolute address, or mov.l/mov.w @(disp,PC) of one."""

    def encode(_labels: dict[str, int], pc: int) -> bytes:
        if kind in ("bsr", "bra"):
            disp, rest = divmod(target - (pc + 4), 2)
            assert not rest and -0x800 <= disp < 0x800, (kind, hex(pc))
            code = 0xB000 if kind == "bsr" else 0xA000
            return (code | disp & 0xFFF).to_bytes(2, "big")
        if kind == "bf":
            disp, rest = divmod(target - (pc + 4), 2)
            assert not rest and -0x80 <= disp < 0x80, (kind, hex(pc))
            return (0x8B00 | disp & 0xFF).to_bytes(2, "big")
        if kind == "mov.l":
            disp, rest = divmod(target - ((pc & ~3) + 4), 4)
        else:  # mov.w
            disp, rest = divmod(target - (pc + 4), 2)
        assert not rest and 0 <= disp < 0x100, (kind, hex(pc), hex(target))
        code = 0xD000 if kind == "mov.l" else 0x9000
        return (code | n << 8 | disp).to_bytes(2, "big")

    a._emit(2, encode)


def _label(a: Assembler, code: int, label: str) -> None:
    """bsr or mova (code 0xB000 / 0xC700) to a label of the same block."""

    def encode(labels: dict[str, int], pc: int) -> bytes:
        if code == 0xB000:
            disp, rest = divmod(labels[label] - (pc + 4), 2)
            assert not rest and -0x800 <= disp < 0x800
            return (code | disp & 0xFFF).to_bytes(2, "big")
        disp, rest = divmod(labels[label] - ((pc & ~3) + 4), 4)
        assert not rest and 0 <= disp < 0x100
        return (code | disp).to_bytes(2, "big")

    a._emit(2, encode)


def block_a() -> bytes:
    """The sprite loop, its table, and the hook up to the table fill."""
    a = Assembler(A[0])
    _label(a, 0xC700, "table")  # mova table,r0
    a.mov(0, 9)
    a.mov_imm(len(SPRITES), 12)
    a.label("next")
    a.op(0x6195)  # mov.w @r9+,r1        y << 8 | x
    a.mov(1, 0)
    a.op(0x4019)  # shlr8 r0
    a.op(0x2F06)  # mov.l r0,@-r15       y
    a.extu_b(1, 0)
    a.op(0x2F06)  # mov.l r0,@-r15       x
    a.op(0xC910)  # and #0x10,r0
    a.mov(0, 4)  # CMDCTRL
    a.op(0x6595)  # mov.w @r9+,r5        COLR
    a.op(0x6695)  # mov.w @r9+,r6        SRCA
    _abs(a, "bsr", EMIT)
    a.op(0x6795)  # mov.w @r9+,r7        size
    _abs(a, "mov.w", WORD_0621)
    a.cmp_eq(7, 0)
    a.branch("bf", "done")
    _label(a, 0xB000, "hook")
    a.nop()
    a.label("done")
    a.dt(12)
    a.branch("bf", "next")
    _abs(a, "mov.w", WORD_1690, 13)  # r13 = 0x1690 for the code after, as stock
    _abs(a, "bra", RESUME)
    a.nop()
    a.align4()
    a.label("table")
    for x, y, colr, srca, size in SPRITES:
        for value in (y << 8 | x, colr, srca, size):
            a.word(value)
    a.label("hook")  # after a face; r4-r7 and the pushed x, y are the face's
    a.mov(4, 0)
    a.add(0, 0)  # side * 32
    _abs(a, "mov.l", LUT_LONG, 1)
    a.add(0, 1)  # r1 = the side's table
    a.op(0x4008)  # shll2 r0
    a.op(0x4008)  # shll2 r0
    a.shll(0)  # side * 0x400
    _abs(a, "mov.l", MARK_LONG, 2)
    a.op(0x002C)  # mov.b @(r0,r2),r0
    a.op(0x8801)  # cmp/eq #1,r0
    _abs(a, "bf", RET)
    a.mov(5, 2)  # r2 = stock COLR, the table's base
    a.mov(1, 5)
    a.op(0x4509)  # shlr2 r5
    a.op(0x4501)  # shlr r5              COLR = table address / 8 (low 16 bits)
    _abs(a, "mov.w", WORD_060C, 7)
    a.op(0x2FE6)  # mov.l r14,@-r15      the emitter's own prologue
    a.op(0x2FD6)  # mov.l r13,@-r15
    _abs(a, "bra", C[0])
    a.mov_imm(16, 3)
    code = a.assemble()
    assert len(code) == A[1] - A[0], hex(A[0] + len(code))
    return code


def block_b() -> bytes:
    """Words for A (0x1690 and 0x0621 stay where stock had them) and RET."""
    out = 0x1690.to_bytes(2, "big") + LUT_VRAM.to_bytes(4, "big")
    out += SLOT_MARK.to_bytes(4, "big") + ROWS_SIZE.to_bytes(2, "big")
    out += FACE_SIZE.to_bytes(2, "big") + bytes.fromhex("000B 0009")  # rts; nop
    assert B[0] + len(out) == RET + 4
    return out


def block_c() -> bytes:
    """Fill the side's table, then enter the emitter with PMOD 0x0088."""
    a = Assembler(C[0])
    a.label("fill")  # r1 = table, r2 = base, r3 = 16
    a.mov_w_store(2, 1)
    a.add_imm(1, 2)
    a.dt(3)
    a.branch("bf/s", "fill")
    a.add_imm(2, 1)
    a.add_imm(-16, 1)  # back to entry 8
    a.mov_w_label("red", 2)
    a.mov_imm(5, 3)
    a.label("reds")
    a.mov_w_store(2, 1)
    a.add_imm(1, 2)
    a.dt(3)
    a.branch("bf/s", "reds")
    a.add_imm(2, 1)
    _abs(a, "mov.l", COUNT, 13)
    a.op(0x6ED1)  # mov.w @r13,r14
    _abs(a, "mov.l", LIST, 3)
    a.mov_w_label("pmod", 2)
    _abs(a, "bra", EMIT_AFTER_PMOD)
    a.op(0x6EED)  # extu.w r14,r14
    a.label("red")
    a.word(RED)
    a.label("pmod")
    a.word(LUT_PMOD)
    code = a.assemble()
    assert C[0] + len(code) <= C[1], hex(C[0] + len(code))
    return code + bytes(C[1] - C[0] - len(code))


def blocks() -> list[tuple[int, bytes]]:
    return [(A[0], block_a()), (B[0], block_b()), (C[0], block_c())]


def stock_blocks(program: bytes) -> list[tuple[int, bytes]]:
    return [
        (lo, program[lo - PROGRAM_BASE : lo - PROGRAM_BASE + len(new)])
        for lo, new in blocks()
    ]


# the 216 replaced bytes as the release 0.BIN holds them (EXP-0060 Task 2)
STOCK_SHA256 = "c5987f4a149413ddbeb7120f812c50c02becc6849c55bbc4666b4b8d566079a2"


def build(program: bytes) -> bytes:
    """``program`` with the HUD block rewritten; refuses non-stock bytes."""
    old = b"".join(b for _, b in stock_blocks(program))
    if hashlib.sha256(old).hexdigest() != STOCK_SHA256:
        raise ValueError("0.BIN does not hold the stock HUD block")
    out = bytearray(program)
    for lo, new in blocks():
        out[lo - PROGRAM_BASE : lo - PROGRAM_BASE + len(new)] = new
    return bytes(out)


def check() -> None:
    """The table reproduces the stock calls; the blocks fit their ranges."""
    assert [x & 0x10 for x, *_ in SPRITES] == list(CTRL)
    assert all(y < 0x80 and x < 0x100 for x, y, *_ in SPRITES)
    assert [s[4] for s in SPRITES].count(FACE_SIZE) == 2
    for (lo, new), hi in zip(blocks(), (A[1], RET + 4, C[1]), strict=True):
        assert lo + len(new) == hi, hex(lo)
    assert block_b()[-4:] == bytes.fromhex("000B0009")
    assert (LUT_VRAM & 0x7FFFF) >> 3 == 0x8658  # COLR the hook computes for P1


def main() -> None:
    check()
    sys.path.insert(0, str(ROOT.parent / "night_warriors_deluxe/tools/sh2"))
    decode = import_module("disasm").decode
    image = bytearray(0x10000)
    for lo, new in blocks():
        image[lo - 0x06010000 : lo - 0x06010000 + len(new)] = new
    for lo, new in blocks():
        print(f"block {lo:08X} {len(new)} bytes {new.hex()}")
        pc = lo
        while pc < lo + len(new):
            print(f"  {pc:08X} {decode(bytes(image), 0x06010000, pc)[1]}")
            pc += 2


if __name__ == "__main__":
    main()
