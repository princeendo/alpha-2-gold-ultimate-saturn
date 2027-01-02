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
    "code, cartridge, filled, fighter, mark",
    (
        (m.CODE, m.FOUR_MIB, 1, m.CHUN_LI, m.LINN),
        (m.CODE, m.FOUR_MIB, 0, m.CHUN_LI, 0),  # the public disc (EXP-0168)
        (m.CODE, 0x5A, None, m.CHUN_LI, 0),  # 1 MiB
        (m.CODE, 0xFF, None, m.CHUN_LI, 0),  # none
        (m.CHUN_LI, m.FOUR_MIB, 1, m.CHUN_LI, 0),
        (m.CLASSIC_SQUARE, 0xFF, None, m.CAMMY, m.CLASSIC),
        (m.CAMMY, 0xFF, None, m.CAMMY, 0),
    ),
)
@pytest.mark.parametrize("playing", (1, 2, 3))
@pytest.mark.parametrize("training", (0, 1))
def test_a_square_gives_a_fighter_and_a_mark(
    code: int,
    cartridge: int,
    filled: int | None,
    fighter: int,
    mark: int,
    playing: int,
    training: int,
) -> None:
    memory = {TABLE + 4: code, m.CARTRIDGE: cartridge}
    memory |= {m.PLAYING: playing, m.TRAINING: training}
    if filled is not None:  # without the cartridge it must not be read
        memory[m.FILLED] = filled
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


@pytest.mark.parametrize("fighter, mark", ((4, 2), (4, 0), (1, 0), (0x0A, 1)))
def test_a_new_cursor_has_her_presses_only_with_her_mark(
    fighter: int, mark: int
) -> None:
    linn = (fighter, mark) == (m.CHUN_LI, m.LINN)
    square, cursor = fighter, 0x06070000
    memory = {m.P1 + m.MARK: mark, m.PLACES + 2 * square: 3}
    memory[m.PLACES + 2 * square + 1] = 1
    poke(memory, m.CURRENT, m.P1)
    cpu = Cpu(m.place(AT), AT, memory)
    cpu.r[4], cpu.r[5], cpu.pr = cursor, fighter, BACK
    assert cpu.run(AT) == BACK
    presses = m.PRESSES if linn else 0
    assert cpu.stores == {cursor + 96: 3, cursor + 97: 1, cursor + 100: presses}
    assert len(m.jump_to(m.PLACE, AT)) <= len(bytes.fromhex(m.PLACE_WAS))


@pytest.mark.parametrize("hers, other", ((0x24, 0x1A), (0x1A, 0x24), (0x35, 0x24)))
def test_two_shots_meet_as_the_stock_kinds_do(hers: int, other: int) -> None:
    (at,), _, new = m.SHOTS_MEET
    code = bytes.fromhex(new) + bytes.fromhex("000B0009")  # then return
    objects = 0x06051000, 0x06052000
    memory = {objects[0] + 2: hers, objects[1] + 2: other}
    literal = (at + 16 & ~3) + 4 + 4 * 10
    code = code.ljust(literal - at, b"\0") + (0x06098A40).to_bytes(4, "big")
    cpu = Cpu(code, at, memory)
    cpu.r[0], cpu.r[2], cpu.pr = hers, objects[1], BACK
    assert cpu.run(at) == BACK
    assert cpu.r[0] == 0x06098A40
    assert cpu.r[4] == 32 * (hers & 31) + (other & 31)


@pytest.mark.parametrize("last, changed", ((0, 0), (4, 0), (1, 1)))
@pytest.mark.parametrize("mark, kept", ((0, 5), (m.LINN, m.HERS | 5)))
def test_a_side_keeps_its_costume_with_her_mark(
    last: int, changed: int, mark: int, kept: int
) -> None:
    field = {m.FIGHTER: 4, m.COSTUME: 5, m.MARK: mark, 0xD0: 7, 0x110: last}
    field[m.COMPUTER] = 0
    memory = {m.P1 + at: value for at, value in field.items()}
    memory |= {m.LAST_TIME: int(last > 0)}
    memory |= {m.P2 + m.COMPUTER: 1, m.P2 + m.FIGHTER: 1, m.P2 + 0x110: 1}
    cpu = Cpu(m.kept(), m.KEPT, memory)
    cpu.pr = BACK
    assert cpu.run(m.KEPT) == BACK
    want = {m.P1 + 0x110: 4, m.P1 + 0x112: 7, m.P1 + 0x111: kept}
    if changed:
        want[m.P1 + 0xE7] = 1
    assert cpu.stores == want  # and nothing for the computer's side
    assert kept & 15 == 5  # the ranking's colours
