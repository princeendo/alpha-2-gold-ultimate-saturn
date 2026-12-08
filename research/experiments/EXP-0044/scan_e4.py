"""List every 0.BIN instruction that can address slot field +0xE4.

CAM-011 Task 1. The stock rival check (0x0602431C) reads the counter as
``mov.w @(disp,PC),r0`` with literal 0x00E4, then ``mov.b @(r0,r14),r3``.
This script finds every PC-relative word or long load whose literal is
0x00E4 (the same pattern), and every long literal equal to the absolute
counter addresses 0x0604F668 / 0x0604FA68. For each hit it prints the next
instructions and marks stores through ``@(r0,Rn)`` (encodings 0nm4-0nm6).
``--offset`` scans for another slot offset with the same pattern.

It uses the read-only Night Warriors Deluxe SH-2 disassembler
(``../night_warriors_deluxe/tools/sh2/disasm.py`` at 876cd71) for decoding.

Usage: python3 -I scan_e4.py 0.BIN [--context N]
"""

from __future__ import annotations

import argparse
import importlib.util
from pathlib import Path

BASE = 0x06008000
ABSOLUTE = (0x0604F668, 0x0604FA68)
DISASM = (
    Path(__file__).resolve().parents[3].parent
    / "night_warriors_deluxe/tools/sh2/disasm.py"
)


def load_decode():
    spec = importlib.util.spec_from_file_location("nwd_disasm", DISASM)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.decode


def word(data: bytes, address: int, size: int) -> int | None:
    offset = address - BASE
    if 0 <= offset <= len(data) - size:
        return int.from_bytes(data[offset : offset + size], "big")
    return None


def literal_loads(data: bytes):
    """Yield (pc, register, literal address, size) for PC-relative loads."""
    for offset in range(0, len(data) - 1, 2):
        pc = BASE + offset
        op = int.from_bytes(data[offset : offset + 2], "big")
        top = op >> 12
        if top == 0x9:  # mov.w @(disp,PC),Rn
            yield pc, (op >> 8) & 0xF, pc + 4 + 2 * (op & 0xFF), 2
        elif top == 0xD:  # mov.l @(disp,PC),Rn
            yield pc, (op >> 8) & 0xF, ((pc + 4) & ~3) + 4 * (op & 0xFF), 4


def scan(data: bytes, offset: int = 0xE4):
    hits = []
    for pc, reg, address, size in literal_loads(data):
        value = word(data, address, size)
        if value == offset or (offset == 0xE4 and size == 4 and value in ABSOLUTE):
            hits.append((pc, reg, address, size, value))
    return hits


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("binary", type=Path)
    parser.add_argument("--context", type=int, default=6)
    parser.add_argument("--offset", type=lambda v: int(v, 0), default=0xE4)
    args = parser.parse_args()
    data = args.binary.read_bytes()
    decode = load_decode()
    for pc, reg, address, size, value in scan(data, args.offset):
        store = False
        lines = []
        cursor = pc
        for _ in range(args.context + 1):
            if word(data, cursor, 2) is None:
                break
            op = word(data, cursor, 2)
            _, text = decode(data, BASE, cursor)
            if reg == 0 and op >> 12 == 0 and op & 0xF in (4, 5, 6):
                store = True
            lines.append(f"    {cursor:08X}: {op:04X}  {text}")
            cursor += 2
        kind = "STORE" if store else "load"
        print(f"{pc:08X} r{reg} <- {value:#x} (lit {address:08X}, {size}) {kind}")
        print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
