"""Load Linn over a marked Chun-Li as a fight is set up (LIN-003, EXP-0129).

``build`` hooks the call that loads the stage, after the fighters' own files. With a
4 MiB cartridge and a slot marked 2 at ``+0x11F``, ``LINN.Z`` goes to the cartridge,
where it stays, and its first part puts her over that side's Chun-Li:

    0       code, with the pack's checksum at 4
    HEAD    her fighter file for P1, then for P2, then her art
"""

from __future__ import annotations

import struct
import zlib
from importlib import import_module
from pathlib import Path

linn = import_module("research.experiments.EXP-0129.linn")
Code = linn.Code

NAME, TEMPLATE = "LINN.Z", "ST01.Z;1"
PROGRAM_BASE = 0x06008000
# The C library's table of character kinds (0x06043E60), from character 80 on: zeros
# that only a number or format text with such a character would look up.
STUB, STUB_END = 0x06043EE0, 0x06043F60
CALL = 0x0601EAD8  # the stage loader's address, or whoever has hooked it
LOADER, FORGET = 0x060169FE, 0x0600D0D0
CARTRIDGE, FOUR_MIB = 0x24FFFFFF, 0x5C
PACK, UNCACHED, LIMIT = 0x02600000, 0x20000000, 0x200000
P1, NEXT = 0x0604F584, 0x400
FIGHTER, MARK, CHUN_LI, LINN = 0xA2, 0x11F, 4, 2
ART = (0x06053710, 0x0604F35C), (0x06053718, 0x0604F360)  # a side's art, twice
P2_FILES = 34
HEAD = 0x200


def stub(back: int, checksum: int) -> bytes:
    a = Code(STUB)
    a.const(CARTRIDGE, 1)
    a.mov_b_load(1, 0)
    a.op(0x8800 | FOUR_MIB)  # cmp/eq #n,r0
    a.branch("bf", "stock")
    a.const(P1 + MARK, 2)
    a.mov_b_load(2, 0)
    a.op(0x8800 | LINN)
    a.branch("bt", "marked")
    a.mov_imm(NEXT >> 8, 0)
    a.shll8(0)
    a.op(0x002C)  # mov.b @(r0,r2),r0
    a.op(0x8800 | LINN)
    a.branch("bf", "stock")
    a.label("marked")
    a.push_pr()
    a.push(4)
    a.const(PACK | UNCACHED, 5)
    a.op(0x5051)  # mov.l @(4,r5),r0
    a.const(checksum, 1)
    a.cmp_eq(1, 0)
    a.branch("bt", "loaded")
    a.op(0xC700 | 0)  # mova name,r0; the distance is set below
    mova = a.pc - 2
    a.const(PACK, 5)  # the loader stops the game if this is the uncached address
    a.const(LOADER, 3)
    a.jsr(3)
    a.mov(0, 4)
    a.label("loaded")
    a.const(PACK | UNCACHED, 5)
    a.jsr(5)
    a.nop()
    a.pull(4)
    a.pop_pr()
    a.label("stock")
    a.const(back, 3)
    a.op(0x432B)  # jmp @r3
    a.nop()
    code = bytearray(a.finish())
    code[mova - STUB + 1] = (STUB + len(code) - (mova + 4 & ~3)) // 4
    return bytes(code) + NAME.encode() + b"\0"


def starter(sizes: int, art: int, checksum: int) -> bytes:
    """For each side with a marked Chun-Li: her file, her art, and forget what the
    game thinks it has loaded there."""
    a = Code(PACK | UNCACHED)
    a.branch("bra", "start")
    a.nop()
    a.long(checksum)
    a.label("start")
    a.push_pr()
    for side, base in enumerate(linn.overlay.BASES):
        slot = P1 + side * NEXT
        for field, value in ((FIGHTER, CHUN_LI), (MARK, LINN)):
            a.const(slot + field, 1)
            a.mov_b_load(1, 0)
            a.op(0x8800 | value)
            a.branch("bf", f"not{side}")
        a.branch("bra", f"load{side}")
        a.nop()
        a.label(f"not{side}")
        a.branch("bra", f"next{side}")
        a.nop()
        a.label(f"load{side}")
        a.const(PACK | UNCACHED | HEAD + side * sizes, 1)
        a.const(base, 2)
        a.const(sizes // 4, 3)
        a.label(f"copy{side}")
        a.mov_l_load(1, 0, post=True)
        a.mov_l_store(0, 2)
        a.dt(3)
        a.branch("bf/s", f"copy{side}")
        a.add_imm(4, 2)
        a.const(PACK + art, 0)
        for at in ART[side]:
            a.const(at, 1)
            a.mov_l_store(0, 1)
        a.const(FORGET, 3)
        a.jsr(3)
        a.mov_imm(CHUN_LI + side * P2_FILES, 4)
        a.label(f"next{side}")
    a.pop_pr()
    a.rts()
    a.nop()
    code = a.finish()
    assert len(code) <= HEAD
    return code.ljust(HEAD, b"\0")


def pack(one: bytes, two: bytes, art: bytes) -> tuple[bytes, int]:
    """(LINN.Z, its checksum)"""
    size = -(-len(one) // 4) * 4
    body = one.ljust(size, b"\0") + two.ljust(size, b"\0") + art
    checksum = zlib.crc32(starter(size, HEAD + 2 * size, 0) + body)
    data = starter(size, HEAD + 2 * size, checksum) + body
    if len(data) > LIMIT:
        raise ValueError("over her part of the cartridge")
    return data, checksum


def patch_program(program: bytes, checksum: int) -> bytes:
    out = bytearray(program)
    call, at = CALL - PROGRAM_BASE, STUB - PROGRAM_BASE
    code = stub(int.from_bytes(out[call : call + 4], "big"), checksum)
    if len(code) > STUB_END - STUB:
        raise ValueError(f"the hook is {len(code)} bytes")
    if any(out[at : at + len(code)]):
        raise ValueError("the hook's place is taken")
    out[at : at + len(code)] = code
    struct.pack_into(">I", out, call, STUB)
    return bytes(out)


def build(files: dict[str, bytes], arcade: Path) -> tuple[bytes, bytes]:
    """(0.BIN, LINN.Z)"""
    one, two, art, _ = linn.build(files, arcade)
    data, checksum = pack(one, two, art)
    return patch_program(files["0.BIN"], checksum), data
