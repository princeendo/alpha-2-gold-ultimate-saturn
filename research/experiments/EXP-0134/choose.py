"""Choose Linn, and keep her chosen (LIN-008, EXP-0134).

She is Chun-Li (04) with the mark 2 at slot ``+0x11F``, as classic Cammy is Cammy (1E)
with the mark 1 (EXP-0047). ``build`` takes the finished files and changes:

- SELECT.Z: Start three times on Chun-Li's square (Ken's until EXP-0146).
  The lists of fighters have her as ``CODE``.
- 0.BIN: the same on Chun-Li's row of the Versus list. Her entry there stays FF, the
  end of the row, until Mode Select has seen a 4 MiB cartridge (``dramatic.resident``).
- SELECT.Z again: what the score ranking copies from a slot as the costume also says if
  she is Linn (EXP-0146).
- PLAYER.Z: a round's setup kept the mark for Cammy only.
"""

from __future__ import annotations

import struct
from importlib import import_module

Code = import_module("research.experiments.EXP-0130.kit").Code

CAMMY, CHUN_LI = 0x1E, 4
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
# Chun-Li's square after three presses, which gave her again, in the lists with Cammy
# and without (Survival, Akuma). The next press starts over, as after classic Cammy
# (EXP-0106).
PRESSES = 3
SQUARES = 0x06082978 + 20 * PRESSES + 2, 0x06082900 + 20 * PRESSES + 2
CHOOSER = 0x06068FF0
CURRENT = 0x06053974  # which slot is choosing
SELECT_END = 0x0608F2C0  # EXP-0056
CLASSIC_SQUARE = 0x9E  # EXP-0047's code for classic Cammy
# Puts a new cursor on its fighter's square: r4 the cursor, r5 the fighter. It has the
# column, the row and the presses of Start at 96, 97 and 100.
PLACE, PLACES = 0x06068E8C, 0x06082870
PLACE_WAS = "d323 e060 655c 4500 353c 6254 0424 e061 6150 e200 0414 e064 000b 0424"
# As a side is done choosing, the game keeps its fighter and its costume at 0x110 and
# 0x111. The ranking's row takes both, and uses four bits of the costume. HERS is one
# more.
KEPT, KEPT_END = 0x06067618, 0x06067692
KEPT_WAS = "D62B6463904E054CD32A6130"
LAST_TIME, COMPUTER, COSTUME = 0x0604F3A0, 0xC5, 0xCC
HERS = LINN << 4
# 0.BIN
VERSUS, OTHER_VERSUS = 0x06047B44, 0x06047B90  # four entries for each row
ENTRY, OTHER_ENTRY = VERSUS + 4 * CHUN_LI + 3, OTHER_VERSUS + 4 * CHUN_LI + 2
# The list counts presses to 2, so the fourth entry of a row was never read. All others
# there are FF, which goes back to the first.
COUNT, COUNT_WAS, COUNT_IS = 0x06015522, "E203", "E204"  # mov #n,r2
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
    a.mov_imm(CHUN_LI, 0)
    a.mov_imm(LINN, 2)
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
    """As the game's, but Linn is there after three presses."""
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
    a.mov_imm(PRESSES, 7)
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


def kept() -> bytes:
    """As the game's, for both sides in one loop, but the costume has the mark too."""
    a = Code(KEPT)
    a.const(P1, 6)
    a.mov_imm(2, 7)
    a.label("side")
    a.get("b", FIGHTER, 6, 5)
    a.const(LAST_TIME, 3)
    a.mov_b_load(3, 1)
    a.tst(1, 1)
    a.branch("bt", "same")
    a.get("b", 0x110, 6, 2)
    a.cmp_eq(5, 2)
    a.branch("bt/s", "same")
    a.mov_imm(1, 1)
    a.const(0xE7, 0)
    a.op(0x0614)  # mov.b r1,@(r0,r6)
    a.label("same")
    a.get("b", COMPUTER, 6, 1)
    a.tst(1, 1)
    a.branch("bf", "next")
    a.const(0x110, 0)
    a.op(0x0654)  # mov.b r5,@(r0,r6)
    a.add_imm(0xD0 - 0x110, 0)
    a.op(0x036C)  # mov.b @(r0,r6),r3
    a.add_imm(0x112 - 0xD0, 0)
    a.op(0x0634)
    a.add_imm(COSTUME - 0x112, 0)
    a.op(0x026C)  # mov.b @(r0,r6),r2
    a.add_imm(MARK - COSTUME, 0)
    a.op(0x016C)  # mov.b @(r0,r6),r1
    a.op(0x4108)  # shll2 r1 twice
    a.op(0x4108)
    a.op(0x221B)  # or r1,r2
    a.add_imm(0x111 - MARK, 0)
    a.op(0x0624)
    a.label("next")
    a.const(P2 - P1, 0)
    a.dt(7)
    a.branch("bf/s", "side")
    a.add(0, 6)
    a.rts()
    a.nop()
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


# Two tables have a row, and one a column, for each of 32 kinds of shot: what two shots
# do to each other, and what the computer does about one. Linn's kinds (EXP-0130) are 32
# more than Chun-Li's, and past the tables; a clash with some shots reset the console
# (EXP-0146). Each place now takes the low five bits.
# extu.b r0,r5; exts.w r5,r5  ->  and #31,r0; mov r0,r5
SHOT_SEEN = (0x060830EC, 0x06083138), "650C655F", "C91F6503"
SHOTS_MEET = (
    (0x060862F2,),
    "640C 8422 4408 4408 4400 600C 340C D00A 644F",
    "C91F 6403 8422 4408 4408 4400 C91F 340C D00A",
)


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
        put(SELECT, square, bytes([CHUN_LI]), bytes([CODE]))
    # EXP-0047's chooser begins with extu.b r6,r0 and mov.b @(r0,r5),r0.
    put(SELECT, CHOOSER, bytes.fromhex("606C005C"), jump_to(CHOOSER, end))

    code = kept()
    if KEPT + len(code) > KEPT_END:
        raise ValueError(f"what a side keeps takes {len(code)} bytes")
    put(SELECT, KEPT, bytes.fromhex(KEPT_WAS), code)

    code = versus()
    assert len(code) == CAVE_SIZE, len(code)
    put(PROGRAM, CAVE, bytes.fromhex("400001ECE25E"), code)
    for entry in CAMMY_ENTRIES:
        put(PROGRAM, entry, bytes([OLD_CLASSIC]), bytes([CLASSIC << 5 | CAMMY]))

    for places, old, new in (SHOT_SEEN, SHOTS_MEET):
        for at in places:
            put(PLAYER, at, bytes.fromhex(old), bytes.fromhex(new))
    put(PROGRAM, COUNT, bytes.fromhex(COUNT_WAS), bytes.fromhex(COUNT_IS))

    here, room = keep()
    put(PLAYER, KEEP, bytes.fromhex("27690E74"), here)
    put(PLAYER, ROOM, struct.pack(">H", 9) * (len(room) // 2), room)
    return {name: bytes(data) for name, data in out.items()}
