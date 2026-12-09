"""Find where alternate fighter IDs (12-1F) can diverge from their base IDs.

CAM-012 Task 3 (EXP-0046). Static scan of the stock 0.BIN (bus 0x06008000).
It extends EXP-0044 ``scan_e4.py`` (imported for its PC-relative literal
decoder ``literal_loads``, unchanged) with two scanners:

1. ``find_tables``: candidate ID-indexed tables. Heuristics, all explicit:
   - Bases come from long literals loaded by ``mov.l @(disp,PC),Rn`` whose
     value is inside 0.BIN. If one of the next ``READ_WINDOW`` instructions
     is ``mov.b/w/l @(disp,Rm)`` through the literal register, literal +
     displacement is also a base (the "base minus a small offset" case).
   - For entry size 1, 2 and 4, the run is the number of entries from the
     base that stay in the value class of entry 0: bytes < 0x40 or 0xFF;
     halfwords < 0x1000 or >= 0xF000 (small signed); longs that are work-RAM
     pointers (0x06000000-0x060FFFFF, 0x00200000-0x002FFFFF) or small
     (< 0x10000 or >= 0xFFFF0000). The run also stops at the next address
     any literal names (another table starts there; a literal +
     displacement base does not end a run) and at the end of 0.BIN.
   - A run of at least ``MIN_ENTRIES`` (0x19, so entry 0x18 exists) is a
     candidate. ``indexed`` means a reader uses ``mov.x @(r0,Rm)`` or
     ``add`` with the literal register in the next ``READ_WINDOW``
     instructions; ``code`` means a reader does ``jsr/jmp @Rm`` with it (a
     function, not a table). Neither proves a fighter-ID index: the reader
     must be disassembled for that. False positives are expected.
2. ``id_compares``: ``cmp/eq #imm,r0`` (88ii) and ``mov #imm,Rn`` (Enii)
   with imm in 0x12-0x1F, in the ``window`` instructions after a load of
   the slot offset 0x00A2 (the fighter byte; same literal pattern as
   scan_e4 uses for 0xE4) or of the absolute fighter bytes 0x0604F626 (P1)
   and 0x0604FA26 (P2). The scan stops after an ``rts`` delay slot. The
   value flow is not traced, so a hit is a lead only.

The report also prints the known per-ID tables (EXP-0042 Part 1c, the rival
table and EXP-0045 course rows) and every ``cmp/eq #imm,r0`` with imm in
0x12-0x1F anywhere (unanchored, may include data).

Disassembly context uses the read-only Night Warriors Deluxe SH-2
disassembler (``../night_warriors_deluxe/tools/sh2/disasm.py`` at 876cd71).
The two scanners decode their opcodes directly and do not need it.

Usage: python3 -I scan_id.py 0.BIN [--window N] [--context N]
"""

from __future__ import annotations

import argparse
import importlib.util
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

_SPEC = importlib.util.spec_from_file_location(
    "exp0044_scan_e4", Path(__file__).resolve().parents[1] / "EXP-0044/scan_e4.py"
)
scan_e4 = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(scan_e4)

BASE = scan_e4.BASE
MIN_ENTRIES = 0x19
MAX_ENTRIES = 0x400
READ_WINDOW = 8
ID_LO, ID_HI = 0x12, 0x1F
FIGHTER_OFFSET = 0x00A2
FIGHTER_BYTES = (0x0604F626, 0x0604FA26)
SHOW_IDS = (0x0A, 0x18, 0x1E, 0x1F, 0x20)
# EXP-0046 Task 1 roster Start-press forms (stock), plus Gen's 13.
FORMS = (
    (0x00, 0x1B),
    (0x00, 0x17),
    (0x01, 0x1A),
    (0x04, 0x12),
    (0x04, 0x1C),
    (0x0A, 0x18),
    (0x0B, 0x19),
    (0x0F, 0x16),
    (0x10, 0x15),
    (0x11, 0x13),
)
# (name, base, stride, entry size) of the per-ID tables known before this scan.
KNOWN = (
    ("BDMUS pack name (EXP-0042 #1)", 0x06046064, 4, 4),
    ("BDMUS transfer list (EXP-0042 #2)", 0x060458D8, 4, 4),
    ("portrait layout base (EXP-0042 #3)", 0x0604B6B0, 4, 4),
    ("final scene index (EXP-0042 #4)", 0x0604B472, 1, 1),
    ("box record offset (EXP-0042 #5)", 0x0604EDF4, 2, 2),
    ("portrait offsets k=0 (EXP-0042 #6)", 0x0604ECC0, 8, 2),
    ("rival (EXP-0045)", 0x0604B5B0, 1, 1),
    ("course row byte 0 (EXP-0045, 0x80 rows)", 0x0604A3EF, 0x80, 1),
)


def u(data: bytes, address: int, size: int) -> int | None:
    offset = address - BASE
    if 0 <= offset <= len(data) - size:
        return int.from_bytes(data[offset : offset + size], "big")
    return None


def value_class(value: int, size: int) -> str | None:
    if size == 1:
        return "id" if value < 0x40 or value == 0xFF else None
    if size == 2:
        return "s16" if value < 0x1000 or value >= 0xF000 else None
    if 0x06000000 <= value < 0x06100000 or 0x00200000 <= value < 0x00300000:
        return "ptr"
    return "small" if value < 0x10000 or value >= 0xFFFF0000 else None


@dataclass
class Table:
    base: int
    size: int
    count: int
    refs: list[int]
    indexed: bool
    code: bool
    entries: tuple[int, ...]
    kind: str

    def entry(self, index: int) -> int | None:
        return self.entries[index] if index < self.count else None

    @property
    def differs(self) -> bool:
        return self.count > 0x18 and self.entries[0x18] != self.entries[0x0A]


def follow(data: bytes, pc: int, count: int):
    """Yield (pc, opcode) for the ``count`` instructions after ``pc``."""
    for step in range(1, count + 1):
        op = u(data, pc + 2 * step, 2)
        if op is None:
            return
        yield pc + 2 * step, op


def reader_flags(data: bytes, pc: int, reg: int):
    """(indexed, code, displacements) for one literal load into ``reg``."""
    indexed = code = False
    disps = set()
    for _, op in follow(data, pc, READ_WINDOW):
        top, n, m, low = op >> 12, (op >> 8) & 0xF, (op >> 4) & 0xF, op & 0xF
        r0_load = top == 0 and low in (0xC, 0xD, 0xE) and m == reg
        if r0_load or (top == 3 and low == 0xC and reg in (n, m)):
            indexed = True
        elif top == 4 and (op & 0xFF) in (0x0B, 0x2B) and n == reg:
            code = True
        elif top == 5 and m == reg:
            disps.add(4 * low)
        elif top == 8 and n in (4, 5) and m == reg:
            disps.add(low * (1 if n == 4 else 2))
    return indexed, code, disps


def find_tables(data: bytes, min_entries: int = MIN_ENTRIES) -> list[Table]:
    end = BASE + len(data)
    refs: dict[int, set[int]] = defaultdict(set)
    flags: dict[int, list[bool]] = defaultdict(lambda: [False, False])
    literals: set[int] = set()
    for pc, reg, address, size in scan_e4.literal_loads(data):
        value = u(data, address, size) if size == 4 else None
        if value is None or not BASE <= value < end:
            continue
        literals.add(value)
        indexed, code, disps = reader_flags(data, pc, reg)
        for base in {value} | {value + d for d in disps}:
            refs[base].add(pc)
            flags[base][0] |= indexed
            flags[base][1] |= code
    bounds = sorted(literals)
    tables = []
    for base in sorted(refs):
        # Only a literal value ends a table: a literal + displacement base
        # lies inside the table its literal names.
        limit = next((b for b in bounds if b > base), end)
        for size in (1, 2, 4):
            first = u(data, base, size)
            kind = None if first is None else value_class(first, size)
            if kind is None:
                continue
            entries = []
            address = base
            while address + size <= limit and len(entries) < MAX_ENTRIES:
                value = u(data, address, size)
                if value_class(value, size) != kind:
                    break
                entries.append(value)
                address += size
            if len(entries) >= min_entries:
                indexed, code = flags[base]
                tables.append(
                    Table(
                        base,
                        size,
                        len(entries),
                        sorted(refs[base]),
                        indexed,
                        code,
                        tuple(entries),
                        kind,
                    )
                )
    return tables


@dataclass
class IdHit:
    anchor: int
    anchor_value: int
    pc: int
    op: int
    kind: str
    imm: int
    reg: int


def id_compares(data: bytes, window: int = 12, lo: int = ID_LO, hi: int = ID_HI):
    hits = []
    for pc, _, address, size in scan_e4.literal_loads(data):
        value = u(data, address, size)
        if value != FIGHTER_OFFSET and not (size == 4 and value in FIGHTER_BYTES):
            continue
        after_rts = False
        for cursor, op in follow(data, pc, window):
            imm = op & 0xFF
            if op >> 8 == 0x88 and lo <= imm <= hi:
                hits.append(IdHit(pc, value, cursor, op, "cmp/eq", imm, 0))
            elif op >> 12 == 0xE and lo <= imm <= hi:
                hits.append(IdHit(pc, value, cursor, op, "mov", imm, (op >> 8) & 0xF))
            if after_rts:
                break
            after_rts = op == 0x000B
    return hits


def fmt(value: int | None, size: int) -> str:
    return "-" * (2 * size) if value is None else f"{value:0{2 * size}X}"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("binary", type=Path)
    parser.add_argument("--window", type=int, default=12)
    parser.add_argument("--context", type=int, default=8)
    args = parser.parse_args()
    data = args.binary.read_bytes()
    decode = scan_e4.load_decode()
    ids = " ".join(f"[{i:02X}]" for i in SHOW_IDS)

    print("== Known per-ID tables (entry = stride * ID) ==")
    for name, base, stride, size in KNOWN:
        values = [u(data, base + stride * i, size) for i in SHOW_IDS]
        pairs = sum(
            u(data, base + stride * a, size) == u(data, base + stride * b, size)
            for a, b in FORMS
        )
        print(
            f"{base:08X} x{stride:<3X} {ids} = "
            + " ".join(fmt(v, size) for v in values)
            + f"  forms equal {pairs}/{len(FORMS)}  {name}"
        )

    tables = find_tables(data)
    print(f"\n== Candidate tables ({len(tables)}; heuristic, see docstring) ==")
    print(f"flags: D = [18]!=[0A], i = indexed reader, c = jsr/jmp reader; {ids}")
    for t in sorted(
        tables, key=lambda t: (not t.differs, t.code, not t.indexed, t.base)
    ):
        flag = (
            ("D" if t.differs else "-")
            + ("i" if t.indexed else "-")
            + ("c" if t.code else "-")
        )
        pairs = sum(t.entries[a] == t.entries[b] for a, b in FORMS if b < t.count)
        valid = sum(b < t.count for _, b in FORMS)
        distinct = len(set(t.entries))
        print(
            f"{flag} {t.base:08X} u{8 * t.size:<2} {t.kind:5} n={t.count:#05x} "
            f"distinct={distinct:<3} forms-equal {pairs}/{valid} "
            + " ".join(fmt(t.entry(i), t.size) for i in SHOW_IDS)
            + "  refs "
            + " ".join(f"{r:08X}" for r in t.refs[:6])
            + (" ..." if len(t.refs) > 6 else "")
        )

    hits = id_compares(data, args.window)
    print(f"\n== Immediates 12-1F after fighter-byte loads ({len(hits)}) ==")
    for hit in hits:
        print(
            f"{hit.pc:08X} {hit.op:04X} {hit.kind} #{hit.imm:#04x}"
            + (f",r{hit.reg}" if hit.kind == "mov" else ",r0")
            + f"  (anchor {hit.anchor:08X} lit {hit.anchor_value:#x})"
        )
        for cursor in range(hit.anchor, hit.pc + 2 * args.context, 2):
            if u(data, cursor, 2) is None:
                break
            _, text = decode(data, BASE, cursor)
            mark = ">" if cursor == hit.pc else " "
            print(f"   {mark}{cursor:08X}: {u(data, cursor, 2):04X}  {text}")

    print("\n== Every cmp/eq #imm,r0 with imm 12-1F (unanchored; may be data) ==")
    found: dict[int, list[int]] = defaultdict(list)
    for offset in range(0, len(data) - 1, 2):
        op = u(data, BASE + offset, 2)
        if op >> 8 == 0x88 and ID_LO <= op & 0xFF <= ID_HI:
            found[op & 0xFF].append(BASE + offset)
    for imm in sorted(found):
        print(
            f"#{imm:#04x} x{len(found[imm])}: "
            + " ".join(f"{pc:08X}" for pc in found[imm])
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
