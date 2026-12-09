"""Synthetic checks for the EXP-0051 beret masks (CAM-017 Task 2)."""

from importlib import import_module

bm = import_module("research.experiments.EXP-0051.beret_masks")


def test_mask_keeps_beret_pixels_and_drops_conflicts() -> None:
    rows = [
        {"frame": 0, "beret": {7: {0, 1, 255}}, "other": {}},
        {"frame": 1, "beret": {}, "other": {7: {1}}},
    ]
    m = bm.masks(rows)[7]
    assert len(m) == 32 and m[0] == 0b1000_0000 and m[31] == 0b0000_0001


def test_pack_indexes_cells_and_appends_masks() -> None:
    data = bm.pack({2: bytes([0xFF]) + bytes(31)}, ncells=4)
    assert data[:8] == bytes.fromhex("FFFFFFFF0000FFFF")
    assert data[8:40] == bytes([0xFF]) + bytes(31)


def test_conflicts_counts_cells_with_beret_and_other_on_one_pixel() -> None:
    rows = [
        {"frame": 0, "beret": {3: {5}}, "other": {}},
        {"frame": 1, "beret": {}, "other": {3: {5}}},
    ]
    assert bm.conflicts(rows) == 1


def test_unpack_inverts_pack() -> None:
    m = {1: bytes([1]) * 32, 3: bytes([2]) * 32}
    assert bm.unpack(bm.pack(m, ncells=5), ncells=5) == m
