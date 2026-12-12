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


scan = import_module("research.experiments.EXP-0029.scan_literals")


def raw_track(blocks: dict[int, bytes], sectors: int) -> bytes:
    """Raw 2352-byte Mode 1 sectors with user data from ``blocks``."""
    track = bytearray(scan.RAW * sectors)
    for lsn, data in blocks.items():
        start = lsn * scan.RAW + scan.DATA
        track[start : start + len(data)] = data
    return bytes(track)


def test_scan_reads_files_across_sectors_and_classifies_literals() -> None:
    data = bytearray(scan.BLOCK + 16)
    data[8:12] = (0x0600CC3A).to_bytes(4, "big")  # Direct, aligned.
    data[scan.BLOCK + 1 : scan.BLOCK + 5] = (0x0600CC00).to_bytes(
        4, "big"
    )  # Base, unaligned.
    data[scan.BLOCK + 8 : scan.BLOCK + 12] = (0x0600CC40).to_bytes(4, "big")  # Outside.
    track = raw_track({3: bytes(data[: scan.BLOCK]), 4: bytes(data[scan.BLOCK :])}, 6)
    got = scan.read_file(track, 3, len(data))
    assert got == bytes(data)
    assert scan.scan(got) == [(8, 0x0600CC3A), (scan.BLOCK + 1, 0x0600CC00)]
