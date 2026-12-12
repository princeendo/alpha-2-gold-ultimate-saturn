"""Assemble and check the classic-Cammy hooks of the Part 4 design (EXP-0047).

usage: design_hooks.py [IMAGE-FILES-DIR]

It also scans ``0.BIN`` and every ``*.Z`` for branches and literal-shaped
words into the rewritten ranges and for any use of the mark offset
``0x011F`` (``scan:`` lines; data words that only look like literals are
listed too).

IMAGE-FILES-DIR defaults to ``build/EXP-0045/image-files`` (the default
image's extracted files). The script changes no file. For each hook it
checks the stock bytes (or the free bytes) at the target in the default
image, assembles the new bytes with the Night Warriors Deluxe assembler,
and prints the file, bus address, file offset, byte count, stock bytes,
new bytes and a disassembly of the new bytes.

Design (README Part 4): the chooser in ``SELECT.Z`` turns the marker grid
byte ``MARK`` into ``1E`` and writes the per-side mark (slot ``+0x11F``:
1 for classic Cammy, 0 for any other pick); the round init in ``PLAYER.Z``
sets ``+0xD2`` = 2 and loads SUIT into the side's save buffer before the
stock buffer-to-shadow copy when ``+0xA2`` = ``1E`` and the mark is 1, and
clears the mark in any round whose ``+0xA2`` is not ``1E``; the
meter-gain function and the Training refill skip a slot whose ``+0xD2`` is
2. The refill is rewritten in place in fewer bytes; the round-init code
lives in the bytes this frees. The gain code lives in a free ``0.BIN`` run.
H1d (the optional Versus hook) is dropped (Colin, 2026-12-08): Versus never
loads SELECT.Z (Part 4b).

CAM-015 SELECT.Z ownership: H1b/H1c rewrite SELECT.Z bytes the cammy
component (EXP-0025 + EXP-0029 ``build_unlock``) already changes, so they
belong inside that component, after ``build_unlock`` (see ``hooks``).
"""

import hashlib
import struct
import sys
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT.parent / "night_warriors_deluxe/tools/sh2"))


BASES = {"0.BIN": 0x06008000, "SELECT.Z": 0x06066000, "PLAYER.Z": 0x06075C00}
DIGESTS = {
    "0.BIN": "6e7889b54688b5a19e47fe289c4c99f69fb19f6a677a15489522b613e77a6c95",
    "PLAYER.Z": "0c66d56cfb78f3ba7949cbbd14bfe68f8c3b5118727700fc5d2c3ce0ee88e197",
    "SELECT.Z": "32733960c0472c4b7383d5fa7f1db5abfbb0080855d88da1e4124f165b1242f6",
}

CAMMY = 0x1E
MARK = 0x9E  # Grid byte for classic Cammy (bit 7 set; no fighter uses it).
MARK_OFFSET = 0x11F  # Per-side mark: slot +0x11F (P1 0x0604F6A3, P2 0x0604FAA3).
CLASSIC_D2 = 2  # +0xD2 for classic Cammy; stock writes 0 or 1.
# CAM-017: the arcade suit greens (classic CPS 0462..0AC8) replace G2 in 8-C,
# and the beret overlay bank 510 gets R2 (EXP-0049 mockup.py, EXP-0051).
SUIT = (0xC735, 0xB2B1, 0xA22C, 0x9188, 0x8108)
BERET = (0x801F, 0x801A, 0x8015, 0x8010, 0x800A)
BANK510 = 0x06053C0C + 2 * 0x510 + 16  # CRAM shadow, colour 8 of bank 510
BANK510_COPY = BANK510 + 0x1000  # the palette loader's second copy
SUIT_CAVE = 0x06049F6C  # 64 zero bytes in 0.BIN (EXP-0049 step 7: unreferenced)
BUFFER8 = 0x0609F2B2  # P1 colour 8 in the save buffer; P2 is +0x60.

# Cammy's grid table in SELECT.Z: grid g, cell 17 (M. Bison) at
# 0x06082978 + 20 * g + 17. Bison's six bytes 0A 18 1E 0A 18 1E become
# 0A 18 1E MARK 0A 18.
GRID_BYTES = (
    (0x060829C5, 0x0A, MARK),
    (0x060829D9, 0x18, 0x0A),
    (0x060829ED, 0x1E, 0x18),
)

CHOOSER_JOIN = 0x06068FF0  # Start of the 30 bytes the chooser hook rewrites.
SLOT_POINTER_LITERAL = 0x06069018  # Stock literal 0x06053974 (current slot cell).
ROUND_INIT_HOOK = 0x060763B4  # 22 bytes: the buffer-to-shadow call and +0xD2 writer.
ROUND_INIT_RESUME = 0x060763CA
REFILL = 0x06076522  # 144 bytes: the three Training refill blocks.
REFILL_END = 0x060765B2
GAIN = 0x060807AC  # 12 bytes: the gain function's entry.
GAIN_BACK = 0x060807B8
GAIN_EXIT = 0x06080856
GAIN_CAVE = 0x0600BBA0  # 32 free FF bytes in 0.BIN (EXP-0027: unclaimed).

STOCK = {
    "chooser-branches": (0x06068FE8, "A00D0009A00B6543"),
    "chooser-join": (CHOOSER_JOIN, "0009" * 11 + "606C005C000B6EF6"),
    "round-init": (ROUND_INIT_HOOK, "D235420B64E364E3904F034CD033633C023C904B0424"),
    "gain-entry": (GAIN, "2FE6E0746E4300EC20088B4E"),
    "gain-cave": (GAIN_CAVE, "FF" * 32),
    "suit-cave": (SUIT_CAVE, "00" * 64),
}
REFILL_STOCK = bytes.fromhex(
    "640324488B14906602EC22288B1084E6600C8808890C905F00EC20088B08905C"
    "E23003ED33238903905701ED71010E15604388018B14904E00EC20088B1084E6"
    "600C8808890C904700EC20088B089044E26003ED33238903903F01ED71010E15"
    "604388028B14903600EC20088B1084E6600C8808890C902F00EC20088B08902C"
    "03ED922B33238903902701ED71010E15"
)  # 144 stock bytes at REFILL (default image)
# Literals the new code reads from stock pools (address: value).
POOL = {
    "SELECT.Z": {SLOT_POINTER_LITERAL: (4, 0x06053974)},
    "PLAYER.Z": {
        0x0607645E: (2, 0x00A2),
        0x06076490: (4, 0x06097248),
        0x0607648C: (4, 0x0607CFB4),
        0x060765F8: (2, 0x015D),
        0x060765FA: (2, 0x0080),
        0x060765FC: (2, 0x00BE),
        0x06076602: (2, 0x00A1),
    },
}


def ext(a, name: str, address: int) -> None:
    """Name a stock address so the assembler can reach it."""
    a.labels[name] = address


def chooser_branches() -> bytes:
    a = import_module("asm").Assembler(0x06068FE8)
    ext(a, "join", CHOOSER_JOIN)
    a.branch("bra", "join")  # Cammy's table (r5 set at 0x06068FE6).
    a.nop()
    a.branch("bra", "join")  # Stock table.
    a.mov(4, 5)
    return a.assemble()


def chooser_join() -> bytes:
    """r5 = table, r6 = grid offset. Returns the fighter in r0; writes the mark."""
    a = import_module("asm").Assembler(CHOOSER_JOIN)
    ext(a, "slot_pointer", SLOT_POINTER_LITERAL)
    a.extu_b(6, 0)
    a.op(0x005C)  # mov.b @(r0,r5),r0     grid byte (stock)
    a.mov_l_label("slot_pointer", 1)  # 0x06053974
    a.mov_l_load(1, 1)  # mov.l @r1,r1          current slot
    a.op(0x8800 | MARK)  # cmp/eq #MARK,r0
    a.op(0x0229)  # movt r2               mark = 1 if MARK
    a.branch("bf", "store")
    a.mov_imm(CAMMY, 0)  # MARK -> 1E
    a.label("store")
    a.mov_w_label("mark_offset", 3)
    a.add(3, 1)
    a.mov_b_store(2, 1)  # mov.b r2,@r1         slot+0x11F = mark
    a.rts()
    a.op(0x6EF6)  # mov.l @r15+,r14 (stock)
    a.label("mark_offset")
    a.word(MARK_OFFSET)
    a.nop()  # Pad to the stock pool at 0x0606900E.
    return a.assemble()


def round_init_hook(cave: int) -> bytes:
    """In place of the stock call and +0xD2 writer; r14 = slot."""
    a = import_module("asm").Assembler(ROUND_INIT_HOOK)
    ext(a, "w_a2", 0x0607645E)
    ext(a, "table", 0x06076490)
    ext(a, "copy", 0x0607648C)
    ext(a, "cave", cave)
    a.mov_w_label("w_a2", 0)  # 0xA2
    a.op(0x03EC)  # mov.b @(r0,r14),r3    ID
    a.mov_l_label("table", 0)  # 0x06097248 (per-ID +0xD2)
    a.extu_b(3, 3)
    a.op(0x023C)  # mov.b @(r0,r3),r2     stock +0xD2 value
    a.mov_l_label("copy", 1)  # 0x0607CFB4 (buffer-to-shadow copy)
    a.branch("bra", "cave")
    a.mov(3, 0)
    for _ in range(3):
        a.nop()  # Not reached.
    return a.assemble()


def refill_block() -> tuple[bytes, int]:
    """The rewritten refill (same rule, plus +0xD2 = 2 skips) and the round-init cave.

    Layout: 0x06076522 bra to the refill; the round-init cave; the refill,
    which ends at 0x060765B2 (stock continuation).
    """
    a = import_module("asm").Assembler(REFILL)
    for name, address in (
        ("done", REFILL_END),
        ("resume", ROUND_INIT_RESUME),
        ("w_15d", 0x060765F8),
        ("w_80", 0x060765FA),
        ("w_be", 0x060765FC),
        ("w_a1", 0x06076602),
    ):
        ext(a, name, address)
    a.branch("bra", "refill")
    a.mov(0, 4)  # mov r0,r4 (stock: r4 = refill setting)

    # Round-init cave. In: r0 = r3 = ID, r2 = stock +0xD2 value, r1 = 0x0607CFB4,
    # r14 = slot. Classic: r2 = 2, SUIT into the side's buffer colours 8-C and
    # BERET into bank 510 (suit_cave).
    # The mark is kept only for a 1E round: mark &= (ID == 1E), stored back,
    # so any non-Cammy round on that side clears it.
    a.label("round_init")
    a.op(0x8800 | CAMMY)  # cmp/eq #0x1E,r0
    a.op(0x0629)  # movt r6               r6 = (ID == 1E)
    a.mov_w_label("w_mark", 0)
    a.op(0x07EC)  # mov.b @(r0,r14),r7    mark
    a.op(0x2769)  # and r6,r7
    a.op(0x0E74)  # mov.b r7,@(r0,r14)    mark = mark & (ID == 1E)
    a.tst(7, 7)
    a.branch("bt", "call")  # not classic: stock path
    a.mov_w_label("w_a1", 0)
    a.op(0x00EC)  # mov.b @(r0,r14),r0    side
    a.mov_l_label("buffer8", 5)
    a.tst(0, 0)
    a.branch("bt/s", "p1")
    a.mov_imm(CLASSIC_D2, 2)
    a.add_imm(0x60, 5)  # P2 buffer
    a.label("p1")
    a.mov_l_label("suit_cave", 0)
    a.jsr(0)  # SUIT_CAVE (r5 = buffer colour 8)
    a.nop()
    a.label("call")
    a.op(0x2F26)  # mov.l r2,@-r15
    a.jsr(1)  # 0x0607CFB4 (stock call)
    a.mov(14, 4)
    a.op(0x62F6)  # mov.l @r15+,r2
    a.mov_w_label("w_d2", 0)
    a.branch("bra", "resume")
    a.op(0x0E24)  # mov.b r2,@(r0,r14)   +0xD2 (stock store)
    a.label("w_mark")
    a.word(MARK_OFFSET)
    a.label("w_d2")
    a.word(0x00D2)
    a.align4()
    a.label("buffer8")
    a.long(BUFFER8)
    a.label("suit_cave")
    a.long(SUIT_CAVE)
    while a.pc < REFILL_END - 64:
        a.nop()
    cave_end = a.pc

    # Refill: r4 = setting (0, 1, 2 refill to 0x30, 0x60, 0x90; others none).
    a.label("refill")
    a.mov_imm(2, 1)
    a.op(0x3416)  # cmp/hi r1,r4
    a.branch("bt", "done")
    a.mov_w_label("w_15d", 0)
    a.op(0x00EC)  # mov.b @(r0,r14),r0
    a.tst(0, 0)
    a.branch("bf", "done")
    a.op(0x84E6)  # mov.b @(6,r14),r0
    a.extu_b(0, 0)
    a.op(0x8808)  # cmp/eq #8,r0
    a.branch("bt", "done")
    a.mov_w_label("w_80", 0)
    a.op(0x01EC)  # mov.b @(r0,r14),r1   +0x80
    a.tst(1, 1)
    a.branch("bf", "done")
    a.add_imm(0x52, 0)  # r0 = 0xD2
    a.op(0x00EC)  # mov.b @(r0,r14),r0
    a.op(0x8800 | CLASSIC_D2)  # cmp/eq #2,r0
    a.branch("bt", "done")
    a.mov_w_label("w_be", 0)
    a.op(0x03ED)  # mov.w @(r0,r14),r3   meter
    a.mov(4, 2)
    a.add_imm(1, 2)
    a.mov(2, 1)
    a.shll(2)
    a.add(1, 2)
    a.op(0x4208)  # shll2 r2
    a.op(0x4208)  # shll2 r2             cap = 0x30 * (setting + 1)
    a.op(0x3323)  # cmp/ge r2,r3
    a.branch("bt", "done")
    a.add_imm(1, 3)
    a.op(0x0E35)  # mov.w r3,@(r0,r14)
    code = a.assemble()
    if a.pc != REFILL_END:
        raise SystemExit(f"refill block ends at {a.pc:08X}")
    return bytes(code), cave_end


def gain_entry() -> bytes:
    a = import_module("asm").Assembler(GAIN)
    a.op(0x2FE6)  # mov.l r14,@-r15 (stock)
    a.mov_l_label("cave", 0)
    a.op(0x402B)  # jmp @r0
    a.op(0x6E43)  # mov r4,r14 (stock)
    a.label("cave")
    a.long(GAIN_CAVE)
    return a.assemble()


def gain_cave() -> bytes:
    """Stock +0x74 test, then skip the whole function when +0xD2 = 2."""
    a = import_module("asm").Assembler(GAIN_CAVE)
    a.mov_imm(0x74, 0)
    a.op(0x01EC)  # mov.b @(r0,r14),r1   +0x74
    a.tst(1, 1)
    a.mov_l_label("exit", 2)
    a.branch("bf", "go")
    a.add_imm(0x5E, 0)  # r0 = 0xD2
    a.op(0x00EC)  # mov.b @(r0,r14),r0
    a.op(0x8800 | CLASSIC_D2)  # cmp/eq #2,r0
    a.branch("bt", "go")
    a.mov_l_label("back", 2)
    a.label("go")
    a.op(0x422B)  # jmp @r2
    a.nop()
    a.label("exit")
    a.long(GAIN_EXIT)
    a.label("back")
    a.long(GAIN_BACK)
    return a.assemble()


def suit_cave() -> bytes:
    """r5 = side buffer colour 8: SUIT there, BERET into bank 510 (both copies).

    Uses r0 r3-r7; keeps r1, r2 and r14 for the round-init cave.
    """
    a = import_module("asm").Assembler(SUIT_CAVE)
    a.op(0xC700)  # mova words,r0 (patched below)
    a.mov_l_label("bank", 3)
    a.mov_l_label("copy", 4)
    a.mov_imm(len(SUIT), 7)
    a.label("loop")
    a.op(0x6605)  # mov.w @r0+,r6        suit
    a.mov_w_store(6, 5)
    a.add_imm(2, 5)
    a.op(0x6605)  # mov.w @r0+,r6        beret
    a.mov_w_store(6, 3)
    a.add_imm(2, 3)
    a.mov_w_store(6, 4)
    a.dt(7)
    a.branch("bf/s", "loop")
    a.add_imm(2, 4)
    a.op(0x000B)  # rts
    a.nop()
    a.align4()
    a.label("bank")
    a.long(BANK510)
    a.label("copy")
    a.long(BANK510_COPY)
    a.label("words")
    a.data(
        struct.pack(
            ">10H", *(w for pair in zip(SUIT, BERET, strict=True) for w in pair)
        )
    )
    code = bytearray(a.assemble())
    disp = (a.labels["words"] - (SUIT_CAVE & ~3) - 4) // 4
    code[0:2] = (0xC700 | disp).to_bytes(2, "big")
    code += bytes(64 - len(code))
    return bytes(code)


def listing(code: bytes, address: int) -> list[str]:
    decode = import_module("disasm").decode
    lines, pc = [], address
    while pc < address + len(code):
        _size, text = decode(code, address, pc)
        word = code[pc - address : pc - address + 2].hex().upper()
        lines.append(f"  {pc:08X}: {word}  {text}")
        pc += 2
    return lines


def load(files: Path) -> dict[str, bytes]:
    data = {name: (files / name).read_bytes() for name in BASES}
    for name, digest in DIGESTS.items():
        if hashlib.sha256(data[name]).hexdigest() != digest:
            raise SystemExit(f"{name} is not the default image's")
    for name, pool in POOL.items():
        for address, (size, value) in pool.items():
            off = address - BASES[name]
            if int.from_bytes(data[name][off : off + size], "big") != value:
                raise SystemExit(f"{name} literal {address:08X} != {value:X}")
    return data


# Rewritten ranges (file, first, last): branches and literals into them are scanned.
REWRITTEN = (
    ("SELECT.Z", 0x06068FF0, 0x0606900D),
    ("PLAYER.Z", 0x060763B6, 0x060763C9),
    ("PLAYER.Z", 0x06076524, 0x060765B1),
    ("PLAYER.Z", 0x060807AE, 0x060807B7),
    ("0.BIN", GAIN_CAVE, GAIN_CAVE + 31),
    ("0.BIN", SUIT_CAVE, SUIT_CAVE + 63),
)
# Branches the hooks themselves retarget or contain (from, to-range file).
KNOWN_BRANCHES = {0x06068FE8, 0x06068FEC}


def scan(files: Path) -> None:
    """Print branches into the rewritten ranges from outside them, literal-shaped
    words that point into them, and every use of 0x011F as a mov.w literal or
    an absolute slot+0x11F long, in 0.BIN and every *.Z file."""
    paths = [*sorted(files.glob("*.Z")), files / "0.BIN"]
    for name, first, last in REWRITTEN:
        data = (files / name).read_bytes()
        base = BASES[name]
        for off in range(0, len(data) - 1, 2):
            op = int.from_bytes(data[off : off + 2], "big")
            pc = base + off
            if op >> 12 in (0xA, 0xB):
                disp = (op & 0xFFF) - (0x1000 if op & 0x800 else 0)
            elif op >> 8 in (0x89, 0x8B, 0x8D, 0x8F):
                disp = (op & 0xFF) - (0x100 if op & 0x80 else 0)
            else:
                continue
            target = pc + 4 + 2 * disp
            inside = first - 2 <= pc <= last  # 0x06076522 is the refill entry
            if first <= target <= last and not inside and pc not in KNOWN_BRANCHES:
                print(f"scan: branch-shaped word at {name} {pc:08X} -> {target:08X}")
    slots = {0x0604F584 + MARK_OFFSET, 0x0604F984 + MARK_OFFSET}
    for path in paths:
        data = path.read_bytes()
        for off in range(0, len(data) - 3, 2):
            value = int.from_bytes(data[off : off + 4], "big")
            for _name, first, last in REWRITTEN:
                if first <= value <= last:
                    print(f"scan: literal-shaped {value:08X} at {path.name} +{off:X}")
            if value in slots and off % 4 == 0:
                print(f"scan: slot+0x11F long {value:08X} at {path.name} +{off:X}")
        for off in range(0, len(data) - 1, 2):
            op = int.from_bytes(data[off : off + 2], "big")
            if op >> 12 == 9:
                at = off + 4 + (op & 0xFF) * 2
                if data[at : at + 2] == MARK_OFFSET.to_bytes(2, "big"):
                    print(f"scan: mov.w literal 0x011F at {path.name} +{off:X}")
    print("scan: done")


def hooks(files: Path | None = None) -> list[tuple[str, str, int, bytes, bytes]]:
    """Every hook as (title, file, address, stock, new): the single hook list.

    ``classic_poke.py`` and the CAM-015 builder import this. H1d (the
    optional Versus hook) is dropped (Colin, 2026-12-08): Versus never
    loads SELECT.Z (README Part 4b), so there is no H1d hook.

    The stock bytes come from the default image's extracted files
    (``load`` checks them by SHA-256) and are the DEFAULT image's (EXP-0029)
    bytes, not SRC-001's. CAM-015 note: H1b and H1c rewrite SELECT.Z bytes
    that the cammy component (EXP-0025 + EXP-0029 ``build_unlock``) already
    changes (about 0x06068FCE..0x06069005; EXP-0027 gives 0x06068FD2..9005),
    and ``build_combined.merge`` raises ``Conflict`` when a second component
    changes the same bytes. So H1b and H1c must be applied inside the cammy
    component, after ``build_unlock``, not as a separate component.
    """
    data = load(files or ROOT / "build/EXP-0045/image-files")
    out = code_hooks()
    for title, file, address, stock, _new in out:
        off = address - BASES[file]
        if data[file][off : off + len(stock)] != stock:
            raise SystemExit(f"{title}: stock bytes differ at {address:08X}")
    return out


def code_hooks() -> list[tuple[str, str, int, bytes, bytes]]:
    """The ``hooks()`` list with the stock bytes from constants (no file read)."""
    out = [
        ("H1a grid bytes", "SELECT.Z", address, bytes([old]), bytes([new]))
        for address, old, new in GRID_BYTES
    ]
    refill, _cave_end = refill_block()
    stock = {key: bytes.fromhex(hexes) for key, (_a, hexes) in STOCK.items()}
    for title, file, address, old, code in (
        ("H1b chooser branches", "SELECT.Z", 0x06068FE8, stock["chooser-branches"],
         chooser_branches()),
        ("H1c chooser join", "SELECT.Z", CHOOSER_JOIN, stock["chooser-join"],
         chooser_join()),
        ("H2 round-init hook", "PLAYER.Z", ROUND_INIT_HOOK, stock["round-init"],
         round_init_hook(REFILL + 4)),
        ("H4 refill + round-init cave", "PLAYER.Z", REFILL, REFILL_STOCK, refill),
        ("H3a gain entry", "PLAYER.Z", GAIN, stock["gain-entry"], gain_entry()),
        ("H3b gain cave", "0.BIN", GAIN_CAVE, stock["gain-cave"], gain_cave()),
        ("H2b suit cave", "0.BIN", SUIT_CAVE, stock["suit-cave"], suit_cave()),
    ):  # fmt: skip
        if len(old) != len(code):
            raise SystemExit(f"{title}: {len(code)} bytes, stock {len(old)}")
        out.append((title, file, address, old, code))
    return out


def main() -> None:
    files = (
        Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "build/EXP-0045/image-files"
    )
    data = load(files)
    _refill, cave_end = refill_block()
    print("H1d Versus: dropped (Colin, 2026-12-08); Versus never loads SELECT.Z")
    total = differ = 0
    for title, name, address, stock, code in hooks(files):
        base = BASES[name]
        off = address - base
        if title == "H1a grid bytes":
            where = f"{name} {address:08X} (file 0x{off:X})"
            if data[name][off] != stock[0]:
                raise SystemExit(f"grid byte {address:08X} != {stock[0]:02X}")
            print(f"{title}: {where} {stock[0]:02X} -> {code[0]:02X}")
            total += 1
            differ += 1
            continue
        key = {
            "H1b chooser branches": "chooser-branches",
            "H1c chooser join": "chooser-join",
            "H2 round-init hook": "round-init",
            "H3a gain entry": "gain-entry",
            "H3b gain cave": "gain-cave",
            "H2b suit cave": "suit-cave",
        }.get(title)
        if key:
            want = bytes.fromhex(STOCK[key][1])
            if STOCK[key][0] != address or stock != want:
                raise SystemExit(f"{title}: stock bytes differ: {stock.hex()}")
        elif stock != data[name][REFILL - base : REFILL_END - base]:
            raise SystemExit("refill bytes differ")
        changed = sum(1 for x, y in zip(stock, code, strict=True) if x != y)
        total += len(code)
        differ += changed
        span = f"{address:08X}-{address + len(code) - 1:08X} (file 0x{off:X})"
        print(f"{title}: {name} {span} {len(code)} bytes, {changed} differ")
        print(f"  stock {stock.hex().upper()}")
        print(f"  new   {code.hex().upper()}")
        print("\n".join(listing(code, address)))
    size = cave_end - REFILL - 4
    print(f"round-init cave {REFILL + 4:08X}-{cave_end - 1:08X} ({size} bytes)")
    print(f"bytes rewritten in all: {total}, differing: {differ}")
    scan(files)


if __name__ == "__main__":
    main()
