"""Linn's row on the Versus list, on synthetic data (EXP-0150)."""

from importlib import import_module
from pathlib import Path

import pytest

from tests.unit.sh2_cpu import Cpu

if not (
    Path(__file__).resolve().parents[3] / "night_warriors_deluxe/tools/sh2/asm.py"
).exists():
    pytest.skip("needs the NWD assembler", allow_module_level=True)
m = import_module("research.experiments.EXP-0150.versus_row")
Code = import_module("research.experiments.EXP-0130.kit").Code
AT, BACK = 0x02700000, 0x06000000


@pytest.mark.parametrize("row, changed", ((19, 0), (19, 1), (4, 0), (4, 1), (18, 1)))
@pytest.mark.parametrize("back", (False, True))
def test_counts_change_places_with_the_cursor_on_her_row(
    row: int, changed: int, back: bool
) -> None:
    a = Code(AT)
    m.change_places(a, "t", back)
    a.rts()
    a.nop()
    memory = {m.LIST + 3: 0, m.LIST + 16 + 3: row}
    for side in range(2):
        for i, value in enumerate((10 + side, 20 + side)):
            memory[m.COUNTS + 4 * side + i] = value
            memory[m.CHUN_LIS + 64 * side + 31 * i] = value + 40
    memory |= {m.COUNTS + 2: 0, m.COUNTS + 6: changed}
    cpu = Cpu(bytes(a.finish()), AT, memory)
    cpu.pr = BACK
    assert cpu.run(AT) == BACK
    want = {}
    hers = row == m.ROW and not back
    if hers != changed:
        want = {m.COUNTS + 6: int(hers), m.COUNTS + 4: 51, m.COUNTS + 5: 61}
        want |= {m.CHUN_LIS + 64: 11, m.CHUN_LIS + 64 + 31: 21}
    assert cpu.stores == want


def test_the_tables_get_her_row_after_the_games() -> None:
    program = bytes(range(256)) * 0x420
    a = Code(AT)
    m.code(a, program, (bytes(4), 2))
    out = bytes(a.finish())
    for label, at in zip(("versus rows", "other versus rows"), m.TABLES, strict=True):
        rows = out[a.labels[label] - AT :][:80]
        assert a.labels[label] % 4 == 0
        assert rows[:76] == program[at - 0x06008000 :][:76]
        assert rows[76:] == bytes.fromhex("C4C4FFFF")


def test_a_taken_place_is_refused() -> None:
    with pytest.raises(ValueError):
        m.patch(bytes(0x48000))
