"""Linn's own row on the Versus list, the 20th, under CAMMY's (LIN-015, EXP-0150).

The row needs the 4 MiB cartridge, as she does, so its code is in LINS.Z, and nothing in
0.BIN sends the list there until ``install`` has run: the disc's list is as before.
In place there: the last row's number, where the two tables of fighters are, and the
list's two routines (first drawing, every frame), which run from here with her part
after them.

A fight counts for the fighter's number, which is Chun-Li's, and nothing can say that it
was Linn. So with a side's cursor on her row, that side's counts for Chun-Li change
places with hers. They change back once it is elsewhere, and before the list is drawn
again, as that keeps the cursors where they were.
"""

from __future__ import annotations

from importlib import import_module
from typing import Any

choose = import_module("research.experiments.EXP-0134.choose")
call = import_module("research.experiments.EXP-0167.versus_call")

ROW, LINE = 19, 25  # from 0; the screen's line, over TOTAL
SINGLE = 0x80  # in a table: the fighter has no other versions, and Start does nothing
TABLES = choose.VERSUS, choose.OTHER_VERSUS
TABLE_WORDS = 0x06015608, 0x06015604  # literals
LAST_ROW = 0x06015112, 0xE500 | 18, 0xE500 | ROW  # mov #n,r5
ROUTINES = (0x06047B24, 0x06014E28), (0x06047B28, 0x060150B0)
NAME, NAME_AT = b" LINN  #", 0x0604713C + 8 * ROW  # eight zero bytes
LIST = 0x060635A6  # 16 bytes for each side, with its row at 3
# For each side: its wins with each fighter, and 31 bytes on its losses
CHUN_LIS, LOSSES, OTHER_SIDE = 0x06046454 + 2 + choose.CHUN_LI, 31, 64
# Hers: wins, losses, 1 if they have changed places, 0. Free bytes of 0.BIN (EXP-0056),
# as a fight can take LINS.Z's place.
COUNTS = 0x0600BC74
TEXT, NUMBER = 0x0601DCC8, 0x06015048  # r4 column, r5 line, then colour and text, or n
NAME_COLUMNS, WINS, LOST, NEXT = (6, 31), 15, 3, 9


def change_places(a: Any, name: str, back: bool = False) -> None:
    """``back``: wherever the cursors are. Uses r0 to r7."""
    a.const(LIST, 4)
    a.const(COUNTS, 5)
    a.const(CHUN_LIS, 6)
    a.mov_imm(2, 7)
    a.label(f"{name} side")
    a.mov_imm(0, 1)
    if not back:
        a.op(0x8443)  # mov.b @(3,r4),r0
        a.op(0x8800 | ROW)
        a.op(0x0129)  # movt r1
    a.op(0x8452)  # mov.b @(2,r5),r0
    a.cmp_eq(1, 0)
    a.branch("bt", f"{name} right")
    a.mov(1, 0)
    a.op(0x8052)  # mov.b r0,@(2,r5)
    a.mov_b_load(5, 1)
    a.mov_b_load(6, 2)
    a.mov_b_store(1, 6)
    a.mov_b_store(2, 5)
    a.op(0x8451)  # mov.b @(1,r5),r0
    a.mov(0, 1)
    a.mov_imm(LOSSES, 0)
    a.op(0x026C)  # mov.b @(r0,r6),r2
    a.op(0x0614)  # mov.b r1,@(r0,r6)
    a.mov(2, 0)
    a.op(0x8051)  # mov.b r0,@(1,r5)
    a.label(f"{name} right")
    a.add_imm(16, 4)
    a.add_imm(4, 5)
    a.dt(7)
    a.branch("bf/s", f"{name} side")
    a.add_imm(OTHER_SIDE, 6)


def install(a: Any) -> None:
    for at, value in (
        *zip(TABLE_WORDS, ("versus rows", "other versus rows"), strict=True),
        (ROUTINES[0][0], "versus list"),
        (ROUTINES[1][0], "versus frame"),
        (call.CALL_WORD, "versus call"),
        (NAME_AT, int.from_bytes(NAME[:4], "big")),
        (NAME_AT + 4, int.from_bytes(NAME[4:], "big")),
    ):
        a.const(value, 0)
        a.const(at, 1)
        a.mov_l_store(0, 1)
    a.const(LAST_ROW[2], 0)
    a.const(LAST_ROW[0], 1)
    a.mov_w_store(0, 1)
    change_places(a, "start", back=True)
    a.flush_over("versus installed")


def code(a: Any, program: bytes, name: tuple[bytes, int]) -> None:
    """``program`` is the finished 0.BIN, for its tables. ``name`` is of call.bank."""
    a.label("versus list")
    a.push_pr()
    a.call(ROUTINES[0][1])
    for column in NAME_COLUMNS:
        a.mov_imm(column, 4)
        a.mov_imm(LINE, 5)
        a.mov_imm(10, 6)
        a.const(NAME_AT, 7)
        a.call(TEXT)
    a.branch("bra", "versus counts")
    a.nop()
    a.label("versus frame")
    a.push_pr()
    a.call(ROUTINES[1][1])
    a.label("versus counts")
    change_places(a, "frame")
    a.push(8, 9, 10, 11)
    a.const(COUNTS, 8)
    a.const(CHUN_LIS, 9)
    a.mov_imm(WINS, 10)
    a.label("versus number")
    a.op(0x8482)  # mov.b @(2,r8),r0
    a.tst(0, 0)
    a.branch("bf/s", "changed")
    a.mov(9, 1)
    a.mov(8, 1)
    a.label("changed")
    a.mov_b_load(1, 6)
    a.mov_imm(LOSSES, 0)
    a.branch("bf", "her losses")  # T is still from the tst
    a.mov_imm(1, 0)
    a.label("her losses")
    a.op(0x0B1C)  # mov.b @(r0,r1),r11
    a.mov(10, 4)
    a.mov_imm(LINE, 5)
    a.call(NUMBER)
    a.mov(10, 4)
    a.add_imm(LOST, 4)
    a.mov_imm(LINE, 5)
    a.mov(11, 6)
    a.call(NUMBER)
    a.add_imm(4, 8)
    a.add_imm(OTHER_SIDE, 9)
    a.add_imm(NEXT, 10)
    a.mov(10, 0)
    a.op(0x8800 | WINS + 2 * NEXT)
    a.branch("bf", "versus number")
    a.pull(11, 10, 9, 8)
    a.pop_pr()
    a.rts()
    a.nop()
    a.flush()
    row = bytes([SINGLE | choose.CODE] * 2 + [0xFF] * 2)
    for label, at in zip(("versus rows", "other versus rows"), TABLES, strict=True):
        a.label(label)
        a.data(program[at - 0x06008000 :][: 4 * ROW] + row)
    call.code(a, *name)


def patch(program: bytes) -> bytes:
    """Clears her counts, and checks what ``install`` will write over."""
    out = bytearray(program)

    def old(at: int, was: bytes) -> int:
        offset = at - 0x06008000
        if out[offset : offset + len(was)] != was:
            raise ValueError(f"unexpected bytes at {at:08X}")
        return offset

    for at, table in zip(TABLE_WORDS, TABLES, strict=True):
        old(at, table.to_bytes(4, "big"))
    for at, routine in ROUTINES:
        old(at, routine.to_bytes(4, "big"))
    old(call.CALL_WORD, call.CALL.to_bytes(4, "big"))
    old(LAST_ROW[0], LAST_ROW[1].to_bytes(2, "big"))
    old(NAME_AT, bytes(8))
    offset = old(COUNTS, b"\xff" * 8)
    out[offset : offset + 8] = bytes(8)
    return bytes(out)
