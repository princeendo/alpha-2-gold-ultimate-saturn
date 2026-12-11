"""Classic Cammy's select-screen cue (CAM-018, EXP-0056): a grown ``SELECT.Z``.

When the slot's fighter is Cammy (``+0xA2`` = ``1E``), her large portrait's
beret run and her small sprite's beret cells draw from banks of their own;
with the classic mark (``+0x11F`` = 1) those banks are red and the suit is
the arcade greens. Everything else on the screen keeps its stock path.

In place (inside ``SELECT.Z``):

- The two stock colour copies (small sprite ``0x0606932E``, portrait
  ``0x06069D8C``; six callers over the objects' four states) start with a
  jump to ``sprite_copy`` / ``portrait_copy``, which redo the displaced
  instructions, call the rest of the stock copy, then ``fill``.
- The eight state handlers of the two objects (tables ``0x06082A00`` and
  ``0x06082EE0``) point at stubs that call the stock handler through
  ``common``: in state 2 a change of the slot's key (0 other, 1 Cammy, 2
  classic) forces the stock copy (object ``+3`` = ``FF``); after the
  handler, Cammy's small sprite draws in add mode (``+12`` = ``FF``, so a
  run's field adds to the side) from base bank ``0x30`` (colour word
  ``+28`` = ``0x3D00`` for the stock ``0x4000``), once no CRAM upload is
  pending, and P2's portrait gets a script entry that names P2's own copy
  of the portrait record.
- Records are reached by signed 16-bit offsets from ``0x0607AB00`` (the
  script entry word ``+4``, read at ``0.BIN`` ``0x0601146E``), so they must
  stay near it. Cammy's row tables (reached by absolute pointers) move to
  the extension; the freed bytes and her old sprite records hold the new
  records: her 8 sprite frames as type-6 records (beret cells on field
  ``0x1E``) and P2's portrait record (run 0 on field ``0x17`` + 3 = bank
  ``0x7A``). The shared portrait record's run 0 goes to field ``0x1C`` (bank
  ``0x7C`` for P1).

Banks (EXP-0056 ``bank_usage.py``: unused by VDP1 over a two-player session
and by every layer at three moments): portrait berets ``0x7C`` / ``0x7A``;
the shifted sprite ``0x30`` / ``0x31`` and its berets ``0x4E`` / ``0x4F``.
At the top of CRAM only ``0x7A`` and ``0x7C`` are free once P2 joins (the 2P
marker uses ``0x7E``).

``fill`` copies the stock banks into Cammy's banks and, for classic, writes
the classic words (EXP-0056 ``mock_colours.py``) into both CRAM shadows,
then sets the upload flag.

The extension starts after ``SELECT.Z``'s own variables
(``0x0608B2A8..0x0608B2C3``), which the grown file now sets to zero at load.
"""

from __future__ import annotations

import struct
import sys
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT.parent / "night_warriors_deluxe/tools/sh2"))
Assembler = import_module("asm").Assembler

BASE = 0x06066000
STOCK_SIZE = 0x252A8
EXT = 0x0608B2C4  # after the file's own variables at 0x0608B2A8..B2C3
RECORD_BASE = 0x0607AB00  # value of 0x0605E068 on the select screen
SLOT = 0x06053974  # current player slot pointer
SHADOW, SHADOW_GAP, UPLOAD = 0x06053C0C, 0x1000, 0x06053C07
CAMMY = 0x1E

SPRITE_COPY, SPRITE_BODY, SPRITE_VRAM = 0x0606932E, 0x06069338, 0x25E77340
PORTRAIT_COPY, PORTRAIT_BODY = 0x06069D8C, 0x06069D9C
SPRITE_COPY_STOCK = bytes.fromhex("d425d32065329033025c")
PORTRAIT_COPY_STOCK = bytes.fromhex("d32d61329053001c20088d01")
STATE_TABLES = {  # kind: (table, stock handlers for states 0-3)
    0: (0x06082A00, (0x0606906C, 0x060690DC, 0x06069226, 0x060692C8)),
    1: (0x06082EE0, (0x06069A8C, 0x06069AF0, 0x06069C18, 0x06069CBC)),
}
TRIGGER_STATE = 2  # compares object +3 with +0x48 and copies on a change
# Cammy's small sprite: colour word +28 (stock 0x4000) shifted to base bank 0x30.
SPRITE_WORD, SPRITE_BASE = 0x4000, 0x30
SPRITE_SHIFTED = SPRITE_WORD - (0x60 - SPRITE_BASE) * 16

PORTRAIT = 0x0607B310  # Cammy's portrait record (type 6), script offset 0x810
PORTRAIT_ENTRY = 0x0607FE6C  # her portrait script entry
SPRITE_ENTRIES = 0x06080B20  # her 8 sprite script entries, 12 bytes apart
SPRITE_RECORDS = (
    0x0607CF88, 0x0607CF9C, 0x0607CFA8, 0x0607CFBC,
    0x0607CFC8, 0x0607CFD4, 0x0607CFEC, 0x0607D00C,
)  # fmt: skip
# Cammy-only row tables (each start referenced only by her record headers).
ROWS = ((0x0607E6B4, 150), (0x0607D412, 42))
BERET_CELLS = frozenset((
    0x19CF, 0x19D0, 0x19E4, 0x19E5, 0x19F9, 0x19FA, 0x1A0D, 0x1A0E, 0x1A0F,
    0x1A24, 0x1A25, 0x1A26, 0x1A3C, 0x1A3D, 0x1A46, 0x1A47, 0x1A4F,
))  # fmt: skip
SPRITE_BERET_FIELD = 0x1E
PORTRAIT_FIELD, P1_BERET_FIELD, P2_BERET_FIELD = 3, 0x1C, 0x17

# Classic words (EXP-0056 mock_colours.py, mock.log): SUIT and R2 for the
# sprite's 8-12; the portrait's sweater (bank 2 of 3, 10-15), collar (bank 3,
# 9-15) and beret (9-15) mapped onto SUIT / R2 by brightness rank.
SUIT = (0xC735, 0xB2B1, 0xA22C, 0x9188, 0x8108)
R2 = (0x801F, 0x801A, 0x8015, 0x8010, 0x800A)
SWEATER = (0x8108, 0x8D68, 0x99EA, 0xAA6E, 0xB6D2, 0xC735)
COLLAR = (0x8108, 0x8D68, 0x95C9, 0xA22C, 0xAE8F, 0xBAD2, 0xC735)
BERET = (0x800A, 0x800E, 0x8012, 0x8015, 0x8018, 0x801C, 0x801F)


def bank(n: int, entry: int = 0) -> int:
    return n * 32 + entry * 2


SPRITE_BERET = SPRITE_BASE + SPRITE_BERET_FIELD
# Copies (src P1, src P2, dst P1, dst P2); classic writes (P1, P2, words).
SPRITE_FILL = (
    (
        (bank(0x60), bank(0x61), bank(SPRITE_BASE), bank(SPRITE_BASE + 1)),
        (bank(0x60), bank(0x61), bank(SPRITE_BERET), bank(SPRITE_BERET + 1)),
    ),
    (
        (bank(SPRITE_BASE, 8), bank(SPRITE_BASE + 1, 8), SUIT),
        (bank(SPRITE_BERET, 8), bank(SPRITE_BERET + 1, 8), R2),
    ),
)
PORTRAIT_FILL = (
    ((bank(0x63), bank(0x66), bank(0x7C), bank(0x7A)),),
    (
        (bank(0x62, 10), bank(0x65, 10), SWEATER),
        (bank(0x63, 9), bank(0x66, 9), COLLAR),
        (bank(0x7C, 9), bank(0x7A, 9), BERET),
    ),
)


def u16(data, address: int) -> int:
    return struct.unpack_from(">H", data, address - BASE)[0]


def u32(data, address: int) -> int:
    return struct.unpack_from(">I", data, address - BASE)[0]


def read_record(data, header: int) -> tuple[int, int, list[tuple[int, int]]]:
    """(type word, rows, [(cell, field)]) of a type-4 or type-6 record."""
    count, kind, rows = u16(data, header), u16(data, header + 2), u32(data, header + 4)
    cells, at = [], header + 8
    while len(cells) < count:
        if kind & 0xFF == 4:
            first, extra, field = u16(data, at), u16(data, at + 2), None
            at += 4
        elif kind & 0xFF == 6:
            first, field, extra = (u16(data, at + i) for i in (0, 2, 4))
            at += 6
        else:
            raise ValueError(f"record {header:08X} has type {kind:04X}")
        cells += [(first + i, field) for i in range(extra + 1)]
    if len(cells) != count:
        raise ValueError(f"record {header:08X} runs overrun its count")
    return kind, rows, cells


def runs_of(data, header: int) -> list[int]:
    """Addresses of a type-6 record's runs."""
    count, at, cells, runs = u16(data, header), header + 8, 0, []
    while cells < count:
        runs.append(at)
        cells += u16(data, at + 4) + 1
        at += 6
    return runs


def branch_targets(data) -> set[int]:
    """Targets of every bra, bsr, bt, bf (and /s) in DATA, read as code."""
    out = set()
    for i in range(0, len(data) - 1, 2):
        op, pc = struct.unpack_from(">H", data, i)[0], BASE + i
        if op >> 12 in (0xA, 0xB):
            d = op & 0xFFF
            out.add(pc + 4 + 2 * (d - 0x1000 if d & 0x800 else d))
        elif op >> 8 in (0x89, 0x8B, 0x8D, 0x8F):
            d = op & 0xFF
            out.add(pc + 4 + 2 * (d - 0x100 if d & 0x80 else d))
    return out


def type6(cells: list[tuple[int, int]], rows: int) -> bytes:
    """A type-6 record drawing CELLS (cell, field) in order."""
    runs: list[list[int]] = []
    for cell, field in cells:
        if runs and runs[-1][1] == field and runs[-1][0] + runs[-1][2] + 1 == cell:
            runs[-1][2] += 1
        else:
            runs.append([cell, field, 0])
    out = struct.pack(">HHI", len(cells), 6, rows)
    return out + b"".join(struct.pack(">3H", *run) for run in runs)


def type6_cell(word: int) -> tuple[int, int]:
    """A type-4 cell word as a type-6 (cell, field): type 4 reads its flips
    from cell bits 14-15 (``0x06011D64``), type 6 from field bits 5-6
    (``0x06011ECC``, shifted one bit lower), so they move to the field."""
    field = SPRITE_BERET_FIELD if word in BERET_CELLS else 0
    return word & 0x3FFF, field | (word >> 9) & 0x60


def sprite_records(data, moved: dict[int, int]) -> list[bytes]:
    out = []
    for header in SPRITE_RECORDS:
        kind, rows, cells = read_record(data, header)
        if kind != 4:
            raise ValueError(f"sprite record {header:08X} is not stock type 4")
        out.append(type6([type6_cell(c) for c, _ in cells], moved[rows]))
    return out


def portrait_records(data, moved: dict[int, int]) -> tuple[bytes, bytes]:
    """The shared record (run 0 on P1's beret field) and P2's copy."""
    kind, rows, _ = read_record(data, PORTRAIT)
    run0 = PORTRAIT + 10
    if kind != 6 or u16(data, run0) != PORTRAIT_FIELD:
        raise ValueError("portrait record differs from stock")
    end = PORTRAIT + 8 + 6 * len(runs_of(data, PORTRAIT))
    record = bytearray(data[PORTRAIT - BASE : end - BASE])
    struct.pack_into(">I", record, 4, moved[rows])
    p1, p2 = bytearray(record), bytearray(record)
    struct.pack_into(">H", p1, 10, P1_BERET_FIELD)
    struct.pack_into(">H", p2, 10, P2_BERET_FIELD)
    return bytes(p1), bytes(p2)


def place(slots: list[tuple[int, int]], blobs: dict[str, bytes]) -> dict[str, int]:
    """First fit, largest first; addresses stay even."""
    free = [list(slot) for slot in slots]
    where = {}
    for name, blob in sorted(blobs.items(), key=lambda kv: -len(kv[1])):
        slot = next((s for s in free if s[1] >= len(blob)), None)
        if slot is None:
            raise ValueError(f"no room near the record base for {name}")
        where[name] = slot[0]
        slot[0] += len(blob)
        slot[1] -= len(blob)
    return where


# --- SH-2 helpers for forms the shared assembler lacks ---------------------


def push(a, m: int) -> None:
    a.op(0x2F06 | m << 4)  # mov.l Rm,@-r15


def pop(a, n: int) -> None:
    a.op(0x60F6 | n << 8)  # mov.l @r15+,Rn


def movb_index(a, m: int, n: int) -> None:
    a.op(0x000C | n << 8 | m << 4)  # mov.b @(r0,Rm),Rn


def movb_r0_load(a, disp: int, m: int) -> None:
    a.op(0x8400 | m << 4 | disp)  # mov.b @(disp,Rm),r0


def movb_r0_store(a, disp: int, n: int) -> None:
    a.op(0x8000 | n << 4 | disp)  # mov.b r0,@(disp,Rn)


def movl_disp_load(a, disp: int, m: int, n: int) -> None:
    a.op(0x5000 | n << 8 | m << 4 | disp // 4)  # mov.l @(disp,Rm),Rn


def movl_disp_store(a, m: int, disp: int, n: int) -> None:
    a.op(0x1000 | n << 8 | m << 4 | disp // 4)  # mov.l Rm,@(disp,Rn)


def movw_r0_store(a, disp: int, n: int) -> None:
    a.op(0x8100 | n << 4 | disp // 2)  # mov.w r0,@(disp,Rn)


def movw_post(a, m: int, n: int) -> None:
    a.op(0x6005 | n << 8 | m << 4)  # mov.w @Rm+,Rn


def extu_w(a, m: int, n: int) -> None:
    a.op(0x600D | n << 8 | m << 4)


def sub(a, m: int, n: int) -> None:
    a.op(0x3008 | n << 8 | m << 4)


def cmp_eq_imm(a, imm: int) -> None:
    a.op(0x8800 | imm & 0xFF)


def jmp(a, m: int) -> None:
    a.op(0x402B | m << 8)


def bsr(a, label: str) -> None:
    def encode(labels, pc):
        disp, rest = divmod(labels[label] - (pc + 4), 2)
        if rest or not -0x800 <= disp < 0x800:
            raise ValueError(f"bsr {label} out of reach")
        return (0xB000 | disp & 0xFFF).to_bytes(2, "big")

    a._emit(2, encode)


def mova(a, label: str) -> None:
    def encode(labels, pc):
        disp, rest = divmod(labels[label] - ((pc & ~3) + 4), 4)
        if rest or not 0 <= disp <= 0xFF:
            raise ValueError(f"mova {label} out of reach")
        return (0xC700 | disp).to_bytes(2, "big")

    a._emit(2, encode)


def fill_desc(spec) -> bytes:
    copies, ops = spec
    out = struct.pack(">H", len(copies))
    out += b"".join(struct.pack(">4H", *copy) for copy in copies)
    out += struct.pack(">H", len(ops))
    for o1, o2, words in ops:
        out += struct.pack(f">3H{len(words)}H", o1, o2, len(words), *words)
    return out


def extension(p2_offset: int, data) -> tuple[bytes, dict]:
    """Code and data placed at EXT; returns (bytes, labels)."""
    a = Assembler(EXT)
    w = {"a1": 0xA1, "a2": 0xA2, "mark": 0x11F}

    # key: r0 = 0 (not Cammy), 1 (Cammy), 2 (classic); r1 = side. Uses r3.
    a.label("key")
    a.mov_l_label("slot", 3)
    a.mov_l_load(3, 3)
    a.mov_w_label("w_a1", 0)
    movb_index(a, 3, 1)
    a.extu_b(1, 1)
    a.mov_w_label("w_a2", 0)
    movb_index(a, 3, 0)
    a.extu_b(0, 0)
    cmp_eq_imm(a, CAMMY)
    a.branch("bf", "key_none")
    a.mov_w_label("w_mark", 0)
    movb_index(a, 3, 0)
    a.extu_b(0, 0)
    a.rts()
    a.add_imm(1, 0)
    a.label("key_none")
    a.rts()
    a.mov_imm(0, 0)

    # common: r4 = object, r5 = params (.long handler; .byte kind, trigger).
    a.label("common")
    push(a, 14)
    push(a, 13)
    push(a, 12)
    a.push_pr()
    a.mov(4, 14)
    a.mov(5, 13)
    bsr(a, "key")
    a.nop()
    a.mov(0, 12)
    movb_r0_load(a, 5, 13)
    a.tst(0, 0)
    a.branch("bt", "call")
    movb_r0_load(a, 4, 13)
    a.shll(0)
    a.add(1, 0)
    a.mov_l_label("last", 2)
    a.add(0, 2)
    a.mov_b_load(2, 0)
    a.extu_b(0, 0)
    a.cmp_eq(12, 0)
    a.branch("bt", "call")
    a.mov_b_store(12, 2)
    a.mov_imm(-1, 0)
    movb_r0_store(a, 3, 14)  # force the stock copy
    a.label("call")
    a.mov_l_load(13, 1)
    a.jsr(1)
    a.mov(14, 4)
    bsr(a, "key")
    a.nop()
    movb_r0_load(a, 4, 13)
    a.tst(0, 0)
    a.branch("bf", "portrait_post")
    a.tst(12, 12)
    a.branch("bt", "sprite_stock")
    a.mov_l_label("upload_at", 1)
    a.mov_b_load(1, 0)
    a.tst(0, 0)
    a.branch("bf", "done")  # wait until her banks are in CRAM
    a.mov_imm(-1, 0)
    movb_r0_store(a, 12, 14)  # Cammy: add mode
    a.mov_w_label("w_shifted", 0)
    a.branch("bra", "done")
    movw_r0_store(a, 28, 14)  # from base bank 0x30
    a.label("sprite_stock")
    movb_r0_load(a, 12, 14)
    cmp_eq_imm(a, -1)
    a.branch("bf", "done")
    a.mov_imm(1, 0)
    movb_r0_store(a, 12, 14)  # back to the stock replace mode
    a.mov_w_label("w_stock", 0)
    a.branch("bra", "done")
    movw_r0_store(a, 28, 14)
    a.label("portrait_post")
    a.tst(1, 1)
    a.branch("bt", "done")
    movl_disp_load(a, 24, 14, 0)
    a.mov_l_label("entry", 2)
    a.cmp_eq(2, 0)
    a.branch("bf", "done")
    a.mov_l_label("p2_entry_at", 0)
    movl_disp_store(a, 0, 24, 14)
    a.label("done")
    a.pop_pr()
    pop(a, 12)
    pop(a, 13)
    a.rts()
    pop(a, 14)
    a.align4()
    a.label("slot")
    a.long(SLOT)
    a.label("last")
    a.long("last_keys")
    a.label("entry")
    a.long(PORTRAIT_ENTRY)
    a.label("p2_entry_at")
    a.long("p2_entry")
    a.label("upload_at")
    a.long(UPLOAD)
    a.label("w_shifted")
    a.word(SPRITE_SHIFTED)
    a.label("w_stock")
    a.word(SPRITE_WORD)
    for name in ("a1", "a2", "mark"):
        a.label(f"w_{name}")
        a.word(w[name])

    # Copies: the displaced stock instructions, the rest of the stock copy, fill.
    a.label("sprite_copy")
    a.push_pr()
    a.mov_l_label("sprite_vram", 4)
    a.mov_l_label("slot2", 3)
    a.mov_l_load(3, 5)
    a.mov_w_label("w2_a2", 0)
    movb_index(a, 5, 2)
    a.mov_l_label("sprite_body", 3)
    a.jsr(3)
    a.nop()
    a.pop_pr()
    mova(a, "sprite_desc")
    a.branch("bra", "fill")
    a.mov(0, 5)
    a.label("portrait_copy")
    a.push_pr()
    a.mov_l_label("slot2", 3)
    a.mov_l_load(3, 1)
    a.mov_w_label("w2_a1", 0)
    movb_index(a, 1, 0)
    a.tst(0, 0)
    a.branch("bt/s", "portrait_p1")
    a.mov_imm(2, 5)
    a.mov_imm(5, 5)
    a.label("portrait_p1")
    a.mov_l_label("portrait_body", 3)
    a.jsr(3)
    a.nop()
    a.pop_pr()
    mova(a, "portrait_desc")
    a.branch("bra", "fill")
    a.mov(0, 5)

    # fill: r5 = descriptor. Uses r0-r7.
    a.label("fill")
    a.push_pr()
    bsr(a, "key")
    a.nop()
    a.tst(0, 0)
    a.branch("bt", "fill_out")
    push(a, 0)  # key
    a.mov(1, 6)
    a.shll(6)  # side * 2
    a.mov_l_label("gap", 4)
    a.mov(5, 2)
    movw_post(a, 2, 1)  # copies
    a.label("fill_pair")
    a.mov(6, 0)
    a.mov_w_index(2, 3)
    extu_w(a, 3, 3)
    a.add_imm(4, 0)
    a.mov_w_index(2, 5)
    extu_w(a, 5, 5)
    a.mov_l_label("shadow", 0)
    a.add(0, 3)
    a.add(0, 5)
    a.add_imm(8, 2)
    a.mov_imm(16, 7)
    a.label("fill_copy")
    movw_post(a, 3, 0)
    a.mov_w_store(0, 5)
    a.add(4, 5)
    a.mov_w_store(0, 5)
    sub(a, 4, 5)
    a.dt(7)
    a.branch("bf/s", "fill_copy")
    a.add_imm(2, 5)
    a.dt(1)
    a.branch("bf", "fill_pair")
    pop(a, 0)
    cmp_eq_imm(a, 2)
    a.branch("bf", "fill_up")
    movw_post(a, 2, 1)  # classic writes
    a.label("fill_op")
    a.mov(6, 0)
    a.mov_w_index(2, 3)
    extu_w(a, 3, 3)
    a.mov_l_label("shadow", 0)
    a.add(0, 3)
    a.add_imm(4, 2)
    movw_post(a, 2, 7)
    a.label("fill_word")
    movw_post(a, 2, 0)
    a.mov_w_store(0, 3)
    a.add(4, 3)
    a.mov_w_store(0, 3)
    sub(a, 4, 3)
    a.dt(7)
    a.branch("bf/s", "fill_word")
    a.add_imm(2, 3)
    a.dt(1)
    a.branch("bf", "fill_op")
    a.label("fill_up")
    a.mov_l_label("upload", 1)
    a.mov_imm(1, 0)
    a.mov_b_store(0, 1)
    a.label("fill_out")
    a.pop_pr()
    a.rts()
    a.nop()
    a.align4()
    for name, value in (
        ("slot2", SLOT),
        ("sprite_vram", SPRITE_VRAM),
        ("sprite_body", SPRITE_BODY),
        ("portrait_body", PORTRAIT_BODY),
        ("shadow", SHADOW),
        ("gap", SHADOW_GAP),
        ("upload", UPLOAD),
    ):
        a.label(name)
        a.long(value)
    a.label("w2_a1")
    a.word(0xA1)
    a.label("w2_a2")
    a.word(0xA2)
    a.align4()
    a.label("sprite_desc")
    a.data(fill_desc(SPRITE_FILL))
    a.align4()
    a.label("portrait_desc")
    a.data(fill_desc(PORTRAIT_FILL))

    # Handler stubs: r4 = object; r5 = their params; then common.
    for kind, (_table, handlers) in STATE_TABLES.items():
        for state, handler in enumerate(handlers):
            a.align4()
            a.label(f"stub_{kind}_{state}")
            mova(a, f"params_{kind}_{state}")
            a.branch("bra", "common")
            a.mov(0, 5)
            a.align4()
            a.label(f"params_{kind}_{state}")
            a.long(handler)
            a.data(bytes((kind, state == TRIGGER_STATE, 0, 0)))

    # Data: last keys (kind * 2 + side), P2's portrait script entry, rows.
    a.align4()
    a.label("last_keys")
    a.data(bytes(4))
    a.label("p2_entry")
    entry = bytearray(data[PORTRAIT_ENTRY - BASE : PORTRAIT_ENTRY - BASE + 12])
    struct.pack_into(">h", entry, 4, p2_offset)
    a.data(bytes(entry))
    for start, size in ROWS:
        a.label(f"rows_{start:08X}")
        a.data(bytes(data[start - BASE : start - BASE + size]))
    code = a.assemble()
    return code, dict(a.labels)


def stub(address: int, target: int, length: int) -> bytes:
    """mov.l lit,r0; jmp @r0; nop [; nop]; lit: target, LENGTH bytes."""
    a = Assembler(address)
    a.mov_l_label("target", 0)
    jmp(a, 0)
    a.nop()
    a.align4()
    a.label("target")
    a.long(target)
    code = a.assemble()
    if len(code) != length:
        raise AssertionError(f"stub at {address:08X} is {len(code)} bytes")
    return code


def check(data, address: int, stock: bytes, what: str) -> None:
    if bytes(data[address - BASE : address - BASE + len(stock)]) != stock:
        raise ValueError(f"{what} at {address:08X} differs from stock")


def build(select: bytes) -> bytes:
    """The grown SELECT.Z from the merged one."""
    if len(select) != STOCK_SIZE:
        raise ValueError("SELECT.Z has an unexpected size")
    data = bytearray(select)
    check(data, SPRITE_COPY, SPRITE_COPY_STOCK, "sprite copy")
    check(data, PORTRAIT_COPY, PORTRAIT_COPY_STOCK, "portrait copy")
    targets = branch_targets(data)
    for site, length in ((SPRITE_COPY, 10), (PORTRAIT_COPY, 12)):
        if any(site < t < site + length for t in targets):
            raise ValueError(f"a branch lands inside the stub at {site:08X}")
    for table, handlers in STATE_TABLES.values():
        check(data, table, struct.pack(">4I", *handlers), "state table")
    # Rows move (each start must be referenced only by Cammy's headers).
    rows_starts = {u32(data, h + 4) for h in (*SPRITE_RECORDS, PORTRAIT)}
    in_blocks = {
        a for start, size in ROWS for a in rows_starts if start <= a < start + size
    }
    if in_blocks != rows_starts:
        raise ValueError("a Cammy row table lies outside the moved blocks")
    for i in range(0, len(data) - 3, 2):
        value = struct.unpack_from(">I", data, i)[0]
        here = BASE + i
        owners = {h + 4 for h in (*SPRITE_RECORDS, PORTRAIT)}
        if any(s <= value < s + n for s, n in ROWS) and here not in owners:
            raise ValueError(f"{here:08X} also points into a moved row table")
    for i, header in enumerate(SPRITE_RECORDS):
        if u16(data, SPRITE_ENTRIES + 12 * i + 4) != header - RECORD_BASE:
            raise ValueError("sprite script entries differ from stock")
    if u16(data, PORTRAIT_ENTRY + 4) != PORTRAIT - RECORD_BASE:
        raise ValueError("portrait script entry differs from stock")

    # Lay out the extension twice: labels first, then with the real offsets.
    def moved_rows(labels):
        return {
            start + d: labels[f"rows_{start:08X}"] + d
            for start, size in ROWS
            for d in range(0, size, 2)
        }

    _, labels = extension(0, data)
    moved = moved_rows(labels)
    sprites = sprite_records(data, moved)
    p1_portrait, p2_portrait = portrait_records(data, moved)
    old_span = (SPRITE_RECORDS[0], read_end(data, SPRITE_RECORDS[-1]))
    slots = [(old_span[0], old_span[1] - old_span[0]), *ROWS]
    blobs = {f"sprite{i}": b for i, b in enumerate(sprites)} | {"p2": p2_portrait}
    where = place(slots, blobs)
    code, labels2 = extension(where["p2"] - RECORD_BASE, data)
    if labels2 != labels:
        raise AssertionError("extension layout moved")

    for start, size in slots:
        data[start - BASE : start - BASE + size] = bytes(size)
    for name, address in where.items():
        data[address - BASE : address - BASE + len(blobs[name])] = blobs[name]
    data[PORTRAIT - BASE : PORTRAIT - BASE + len(p1_portrait)] = p1_portrait
    for i in range(len(SPRITE_RECORDS)):
        offset = where[f"sprite{i}"] - RECORD_BASE
        struct.pack_into(">h", data, SPRITE_ENTRIES + 12 * i + 4 - BASE, offset)
    data[SPRITE_COPY - BASE : SPRITE_COPY - BASE + 10] = stub(
        SPRITE_COPY, labels["sprite_copy"], 10
    )
    data[PORTRAIT_COPY - BASE : PORTRAIT_COPY - BASE + 12] = stub(
        PORTRAIT_COPY, labels["portrait_copy"], 12
    )
    for kind, (table, handlers) in STATE_TABLES.items():
        stubs = [labels[f"stub_{kind}_{s}"] for s in range(len(handlers))]
        struct.pack_into(">4I", data, table - BASE, *stubs)
    return bytes(data) + bytes(EXT - BASE - len(data)) + code


def read_end(data, header: int) -> int:
    """First byte after a type-4 record."""
    count, at, cells = u16(data, header), header + 8, 0
    while cells < count:
        cells += u16(data, at + 2) + 1
        at += 4
    return at
