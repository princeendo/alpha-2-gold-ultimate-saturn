"""Six fight colours for both Cammys (CAM-021, EXP-0086).

usage: fight_colours.py           print the new code as a listing

The game keeps its own two-way variant (slot ``+0xCC``, 0 or 1), so every
screen that indexes by it still finds a palette. The button's six-way choice
goes to slot ``+0x11E``, which no stock code uses (EXP-0047), and the round
init writes that colour over her fight bank.

- ``PICK`` (``0.BIN`` ``0x06016910``, button to variant) is reassembled: same
  result, and it stores the unreduced 0-5 at ``+0x11E``.
- ``resolve`` gives the colour to show: ``+0xCC`` for a CPU fighter; the
  choice when its low bit matches ``+0xCC``; otherwise the game moved this
  side off the other's variant, and the choice stands unless both sides chose
  the same one. ``paint`` stores the answer at ``+0x11E``.
- EXP-0047's round-init cave in ``PLAYER.Z`` now runs its colour step for any
  Cammy, not only classic. ``SUIT_CAVE`` jumps to ``paint``, which with its
  table is appended to each side's own fighter file (``PL1E0.Z`` for P1,
  ``PL1E1.Z`` for P2). Those stay below the largest stock fighter file.
- Two classics can differ, so P2's beret has bank ``0x5F`` (never on screen in
  EXP-0050's runs) when P1 is classic too: ``beret_tail`` ends EXP-0059's
  overlay dispatcher with that choice, ``hud_reds`` does it for EXP-0060's
  timer portrait, and P2's ``paint`` fills ``0x5F``, and ``0x51`` as well
  unless P1's classic is using it. Both fit in bytes the first two free.
"""

import hashlib
import struct
import sys
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT.parent / "night_warriors_deluxe/tools/sh2"))
Assembler = import_module("asm").Assembler
design = import_module("research.experiments.EXP-0047.design_hooks")
cue = import_module("research.experiments.EXP-0056.select_cue")
hud = import_module("research.experiments.EXP-0060.hud_beret")
map_beret = import_module("research.experiments.EXP-0059.map_beret")

PROGRAM_BASE, PLAYER_BASE = 0x06008000, 0x06075C00
Z_FILES = (("PL1E0.Z", 0x060A2C00), ("PL1E1.Z", 0x060BFC00))
Z_LIMIT = 115215  # PL111.Z, the largest stock P2 file
ID, SIDE, VARIANT, CPU = 0xA2, 0xA1, 0xCC, 0xC5
CHOICE, MARK = 0x11E, 0x11F
SLOTS = 0x0604F584 + 0x0604F984  # either slot is this minus the other
PICK, PICK_END = 0x06016910, 0x06016990
HUD_REDS = PICK + 92  # after pick()
HUD_BACK = hud.C[0] + 26  # after EXP-0060's red loop
BERET_TAIL = design.SUIT_CAVE + 28  # after switch()
P1_MARK = 0x0604F584 + MARK
P2_BANK = 0x5F
TO_P2_BANK = (P2_BANK - 0x51) * 32
PICK_SHA256 = "4388ce7104c27fbe7d576b7838d3d1bf904ce8e80311496daca20b13a033eaff"

# Colours 8-D, by choice (X A Y B Z C = 0-5). 0 and 1 are her stock pair.
REGULAR = {  # Alpha 3 dark green, deep blue, pink-red, purple
    2: (0xBAEA, 0xA226, 0x9944, 0x8902, 0x8080, 0x80DF),
    3: (0xFE60, 0xED80, 0xD500, 0xB8C0, 0xA880, 0x815F),
    4: (0xD5DF, 0xB91B, 0xA899, 0xA053, 0x900E, 0xED1F),
    5: (0xFDD7, 0xED53, 0xDD0E, 0xC4CA, 0xB086, 0xDC1F),
}
CLASSIC = {  # SSF2 green (as EXP-0051), white, pink, silver, blue, grey
    0: (*design.SUIT, 0x815E),
    1: (0xFFFF, 0xEF79, 0xDEAE, 0xD5CE, 0xA8C6, 0xD5DD),
    2: (0xE6BF, 0xD63D, 0xCD9B, 0xB897, 0x9811, 0xB15F),
    3: (0xEF75, 0xDEF3, 0xC631, 0xB18E, 0xA10C, 0x823D),
    4: (0xF72E, 0xEEA8, 0xDE26, 0xCD82, 0xC540, 0x801F),
    5: (0xDEF7, 0xCE73, 0xB9CE, 0xA94A, 0x98C6, 0x801F),
}
STEPS = tuple((w & 31) / 31 for w in design.BERET)


def ramp(word: int) -> tuple[int, ...]:
    """Five beret shades of one colour, by the steps of EXP-0051's reds."""
    parts = [word >> shift & 31 for shift in (0, 5, 10)]
    return tuple(
        0x8000 | sum(round(p * step) << 5 * i for i, p in enumerate(parts))
        for step in STEPS
    )


def berets(choice: int) -> tuple[int, ...]:
    return design.BERET if choice == 0 else ramp(CLASSIC[choice][5])


def pick() -> bytes:
    """r4 = slot, r5 = input. Stock result in r0; the 0-5 choice at +0x11E."""
    a = Assembler(PICK)
    a.push_pr()
    a.op(0x8554)  # mov.w @(8,r5),r0
    a.mov(0, 1)
    a.op(0xC970)  # and #0x70,r0        kicks
    a.tst(0, 0)
    a.branch("bt/s", "punch")
    a.mov_imm(0, 6)
    a.mov_l_label("kicks", 7)
    a.op(0x4009)  # shlr2 r0
    a.branch("bra", "look")
    a.op(0x4009)  # shlr2 r0
    a.label("punch")
    a.mov(1, 0)
    a.op(0x4019)  # shlr8 r0
    a.op(0xC907)  # and #7,r0
    a.tst(0, 0)
    a.branch("bt", "store")
    a.mov_imm(1, 6)
    a.mov_l_label("punches", 7)
    a.label("look")
    a.op(0x007C)  # mov.b @(r0,r7),r0
    a.add(0, 6)
    a.label("store")
    a.mov_w_label("choice", 0)
    a.op(0x0464)  # mov.b r6,@(r0,r4)
    a.mov_w_label("id", 0)
    a.op(0x014C)  # mov.b @(r0,r4),r1
    a.mov_l_label("shift", 3)
    a.extu_b(1, 1)
    a.jsr(3)  # 1 << ID, as stock
    a.mov_imm(1, 0)
    a.mov_l_label("two", 2)
    a.tst(2, 0)
    a.branch("bt/s", "out")
    a.mov(6, 0)
    a.op(0xC901)  # and #1,r0
    a.label("out")
    a.pop_pr()
    a.rts()
    a.nop()
    a.label("choice")
    a.word(CHOICE)
    a.label("id")
    a.word(ID)
    a.align4()
    for name, value in (
        ("kicks", 0x06047D50),
        ("punches", 0x06047D58),
        ("shift", 0x0603347C),
        ("two", 0x5F000000),
    ):
        a.label(name)
        a.long(value)
    code = a.assemble()
    assert PICK + len(code) == HUD_REDS, len(code)
    return (code + hud_reds()).ljust(PICK_END - PICK, b"\0")


def hud_reds() -> bytes:
    """EXP-0060's red entries 8-C, by side. r1 = entry 8, r4 = 0 or 16."""
    a = Assembler(HUD_REDS)
    a.mov_w_label("p1", 2)  # not in a delay slot: PC is the target's there
    a.tst(4, 4)
    a.branch("bt", "go")
    a.mov_w_label("p2", 2)
    a.label("go")
    a.mov_imm(5, 3)
    a.label("reds")
    a.mov_w_store(2, 1)
    a.add_imm(1, 2)
    a.dt(3)
    a.branch("bf/s", "reds")
    a.add_imm(2, 1)
    a.mov_l_label("back", 3)
    a.op(0x432B)  # jmp @r3
    a.nop()
    a.label("p1")
    a.word(hud.RED)
    a.label("p2")
    a.word(hud.RED + (P2_BANK - 0x51) * 16)
    a.align4()
    a.label("back")
    a.long(HUD_BACK)
    code = a.assemble()
    assert len(code) <= PICK_END - HUD_REDS, len(code)
    return code


def hud_block() -> tuple[bytes, bytes]:
    """EXP-0060's block C and the same with its red loop moved to hud_reds."""
    old = hud.block_c()
    a = Assembler(hud.C[0] + 10)
    a.mov_l_label("reds", 3)
    a.op(0x432B)  # jmp @r3
    a.add_imm(-16, 1)  # back to entry 8
    a.align4()
    a.label("reds")
    a.long(HUD_REDS)
    new = old[:10] + a.assemble()
    skip = HUD_BACK - hud.C[0]
    return old, new + bytes(skip - len(new)) + old[skip:]


def dispatcher(map_side: bool = True) -> bytes:
    """EXP-0059's dispatcher, keeping the side bit in r1 and ending in the tail.

    The map draws either side from one base. ``map_side`` (CAM-038) takes the side
    there from r9, which points into the figure's own fighter file: bit 18 is 0 in
    all of P1's file and 1 in P2's past its first 0x400 bytes.
    """
    bh = map_beret.bh
    a = Assembler(bh.DISPATCH)
    a.mov_w_label("first", 0)
    a.op(0x3802)  # cmp/hs r0,r8
    a.branch("bf", "ret")
    a.op(0x50F4)  # mov.l @(16,r15),r0   SRCA base
    a.op(0x4019)  # shlr8 r0
    a.op(0x4009)  # shlr2 r0
    bases = [map_beret.P1_BASE, map_beret.MAP_BASE, map_beret.P2_BASE]
    if map_side:
        bases[1:] = bases[:0:-1]
    for base in bases[:2]:
        a.op(0x8800 | base >> 10)  # cmp/eq #imm,r0
        a.branch("bt", "side")
    a.op(0x8800 | bases[2] >> 10)
    a.branch("bf", "ret")
    if map_side:
        a.mov(9, 0)
        a.op(0x4029)  # shlr16 r0
        a.op(0xC904)  # and #4,r0
        a.op(0x4008)  # shll2 r0
    a.label("side")
    a.op(0xC910)  # and #0x10,r0
    a.mov(0, 1)
    a.op(0x4009)  # shlr2 r0
    a.shll8(0)  # side * 0x400
    a.mov_l_label("mark", 2)
    a.op(0x002C)  # mov.b @(r0,r2),r0
    a.op(0x8801)  # cmp/eq #1,r0
    a.branch("bf", "ret")
    hud._abs(a, "bra", BERET_TAIL)
    a.nop()
    a.label("ret")
    a.rts()
    a.nop()
    a.label("first")
    a.word(bh.FIRST_NEW)
    a.align4()
    a.label("mark")
    a.long(P1_MARK)
    return a.assemble().ljust(64, b"\0")


def beret_tail() -> bytes:
    """r12 = the next command, r1 = side bit, r2 = P1's mark address."""
    a = Assembler(BERET_TAIL)
    a.op(0x6020)  # mov.b @r2,r0         P1's mark
    a.tst(0, 0)
    a.branch("bf", "own")
    a.mov_imm(0, 1)
    a.label("own")
    a.mov(12, 2)
    a.add_imm(6 - 32, 2)  # the part's COLR
    a.op(0x6020)  # mov.b @r2,r0
    a.op(0xC9F8)  # and #0xF8,r0
    a.op(0xCB05)  # or #0x05,r0
    a.op(0x2200)  # mov.b r0,@r2
    a.mov_imm(0x10, 0)
    cue.sub(a, 1, 0)
    cue.sub(a, 1, 0)  # 0x10, or 0xF0
    a.rts()
    a.op(0x8021)  # mov.b r0,@(1,r2)
    return a.assemble()


def resolve(a) -> None:
    """Label ``resolve``: r14 = slot; r0 = the colour to show. Uses r3 r6 r7."""
    a.align4()
    a.label("resolve")
    a.mov_w_label("variant", 0)
    a.op(0x07EC)  # mov.b @(r0,r14),r7
    a.mov_w_label("cpu", 0)
    a.op(0x03EC)  # mov.b @(r0,r14),r3
    a.tst(3, 3)
    a.branch("bf", "stock")
    a.mov_w_label("choice", 0)
    a.op(0x06EC)  # mov.b @(r0,r14),r6
    a.mov(6, 0)
    a.op(0x207A)  # xor r7,r0
    a.op(0xC801)  # tst #1,r0
    a.branch("bt", "chosen")
    a.mov_l_label("slots", 3)
    a.op(0x33E8)  # sub r14,r3          the other slot
    a.mov_w_label("choice", 0)
    a.op(0x003C)  # mov.b @(r0,r3),r0
    a.cmp_eq(6, 0)
    a.branch("bt", "stock")
    a.label("chosen")
    a.rts()
    a.mov(6, 0)
    a.label("stock")
    a.rts()
    a.mov(7, 0)
    for name, value in (("variant", VARIANT), ("cpu", CPU), ("choice", CHOICE)):
        a.label(name)
        a.word(value)
    a.align4()
    a.label("slots")
    a.long(SLOTS)


def switch(paint_offset: int) -> bytes:
    """SUIT_CAVE: jump to this side's own ``paint``. r14 = slot."""
    a = Assembler(design.SUIT_CAVE)
    a.mov_w_label("side", 0)
    a.op(0x00EC)  # mov.b @(r0,r14),r0
    a.mov_l_label("p1", 3)
    a.tst(0, 0)
    a.branch("bt", "go")
    a.mov_l_label("p2", 3)
    a.label("go")
    a.op(0x432B)  # jmp @r3
    a.nop()
    a.label("side")
    a.word(SIDE)
    a.align4()
    for name, (_file, base) in zip(("p1", "p2"), Z_FILES, strict=True):
        a.label(name)
        a.long(base + paint_offset)
    code = a.assemble()
    assert design.SUIT_CAVE + len(code) == BERET_TAIL
    return (code + beret_tail()).ljust(64, b"\0")


def paint(origin: int) -> bytes:
    """r14 = slot, r5 = its buffer's colour 8. Keeps r1; r2 = 2 for classic."""
    a = Assembler(origin)
    a.push_pr()
    cue.bsr(a, "resolve")
    a.nop()
    a.mov(0, 6)
    a.mov_w_label("choice", 0)
    a.op(0x0E64)  # mov.b r6,@(r0,r14)
    a.mov_w_label("mark", 0)
    a.op(0x07EC)  # mov.b @(r0,r14),r7
    a.tst(7, 7)
    a.branch("bt/s", "plain")
    a.op(0x6063)  # mov r6,r0
    a.mov_imm(design.CLASSIC_D2, 2)
    a.branch("bra", "found")
    a.add_imm(6, 6)
    a.label("plain")
    a.op(0xC8FE)  # tst #0xFE,r0
    a.branch("bt", "out")  # 0 and 1 are the stock palettes
    a.label("found")  # r6 = row: Regular 0-5, Classic 6-11
    a.mov(6, 0)
    a.shll(0)
    a.add(6, 0)
    a.op(0x4008)  # shll2 r0            row * 12
    a.mov_l_label("suits", 4)
    a.add(0, 4)
    a.mov_imm(6, 3)
    a.label("suit")
    a.op(0x6045)  # mov.w @r4+,r0
    a.mov_w_store(0, 5)
    a.dt(3)
    a.branch("bf/s", "suit")
    a.add_imm(2, 5)
    a.tst(7, 7)
    a.branch("bt", "out")
    a.mov(6, 0)
    a.add_imm(-6, 0)
    a.mov(0, 3)
    a.op(0x4008)  # shll2 r0
    a.add(3, 0)
    a.shll(0)  # choice * 10
    a.mov_l_label("berets", 4)
    a.add(0, 4)
    a.mov_l_label("bank", 5)
    a.mov_w_label("side", 0)
    a.op(0x00EC)  # mov.b @(r0,r14),r0
    a.tst(0, 0)
    a.branch("bt", "shared")
    a.mov_w_label("to_p2", 0)
    a.add(0, 5)
    cue.bsr(a, "beret")
    a.nop()
    a.mov_l_label("p1_mark", 3)
    a.mov_b_load(3, 0)
    a.tst(0, 0)
    a.branch("bf", "out")
    a.add_imm(-10, 4)
    a.mov_l_label("bank", 5)
    a.label("shared")
    cue.bsr(a, "beret")
    a.nop()
    a.label("out")
    a.pop_pr()
    a.rts()
    a.nop()
    a.label("beret")  # five words from r4 to r5 and its second copy
    a.mov_w_label("gap", 6)
    a.add(5, 6)
    a.mov_imm(5, 3)
    a.label("beret_word")
    a.op(0x6045)  # mov.w @r4+,r0
    a.mov_w_store(0, 5)
    a.add_imm(2, 5)
    a.mov_w_store(0, 6)
    a.dt(3)
    a.branch("bf/s", "beret_word")
    a.add_imm(2, 6)
    a.rts()
    a.nop()
    for name, value in (
        ("mark", MARK),
        ("side", SIDE),
        ("to_p2", TO_P2_BANK),
        ("gap", cue.SHADOW_GAP),
    ):
        a.label(name)
        a.word(value)
    a.align4()
    for name, value in (
        ("suits", "suit_rows"),
        ("berets", "beret_rows"),
        ("bank", design.BANK510),
        ("p1_mark", P1_MARK),
    ):
        a.label(name)
        a.long(value)
    resolve(a)
    a.align4()
    a.label("suit_rows")
    for table in (REGULAR, CLASSIC):
        for choice in range(6):
            a.data(struct.pack(">6H", *table.get(choice, (0,) * 6)))
    a.label("beret_rows")
    for choice in range(6):
        a.data(struct.pack(">5H", *berets(choice)))
    return a.assemble()


def swap(data: bytearray, at: int, old: bytes, new: bytes) -> None:
    if data[at : at + len(old)] != old:
        raise ValueError(f"unexpected bytes at +{at:X}")
    data[at : at + len(new)] = new


def build(files: dict[str, bytes], map_side: bool = True) -> dict[str, bytes]:
    """Patched 0.BIN, PLAYER.Z, PL1E0.Z and PL1E1.Z of a classic-Cammy build."""
    out = {}
    offsets = {(len(files[name]) + 3) & ~3 for name, _base in Z_FILES}
    if len(offsets) != 1:
        raise ValueError("her two fighter files differ in size")
    offset = offsets.pop()
    for name, base in Z_FILES:
        out[name] = files[name].ljust(offset, b"\0") + paint(base + offset)
        if len(out[name]) > Z_LIMIT:
            raise ValueError(f"{name} {len(out[name])} > {Z_LIMIT}")
    program = bytearray(files["0.BIN"])
    span = slice(PICK - PROGRAM_BASE, PICK_END - PROGRAM_BASE)
    if hashlib.sha256(program[span]).hexdigest() != PICK_SHA256:
        raise ValueError("the button-to-variant function is not stock")
    program[span] = pick()
    cave = design.SUIT_CAVE - PROGRAM_BASE
    swap(program, cave, design.suit_cave(), switch(offset))
    at = map_beret.bh.DISPATCH - PROGRAM_BASE
    swap(program, at, map_beret.dispatcher(), dispatcher(map_side))
    swap(program, hud.C[0] - PROGRAM_BASE, *hud_block())
    out["0.BIN"] = bytes(program)
    player = bytearray(files["PLAYER.Z"])
    refill = design.REFILL - PLAYER_BASE
    stock = design.refill_block()[0]
    swap(player, refill, stock, stock)
    for old, new in ((0x2778, 0x2668), (0xE202, 0x0009)):  # any Cammy; r2 in paint
        at = stock.index(old.to_bytes(2, "big"))
        swap(player, refill + at, old.to_bytes(2, "big"), new.to_bytes(2, "big"))
    out["PLAYER.Z"] = bytes(player)
    return out


def main() -> None:
    decode = import_module("disasm").decode
    for title, code, origin in (
        ("pick", pick(), PICK),
        ("switch", switch(0x1AA78), design.SUIT_CAVE),
        ("paint", paint(0x060BD678), 0x060BD678),
        ("dispatcher", dispatcher(), map_beret.bh.DISPATCH),
        ("hud", hud_block()[1], hud.C[0]),
    ):
        print(f"{title} {origin:08X} {len(code)} bytes")
        for pc in range(origin, origin + len(code), 2):
            print(" ", decode(code, origin, pc)[1])


if __name__ == "__main__":
    main()
