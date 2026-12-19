"""Stock vs new WINNER palette address code on the real 0.BIN (EXP-0065).

usage: equivalence.py STOCK-0.BIN

Runs ``0x0602A9F4`` (VRAM entry) and ``0x0602AA78`` (RAM entry) of the stock
program and of ``winner_beret.build(program)`` in the test SH-2 model, for
every fighter ID 0x00-0x1F, colour variants 0-5 and classic mark 0/1, up to
the bank copies at ``0x0602AAC4``. Prints each r9 source difference and the
extra bank copies the new code makes (expected only for ID 1E), but for
Cammy's variants 2-5 it checks only that the source is unchanged outside the
classic case; their extra copies, and their classic source, are not checked
or printed. The
source may change only for classic Cammy on the RAM entry: the classic blob
is traced loaded only there (a CPU winner's victory loader loads a
``CDMLUSxx.PAK`` pack in EXP-0056 (kept) and EXP-0026 (archived) runs). For Cammy's
variants 0-1 the source and the two
extra copies' sources and banks must equal the expected ones exactly (mark 1
on the VRAM entry as mark 0); the copies' group r5 is not compared (the unit
tests and the emulator ``copies`` gates check it).
"""

import sys
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tests.unit.sh2_cpu import Cpu, poke  # noqa: E402

win = import_module("research.experiments.EXP-0065.winner_beret")
LO, HI = 0x0602A900, 0x0602AB50
SLOT, TABLE, OFFSETS = 0x0604F584, 0x060437A0, 0x0604F1AC


def run(program: bytes, entry: int, fighter: int, variant: int, mark: int):
    at = LO - win.PROGRAM_BASE
    memory: dict[int, int] = {}
    poke(memory, SLOT + 0xA2, bytes([fighter]))
    poke(memory, SLOT + 0xCC, bytes([variant]))
    poke(memory, SLOT + 0x11F, bytes([mark]))
    table = program[OFFSETS - win.PROGRAM_BASE : OFFSETS - win.PROGRAM_BASE + 0x40]
    poke(memory, OFFSETS, table)
    cpu = Cpu(program[at : at + HI - LO], LO, memory)
    copies = []

    def copy(c: Cpu) -> None:  # Record the call, then clobber r0-r7 as a callee may.
        copies.append((c.r[4], c.r[6]))
        c.r[0:8] = [0xDEAD0000 + i for i in range(8)]

    cpu.stubs[0x0601B500] = copy
    cpu.r[15] = 0x060FFF00
    cpu.r[4], cpu.r[6], cpu.r[13] = TABLE, OFFSETS, SLOT
    cpu.r[5] = fighter * 0x120
    cpu.r[10], cpu.r[11], cpu.r[12] = 0x0601B500, 6, 0xB
    cpu.r[8], cpu.r[14] = 0x8888, 0xEEEE
    kept = [cpu.r[n] for n in (8, 10, 11, 12, 13, 14, 15)]
    assert cpu.run(entry, stops={win.RESUME}, limit=200) == win.RESUME
    # The stock code after RESUME and the epilogue need these intact.
    assert [cpu.r[n] for n in (8, 10, 11, 12, 13, 14, 15)] == kept
    assert cpu.stack == {}
    return cpu.r[9], copies


def main() -> None:
    stock = Path(sys.argv[1]).read_bytes()
    new = win.build(stock)
    cases = differences = 0
    for entry in (win.A[0], win.B[0]):
        for fighter in range(0x20):
            for variant in range(6):
                for mark in (0, 1):
                    cases += 1
                    a, extra_a = run(stock, entry, fighter, variant, mark)
                    b, extra_b = run(new, entry, fighter, variant, mark)
                    cammy = fighter == win.CAMMY_ID
                    classic = cammy and mark == 1 and entry == win.B[0]
                    # Cammy: stock source, plus copies of her 0x6C bank to F and E;
                    # classic (variants 0-1) reads the blob, beret block to E.
                    src = win.BLOB + variant * 0x60 if classic else a
                    expect = [
                        (a + 0x20, 0xF),
                        (src + win.BERET_BLOCK if classic else a + 0x20, 0xE),
                    ]
                    if (
                        extra_a
                        or (extra_b and not cammy)
                        or (a != b and not classic)
                        or (
                            cammy
                            and variant < win.VARIANTS
                            and (b, extra_b) != (src, expect)
                        )
                    ):
                        differences += 1
                        print(
                            f"{entry:08X} id {fighter:02X} v{variant} m{mark}: "
                            f"{a:08X} {extra_a} -> {b:08X} {extra_b}"
                        )
                    elif cammy and variant < 2:
                        print(
                            f"{entry:08X} id 1E v{variant} m{mark}: {a:08X} -> {b:08X} "
                            + " ".join(f"{s:08X}>{k:X}" for s, k in extra_b)
                        )
    print(f"{cases} cases, {differences} unexpected differences")
    if differences:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
