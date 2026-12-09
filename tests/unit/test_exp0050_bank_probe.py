"""Synthetic checks for the EXP-0050 CRAM bank probe (CAM-017)."""

from importlib import import_module

bp = import_module("research.experiments.EXP-0050.bank_probe")


def test_shadow_offset_of_a_bank() -> None:
    assert bp.shadow_offset(0x000) == 0x06053C0C - 0x06000000
    assert bp.shadow_offset(0x700) == 0x06054A0C - 0x06000000  # P1 body (EXP-0047)


def test_changed_pixels_counts_differing_rgb_triples() -> None:
    a = [bytes([0, 0, 0, 9, 9, 9]), bytes([1, 2, 3, 4, 5, 6])]
    b = [bytes([0, 0, 0, 9, 9, 8]), bytes([1, 2, 3, 4, 5, 6])]
    assert bp.changed_pixels(a, b, bpp=3) == 1
    assert bp.changed_pixels(a, a, bpp=3) == 0


def test_bank_in_cram_checks_all_sixteen_words() -> None:
    cram = bytearray(0x1000)
    cram[0x20:0x40] = bp.MAGENTA.to_bytes(2, "big") * 16  # bank 0x010
    assert bp.bank_in_cram(bytes(cram), 0x010)
    cram[0x3E] = 0
    assert not bp.bank_in_cram(bytes(cram), 0x010)


wb = import_module("research.experiments.EXP-0050.watch_banks")


def test_each_bank_gets_its_own_magenta_shade() -> None:
    colours = [wb.tag(i) for i in range(64)]
    assert len(set(colours)) == 64
    assert all(c >> 10 & 31 == 31 and c & 31 >= 30 for c in colours)


def test_seen_banks_maps_screenshot_levels_back_to_banks() -> None:
    banks = [0x170, 0x7F0]
    level = wb.level(wb.tag(1))  # 7F0's shade as Mednafen saves it (<<3)
    rows = [bytes([0, 0, 0]) + level + level]
    assert wb.seen_banks(rows, 3, banks) == {0x7F0: 2}
