"""Run the stock and built palette code for every fighter ID and compare.

usage: equivalence.py STOCK-0.BIN BUILT-0.BIN

Uses the unit tests' SH-2 model (tests/unit/sh2_cpu.py) on the two routines and
their literals from each program file, with the copy routines replaced by
recorders. For IDs 0x00-0x1F, variants
0-5, marks 0/1 and both sides, every ID but 0x1E must copy the same sources to
the same banks. For 0x1E (variants 0-1, the only ones she has) the built code
must add one copy: with mark 0 of her second stock block, and with mark 1 of
the classic beret block, with the classic blocks as the other sources.
"""

import struct
import sys
from importlib import import_module
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from tests.unit.sh2_cpu import Cpu, poke

face = import_module("research.experiments.EXP-0067.portrait_beret")
STATE, P1, P2 = 0x0604F384, 0x0604F584, 0x0604F984
HUMAN, OPPONENT, CHUNK3 = 0x06063C74, 0x06063C78, 0x06073100
OFFSETS = 0x0604F1AC
COPY96, COPY32 = 0x0602A4B4, 0x0601B500
Copies = list[tuple[int, int]]  # source, destination (bank or address)


def machine(
    program: bytes,
    span: tuple[int, int],
    slot: int,
    fighter: int,
    variant: int,
    mark: int,
) -> Cpu:
    lo, hi = (address - face.PROGRAM_BASE for address in span)
    at = OFFSETS - face.PROGRAM_BASE
    memory: dict[int, int] = {}
    poke(memory, OFFSETS, program[at : at + 0x40])
    for offset, value in ((0xA2, fighter), (0xCC, variant), (0x11F, mark)):
        poke(memory, slot + offset, bytes([value]))
    poke(memory, STATE + 0x78, struct.pack(">I", slot))
    return Cpu(program[lo:hi], span[0], memory)


def versus(program: bytes, slot: int, fighter: int, variant: int, mark: int) -> Copies:
    cpu = machine(program, (face.VS[0], 0x0602AC94), slot, fighter, variant, mark)
    copies: Copies = []

    def by_id(c: Cpu) -> None:  # 0x0602A480's address arithmetic
        assert c.r[4] == slot, "the copy reads the variant from the slot in r4"
        copies.append((c.r[5] * 0x120 + variant * 0x60 + c.r[6], c.r[7]))
        c.r[0:8] = [0xDEAD0000] * 8

    def plain(c: Cpu) -> None:
        copies.append((c.r[4], c.r[5]))
        c.r[0:8] = [0xDEAD0000] * 8

    cpu.stubs = {face.COPY: by_id, COPY96: plain}
    cpu.r[12] = 0x06053C0C + 32 * (0x6B if slot == P1 else 0x70)
    cpu.r[13], cpu.r[15] = slot, 0x060FFF00
    assert cpu.run(face.VS[0], {face.VS[1]}, limit=300) == face.VS[1]
    return copies


def exchange(
    program: bytes, slot: int, fighter: int, variant: int, mark: int
) -> Copies:
    cpu = machine(program, (face.DEMO[0], 0x060248C0), slot, fighter, variant, mark)
    human = CHUNK3 + variant * 0x60
    poke(cpu.bytes_at, HUMAN, struct.pack(">I", human))
    copies: Copies = []

    def copy(c: Cpu) -> None:
        for address, value in c.stores.items():
            poke(c.bytes_at, address, value.to_bytes(4, "big"))
        copies.append((c.r[4], 0x10 * c.r[5] + c.r[6]))
        c.r[0:8] = [0xDEAD0000] * 4 + [c.r[4] + 32] + [0xDEAD0000] * 3

    cpu.stubs = {COPY32: copy}
    cpu.r[1], cpu.r[8] = CHUNK3 + 0x240, COPY32
    cpu.r[10], cpu.r[13], cpu.r[14], cpu.r[15] = HUMAN, OPPONENT, STATE, 0x060FFF00
    assert cpu.run(face.DEMO[0], {face.DEMO_END}, limit=400) == face.DEMO_END
    return copies


def expected(kind: str, stock: Copies, variant: int, mark: int) -> Copies:
    beret = face.win.BERET_BLOCK
    if kind == "versus":
        ((source, to),) = stock
        if mark:
            source = face.BLOB + variant * 0x60
        return [(source + (beret if mark else 32), to - 64), (source, to)]
    first = stock[0][0]
    if mark:
        first += face.DEMO_BLOB
    human = [(first + 32 * i, 0x75 + i) for i in range(3)]
    return [(first + (beret if mark else 32), 0x7F), *human, *stock[3:]]


def main() -> None:
    stock, built = (Path(p).read_bytes() for p in sys.argv[1:3])
    same = cammy = 0
    for kind, run in (("versus", versus), ("exchange", exchange)):
        for fighter in range(0x20):
            for variant in range(6):
                for mark in (0, 1):
                    for slot in (P1, P2):
                        case = (slot, fighter, variant, mark)
                        old, new = run(stock, *case), run(built, *case)
                        if fighter != face.CAMMY_ID:
                            if new != old:
                                raise SystemExit(f"{kind} {case}: {old} -> {new}")
                            same += 1
                        elif variant < 2:
                            want = expected(kind, old, variant, mark)
                            if new != want:
                                raise SystemExit(f"{kind} {case}: {new} != {want}")
                            cammy += 1
    print(f"{same} cases of other IDs equal, {cammy} Cammy cases as designed")


if __name__ == "__main__":
    main()
