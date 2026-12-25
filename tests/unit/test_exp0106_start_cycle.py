"""Start presses on the select screen (CAM-039), run on synthetic memory."""

from importlib import import_module
from pathlib import Path

import pytest

from tests.unit.sh2_cpu import Cpu, poke

pytestmark = pytest.mark.skipif(
    not (
        Path(__file__).resolve().parents[3] / "night_warriors_deluxe/tools/sh2/asm.py"
    ).is_file(),
    reason="needs the NWD assembler",
)

import_module("research.experiments.EXP-0047.design_hooks")
cycle = import_module("research.experiments.EXP-0106.start_cycle")
STATE, PAD, POINTER, SLOT = 0x06051134, 0x06052000, 0x06053974, 0x0604F584


def stock() -> bytes:
    out = bytearray(0x5440)
    for at, literal, _ in cycle.STEPS:
        i, j = at - cycle.BASE, literal - cycle.BASE
        out[i : i + len(cycle.STOCK)] = cycle.STOCK
        out[i + 3] = (j - i - 6) // 2
        out[j : j + 2] = b"\x08\x00"
    return bytes(out)


@pytest.mark.parametrize("which", [0, 1])
@pytest.mark.parametrize(
    ("count", "classic", "buttons", "then"),
    [
        (0, 0, 0x0800, 1),
        (3, 0, 0x0800, 4),  # a square with six forms
        (5, 0, 0x0800, 0),
        (3, 1, 0x0800, 0),  # classic Cammy: back to Bison
        (3, 1, 0x4000, 0),  # any other new button, as in stock
        (2, 0, 0x4000, 0),
    ],
)
def test_count(which: int, count: int, classic: int, buttons: int, then: int) -> None:
    at, _, pointer = cycle.STEPS[which]
    memory: dict[int, int] = {}
    poke(memory, STATE + cycle.COUNT, bytes([count]))
    poke(memory, PAD + 8, buttons.to_bytes(2))
    poke(memory, POINTER, SLOT.to_bytes(4))
    poke(memory, SLOT + cycle.MARK, bytes([classic]))
    cpu = Cpu(cycle.build(stock()), cycle.BASE, memory)
    cpu.r[14], cpu.r[5], cpu.r[4], cpu.r[pointer] = STATE, PAD, 0, POINTER
    cpu.run(at, stops=(at + len(cycle.STOCK),))
    assert cpu.stores == {STATE + cycle.COUNT: then}


def test_other_bytes_are_refused() -> None:
    with pytest.raises(ValueError, match="not the count step"):
        cycle.build(bytes(0x5440))
