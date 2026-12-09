"""Synthetic checks for CAM-012 form_map.py (EXP-0046)."""

from importlib import import_module

fm = import_module("research.experiments.EXP-0046.form_map")


def test_cycle_stops_at_wrap() -> None:
    assert fm.cycle([0x0A, 0x18, 0x0A, 0x18, 0x0A]) == [0x0A, 0x18]


def test_cycle_three_forms() -> None:
    assert fm.cycle([0x00, 0x12, 0x13, 0x00, 0x12]) == [0x00, 0x12, 0x13]


def test_cycle_no_form() -> None:
    assert fm.cycle([0x06, 0x06, 0x06, 0x06, 0x06]) == [0x06]


def test_form_table_drops_bases_without_forms() -> None:
    assert fm.form_table({0x0A: [0x0A, 0x18], 0x06: [0x06]}) == {0x0A: [0x18]}
