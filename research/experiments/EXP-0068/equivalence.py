"""Run the stock and built figure routine for every fighter and compare.

usage: equivalence.py STOCK-0.BIN [BUILT-0.BIN]

Uses the unit tests' SH-2 model (tests/unit/sh2_cpu.py) on 0x06022648 and its
literals from each program file, with the bank copy replaced by a recorder.
Without BUILT-0.BIN the block is applied to the stock file in memory. For IDs
0x00-0x1E, variants 0-5 (all the table holds), marks 0/1 and both sides, both
must make the same copies in the same order; only classic Cammy (0x1E, mark 1)
must get the new entry in place of her own and the reds in bank 0x51 last.
"""

import sys
from importlib import import_module
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from tests.unit.sh2_cpu import Cpu, poke

fig = import_module("research.experiments.EXP-0068.figure_colours")
P1, HUMAN = 0x0604F584, 0x0604F3AC
TABLE, SHADOW, COPY = 0x05C57FAC, 0x06053C0C, 0x06028548
RETURN = 0x06022916


def copies(
    program: bytes, side: int, fighter: int, variant: int, mark: int
) -> list[tuple[int, int]]:
    """(table entry, bank) per copy."""
    lo, hi = (address - fig.PROGRAM_BASE for address in fig.PINNED)
    memory: dict[int, int] = {}
    poke(memory, HUMAN, bytes([1 - side]))
    slot = P1 + 0x400 * side
    for offset, value in ((0xA2, fighter), (0xCC, variant), (0x11F, mark)):
        poke(memory, slot + offset, bytes([value]))
    cpu = Cpu(program[lo:hi], fig.PINNED[0], memory)
    out: list[tuple[int, int]] = []

    def copy(c: Cpu) -> None:
        source, bank = divmod(c.r[4] - TABLE, 32), divmod(c.r[5] - SHADOW, 32)
        assert source[1] == bank[1] == 0
        out.append((source[0], bank[0]))
        c.r[:8] = [0xDEAD0000] * 8

    cpu.stubs[COPY] = copy
    cpu.r[8:16] = [0x1000 + n for n in range(8, 15)] + [0x060FFF00]
    kept, cpu.pr = cpu.r[8:16], RETURN
    assert cpu.run(fig.BLOCK[0], {RETURN}, limit=400) == RETURN
    assert cpu.r[8:16] == kept
    return out


def main() -> None:
    stock = Path(sys.argv[1]).read_bytes()
    built = Path(sys.argv[2]).read_bytes() if len(sys.argv) > 2 else fig.build(stock)
    same = classic = 0
    for fighter in range(fig.win.CAMMY_ID + 1):
        for variant in range(6):
            for mark in (0, 1):
                for side in (0, 1):
                    case = (side, fighter, variant, mark)
                    want, new = copies(stock, *case), copies(built, *case)
                    if (fighter, mark) == (fig.win.CAMMY_ID, 1):
                        want = [(fig.CLASSIC, 0x67), *want[1:], (fig.CLASSIC + 1, 0x51)]
                        classic += 1
                    else:
                        same += 1
                    if new != want:
                        raise SystemExit(f"{case}: {new} != {want}")
    print(f"{same} cases equal, {classic} classic Cammy cases as designed")


if __name__ == "__main__":
    main()
