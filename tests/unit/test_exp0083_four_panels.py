"""CAM-036. Exercise the actual transition on an isolated SH-2 and fake RAM."""

import struct
from importlib import import_module
from typing import Any

import pytest

from tests.unit.test_exp0070_classic_ending import ending, stock_ending, stock_files

four = import_module("research.experiments.EXP-0083.four")
sh2 = import_module("research.experiments.EXP-0077.sh2")


@pytest.mark.parametrize("scene", [1, 2, 3])
def test_shared_transition(scene: int) -> None:
    cpu = sh2.CPU()
    base = 0x06080000
    state, shadow = 0x0604F364, 0x060539C0
    code = four.transition(bytes(0x310))
    cpu.high[0x80000 : 0x80000 + len(code)] = code
    for address, value in (
        (0x9B74, state),
        (0x9B7C, 16 << 16),
        (0x9B80, shadow),
        (0x9B88, 0x0602FD4E),
    ):
        cpu.write(base + address - 0x99CC, 4, value)
    cpu.write(state + 8, 2, scene * 2 + 1)
    cpu.r[15] = 0x060FF000
    cpu.write(cpu.r[15], 4, 0x0604F384)
    calls = []

    def fade(c: Any) -> None:
        assert c.read(shadow + 0x84, 4) == 0
        c.r[:8] = [0xDEAD] * 8

    def message(c: Any) -> None:
        calls.append((c.r[4], c.r[5]))

    cpu.stubs[0x0602FD4E] = fade
    cpu.stubs[base + 0x9C82 - 0x99CC] = message
    cpu.stubs[base + 0x9B42 - 0x99CC] = lambda c: setattr(c, "pr", sh2.END)
    cpu.write(shadow + 0x84, 4, 0xDEAD)
    cpu.call(base + 0x9AE4 - 0x99CC, limit=50)
    assert calls == [(0x0604F384, scene)]
    assert cpu.read(shadow + 0x70, 4) == cpu.read(shadow + 0x80, 4) == 16 << 16
    scroll = cpu.read(shadow + 0x74, 4) >> 16
    assert (96, (800 - scroll) % 1024) == four.ORIGINS[scene]


def test_four_timing_lists_and_dispatch(monkeypatch: pytest.MonkeyPatch) -> None:
    program, _ = stock_files()
    source = bytearray(stock_ending())
    for i in range(7):
        struct.pack_into(
            ">I",
            source,
            ending.SUBSTEPS - ending.ENDING_BASE + 4 * i,
            ending.ROUTINE + 2 * i,
        )
    with pytest.raises(ValueError, match="unexpected Bison ending routine"):
        ending.patch_ending(bytes(source), program, b"A" * 8, b"B" * 8, four=True)
    monkeypatch.setattr(four, "check_routine", lambda _code: None)
    data, tables, _ = ending.patch_ending(
        bytes(source), program, b"A" * 8, b"B" * 8, four=True
    )

    def read(at: int) -> int:
        return int(ending.u32(data, at, ending.ENDING_BASE))

    routine = read(tables[ending.ROUTINES] + 4 * ending.CAMMY)
    # Locations of the literals in stock_ending()'s synthetic routine.
    messages, timings, _, steps = [read(routine + 0x200 + 4 * i) for i in range(4)]
    assert [read(steps + 4 * i) - routine for i in range(9)] == [
        0,
        2,
        4,
        6,
        4,
        6,
        4,
        10,
        12,
    ]
    for scene, count in enumerate((2, 3, 4, 3)):
        at = read(timings + 4 * scene) - ending.ENDING_BASE
        last = ending.TIMING - (ending.HOLD if scene == 3 else 0)
        assert struct.unpack_from(f">{count + 1}H", data, at) == (
            *([ending.TIMING] * (count - 1)),
            last,
            0x8000 if scene == 3 else 0xFFFF,
        )
    for i, lines in enumerate(line for group in ending.SCENES for line in group):
        record = read(messages + 4 * i)
        for j, line in enumerate(lines):
            at = read(record + 8 + 4 * j) - ending.ENDING_BASE
            assert data[at : at + 40] == ending.line_bytes(line)


def test_native_panels() -> None:
    alpha, classic = four.panels(), four.panels(classic=True)
    assert len(alpha) == len(classic) == 4
    assert [a == b for a, b in zip(alpha, classic, strict=True)] == [
        False,
        True,
        False,
        False,
    ]
    for palettes, choices, tiles in alpha + classic:
        assert len(palettes) == len(ending.FREE_BANKS) // 4
        assert len(choices) == len(tiles) == 84
        assert all(
            0x8000 <= w <= 0xFFFF and w & 0x421 == 0 for p in palettes for w in p
        )
