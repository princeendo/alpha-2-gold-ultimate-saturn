"""Small faces in the game's four tables of scores (LIN-026), on made-up rows."""

from importlib import import_module
from pathlib import Path

import pytest

from tests.unit.sh2_cpu import Cpu, poke

if not (
    Path(__file__).resolve().parents[3] / "night_warriors_deluxe/tools/sh2/asm.py"
).exists():
    pytest.skip("needs the NWD assembler", allow_module_level=True)
m = import_module("research.experiments.EXP-0135.screens")

AT, FACE, BACK = 0x06001000, 0x06002000, 0x06000000


# The title's loop (demo) and the screens after a game, each with its table
@pytest.mark.parametrize(
    "demo, shown, survival, screen, table",
    (
        *((1, n, n & 1, 1, n) for n in range(4)),
        (0, 3, 0, 7, 0),
        (0, 0, 0, 8, 1),
        (0, 0, 1, 7, 2),
        (0, 0, 1, 8, 3),
    ),
)
@pytest.mark.parametrize("player", range(5))  # the row that goes first
def test_a_face_reads_its_own_row(
    demo: int, shown: int, survival: int, screen: int, table: int, player: int
) -> None:
    order = [player, *(row for row in range(5) if row != player)]
    memory: dict[int, int] = {}
    poke(memory, m.ORDER, bytes(order))
    poke(memory, m.MODE + m.DEMO, bytes([demo]))
    poke(memory, m.MODE + m.SURVIVAL, bytes([survival]))
    poke(memory, m.SCREEN, screen.to_bytes(2, "big"))
    poke(memory, m.SHOWN, shown.to_bytes(4, "big"))
    for n in range(20):
        poke(memory, m.RANKING + 16 * n + m.RANK_COSTUME, bytes([n + 1]))
    a = m.Code(AT)
    m.face_costume(a)
    a.rts()
    a.nop()
    code = bytes(a.finish())
    for place, row in enumerate(order):
        poke(memory, FACE + 102, bytes([place]))
        cpu = Cpu(code, AT, dict(memory))
        cpu.r[4], cpu.pr = FACE, BACK
        assert cpu.run(AT) == BACK
        assert (cpu.r[0], cpu.r[5]) == (5 * table + row + 1, place)
