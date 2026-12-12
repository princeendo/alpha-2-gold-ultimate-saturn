"""Synthetic checks for the CAM-015 built-image load check (EXP-0048)."""

from collections.abc import Callable
from importlib import import_module

legs = import_module("research.experiments.EXP-0048.built_legs")

HOOKS = [
    ("H1a grid bytes", "SELECT.Z", 0x100, b"\x0a", b"\x9e"),
    ("H3b gain cave", "0.BIN", 0x200, b"\xff\xff", b"\xe0\x74"),
]


def reader(memory: dict[int, bytes]) -> Callable[[int, int], bytes]:
    return lambda address, size: memory[address][:size]


def test_all_new_passes() -> None:
    memory = {0x100: b"\x9e", 0x200: b"\xe0\x74"}
    assert legs.load_state(reader(memory), HOOKS) == []


def test_one_stock_target_fails() -> None:
    memory = {0x100: b"\x0a", 0x200: b"\xe0\x74"}
    assert legs.load_state(reader(memory), HOOKS) == [
        "H1a grid bytes 00000100 reads stock"
    ]


def test_other_bytes_fail() -> None:
    memory = {0x100: b"\x9e", 0x200: b"\x00\x00"}
    assert legs.load_state(reader(memory), HOOKS) == [
        "H3b gain cave 00000200 reads other"
    ]


def test_control_wants_stock() -> None:
    memory = {0x100: b"\x0a", 0x200: b"\xff\xff"}
    assert legs.load_state(reader(memory), HOOKS, "stock") == []
    memory[0x200] = b"\xe0\x74"
    assert legs.load_state(reader(memory), HOOKS, "stock") == [
        "H3b gain cave 00000200 reads new"
    ]
