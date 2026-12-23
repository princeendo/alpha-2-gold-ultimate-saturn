"""Six fight colours for both Cammys (CAM-021)."""

import itertools
from importlib import import_module
from pathlib import Path

import pytest

NWD = Path(__file__).resolve().parents[3] / "night_warriors_deluxe/tools/sh2/asm.py"
if not NWD.exists():
    pytest.skip("needs the NWD assembler", allow_module_level=True)
fc = import_module("research.experiments.EXP-0086.fight_colours")
sc = import_module("research.experiments.EXP-0086.select_colours")
beret_hooks = import_module("research.experiments.EXP-0051.beret_hooks")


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
        (fc.dispatcher(), 48),
        (fc.hud_block()[1], 38),
        (sc.repaint(0x0608B700, 0x0608B6E0), 0x90),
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


def test_portrait_rule_reproduces_exp0056s_shades() -> None:
    assert sc.spread(sc.cue.SUIT, 6) == sc.cue.SWEATER
    assert sc.spread(sc.cue.R2, 7) == sc.cue.BERET


def test_a_row_fills_its_targets() -> None:
    assert sc.ROW == 32  # repaint indexes rows by 64 bytes
    assert len(sc.row(True, 1)) == len(sc.row(False, 2)) == sc.ROW
