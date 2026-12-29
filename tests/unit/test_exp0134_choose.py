"""Choosing Linn, on synthetic data (EXP-0134)."""

from importlib import import_module
from pathlib import Path

import pytest

from tests.unit.sh2_cpu import Cpu
from tests.unit.sh2_cpu import poke as poke_bytes

if not (
    Path(__file__).resolve().parents[3] / "night_warriors_deluxe/tools/sh2/asm.py"
).exists():
    pytest.skip("needs the NWD assembler", allow_module_level=True)
m = import_module("research.experiments.EXP-0134.choose")


def poke(memory: dict[int, int], address: int, value: int) -> None:
    poke_bytes(memory, address, value.to_bytes(4, "big"))


AT, TABLE, STACK, BACK = 0x0608BAEC, 0x06082900, 0x06001000, 0x06000000


@pytest.mark.parametrize(
    "code, cartridge, fighter, mark",
    (
        (m.CODE, m.FOUR_MIB, m.CHUN_LI, m.LINN),
        (m.CODE, 0x5A, m.KEN, 0),  # 1 MiB
        (m.CODE, 0xFF, m.KEN, 0),  # none
        (m.CHUN_LI, m.FOUR_MIB, m.CHUN_LI, 0),
        (m.CLASSIC_SQUARE, 0xFF, m.CAMMY, m.CLASSIC),
        (m.CAMMY, 0xFF, m.CAMMY, 0),
    ),
)
@pytest.mark.parametrize("playing", (1, 2, 3))
@pytest.mark.parametrize("training", (0, 1))
def test_a_square_gives_a_fighter_and_a_mark(
    code: int, cartridge: int, fighter: int, mark: int, playing: int, training: int
) -> None:
    memory = {TABLE + 4: code, m.CARTRIDGE: cartridge}
    memory |= {m.PLAYING: playing, m.TRAINING: training}
    slot, other = (m.P2, m.P1) if playing == 2 else (m.P1, m.P2)
    poke(memory, m.CURRENT, slot)
    poke(memory, STACK, 0x1234)
    cpu = Cpu(m.chooser(AT), AT, memory)
    named: list[bool] = []
    cpu.stubs[m.NAMES] = lambda _: named.append(True)
    cpu.r[5], cpu.r[6], cpu.r[15], cpu.pr = TABLE, 4, STACK, BACK
    assert cpu.run(AT) == BACK
    assert named == [True] * (cartridge == m.FOUR_MIB)
    assert cpu.r[0] == fighter and cpu.r[14] == 0x1234
    want = {slot + m.MARK: mark}
    if playing != 3 and not training:
        want[other + m.MARK] = 0  # nobody plays there
    assert cpu.stores == want


@pytest.mark.parametrize(
    "entry, fighter, mark",
    ((m.CODE, 4, 2), (m.CLASSIC << 5 | m.CAMMY, 0x1E, 1), (0x1A, 0x1A, 0), (0, 0, 0)),
)
def test_a_versus_entry_is_split(entry: int, fighter: int, mark: int) -> None:
    cpu = Cpu(m.versus(), m.CAVE, {m.P1 + m.FIGHTER: entry})
    cpu.r[0], cpu.r[7], cpu.r[14] = m.FIGHTER // 2, 7, m.P1
    assert cpu.run(m.CAVE) == m.RESUME
    assert cpu.stores == {m.P1 + m.FIGHTER: fighter, m.P1 + m.MARK: mark}
    assert (cpu.r[0], cpu.r[7]) == (0xA1, 7)


@pytest.mark.parametrize(
    "fighter, mark, kept",
    ((4, 2, 2), (4, 1, 0), (0x1E, 1, 1), (0x1E, 2, 0), (1, 2, 0), (0, 1, 0)),
)
def test_a_round_keeps_only_a_fighters_own_mark(
    fighter: int, mark: int, kept: int
) -> None:
    here, room = m.keep()
    code = here.ljust(m.ROOM - m.KEEP, b"\0") + room
    cpu = Cpu(code, m.KEEP)
    cpu.r[0], cpu.r[3], cpu.r[14] = m.MARK, fighter, m.P1
    cpu.r[6], cpu.r[7] = int(fighter == m.CAMMY), mark
    assert cpu.run(m.KEEP, (m.KEEP_BACK,)) == m.KEEP_BACK
    assert cpu.stores == {m.P1 + m.MARK: kept}


def test_linns_cursor_is_on_kens_square() -> None:
    old = bytearray.fromhex(m.CURSOR)
    old[3] = 0x10  # its constant, slot +0xA2: 0x20 bytes on
    new = m.cursor(bytes(old))
    base = 0x06068CF8
    code = (b"\0\x09" + new).ljust(0x28, b"\0") + m.FIGHTER.to_bytes(2, "big")
    for fighter, mark, square in ((4, 2, 1), (4, 0, 4), (0x1E, 1, 0x1E)):
        memory = {m.P1 + m.FIGHTER: fighter, m.P1 + m.MARK: mark}
        poke(memory, m.CURRENT, m.P1)
        for n in range(32):
            poke(memory, TABLE + 4 * n, n << 16 | 100 + n)
        cpu = Cpu(code, base, memory)
        cpu.r[4], cpu.r[13], cpu.r[14] = TABLE, 0x06040000, m.CURRENT
        cpu.run(base, (base + 2 + len(new),))
        assert cpu.stores == {0x06040010: square, 0x06040014: 100 + square}
        assert cpu.r[2] == square  # for its shape
    with pytest.raises(ValueError):
        m.cursor(new)


@pytest.mark.parametrize("fighter, mark", ((4, 2), (4, 0), (1, 0), (0x0A, 1)))
def test_a_new_cursor_is_on_her_square_only_with_her_mark(
    fighter: int, mark: int
) -> None:
    linn = (fighter, mark) == (m.CHUN_LI, m.LINN)
    square, cursor = m.KEN if linn else fighter, 0x06070000
    memory = {m.P1 + m.MARK: mark, m.PLACES + 2 * square: 3}
    memory[m.PLACES + 2 * square + 1] = 1
    poke(memory, m.CURRENT, m.P1)
    cpu = Cpu(m.place(AT), AT, memory)
    cpu.r[4], cpu.r[5], cpu.pr = cursor, fighter, BACK
    assert cpu.run(AT) == BACK
    presses = 2 if linn else 0
    assert cpu.stores == {cursor + 96: 3, cursor + 97: 1, cursor + 100: presses}
    assert len(m.jump_to(m.PLACE, AT)) <= len(bytes.fromhex(m.PLACE_WAS))
