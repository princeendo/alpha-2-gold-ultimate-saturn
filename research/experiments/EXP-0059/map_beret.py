"""Classic Cammy's red beret on the next-battle map (CAM-019).

usage: map_beret.py                 print the new B2 bytes and EXP-0051's

``build(program)`` is the builder step (``build_combined --map-beret on``):
it replaces EXP-0051's B2 in a built ``0.BIN`` and refuses any other bytes.

The map draws the human's figure from ``PL1E0.Z`` record ``0x060B3C48``
(type 4, 27 cells, three of them EXP-0051 beret overlay cells
``17AF 17B6 17B7``) with SRCA base ``0x8800`` (D-058's human chunk slot).
EXP-0051's dispatcher B2 (``0.BIN`` cave ``0x060498DC``, 64 bytes) recolours
overlay cells to bank 510 only for the fighter bases ``0xB000`` (P1) and
``0xD800`` (P2), so the map figure keeps the green beret.

``dispatcher`` is B2 with one more base, ``0x8800`` (``>> 10`` = ``0x22``),
read as P1. It fits the same 64 bytes: the side is bit 4 of ``base >> 10``
(``0x2C`` and ``0x22`` give 0, ``0x36`` gives 1; ``& 0x10, >> 2, << 8`` is
the ``0x400`` side stride), and the new COLR is written as two bytes
(``(hi & 0xF8) | 0x05``, then ``0x10``), which equals EXP-0051's
``(stock & 0xF800) | 0x0510``.
"""

import sys
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
bh = import_module("research.experiments.EXP-0051.beret_hooks")
Assembler = bh.Assembler

PROGRAM_BASE = 0x06008000  # 0.BIN load address
MAP_BASE = 0x8800  # the human's chunk slot (D-058); the map figure's SRCA base
P1_BASE, P2_BASE = 0xB000, 0xD800


def dispatcher() -> bytes:
    """r8 = cell, r12 = the next command; uses r0-r2 (as EXP-0051 B2)."""
    a = Assembler(bh.DISPATCH)
    a.mov_w_label("first", 0)
    a.op(0x3802)  # cmp/hs r0,r8
    a.branch("bf", "ret")
    a.op(0x50F4)  # mov.l @(16,r15),r0   SRCA base
    a.op(0x4019)  # shlr8 r0
    a.op(0x4009)  # shlr2 r0
    for base in (P1_BASE, MAP_BASE):
        a.op(0x8800 | base >> 10)  # cmp/eq #imm,r0
        a.branch("bt", "side")
    a.op(0x8800 | P2_BASE >> 10)  # cmp/eq #0x36,r0
    a.branch("bf", "ret")
    a.label("side")
    a.op(0xC910)  # and #0x10,r0         side bit: P2 only
    a.op(0x4009)  # shlr2 r0
    a.shll8(0)  # side * 0x400
    a.mov_l_label("mark", 2)
    a.op(0x002C)  # mov.b @(r0,r2),r0    mark
    a.op(0x8801)  # cmp/eq #1,r0
    a.branch("bf", "ret")
    a.mov(12, 2)
    a.add_imm(6 - 32, 2)  # the part's COLR
    a.op(0x6020)  # mov.b @r2,r0         COLR high byte
    a.op(0xC900 | bh.COLR_KEEP >> 8)  # and #0xF8,r0
    a.op(0xCB00 | bh.COLR_BANK >> 8)  # or #0x05,r0
    a.op(0x2200)  # mov.b r0,@r2
    a.mov_imm(bh.COLR_BANK & 0xFF, 0)  # mov #0x10,r0
    a.op(0x8021)  # mov.b r0,@(1,r2)     COLR low byte
    a.label("ret")
    a.rts()
    a.nop()
    a.label("first")
    a.word(bh.FIRST_NEW)
    a.align4()
    a.label("mark")
    a.long(bh.SLOT_MARK)
    code = a.assemble()
    assert len(code) == 64, len(code)
    return code


def build(program: bytes) -> bytes:
    """``program`` with EXP-0051's B2 replaced by ``dispatcher``."""
    at = bh.DISPATCH - PROGRAM_BASE
    if program[at : at + 64] != bh.dispatcher():
        raise ValueError("0.BIN does not hold EXP-0051's B2")
    return program[:at] + dispatcher() + program[at + 64 :]


def check() -> None:
    """Both versions end in the same two literals; side bits as designed."""
    new, old = dispatcher(), bh.dispatcher()
    assert new[-6:] == old[-6:], "literals"
    for value, side in ((P1_BASE >> 10, 0), (MAP_BASE >> 10, 0), (P2_BASE >> 10, 1)):
        assert (value & 0x10) >> 2 << 8 == side * 0x400, hex(value)


def main() -> None:
    check()
    print("new", dispatcher().hex())
    print("old", bh.dispatcher().hex())


if __name__ == "__main__":
    main()
