"""Synthetic checks for the EXP-0049 repaint price list (CAM-016, branch B)."""

from importlib import import_module

rc = import_module("research.experiments.EXP-0049.repaint_cost")

# Two frames. Cell 5 is beret in both (pixels 0-2 then 1-3: union 0-3);
# cell 6 is beret in frame 0 (pixel 10) and leotard in frame 1 (pixel 10):
# a conflict. Cell 7 is leotard only. Frame 2 has no beret.
ROWS = [
    {"frame": 0, "beret": {5: {0, 1, 2}, 6: {10}}, "other": {7: {4}}},
    {"frame": 1, "beret": {5: {1, 2, 3}}, "other": {6: {10}, 7: {4}}},
    {"frame": 2, "beret": {}, "other": {7: {4}}},
]
CELL_BYTES = {5: 40, 6: 70, 7: 99}


def test_shared_counts() -> None:
    got = rc.costs(ROWS, CELL_BYTES, reencode_delta=0)
    for option in got.values():
        assert option["frames"] == 2
        assert option["cells"] == 2
        assert option["pixels"] == 5  # 4 in cell 5, 1 in cell 6
        assert option["conflicts"] == 1  # cell 6


def test_disc_bytes_per_option() -> None:
    got = rc.costs(ROWS, CELL_BYTES, reencode_delta=1234)
    assert got["copy-to-D"]["disc_bytes"] == 40 + 70 + 5 * 2  # sparse remap
    assert got["repaint-in-place"]["disc_bytes"] == 1234
    assert got["second-sprite"]["disc_bytes"] == 40 + 70 + 12 * 2
    assert got["repaint-in-place"]["changes_alpha"] is True
    assert got["copy-to-D"]["changes_alpha"] is False
    assert got["second-sprite"]["needs_free_bank"] is True


mk = import_module("research.experiments.EXP-0049.mockup")


def test_r1_is_a_red_ramp_darkening_from_8_to_c() -> None:
    levels = [(w & 31, w >> 5 & 31, w >> 10 & 31) for w in mk.R1]
    assert all(w & 0x8000 for w in mk.R1)
    assert all(r > g >= b for r, g, b in levels)
    assert [r for r, _, _ in levels] == sorted((r for r, _, _ in levels), reverse=True)


def test_recolour_maps_beret_pixels_only() -> None:
    pix = {(0, 0): 8, (1, 0): 9, (2, 0): 3}
    beret = {(0, 0)}
    assert mk.recolour(pix, beret, "flat-D") == {(0, 0): 13, (1, 0): 9, (2, 0): 3}
    assert mk.recolour(pix, beret, "ramp") == {(0, 0): 16, (1, 0): 9, (2, 0): 3}


def test_cps_word_to_rgb555_levels() -> None:
    assert mk.cps_levels(0x0F52) == (31, 10, 4)
    assert mk.cps_levels(0x0000) == (0, 0, 0)


def test_r2_starts_at_the_classic_beret_red_and_darkens() -> None:
    levels = [(w & 31, w >> 5 & 31, w >> 10 & 31) for w in mk.R2]
    assert levels[0] == (31, 0, 0)  # CPS 0F00, the classic palette's beret
    assert all(w & 0x8000 for w in mk.R2)
    assert [r for r, _, _ in levels] == sorted((r for r, _, _ in levels), reverse=True)


def test_classic_suit_is_the_arcade_greens_brightest_first() -> None:
    levels = [(w & 31, w >> 5 & 31, w >> 10 & 31) for w in mk.SUIT]
    assert levels[0] == mk.cps_levels(0x0AC8) == (21, 25, 17)
    assert levels[4] == mk.cps_levels(0x0440) == (8, 8, 0)
    assert all(w & 0x8000 for w in mk.SUIT)
