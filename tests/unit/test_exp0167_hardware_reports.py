"""The faults Colin found on a console with SFA2G-DRA-035 (EXP-0167)."""

import struct
from importlib import import_module

import pytest

from tests.unit.sh2_cpu import poke
from tests.unit.test_exp0093_dramatic import Live

solo = import_module("research.experiments.EXP-0158.solo")
mode = solo.mode
portraits = import_module("research.experiments.EXP-0086.portrait_colours")
screens = import_module("research.experiments.EXP-0135.screens")
call = import_module("research.experiments.EXP-0167.versus_call")


class Zeros(dict[int, int]):
    """Memory that is clear where nothing was put"""

    def __contains__(self, _: object) -> bool:
        return True

    def __missing__(self, _: int) -> int:
        return 0


def test_the_screens_loader_is_not_in_the_palette_buffer() -> None:
    """Classic Cammy's portrait overwrote it, and the next list reset (LIN-019)."""
    end = portraits.BUFFER + 160
    assert screens.STUB_END <= portraits.BUFFER or end <= screens.STUB


@pytest.mark.parametrize("p2_x", (752, 384))
def test_the_second_cpu_starts_on_its_own_side_and_faces_p1(p2_x: int) -> None:
    """Sakura runs in from 384, and took the second CPU with her (DRA-039)."""
    a = mode.Code(0x06020000)
    a.push_pr()
    a.const(mode.THIRD, 9)
    solo.restart_solo(a, 5)
    a.pop_pr()
    a.rts()
    a.nop()
    a.label("mine")
    a.rts()
    a.nop()
    a.flush()
    a.label("p2_saved")
    a.data(bytes(128))
    memory = Zeros()
    poke(memory, mode.P2 + 16, struct.pack(">i", p2_x << 16))
    poke(memory, mode.P2 + 0x40, struct.pack(">I", mode.P1))
    cpu = Live(a.finish(), 0x06020000, memory)
    cpu.pr, cpu.r[15] = 0x06000000, 0x06010000
    cpu.stubs[solo.COPY_ROW] = lambda c: None
    # The game's own setup puts side 1 at 656 + 96, wherever the slot was.
    cpu.stubs[solo.SETUP] = lambda c: c.store(c.r[4] + 16, 752 << 16, 4)
    assert cpu.run(0x06020000, limit=20000) == 0x06000000
    assert cpu.read(mode.THIRD + 16, 4) == 816 << 16
    assert cpu.read(mode.THIRD + 0x40, 4) == mode.P1  # whom it turns to (DRA-038)
    assert cpu.read(mode.THIRD + 0xC5, 1) == 1


def name_call(fighter: int, mark: int) -> Live:
    head = bytearray(0x5A)
    head[0x36:0x3C] = bytes([2, 0, 15, 0, 0x3C, 0x3C])
    data, tones = call.bank(bytes(head), bytes(range(1, 101)), 12019)
    a = mode.Code(0x02700000)
    call.code(a, data, tones)
    memory = Zeros()
    poke(memory, mode.SOUND_MAP - 16, b"\2")
    poke(memory, mode.P2 + 0xA2, bytes([fighter]))
    poke(memory, mode.P2 + 0x11F, bytes([mark]))
    cpu = Live(a.finish(), 0x02700000, memory)
    cpu.r[4], cpu.r[5], cpu.r[14], cpu.r[15] = 1, 8, mode.P2, 0x06010000
    assert cpu.run(a.labels["versus call"], limit=5000) == call.CALL
    assert (cpu.r[4], cpu.r[14], cpu.r[15]) == (1, mode.P2, 0x06010000)
    bank = mode.SOUND_RAM + call.BANK_AT
    assert cpu.bytes(bank, len(data)) == (data if mark == 2 else bytes(len(data)))
    return cpu


def test_linns_name_is_called_from_her_own_bank() -> None:
    cpu = name_call(4, 2)
    assert cpu.r[5] == mode.OWN_ROW
    row = cpu.bytes(mode.SOUND_ROWS + 8 * mode.OWN_ROW, 8)
    assert row == bytes.fromhex("01020300007C0000")
    words = struct.unpack(">5I", cpu.bytes(mode.SOUND_MAP, 20))
    assert [n >> 24 for n in words[::2]] == [3, 0x13, 0xFF]
    assert cpu.read(call.install.LOADED_VOICES, 2) == 0xFFFF  # loaded again


@pytest.mark.parametrize(("fighter", "mark"), ((4, 0), (30, 1), (0, 0)))
def test_every_other_name_is_called_as_before(fighter: int, mark: int) -> None:
    assert name_call(fighter, mark).r[5] == 8
