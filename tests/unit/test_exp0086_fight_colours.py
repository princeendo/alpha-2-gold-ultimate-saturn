"""Six fight colours for both Cammys (CAM-021)."""

import argparse
import itertools
import struct
from importlib import import_module
from pathlib import Path
from typing import Any

import pytest

from tests.unit.sh2_cpu import Cpu, poke

NWD = Path(__file__).resolve().parents[3] / "night_warriors_deluxe/tools/sh2/asm.py"
if not NWD.exists():
    pytest.skip("needs the NWD assembler", allow_module_level=True)
fc = import_module("research.experiments.EXP-0086.fight_colours")
sc = import_module("research.experiments.EXP-0086.select_colours")
pc = import_module("research.experiments.EXP-0086.portrait_colours")
ec = import_module("research.experiments.EXP-0086.ending_colours")
beret_hooks = import_module("research.experiments.EXP-0051.beret_hooks")
P1, P2 = 0x0604F584, 0x0604F984


def halfwords(code: bytes) -> list[int]:
    return [int.from_bytes(code[i : i + 2], "big") for i in range(0, len(code), 2)]


@pytest.mark.parametrize(
    ("code", "size"),
    [
        (fc.pick(), 92),
        (fc.hud_reds(), 26),
        (fc.switch(0x1AA78), 16),
        (fc.beret_tail(), 30),
        (fc.paint(0x060BD678), 0xA0),
        (fc.dispatcher(), 56),
        (fc.dispatcher(map_side=False), 48),
        (fc.hud_block()[1], 38),
        (sc.repaint(0x0608B700, 0x0608B6E0), 0x90),
        (pc.compose()[0], pc.compose()[1]["mark"] - pc.CAVE),
        (pc.demo_block(), 62),
        (pc.vs_block(), 82),
        (pc.winner_block(), 46),
        (pc.figure_call(0x0600B098), 12),
        (ec.stub(0x06081044, 0x0600E430), 68),
    ],
)
def test_no_pc_relative_load_sits_in_a_delay_slot(code: bytes, size: int) -> None:
    ops = halfwords(code[:size])
    for op, slot in itertools.pairwise(ops):
        delayed = (
            op >> 12 in (0xA, 0xB)
            or op >> 8 in (0x8D, 0x8F)
            or op & 0xF0FF in (0x400B, 0x402B)
            or op == 0x000B
        )
        assert not (delayed and (slot >> 12 in (9, 0xD) or slot >> 8 == 0xC7))


def test_colour_zero_is_the_classic_green_and_red_of_the_default_build() -> None:
    assert fc.CLASSIC[0][:5] == fc.design.SUIT
    assert fc.berets(0) == fc.design.BERET
    assert fc.ramp(0x801F) == fc.design.BERET


def test_every_colour_differs_and_is_opaque() -> None:
    rows = [*fc.REGULAR.values(), *fc.CLASSIC.values()]
    assert len(set(rows)) == 10
    assert all(word & 0x8000 for row in rows for word in row)
    assert sorted(fc.REGULAR) == [2, 3, 4, 5]


def test_the_two_paint_copies_differ_only_in_their_own_addresses() -> None:
    offset = 0x1AA78
    a, b = (halfwords(fc.paint(base + offset)) for _name, base in fc.Z_FILES)
    assert sum(x != y for x, y in zip(a, b, strict=True)) == 4  # two pointers


def test_other_bytes_are_refused() -> None:
    with pytest.raises(ValueError, match="unexpected bytes"):
        fc.swap(bytearray(4), 0, b"\1", b"\2")


def test_dispatcher_keeps_exp0051s_first_cell() -> None:
    first = beret_hooks.FIRST_NEW.to_bytes(2, "big")
    assert first in fc.dispatcher()


@pytest.mark.parametrize("marks", [(0, 0), (0, 1), (1, 0), (1, 1)])
@pytest.mark.parametrize(
    ("base", "r9", "side"),
    [
        (0xB000, 0x060B3CB0, 0),
        (0xD800, 0x060D0CB0, 1),
        (0x8800, 0x060A3000, 0),  # the map, from P1's file and P2's
        (0x8800, 0x060BFBFE, 0),
        (0x8800, 0x060C0000, 1),
        (0x8800, 0x060D0CB0, 1),
        (0x9000, 0x060D0CB0, None),
    ],
)
def test_dispatcher_reads_the_mark_of_the_side_drawn(
    base: int, r9: int, side: int | None, marks: tuple[int, int]
) -> None:
    code = fc.dispatcher()
    assert len(code) == 64
    memory: dict[int, int] = {}
    _slot(memory, P1, MARK=marks[0])
    _slot(memory, P2, MARK=marks[1])
    stack = 0x06008000
    poke(memory, stack + 16, base.to_bytes(4, "big"))
    cpu = Cpu(code, beret_hooks.DISPATCH, memory)
    cpu.r[8], cpu.r[9], cpu.r[15], cpu.pr = 0x17B2, r9, stack, 0x06011E7C
    red = side is not None and marks[side] == 1
    want = fc.BERET_TAIL if red else cpu.pr
    assert cpu.run(beret_hooks.DISPATCH, limit=60) == want
    if red:
        assert cpu.r[1] == 0x10 * (side or 0)


def test_portrait_rule_reproduces_exp0056s_shades() -> None:
    assert sc.spread(sc.cue.SUIT, 6) == sc.cue.SWEATER
    assert sc.spread(sc.cue.R2, 7) == sc.cue.BERET


def test_a_row_fills_its_targets() -> None:
    assert sc.ROW == 32  # repaint indexes rows by 64 bytes
    assert len(sc.row(True, 1)) == len(sc.row(False, 2)) == sc.ROW


class Ram(Cpu):
    """Keeps the cave's stored bytes, so words over longs read back right."""

    def __init__(self, *args: Any) -> None:
        super().__init__(*args)
        self.ram = bytearray(pc.CAVE_END - pc.CAVE)

    def store(self, address: int, value: int, size: int) -> None:
        super().store(address, value, size)
        if 0 <= (at := address - pc.CAVE) < len(self.ram):
            self.ram[at : at + size] = (value & (1 << 8 * size) - 1).to_bytes(
                size, "big"
            )


def _slot(memory: dict[int, int], at: int, **fields: int) -> None:
    poke(memory, at, bytes(0x130))
    for name, value in fields.items():
        memory[at + getattr(fc, name)] = value


@pytest.mark.parametrize("mark", [0, 1])
@pytest.mark.parametrize("choice", range(6))
def test_compose_builds_the_chosen_portrait(mark: int, choice: int) -> None:
    code, _labels = pc.compose()
    table = struct.pack(">96H", *(0x8000 + i for i in range(96)))
    memory: dict[int, int] = {}
    poke(memory, pc.win.STOCK_TABLE, table)
    _slot(memory, P1, CHOICE=choice, VARIANT=choice & 1, MARK=mark)
    _slot(memory, P2, CHOICE=(choice + 1) % 6)
    cpu = Ram(code, pc.CAVE, memory)
    cpu.r[1], cpu.r[15], cpu.pr = P1, 0x06008000, 0x0600F000
    kept = cpu.r[8:15] = [0x100 + i for i in range(7)]
    assert cpu.run(pc.CAVE, limit=2000) == 0x0600F000
    assert cpu.r[0] == pc.BUFFER and cpu.r[8:15] == kept
    words = struct.unpack_from(">80H", cpu.ram, pc.BUFFER - pc.CAVE)
    stock = 48 if not mark and choice == 1 else 0
    want = list(struct.unpack_from(">48H", table, stock * 2))
    want += want[16:32] * 2
    if mark or choice > 1:
        sweater, collar, beret = sc.portrait(bool(mark), choice)
        want[10:16], want[25:32], want[57:64] = sweater, collar, beret
    assert list(words) == want


@pytest.mark.parametrize("mark", [0, 1])
@pytest.mark.parametrize("choice", range(6))
def test_figure_picks_the_dimmed_palette_and_beret(mark: int, choice: int) -> None:
    code, labels = pc.compose()
    memory: dict[int, int] = {}
    _slot(memory, P1, CHOICE=choice, VARIANT=choice & 1, MARK=mark, CPU=1)
    cpu = Cpu(code, pc.CAVE, memory)
    cpu.r[5], cpu.r[12], cpu.r[13], cpu.r[15] = 0x1E, 35, P1, 0x06008000
    cpu.pr = 0x0600F000
    assert cpu.run(labels["figure"], limit=300) == 0x0600F000
    row = choice + 6 * mark
    assert cpu.r[12] == (35 if row < 2 else pc.fig.CLASSIC + row)
    bank = [cpu.stores.get(fc.design.BANK510 + 2 * i) for i in range(5)]
    assert bank == (list(fc.berets(choice)) if mark else [None] * 5)


@pytest.mark.parametrize("mark", [0, 1])
@pytest.mark.parametrize("choice", range(6))
def test_ending_stub_writes_the_chosen_words(mark: int, choice: int) -> None:
    origin, loader, state = 0x06081044, 0x0600E430, 0x0604F384
    memory: dict[int, int] = {}
    _slot(memory, P1, CHOICE=choice, MARK=mark)
    poke(memory, state + 0x78, P1.to_bytes(4, "big"))
    cpu = Cpu(ec.stub(origin, loader), origin, memory)
    cpu.r[4], cpu.r[14], cpu.r[15], cpu.pr = 0x1E, state, 0x06008000, 0x0602F95E
    cpu.stubs[loader] = lambda _cpu: None
    assert cpu.run(origin, limit=3000) == 0x0602F95E
    assert cpu.r[14] == state
    stock = choice < (1 if mark else 2)
    want = [] if stock else list(ec.recoloured(bool(mark), choice).values())
    assert list(cpu.stores.values()) == want
    assert all(ec.SHADOW < at < ec.SHADOW + 0x1000 for at in cpu.stores)


def test_ending_entries_are_hers_only() -> None:
    for classic in (False, True):
        assert {panel for panel, *_ in ec.entries(classic)} == {0, 2, 3}


def test_colours_default_on_only_with_every_classic_feature() -> None:
    builder = import_module("research.experiments.EXP-0027.build_combined")
    args = argparse.Namespace(**dict.fromkeys(builder.COLOUR_NEEDS, "on"))
    assert builder.default_colours(args) == "on"
    for name in builder.COLOUR_NEEDS:
        older = argparse.Namespace(**{**vars(args), name: "off"})
        assert builder.default_colours(older) == "off"
