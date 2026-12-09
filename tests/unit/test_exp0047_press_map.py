"""Synthetic checks for CAM-014 press_map.py (EXP-0047)."""

from importlib import import_module

pm = import_module("research.experiments.EXP-0047.press_map")

BASE = 0x06066000
CAMMY_TABLE = 0x06082978


def synthetic_select() -> bytes:
    """Zeros with byte 17 of Cammy's six grids set to 0A 18 1E 0A 18 1E."""
    data = bytearray(CAMMY_TABLE - BASE + 6 * 20)
    for grid, value in enumerate((0x0A, 0x18, 0x1E, 0x0A, 0x18, 0x1E)):
        data[CAMMY_TABLE - BASE + 20 * grid + 17] = value
    return bytes(data)


def test_cell_cycle_bison_cammy_table() -> None:
    data = synthetic_select()
    assert pm.cell_cycle(data, CAMMY_TABLE, 17) == [0x0A, 0x18, 0x1E, 0x0A, 0x18, 0x1E]


def test_grids_are_six_by_twenty() -> None:
    grids = pm.grids(synthetic_select(), CAMMY_TABLE)
    assert len(grids) == 6
    assert all(len(g) == 20 for g in grids)
    assert grids[2][17] == 0x1E
    assert grids[0][16] == 0


cd = import_module("research.experiments.EXP-0047.carry_diff")


def test_carry_pairs_finds_matching_bytes() -> None:
    a = bytes([0, 2, 2, 0x28, 9])
    b = bytes([0, 5, 2, 0x64, 9])
    assert cd.pairs(a, b, ((2, 5), (0x28, 0x64))) == [(1, 2, 5), (3, 0x28, 0x64)]
