"""Her small faces in the four tables of scores, and her figure as a partner
(LIN-026), on made-up memory."""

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
SURVIVAL = 0x0604F3B7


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
    poke(memory, SURVIVAL, bytes([survival]))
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


@pytest.mark.parametrize("flag, survival", ((2, 0), (1, 2)))  # Battle, Survival
@pytest.mark.parametrize("mark", (m.LINN, 0))
def test_a_partner_is_drawn_as_she_after_the_pick(
    flag: int, survival: int, mark: int
) -> None:
    partner, thing, record, picture = 0x06003000, FACE, 0x06002100, 0x1234
    a = m.Code(AT)
    m.draw_pictures(a, partner)
    a.flush()
    names = "first place", "table", "cells", "portrait rows", "figure rows", "chosen"
    for name in names:
        a.label(name)
    a.label("list")
    for value in (m.SELECT_BASE + picture, 0x06002200, m.FIGURE, 0):
        a.long(value)
    code = bytes(a.finish())
    memory: dict[int, int] = {}
    poke(memory, thing, bytes(0x60))
    poke(memory, thing + 24, record.to_bytes(4, "big"))
    poke(memory, thing + 0x40, m.P2.to_bytes(4, "big"))
    poke(memory, record + 4, picture.to_bytes(2, "big"))
    poke(memory, m.RECORDS, m.SELECT_BASE.to_bytes(4, "big"))
    poke(memory, m.MAIN, 0x00010001.to_bytes(4, "big"))
    poke(memory, m.P2 + m.FIGHTER, bytes([0]))  # the first opponent's already
    for at, value in (
        (m.FLAG, flag),
        (SURVIVAL, survival),
        (m.PLAYING, 0),
        (partner, mark),
    ):
        poke(memory, at, bytes([value]))
    cpu = Cpu(code, AT, memory)
    cpu.r[4], cpu.pr = thing, BACK
    hers = a.labels["swap"]
    assert cpu.run(AT, stops=(hers,), limit=99) == (hers if mark else m.PICTURES)
