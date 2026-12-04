"""Synthetic checks for the EXP-0025 victory layout and quote encoders."""

import struct
from importlib import import_module

import pytest

build = import_module("research.experiments.EXP-0025.build_arcade")


Cell = tuple[int, int, int, bytes]


def decode(
    record: bytes,
) -> tuple[int, list[tuple[int, int]], list[tuple[int, int]]]:
    """Expand a stock portrait layout into cell order and screen positions."""
    count, _, rows_pointer = struct.unpack_from(">HHI", record)
    offset, order = 8, list[tuple[int, int]]()
    while offset < rows_pointer - build.DATA:
        first, palette, extra = struct.unpack_from(">HHH", record, offset)
        order += [(first + i, palette) for i in range(extra + 1)]
        offset += 6
    x0, y0, extra = struct.unpack_from(">hhH", record, offset)
    offset += 6
    x, y = build.ORIGIN[0] + x0, build.ORIGIN[1] + y0
    positions = [(x + 16 * i, y) for i in range(extra + 1)]
    while offset < len(record):
        dx, step, extra = struct.unpack_from(">hBB", record, offset)
        offset += 4
        x, y = positions[-1][0] + dx, y + 4 * step
        positions += [(x + 16 * i, y) for i in range(extra + 1)]
    return count, order, positions


def cells(rows: list[tuple[int, list[int], list[int]]]) -> list[Cell]:
    out: list[Cell] = []
    for y, xs, palettes in rows:
        out += [(x, y, p, bytes(128)) for x, p in zip(xs, palettes, strict=True)]
    return out


def test_layout_round_trips_positions_and_palettes() -> None:
    synthetic = cells(
        [
            (17, [79, 95], [3, 3]),
            (33, [47, 63, 79, 95], [3, 4, 4, 2]),
            (49, [31, 47], [2, 2]),
        ]
    )
    count, order, positions = decode(build.layout_record(synthetic))
    assert count == 8
    assert order == [(i + 1, c[2]) for i, c in enumerate(synthetic)]
    assert positions == [(c[0], c[1]) for c in synthetic]


def test_layout_rejects_gaps_and_skipped_rows() -> None:
    with pytest.raises(ValueError, match="gap"):
        build.layout_record(cells([(17, [79, 111], [2, 2])]))
    with pytest.raises(ValueError, match="consecutive"):
        build.layout_record(cells([(17, [79], [2]), (49, [79], [2])]))


def test_quote_lines_are_centred_like_stock_lines() -> None:
    assert build.centred("Leave my sight.") == b" " * 12 + b"Leave my sight.\0"
    assert len(build.centred("I have Shadaloo on my side!")) == 6 + 27 + 1
    with pytest.raises(ValueError):
        build.centred("x" * 31)
