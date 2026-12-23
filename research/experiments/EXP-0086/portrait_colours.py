"""Both Cammys' chosen colour on VS, exchange, WINNER and continue (CAM-021).

usage: portrait_colours.py           print the new code as a listing

``0x0600B00C..0x0600B807`` is the stack of the game's task 4. No stock file
starts that task (every start passes 0-3), the bytes are zero on disc and were
zero in every saved state read, so ``CAVE`` there is always resident.

- ``compose`` (r1 = slot) builds her portrait palettes for the colour
  ``resolve`` gives: the three banks of her stock variant, the beret bank and
  the eye bank, 32 bytes each, in ``BUFFER``. New colours and classic start
  from variant 0 and write the sweater, collar and beret shades over it.
- EXP-0067's VS and exchange blocks and EXP-0065's WINNER hook now take all
  their Cammy palettes from it, on every path.
- ``figure`` gives EXP-0068's block the dimmed palette of the colour, from
  entries added to ``CONT.Z``, and writes the beret to bank ``0x51``. After a
  fight ``+0x11E`` holds the colour ``paint`` showed, so it reads that.
"""

import struct
from importlib import import_module

fc = import_module("research.experiments.EXP-0086.fight_colours")
sc = import_module("research.experiments.EXP-0086.select_colours")
face = import_module("research.experiments.EXP-0067.portrait_beret")
fig = import_module("research.experiments.EXP-0068.figure_colours")
win, cue, Assembler = face.win, fc.cue, fc.Assembler

PROGRAM_BASE = fc.PROGRAM_BASE
CAVE, CAVE_END = 0x0600B00C, 0x0600B808
BERET, EYE = 96, 128  # offsets in BUFFER
BUFFER = CAVE_END - 160
FIRST_ROW = 2  # Regular 0 and 1 are the stock pair
# Words 10-15 of bank 0, 9-15 of bank 1, 9-15 of the beret bank.
PARTS = ((20, 6), (32 + 18, 7), (BERET + 18, 7))
VS_COPY3 = 0x0602A4B4  # r4 -> r5, 0x60 bytes: the copy routine's second entry
FIG_CALL = (0x0602267C, 0x0602268C)  # classic's choice in EXP-0068's block
FIG_OLD = bytes.fromhex("88018B056053881E8B02EC604C007B01")
DIM = 0.45  # the table darkens the stock blues about this much


def rows() -> list[tuple[bool, int]]:
    """(classic, choice) of rows FIRST_ROW-11."""
    return [(n > 5, n % 6) for n in range(FIRST_ROW, 12)]


def dimmed(word: int) -> int:
    return 0x8000 | sum(round((word >> s & 31) * DIM) << s for s in (0, 5, 10))


def _row(a) -> None:
    """After resolve: r0 = r6 = row (Regular 0-5, Classic 6-11)."""
    a.mov(0, 6)
    a.mov_w_label("mark", 0)
    a.op(0x07EC)  # mov.b @(r0,r14),r7
    a.tst(7, 7)
    a.branch("bt", "row")
    a.add_imm(6, 6)
    a.label("row")
    a.mov(6, 0)


def compose() -> tuple[bytes, dict[str, int]]:
    a = Assembler(CAVE)
    a.push_pr()
    cue.push(a, 14)
    a.mov(1, 14)
    cue.bsr(a, "resolve")
    a.nop()
    _row(a)
    a.mov_l_label("table", 4)
    a.op(0x8801)  # cmp/eq #1,r0
    a.branch("bf", "copy")
    a.add_imm(96, 4)  # stock lime
    a.label("copy")
    a.mov(4, 7)
    a.add_imm(32, 7)
    a.mov_l_label("buffer", 5)
    cue.bsr(a, "longs")
    a.mov_imm(24, 3)
    for _ in range(2):  # beret and eye banks start as her second bank
        a.mov(7, 4)
        cue.bsr(a, "longs")
        a.mov_imm(8, 3)
    a.mov(6, 0)
    a.op(0xC8FE)  # tst #0xFE,r0
    a.branch("bt", "built")
    a.add_imm(-FIRST_ROW, 0)
    a.op(0x4008)  # shll2 r0
    a.shll(0)
    a.mov(0, 3)
    a.op(0x4008)  # shll2 r0
    a.add(3, 0)  # * 40
    a.mov_l_label("rows", 4)
    a.add(0, 4)
    for at, count in PARTS:
        a.mov_l_label("buffer", 5)
        a.add_imm(at, 5)
        cue.bsr(a, "words")
        a.mov_imm(count, 3)
    a.label("built")
    cue.pop(a, 14)
    a.mov_l_label("buffer", 0)
    a.pop_pr()
    a.rts()
    a.nop()
    for name, load, store, step in (
        ("longs", 0x6246, 0x2522, 4),  # mov.l @r4+,r2; mov.l r2,@r5
        ("words", 0x6245, 0x2521, 2),
    ):
        a.label(name)
        a.op(load)
        a.op(store)
        a.dt(3)
        a.branch("bf/s", name)
        a.add_imm(step, 5)
        a.rts()
        a.nop()
    # figure: r13 = slot, r5 = ID, r12 = table entry (kept unless hers changes)
    a.align4()
    a.label("figure")
    a.mov(5, 0)
    a.op(0x8800 | face.CAMMY_ID)
    a.branch("bf", "other")
    a.push_pr()
    cue.push(a, 14)
    a.mov(13, 14)
    a.mov_w_label("shown", 0)  # not resolve: a beaten human's slot reads as CPU
    a.op(0x00EC)  # mov.b @(r0,r14),r0
    a.mov(0, 6)
    a.mov_w_label("mark", 0)
    a.op(0x07EC)
    a.tst(7, 7)
    a.branch("bf", "classic")
    a.mov(6, 0)
    a.op(0xC8FE)  # tst #0xFE,r0
    a.branch("bt", "kept")
    a.branch("bra", "entry")
    a.nop()
    a.label("classic")
    a.mov(6, 0)  # choice * 10
    a.mov(6, 3)
    a.op(0x4008)
    a.add(3, 0)
    a.shll(0)
    a.mov_l_label("berets", 4)
    a.add(0, 4)
    a.mov_l_label("bank", 5)
    a.mov_w_label("gap", 7)
    a.add(5, 7)
    a.mov_imm(5, 3)
    a.label("beret")
    a.op(0x6245)  # mov.w @r4+,r2
    a.mov_w_store(2, 5)
    a.add_imm(2, 5)
    a.mov_w_store(2, 7)
    a.dt(3)
    a.branch("bf/s", "beret")
    a.add_imm(2, 7)
    a.add_imm(6, 6)
    a.label("entry")
    a.mov_w_label("first_entry", 12)
    a.add(6, 12)
    a.label("kept")
    cue.pop(a, 14)
    a.pop_pr()
    a.label("other")
    a.rts()
    a.nop()
    for name, value in (
        ("mark", fc.MARK),
        ("shown", fc.CHOICE),
        ("gap", cue.SHADOW_GAP),
        ("first_entry", fig.CLASSIC),
    ):
        a.label(name)
        a.word(value)
    fc.resolve(a)
    a.align4()
    for name, value in (
        ("table", win.STOCK_TABLE),
        ("buffer", BUFFER),
        ("rows", "row_data"),
        ("berets", "beret_data"),
        ("bank", fc.design.BANK510),
    ):
        a.label(name)
        a.long(value)
    a.label("row_data")
    for classic, choice in rows():
        for part in sc.portrait(classic, choice):
            a.data(struct.pack(f">{len(part)}H", *part))
    a.label("beret_data")
    for choice in range(6):
        a.data(struct.pack(">5H", *fc.berets(choice)))
    code = a.assemble()
    if CAVE + len(code) > BUFFER:
        raise ValueError(f"cave needs {len(code)} bytes")
    return code, a.labels


def demo_block() -> bytes:
    """EXP-0067's exchange copies, with her palettes from ``compose``."""
    a = Assembler(face.DEMO[0])
    a.labels.update(A2=face.DEMO_A2, END=face.DEMO_END)
    a.mov_l_store(1, 13)
    a.mov_imm(0x78, 0)
    a.op(0x01EE)  # mov.l @(r0,r14),r1   human slot
    a.mov_w_label("A2", 0)
    a.op(0x001C)  # mov.b @(r0,r1),r0   ID
    a.op(0x8800 | face.CAMMY_ID)
    a.branch("bf", "copies")
    a.mov_l_label("compose", 2)
    a.jsr(2)
    a.nop()
    a.mov_l_store(0, 10)
    a.mov(0, 4)
    a.add_imm(BERET, 4)
    a.mov_imm(5 + face.DEMO_PALETTE, 6)
    a.jsr(8)
    a.mov_imm(7, 5)
    a.label("copies")
    a.mov_l_load(10, 4)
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
    a.align4()
    a.label("compose")
    a.long(CAVE)
    return face._fill(a.assemble(), face.DEMO)


def vs_block() -> bytes:
    """EXP-0067's VS source choice; LONG_BLOB holds ``compose`` instead."""
    a = Assembler(face.VS[0])
    a.labels.update(A2=face.VS_A2, OFFSETS=face.LONG_OFFSETS, TABLE=face.LONG_TABLE)
    a.labels.update(COMPOSE=face.LONG_BLOB, VRAM=face.LONG_VRAM, COPY=face.LONG_COPY)
    a.mov_w_label("A2", 0)
    a.op(0x05DC)  # mov.b @(r0,r13),r5   ID
    a.extu_b(5, 5)
    a.mov_l_label("VRAM", 6)
    a.mov_imm(0x18, 3)
    a.op(0x3533)  # cmp/ge r3,r5
    a.branch("bf", "copy")
    a.mov(5, 0)
    a.op(0x8800 | face.CAMMY_ID)
    a.branch("bt", "cammy")
    a.shll(0)
    a.mov_l_label("OFFSETS", 1)
    a.mov_w_index(1, 1)  # mov.w @(r0,r1),r1
    a.mov_l_label("TABLE", 6)
    a.add(1, 6)
    a.mov_imm(0, 5)  # the table's blocks are not indexed by ID * 0x120
    a.label("copy")
    a.mov(12, 7)
    a.mov_l_label("COPY", 2)
    a.add_imm(64, 7)
    a.jsr(2)
    a.mov(13, 4)
    a.branch("bra", "END")
    a.nop()
    a.label("cammy")
    a.mov_l_label("COMPOSE", 2)
    a.jsr(2)
    a.mov(13, 1)
    a.mov(0, 4)
    a.add_imm(BERET, 4)
    a.mov_l_label("COPY", 2)
    a.add_imm(VS_COPY3 - face.COPY, 2)
    a.jsr(2)
    a.mov(12, 5)
    a.mov_l_label("COMPOSE", 2)
    a.jsr(2)
    a.mov(13, 1)
    a.mov(0, 4)
    a.mov_l_label("COPY", 2)
    a.add_imm(VS_COPY3 - face.COPY, 2)
    a.mov(12, 5)
    a.jsr(2)
    a.add_imm(64, 5)
    a.labels["END"] = face.VS[1]
    return face._fill(a.assemble(), face.VS)


def winner_block() -> bytes:
    """EXP-0065's block B: RAM-mode entry, then her five banks."""
    a = Assembler(win.B[0])
    a.labels.update(RAM=win.LONG_RAM, COMMON=win.COMMON, RESUME=win.RESUME)
    a.mov_l_label("RAM", 1)
    a.branch("bra", "COMMON")
    a.nop()
    assert a.pc == win.CAMMY
    a.mov_l_label("compose", 2)
    a.jsr(2)
    a.mov(13, 1)
    a.mov(0, 9)
    for offset, bank in ((EYE, 4), (BERET, 3)):
        a.mov(9, 4)
        a.add_imm(offset - 64, 4)
        a.add_imm(64, 4)
        a.mov(12, 6)
        a.add_imm(bank, 6)
        a.jsr(10)
        a.mov(11, 5)
    a.branch("bra", "RESUME")
    a.nop()
    a.align4()
    a.label("compose")
    a.long(CAVE)
    return face._fill(a.assemble(), win.B)


def figure_call(figure: int) -> bytes:
    a = Assembler(FIG_CALL[0])
    a.mov_l_label("figure", 3)
    a.jsr(3)
    a.nop()
    a.labels["start"] = FIG_CALL[1]
    a.branch("bra", "start")
    a.nop()
    a.align4()
    a.label("figure")
    a.long(figure)
    code: bytes = a.assemble()
    assert len(code) == len(FIG_OLD)
    return code


def build_program(program: bytes) -> bytes:
    out = bytearray(program)
    code, labels = compose()
    size = CAVE_END - CAVE
    for at, old, new in (
        (CAVE, bytes(size), code.ljust(size, b"\0")),
        (face.DEMO[0], face.demo_block(), demo_block()),
        (face.VS[0], face.vs_block(), vs_block()),
        (face.LONG_BLOB, struct.pack(">I", face.BLOB), struct.pack(">I", CAVE)),
        (win.B[0], win.block_b(), winner_block()),
        (FIG_CALL[0], FIG_OLD, figure_call(labels["figure"])),
    ):
        fc.swap(out, at - PROGRAM_BASE, old, new)
    return bytes(out)


def patch_cont(pack: bytes) -> bytes:
    """CONT.Z with a dimmed palette per new colour, at entry CLASSIC + row."""
    out = bytearray(pack)
    base = bytes(pack[fig.ENTRIES + 32 * fig.STOCK_ENTRY :][:32])
    for classic, choice in rows():
        if classic and choice == 0:
            continue  # EXP-0068's hand-made greens, moved below
        entry = bytearray(base)
        suit = (fc.CLASSIC if classic else fc.REGULAR)[choice]
        entry[16:28] = struct.pack(">6H", *map(dimmed, suit))
        at = fig.ENTRIES + 32 * (fig.CLASSIC + choice + 6 * classic)
        fc.swap(out, at, b"\xff" * 32, bytes(entry))
    green = fig.ENTRIES + 32 * fig.CLASSIC
    fc.swap(out, green + 6 * 32, b"\xff" * 32, pack[green : green + 32])
    return bytes(out)


def main() -> None:
    decode = import_module("disasm").decode
    code, labels = compose()
    for title, block, origin in (
        ("cave", code[: labels["resolve"] - CAVE], CAVE),
        ("demo", demo_block(), face.DEMO[0]),
        ("vs", vs_block(), face.VS[0]),
        ("winner", winner_block(), win.B[0]),
        ("figure call", figure_call(labels["figure"]), FIG_CALL[0]),
    ):
        print(f"{title} {origin:08X} {len(block)} bytes")
        for pc in range(origin, origin + len(block), 2):
            print(f"  {pc:08X}", decode(block, origin, pc)[1])
    print(f"cave used {len(code)} of {BUFFER - CAVE}")


if __name__ == "__main__":
    main()
