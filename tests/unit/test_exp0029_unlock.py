"""Synthetic checks for the CAM-005 default unlock edits."""

from importlib import import_module

import pytest

unlock = import_module("research.experiments.EXP-0029.build_unlock")
combined = import_module("research.experiments.EXP-0027.build_combined")


def select_fixture(gate: bytes = bytes.fromhex("2EE88B0A")) -> bytes:
    data = bytearray(b"\xff" * 0x3100)
    data[0x2FC8:0x2FCE] = bytes.fromhex("6130E0342118")
    data[0x2FCE:0x2FD2] = bytes.fromhex("8D0D072C")
    data[0x2FD2 : 0x2FD2 + len(gate)] = gate
    return bytes(data)


def program_fixture() -> bytes:
    data = bytearray(b"\xff" * 0xCE00)
    data[0xCD6C:0xCD72] = bytes.fromhex("603020088946")
    return bytes(data)


def changed(before: bytes, after: bytes) -> dict[int, int]:
    assert len(before) == len(after)
    return {i: b for i, (a, b) in enumerate(zip(before, after, strict=True)) if a != b}


def test_chooser_branch_becomes_a_nop_and_keeps_its_delay_slot() -> None:
    stock = select_fixture()
    patched = unlock.patch_select(stock)
    assert changed(stock, patched) == {0x2FCE: 0x00, 0x2FCF: 0x09}
    assert patched[0x2FD0:0x2FD2] == bytes.fromhex("072C")


def test_chooser_edit_needs_the_arcade_gate() -> None:
    stock_tail = select_fixture(gate=bytes.fromhex("6EEE2EE8"))
    with pytest.raises(ValueError, match="EXP-0025 gate"):
        unlock.patch_select(stock_tail)


def test_versus_branch_becomes_a_nop() -> None:
    stock = program_fixture()
    patched = unlock.patch_program(stock)
    assert changed(stock, patched) == {0xCD70: 0x00, 0xCD71: 0x09}


def test_edits_refuse_unexpected_original_bytes() -> None:
    with pytest.raises(ValueError, match="chooser branch"):
        unlock.patch_select(unlock.patch_select(select_fixture()))
    with pytest.raises(ValueError, match="Versus branch"):
        unlock.patch_program(unlock.patch_program(program_fixture()))


def test_builder_offers_both_unlock_rules_and_defaults_to_the_open_one() -> None:
    assert combined.UNLOCKS == ("default", "earned")
