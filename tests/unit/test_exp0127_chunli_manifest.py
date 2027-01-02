"""Synthetic checks of Linn's frame map and the Option A2 art (EXP-0127)."""

import csv
import struct
from importlib import import_module

import pytest

from tools.linn_addon import pictures

m = import_module("research.experiments.EXP-0127.chunli_manifest")


def test_scale_and_outline() -> None:
    rows = pictures.scale([[5] * 8 for _ in range(8)])
    assert (len(rows), len(rows[0])) == (9, 9)
    out = pictures.outline([[5]])
    assert out == [[0, 1, 0], [1, 5, 1], [0, 1, 0]]


def test_edits_move_the_corner_with_the_picture() -> None:
    rows = [[2, 3], [4, 5], [6, 7]]
    assert pictures.edit(-1, -3, rows, "h") == (-1, -3, [[3, 2], [5, 4], [7, 6]])
    assert pictures.edit(0, -3, rows, "v")[2] == [[6, 7], [4, 5], [2, 3]]
    assert pictures.edit(0, -3, rows, "r")[2] == [[6, 4, 2], [7, 5, 3]]
    x, y, bent = pictures.edit(0, -3, rows, "s1")
    assert (x, y, bent) == (0, -2, [[2, 3], [4, 5]])  # the feet stay at 0
    with pytest.raises(ValueError):
        pictures.edit(0, 0, rows, "z")


def test_cells_rebuild_the_picture_with_the_fewest_tiles() -> None:
    rows = [[0] * 20 for _ in range(20)]
    for y in range(3, 19):
        for x in range(2, 18):
            rows[y][x] = 1 + (x + y) % 15
    cells = pictures.cells(-10, -20, rows)
    assert [(x, y) for x, y, _ in cells] == [(-8, -17)]
    tile = cells[0][2]
    assert tile[0] >> 4 == rows[3][2] and tile[127] & 15 == rows[18][17]
    assert pictures.cells(0, 0, [[0]]) == []


def test_the_manifest_covers_each_frame_once() -> None:
    new = m.mapping()
    with (m.HERE / "manifest.tsv").open() as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    assert [int(r["stock_entry"], 16) for r in rows] == sorted(new)
    assert len(rows) == 327
    for r in rows:
        frame, ops = new[int(r["stock_entry"], 16)]
        assert (r["kind"], r["edit"]) == (m.kind(frame, ops), ops)
    with pytest.raises(ValueError):
        m.mapping("EB44=1\nEB44=2")


def test_animations_follow_the_pointer_tables(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(m, "TABLES", ((0, "basic"), (8, "end")))
    monkeypatch.setattr(m, "FRAME_BASE", 0x40)
    z = bytearray(0x60)
    struct.pack_into(">2I", z, 0, m.BASE + 0x10, m.BASE + 0x10)
    struct.pack_into(">HHh", z, 0x10, 4, 0, 0)
    struct.pack_into(">HHh", z, 0x1C, 0xFFF, 0x8000, 8)
    assert m.animations(bytes(z), {0x40, 0x48}) == {
        0x10: (["basic00", "basic01"], [0x40, 0x48])
    }
    with pytest.raises(ValueError):
        m.animations(bytes(z), {0x40})


def test_a_thin_edge_adds_no_pixel_and_leaves_white() -> None:
    out = pictures.thin([[5, 5, 5], [5, 5, 5], [2, 5, 9]])
    assert out == [[0] * 5, [0, 7, 7, 7, 0], [0, 7, 5, 7, 0], [0, 2, 7, 11, 0], [0] * 5]


def test_her_breath_takes_out_rows_that_show_twice() -> None:
    top = -90
    rows = [[y // 9, 5] for y in range(-top)]
    for at in (pictures.BELLY, pictures.HIP):
        rows[at - top] = rows[at - top - 1][:]
    for phase in (1, 2):
        _, y0, out = pictures.breathe(0, top, rows, phase)
        assert (y0, y0 + len(out)) == (top + phase, 0)  # the feet stay
        assert out[-5:] == rows[-5:]
    rows[pictures.BELLY - top] = [1, 1]
    with pytest.raises(ValueError):
        pictures.breathe(0, top, rows, 1)
