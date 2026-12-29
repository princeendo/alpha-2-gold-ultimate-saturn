"""Choose Linn, and keep her chosen (LIN-008, EXP-0134).

She is Chun-Li (04) with the mark 2 at slot ``+0x11F``, as classic Cammy is Cammy (1E)
with the mark 1 (EXP-0047). ``build`` takes the finished files and changes:

- SELECT.Z: Start twice on Ken's square. The lists of fighters have her as ``CODE``.
- 0.BIN: Start twice on Ken's row of the Versus list. Her entry there stays FF, the end
  of the row, until Mode Select has seen a 4 MiB cartridge (``dramatic.resident``).
- PLAYER.Z: a round's setup kept the mark for Cammy only.
"""

from __future__ import annotations

import struct
from importlib import import_module

Code = import_module("research.experiments.EXP-0130.kit").Code

CAMMY, CHUN_LI, KEN = 0x1E, 4, 1
FIGHTER, MARK, LINN, CLASSIC = 0xA2, 0x11F, 2, 1
CODE = LINN << 5 | CHUN_LI  # in a list: the mark and the fighter
CARTRIDGE, FOUR_MIB = 0x24FFFFFF, 0x5C
NAMES = (
    0x2270000C  # her name on the select screen, for the marks as they are (EXP-0135)
)
G, P1, P2 = 0x0604F384, 0x0604F584, 0x0604F984
PLAYING, TRAINING = G + 7, G + 0x30
PROGRAM, SELECT, PLAYER = "0.BIN", "SELECT.Z", "PLAYER.Z"
BASES = {PROGRAM: 0x06008000, SELECT: 0x06066000, PLAYER: 0x06075C00}

# SELECT.Z
# Ken's square after two presses, in the lists with Cammy and without (Survival, Akuma)
SQUARES = 0x06082978 + 20 * 2 + 4, 0x06082900 + 20 * 2 + 4
CHOOSER = 0x06068FF0
CURRENT = 0x06053974  # which slot is choosing
SELECT_END = 0x0608F2C0  # EXP-0056
CLASSIC_SQUARE = 0x9E  # EXP-0047's code for classic Cammy
# The two routines that draw a cursor look its place and its shape up by fighter. They
# read the fighter three times; now once, and Linn is on Ken's square.
CURSORS, SHAPE = (0x06068CFA, 0x0606B4BA), 0x38
CURSOR = """
    60e2 9100 001c 600c 4000 4000 6213 004d 81d8 60e2 002c 600c 4000 4000 304c 8501 81da
"""
CURSOR_NOW = """
    63e2 9000 023c 707d 003c 8802 8b00 e201 622c 6023 4008 340c 6041 81d8 8541 81da 0009
"""
# Puts a new cursor on its fighter's square: r4 the cursor, r5 the fighter. It has the
# column, the row and the presses of Start at 96, 97 and 100.
PLACE, PLACES = 0x06068E8C, 0x06082870
PLACE_WAS = "d323 e060 655c 4500 353c 6254 0424 e061 6150 e200 0414 e064 000b 0424"
# 0.BIN
VERSUS, OTHER_VERSUS = 0x06047B44, 0x06047B90  # four entries for each row
KEN_ENTRY, OTHER_KEN_ENTRY = VERSUS + 4 * KEN + 2, OTHER_VERSUS + 4 * KEN + 1
CAMMY_ENTRIES = VERSUS + 4 * 18 + 1, OTHER_VERSUS + 4 * 18 + 1
OLD_CLASSIC = 0x5E
CAVE, CAVE_SIZE, RESUME = 0x0600B9A4, 32, 0x060155DC
# PLAYER.Z
KEEP, KEEP_BACK, ROOM = 0x0607652E, 0x06076532, 0x06076564


def chooser(at: int) -> bytes:
    """r5 the list for this many presses, r6 the square. Gives the fighter in r0."""
    a = Code(at)
    a.extu_b(6, 0)
    a.op(0x005C)  # mov.b @(r0,r5),r0
    a.const(CURRENT, 1)
    a.mov_l_load(1, 1)
    a.mov_imm(0, 2)
    a.op(0x8800 | CLASSIC_SQUARE)  # cmp/eq #n,r0
    a.branch("bf", "not classic")
    a.mov_imm(CLASSIC, 2)
    a.mov_imm(CAMMY, 0)
    a.label("not classic")
    a.op(0x8800 | CODE)
    a.branch("bf", "chosen")
    a.const(CARTRIDGE, 3)
    a.mov_b_load(3, 0)
    a.op(0x8800 | FOUR_MIB)
    a.branch("bf/s", "chosen")
    a.mov_imm(KEN, 0)
    a.mov_imm(LINN, 2)
    a.mov_imm(CHUN_LI, 0)
    a.label("chosen")
    a.const(MARK, 3)
    a.add(3, 1)
    a.mov_b_store(2, 1)
    # Forget the mark of a side that nobody plays, from an earlier fight. In Training
    # one player chooses for both.
    a.mov(0, 2)
    a.const(TRAINING, 3)
    a.mov_b_load(3, 0)
    a.tst(0, 0)
    a.branch("bf", "done")
    a.const(PLAYING, 3)
    a.mov_b_load(3, 0)
    a.mov_imm(0, 6)
    a.op(0x8801)
    a.const(P2 + MARK, 1)
    a.branch("bt", "alone")
    a.op(0x8802)
    a.const(P1 + MARK, 1)
    a.branch("bf", "done")
    a.label("alone")
    a.mov_b_store(6, 1)
    a.label("done")
    a.const(CARTRIDGE, 3)
    a.mov_b_load(3, 0)
    a.op(0x8800 | FOUR_MIB)
    a.branch("bf", "no names")
    a.push(2)
    a.push_pr()
    a.call(NAMES)
    a.pop_pr()
    a.pull(2)
    a.label("no names")
    a.mov(2, 0)
    a.rts()
    a.op(0x6EF6)  # mov.l @r15+,r14
    return bytes(a.finish())


def place(at: int) -> bytes:
    """As the game's, but Linn is on Ken's square, after two presses."""
    a = Code(at)
    a.extu_b(5, 5)
    a.mov_imm(0, 7)
    a.mov(5, 0)
    a.op(0x8800 | CHUN_LI)
    a.branch("bf", "placed")
    a.const(CURRENT, 1)
    a.mov_l_load(1, 1)
    a.const(MARK, 0)
    a.op(0x001C)  # mov.b @(r0,r1),r0
    a.op(0x8800 | LINN)
    a.branch("bf", "placed")
    a.mov_imm(KEN, 5)
    a.mov_imm(2, 7)
    a.label("placed")
    a.const(PLACES, 3)
    a.shll(5)
    a.add(3, 5)
    for field in (96, 97):
        a.mov_imm(field, 0)
        a.op(0x6254)  # mov.b @r5+,r2
        a.op(0x0424)  # mov.b r2,@(r0,r4)
    a.mov_imm(100, 0)
    a.rts()
    a.op(0x0474)  # mov.b r7,@(r0,r4)
    return bytes(a.finish())


def jump_to(at: int, target: int) -> bytes:
    a = Code(at)
    a.const(target, 1)
    a.op(0x412B)  # jmp @r1
    a.nop()
    return bytes(a.finish())


def versus() -> bytes:
    """In place of EXP-0047's: split an entry into the fighter and the mark. r0 is 0x51,
    r14 the slot, and r7 must stay."""
    a = Code(CAVE)
    a.shll(0)
    a.op(0x01EC)  # mov.b @(r0,r14),r1
    a.mov(1, 2)
    for op in (0x4209, 0x4209, 0x4201):  # shlr2 r2 twice, shlr r2
        a.op(op)
    a.mov_imm(0x1F, 3)
    a.op(0x2139)  # and r3,r1
    a.op(0x0E14)  # mov.b r1,@(r0,r14)
    a.add_imm(MARK - FIGHTER, 0)
    a.op(0x0E24)  # mov.b r2,@(r0,r14)
    a.const(RESUME, 1)
    a.op(0x412B)  # jmp @r1
    a.add_imm(0xA1 - MARK, 0)
    return bytes(a.finish())


def keep() -> tuple[bytes, bytes]:
    """r0 is 0x11F, r3 the fighter, r6 1 for Cammy, r7 the mark, r14 the slot."""
    a = Code(KEEP)
    a.labels["room"] = ROOM
    a.branch("bra", "room")
    a.mov_imm(CHUN_LI, 5)
    b = Code(ROOM)
    b.labels["back"] = KEEP_BACK
    b.cmp_eq(5, 3)
    b.branch("bf/s", "other")
    b.mov(6, 5)
    b.mov_imm(LINN, 5)
    b.label("other")
    b.op(0x2759)  # and r5,r7
    b.branch("bra", "back")
    b.op(0x0E74)  # mov.b r7,@(r0,r14)
    return bytes(a.assemble()), bytes(b.assemble())


def cursor(old: bytes) -> bytes:
    """``old`` keeps the distance to its constant, slot +0xA2, in its fourth byte."""
    stock = bytearray.fromhex(CURSOR)
    new = bytearray.fromhex(CURSOR_NOW)
    stock[3] = new[3] = old[3]
    if old != stock:
        raise ValueError("unexpected cursor code")
    return bytes(new)


def build(files: dict[str, bytes]) -> dict[str, bytes]:
    out = {name: bytearray(files[name]) for name in BASES}

    def put(name: str, address: int, old: bytes, new: bytes) -> None:
        at = address - BASES[name]
        if len(old) > len(new) or out[name][at : at + len(old)] != old:
            raise ValueError(f"unexpected bytes at {address:08X}")
        out[name][at : at + len(new)] = new

    select = out[SELECT]
    select += bytes(-len(select) % 4)
    end = BASES[SELECT] + len(select)
    code = chooser(end)
    code += bytes(-len(code) % 4)
    placing = end + len(code)
    code += place(placing)
    if end + len(code) > SELECT_END:
        raise ValueError("SELECT.Z has no more room")
    select += code
    put(
        SELECT,
        PLACE,
        bytes.fromhex(PLACE_WAS),
        jump_to(PLACE, placing).ljust(28, b"\0"),
    )
    for square in SQUARES:
        put(SELECT, square, bytes([KEN]), bytes([CODE]))
    # EXP-0047's chooser begins with extu.b r6,r0 and mov.b @(r0,r5),r0.
    put(SELECT, CHOOSER, bytes.fromhex("606C005C"), jump_to(CHOOSER, end))

    for at in CURSORS:
        start = at - BASES[SELECT]
        old = bytes(select[start : start + len(bytes.fromhex(CURSOR))])
        put(SELECT, at, old, cursor(old))
        # mov.w @(...),r0 and mov.b @(r0,r4),r4 become nop and mov r2,r4
        put(SELECT, at + SHAPE, b"\x90", b"\0\x09")
        put(SELECT, at + SHAPE + 2, b"\x04\x4c", b"\x64\x23")

    code = versus()
    assert len(code) == CAVE_SIZE, len(code)
    put(PROGRAM, CAVE, bytes.fromhex("400001ECE25E"), code)
    for entry in CAMMY_ENTRIES:
        put(PROGRAM, entry, bytes([OLD_CLASSIC]), bytes([CLASSIC << 5 | CAMMY]))

    here, room = keep()
    put(PLAYER, KEEP, bytes.fromhex("27690E74"), here)
    put(PLAYER, ROOM, struct.pack(">H", 9) * (len(room) // 2), room)
    return {name: bytes(data) for name, data in out.items()}
