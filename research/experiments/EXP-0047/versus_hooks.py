"""Assemble and check the Versus classic-Cammy hook (EXP-0047 Task 4b).

usage: versus_hooks.py [IMAGE-FILES-DIR]

The Versus list does not use the SELECT.Z chooser. Each frame, for each
side that has not confirmed, 0.BIN 0x060151FE stores the row's fighter in
slot +0xA2 and calls 0x060154C6, which reads the per-side record's press
count (record +0x0E; a cursor move clears it) and the 19-row, four-entry
table 0x06047B44 (row = list row, entry = count) and stores the result in
+0xA2. A Start press adds 1 (3 wraps to 0). Entry FF: count 0 and entry 0.
Entry with bit 7: the low seven bits, count 0, no press sound. Other
entries: stored as they are. The CAMMY row (0x12) is stock ``9E 9E FF FF``,
so a press there changes nothing.

Task 4b (V1-V3):

- V1 table: CAMMY row entries 0 and 1 become ``1E`` and ``CLASSIC`` (0x5E).
  No press: 1E (Alpha). One press: CLASSIC. Two: FF, so count 0 and 1E.
- V2 join (in place, 0x060155D2..0x060155F1): every path of 0x060154C6
  meets here after its +0xA2 store. It jumps to the cave and keeps the
  stock tail (press sound through 0x060191AE, or rts) in fewer bytes.
- V3 cave (0.BIN free FF run 0x0600B9A4..0x0600B9C3): CLASSIC becomes 1E in
  +0xA2, and the side's mark +0x11F = (stored byte == CLASSIC). It runs every
  frame the side is choosing, so any other row or count writes mark 0.

The script changes no file. It checks the default image's 0.BIN, the stock
bytes and the pool literals the new code reads, assembles V2 and V3 with the
Night Warriors Deluxe assembler, scans 0.BIN and every *.Z for branches and
literal-shaped words into the rewritten ranges, and prints the bytes.
"""

from __future__ import annotations

import hashlib
import sys
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ASM_DIR = ROOT.parent / "night_warriors_deluxe/tools/sh2"

BASE = 0x06008000  # 0.BIN load address
DIGEST = "6e7889b54688b5a19e47fe289c4c99f69fb19f6a677a15489522b613e77a6c95"

CAMMY = 0x1E
CLASSIC = 0x5E  # V1 entry for classic Cammy: bit 7 clear, above every fighter ID.
MARK_OFFSET = 0x11F

TABLE = 0x06047B44  # 19 rows x 4 entries; read at 0x06015544 and 0x06015592
CAMMY_ROW = TABLE + 4 * 0x12  # 0x06047B8C
CAMMY_ROW_STOCK = bytes.fromhex("9E9EFFFF")
CAMMY_ROW_NEW = bytes([CAMMY, CLASSIC, 0xFF, 0xFF])
# The alternate table, used when byte 0x06046310[side] != 0 (0x06015504..12).
ALT_TABLE = 0x06047B90
ALT_CAMMY_ROW = ALT_TABLE + 4 * 0x12  # 0x06047BD8, stock 9E 9E FF FF as well

JOIN = 0x060155D2
JOIN_END = 0x060155F2  # stock pool starts here
JOIN_STOCK = bytes.fromhex(
    "677C 2778 8908 900B E502 6CF6 04EC 6DF6 644C D309 432B 6EF6 6CF6 6DF6 000B 6EF6"
)
RESUME = 0x060155DC  # back in the join after the cave
CAVE = 0x0600B9A4
CAVE_END = 0x0600B9C3
POOL = {  # stock literals the new code reads: address -> (size, value)
    0x0601560C: (4, 0x060191AE),
}


# V4 (CAM-042): a name takes the colour for its press count if its fighter is 12-1D,
# the stock alternates, which are also the only rows with a count. Going by the count
# (record +0x0E) keeps those and adds classic Cammy, who is 1E. In place of
# cmp/ge r3,r4; bf OUT; mov #29,r1; cmp/gt r1,r4; bt OUT:
# mov.b @(14,r13),r0; tst r0,r0; bt OUT; nop; nop.
NAME_COLOUR = [
    (
        f"V4 name colour {i}",
        address,
        bytes.fromhex(f"3433 8B{out + 1:02X} E11D 3417 89{out - 2:02X}"),
        bytes.fromhex(f"84DE 2008 89{out:02X} 0009 0009"),
    )
    for i, (address, out) in enumerate(((0x0601525C, 7), (0x060153F2, 6)))
]


def select_form(row: bytes, count: int, pressed: bool) -> tuple[int, int, bool]:
    """Model of 0x060154C6 for one row.

    Returns the byte stored in +0xA2, the new count and whether a press sound
    is requested."""
    if pressed:
        count = count + 1 if count + 1 < 3 else 0
    entry = row[count]
    if entry == 0xFF:
        return row[0] & 0x7F, 0, pressed
    if entry & 0x80:
        return entry & 0x7F, 0, False
    return entry, count, pressed


def join(stored: int) -> tuple[int, int]:
    """Model of V3: (+0xA2 after the cave, mark +0x11F)."""
    if stored == CLASSIC:
        return CAMMY, 1
    return stored, 0


def _assembler():
    sys.path.insert(0, str(ASM_DIR))
    return import_module("asm").Assembler


def join_code() -> bytes:
    """V2, in place of 0x060155D2..0x060155F1. r14 = slot, r7 = press-sound flag."""
    a = _assembler()(JOIN)
    a.labels["sound"] = 0x0601560C
    a.mov_l_label("cave", 3)
    a.op(0x432B)  # jmp @r3
    # Delay slot: no PC-relative load here. SH-2 rule (to verify against the
    # manual): a PC-relative load in a delay slot does not address from the
    # slot's own position as the assembler assumes (run task4b-proof-try1).
    a.mov_imm(0xA2 >> 1, 0)  # r0 = 0x51; the cave doubles it
    a.label("cave")
    a.long(CAVE)
    a.label("resume")  # r0 = 0xA1 from the cave
    a.op(0x04EC)  # mov.b @(r0,r14),r4    side
    a.op(0x6CF6)  # mov.l @r15+,r12 (stock pops)
    a.op(0x6DF6)  # mov.l @r15+,r13
    a.tst(7, 7)
    a.branch("bt/s", "done")
    a.op(0x6EF6)  # mov.l @r15+,r14 (delay slot, both paths)
    a.mov_l_label("sound", 3)  # 0x060191AE
    a.op(0x432B)  # jmp @r3 (stock tail call)
    a.mov_imm(2, 5)  # r5 = 2 (delay slot)
    a.label("done")
    a.rts()
    a.nop()
    code = a.assemble()
    assert a.labels["resume"] == RESUME
    return code


def cave_code() -> bytes:
    """V3. In: r0 = 0x51, r14 = slot. Out: r0 = 0xA1, back to RESUME."""
    a = _assembler()(CAVE)
    a.shll(0)  # r0 = 0xA2
    a.op(0x01EC)  # mov.b @(r0,r14),r1    stored byte
    a.mov_imm(CLASSIC, 2)
    a.cmp_eq(2, 1)
    a.op(0x0229)  # movt r2               mark = (stored == CLASSIC)
    a.branch("bf", "store")
    a.mov_imm(CAMMY, 1)  # CLASSIC -> 1E
    a.label("store")
    a.op(0x0E14)  # mov.b r1,@(r0,r14)    +0xA2
    a.add_imm(MARK_OFFSET - 0xA2, 0)  # r0 = 0x11F
    a.op(0x0E24)  # mov.b r2,@(r0,r14)    mark
    a.mov_l_label("back", 1)
    a.op(0x412B)  # jmp @r1
    a.add_imm(0xA1 - MARK_OFFSET, 0)  # r0 = 0xA1 (delay slot)
    a.align4()
    a.label("back")
    a.long(RESUME)
    return a.assemble()


def listing(code: bytes, address: int) -> list[str]:
    sys.path.insert(0, str(ASM_DIR))
    decode = import_module("disasm").decode
    lines = []
    for pc in range(address, address + len(code), 2):
        _size, text = decode(code, address, pc)
        word = code[pc - address : pc - address + 2].hex().upper()
        lines.append(f"  {pc:08X}: {word}  {text}")
    return lines


def branch_target(op: int, pc: int) -> int | None:
    if op >> 12 in (0xA, 0xB):
        disp = (op & 0xFFF) - (0x1000 if op & 0x800 else 0)
    elif op >> 8 in (0x89, 0x8B, 0x8D, 0x8F):
        disp = (op & 0xFF) - (0x100 if op & 0x80 else 0)
    else:
        return None
    return pc + 4 + 2 * disp


def data_hooks() -> list[tuple[str, int, bytes, bytes]]:
    """V1, V1b and V4: (title, address, stock, new)."""
    return [
        ("V1 CAMMY row", CAMMY_ROW, CAMMY_ROW_STOCK, CAMMY_ROW_NEW),
        (
            "V1b CAMMY row, alternate table",
            ALT_CAMMY_ROW,
            CAMMY_ROW_STOCK,
            CAMMY_ROW_NEW,
        ),
        *NAME_COLOUR,
    ]


def all_hooks() -> list[tuple[str, str, int, bytes, bytes]]:
    """V1, V1b, V2 and V3 as (title, file, address, stock, new), all in 0.BIN."""
    cave = cave_code()
    return [
        *[(title, "0.BIN", a, old, new) for title, a, old, new in data_hooks()],
        ("V2 join", "0.BIN", JOIN, JOIN_STOCK, join_code()),
        ("V3 cave", "0.BIN", CAVE, b"\xff" * len(cave), cave),
    ]


# The low halves of the Gen Music pool longs 0x0600BE0C and 0x0600BE18
# (0.BIN 0x0600BD88/8C) decode as bsr into the cave; they are data.
ALLOWED = {
    ("branch", "0.BIN", 0x0600BD8A, 0x0600B9A6),
    ("branch", "0.BIN", 0x0600BD8E, 0x0600B9C2),
}


def scan_blobs(blobs: dict[str, bytes]) -> list[tuple[str, str, int, int]]:
    """Branch-shaped words in 0.BIN into the join's inner bytes or the cave
    from outside the join, and literal-shaped words (any file) that point at
    them or at either CAMMY row. Branch hits give the bus address, literal
    hits the file offset."""
    code = ((JOIN + 2, JOIN_END - 1), (CAVE, CAVE_END))
    rows = ((CAMMY_ROW, CAMMY_ROW + 3), (ALT_CAMMY_ROW, ALT_CAMMY_ROW + 3))
    hits = []
    data = blobs.get("0.BIN", b"")
    for off in range(0, len(data) - 1, 2):
        pc = BASE + off
        target = branch_target(int.from_bytes(data[off : off + 2], "big"), pc)
        if target is None or JOIN <= pc < JOIN_END:
            continue
        if any(first <= target <= last for first, last in code):
            hits.append(("branch", "0.BIN", pc, target))
    for name, blob in blobs.items():
        for off in range(0, len(blob) - 3, 2):
            value = int.from_bytes(blob[off : off + 4], "big")
            if any(first <= value <= last for first, last in code + rows):
                hits.append(("literal", name, off, value))
    return hits


def unexpected(
    hits: list[tuple[str, str, int, int]],
) -> list[tuple[str, str, int, int]]:
    return [hit for hit in hits if hit not in ALLOWED]


def scan(files: Path) -> bool:
    """Print every scan hit; True if all are on the allowlist."""
    paths = [*sorted(files.glob("*.Z")), files / "0.BIN"]
    hits = scan_blobs({path.name: path.read_bytes() for path in paths})
    for kind, name, at, value in hits:
        note = " (allowed: data)" if (kind, name, at, value) in ALLOWED else ""
        print(f"scan: {kind}-shaped {name} {at:08X} -> {value:08X}{note}")
    bad = unexpected(hits)
    print(f"scan: done, {len(hits)} hits, {len(bad)} not allowed")
    return not bad


def main() -> None:
    files = (
        Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "build/EXP-0045/image-files"
    )
    data = (files / "0.BIN").read_bytes()
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise SystemExit("0.BIN is not the default image's")

    def at(address: int, size: int) -> bytes:
        return data[address - BASE : address - BASE + size]

    for address, (size, value) in POOL.items():
        if int.from_bytes(at(address, size), "big") != value:
            raise SystemExit(f"literal {address:08X} != {value:X}")
    join_new, cave_new = join_code(), cave_code()
    checks = (
        *data_hooks(),
        ("V2 join", JOIN, JOIN_STOCK, join_new),
        ("V3 cave", CAVE, b"\xff" * (CAVE_END - CAVE + 1), cave_new),
    )
    rewritten = differ = 0
    for title, address, stock, new in checks:
        if at(address, len(stock)) != stock:
            raise SystemExit(f"{title}: stock bytes differ at {address:08X}")
        old = stock[: len(new)]
        n = sum(x != y for x, y in zip(old, new, strict=True))
        rewritten += len(new)
        differ += n
        where = f"0.BIN {address:08X} (file 0x{address - BASE:X})"
        print(f"{title}: {where} {len(new)} bytes, {n} differ")
        print(f"  stock {old.hex().upper()}")
        print(f"  new   {new.hex().upper()}")
        if not title.startswith("V1"):
            print("\n".join(listing(new, address)))
    free = CAVE_END - CAVE + 1 - len(cave_new)
    print(f"total: {rewritten} bytes rewritten, {differ} differ")
    print(f"cave: {len(cave_new)} of 32 bytes ({free} FF left)")
    if not scan(files):
        raise SystemExit("scan: hits outside the allowlist")


if __name__ == "__main__":
    main()
