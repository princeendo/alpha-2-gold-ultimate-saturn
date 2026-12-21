"""Classic Cammy's green suit and overlay reds on the continue, GAME OVER and
name-entry figure (CAM-030, CAM-029; EXP-0068).

usage: figure_colours.py           print the new 0.BIN block as a listing

``0x06022648`` fills the figure screen's banks from the palette table in
``CONT.Z`` (VDP1 VRAM ``0x05C57FAC``): the human's dimmed palette (entry 5 +
ID + 31 x variant) to bank ``0x67`` and entries 0-4 to ``0x60``, ``0x62``,
``0x63``, ``0x66`` and ``0x7A``. It never knew classic, so her figure is dimmed
blue until the game lights it from the fight's bank; and it leaves bank
``0x51``, which EXP-0051's beret overlay cells use, as the last scene left it:
the ending's colours at name entry.

``block`` rewrites its six written-out copies as a loop over ``TABLE``. For
classic (ID ``1E`` and slot ``+0x11F`` = 1) it takes entry ``CLASSIC`` instead
of the human's, and copies one entry more, the reds, to bank ``0x51``. Both new
entries lie in the ``FF`` padding after the table.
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

PROGRAM_BASE = 0x06008000
BLOCK = (0x06022648, 0x060226CE)  # the routine up to its literals
PINNED = (BLOCK[0], 0x06022700)
STOCK_SHA256 = "511b2f9291732a5584f0a8702374be91f45cb556beff4191ec2d26bc973b7e04"
# Literals the block reads, all in place: 0x0400, 0x00A2, P1's slot, the byte
# whose bit 0 says P1 is the human, the table, bank 0x60 and the bank copy.
W400, W0A2 = 0x060226CE, 0x060226D2
SLOT, HUMAN = 0x060226DC, 0x060226EC
SOURCE, BANK60, COPY = 0x060226F0, 0x060226F4, 0x060226F8

PACK = "CONT.Z"
PACK_SHA256 = "39ba46116e7de14eb568203bee19982585b46a8015aa745652cd2253912de4d2"
ENTRIES = 0x27AC  # file offset of the table
CLASSIC = 192  # first new entry; the reds follow
STOCK_ENTRY = 5 + win.CAMMY_ID  # her variant 0
# Suit ramp, indices 8-C: classic's lit greens darkened by hand, channel by
# channel, about as much as this table darkens the stock lit blues.
DIM_SUIT = (0xA5A9, 0x9927, 0x90E5, 0x8883, 0x8043)
REDS = import_module("research.experiments.EXP-0056.select_cue").R2


# (table entry, bank - 0x60) copied after the figure's own palette; classic goes
# one further. 0x51 is written as -15.
TABLE = ((0, 0), (1, 2), (2, 3), (3, 6), (4, 0x1A), (CLASSIC + 1, 0x51 - 0x60))


_TABLE_AT = 0x060226C0


def _mova(pc: int) -> int:
    return (_TABLE_AT - ((pc + 4) & ~3)) // 4


def block() -> bytes:
    a = Assembler(BLOCK[0])
    a.labels.update(W400=W400, A2=W0A2, SLOT=SLOT, HUMAN=HUMAN)
    a.labels.update(SOURCE=SOURCE, BANK60=BANK60, COPY=COPY)
    for n in (14, 13, 12, 11):
        a.op(0x2F06 | n << 4)  # mov.l rn,@-r15
    a.push_pr()
    a.mov_l_label("SLOT", 13)
    a.mov_l_label("HUMAN", 3)
    a.op(0x6030)  # mov.b @r3,r0
    a.op(0xC801)  # tst #1,r0
    a.branch("bf", "p1")
    a.mov_w_label("W400", 0)
    a.add(0, 13)
    a.label("p1")  # r13 = the human's slot
    a.mov_w_label("A2", 0)
    a.op(0x05DC)  # mov.b @(r0,r13),r5   ID (at most 0x1E)
    a.add_imm(0xCC - 0xA2, 0)
    a.op(0x0CDC)  # mov.b @(r0,r13),r12  variant
    a.add_imm(win.MARK - 0xCC, 0)
    a.op(0x00DC)  # mov.b @(r0,r13),r0   classic mark
    a.mov(12, 3)
    a.op(0x4C08)  # shll2 r12
    a.op(0x4C08)
    a.shll(12)
    a.op(0x3C38)  # sub r3,r12
    a.add(5, 12)
    a.add_imm(5, 12)  # r12 = 5 + ID + 31 * variant
    a.mov_imm(len(TABLE), 11)  # copies without the last entry
    a.op(0x8801)  # cmp/eq #1,r0
    a.branch("bf", "start")
    a.mov(5, 0)
    a.op(0x8800 | win.CAMMY_ID)  # cmp/eq #0x1E,r0
    a.branch("bf", "start")
    a.mov_imm(CLASSIC // 2, 12)
    a.shll(12)
    a.add_imm(1, 11)
    a.label("start")
    a.op(0xC700 | (_mova(a.pc)))  # mova table,r0
    a.mov(0, 14)
    a.mov_imm(7, 5)  # bank 0x67
    a.label("next")
    a.extu_b(12, 4)
    for n in (4, 5):
        a.op(0x4008 | n << 8)  # shll2 rn
        a.op(0x4008 | n << 8)
        a.shll(n)
    a.mov_l_label("SOURCE", 3)
    a.add(3, 4)
    a.mov_l_label("BANK60", 3)
    a.mov_l_label("COPY", 2)
    a.jsr(2)
    a.add(3, 5)
    a.op(0x6CE4)  # mov.b @r14+,r12     (one pair past the end, unused)
    a.dt(11)
    a.branch("bf/s", "next")
    a.op(0x65E4)  # mov.b @r14+,r5
    a.pop_pr()
    for n in (11, 12, 13):
        a.op(0x60F6 | n << 8)  # mov.l @r15+,rn
    a.rts()
    a.op(0x6EF6)  # mov.l @r15+,r14
    if a.pc != _TABLE_AT:
        raise AssertionError(f"table at {a.pc:08X}, not {_TABLE_AT:08X}")
    a.data(b"".join(struct.pack(">Bb", *pair) for pair in TABLE))
    code: bytes = a.assemble()
    if len(code) > BLOCK[1] - BLOCK[0]:
        raise ValueError(f"block needs {len(code)} bytes")
    return code.ljust(BLOCK[1] - BLOCK[0], b"\xff")


def stock_digest(program: bytes) -> str:
    lo, hi = (address - PROGRAM_BASE for address in PINNED)
    return hashlib.sha256(program[lo:hi]).hexdigest()


def build(program: bytes) -> bytes:
    if stock_digest(program) != STOCK_SHA256:
        raise ValueError("the figure palette routine is not stock")
    at = BLOCK[0] - PROGRAM_BASE
    code = block()
    return program[:at] + code + program[at + len(code) :]


def patch_cont(pack: bytes) -> bytes:
    """CONT.Z with classic's dimmed palette and the reds after the table."""
    if hashlib.sha256(pack).hexdigest() != PACK_SHA256:
        raise ValueError(f"{PACK} is not stock")
    dim = bytearray(pack[ENTRIES + 32 * STOCK_ENTRY :][:32])
    dim[16:26] = struct.pack(">5H", *DIM_SUIT)
    reds = bytes(16) + struct.pack(">5H", *REDS) + bytes(6)
    at = ENTRIES + 32 * CLASSIC
    if pack[at : at + 64] != b"\xff" * 64:
        raise ValueError(f"{PACK} is not free at {at:#x}")
    return pack[:at] + bytes(dim) + reds + pack[at + 64 :]


def main() -> None:
    decode = import_module("disasm").decode
    code = block()
    for pc in range(BLOCK[0], _TABLE_AT, 2):
        at = pc - BLOCK[0]
        print(f"{pc:08X} {code[at : at + 2].hex()} {decode(code, BLOCK[0], pc)[1]}")
    print(f"{_TABLE_AT:08X} {code[_TABLE_AT - BLOCK[0] :].hex(' ', 2)}")


if __name__ == "__main__":
    main()
