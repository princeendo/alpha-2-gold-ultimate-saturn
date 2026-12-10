"""Self-consistency of the EXP-0051 draw-path facts (CAM-017)."""

from importlib import import_module

f = import_module("research.experiments.EXP-0051.facts")


def test_overlays_fit_the_slots_and_the_command_buffer() -> None:
    assert f.MAX_PARTS + f.MAX_BERET_CELLS <= f.SLOTS
    assert f.PEAK_COMMANDS + 2 * f.MAX_BERET_CELLS <= f.CMD_CAPACITY


def test_emit_hook_replaces_exactly_the_stock_append() -> None:
    assert f.EMIT_HOOK_END - f.EMIT_HOOK == len(f.EMIT_STOCK) == 18
    assert f.EMIT_HOOK % 2 == 0


def test_blob_fits_cammys_slot_on_either_side() -> None:
    assert f.CHA_BYTES % 4 == 0
    assert f.CHA_P1 + f.CHA_BYTES + f.BLOB_MAX <= f.CHA_P1 + f.SLOT_BYTES
    assert f.CHA_P2 + f.CHA_BYTES + f.BLOB_MAX == f.P2_SLOT_END
    assert f.BLOB_MAX > 2 * 5920 + 32 * 471 + 1024  # mask table, masks, code


def test_caves_and_literals_are_aligned_and_disjoint() -> None:
    for lo, hi in f.CAVES:
        assert lo % 4 == 0 and hi - lo >= 64
        assert not lo <= f.EMIT_HOOK < hi
    assert f.DECODER_LITERAL % 4 == 0 and f.CHA_BASES % 4 == 0
    assert f.COPY_SOURCE % 2 == 0 and f.COPY_SOURCE - f.SHADOW == 0x1000
