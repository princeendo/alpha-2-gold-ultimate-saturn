"""Synthetic checks for the EXP-0049 frame-set walker (CAM-016)."""

import struct
from importlib import import_module

fs = import_module("research.experiments.EXP-0049.frame_set")

# The idle layout at 0x060B0888 (PL1E0.Z), as observed: 23 cells.
IDLE = struct.pack(
    ">15h",
    -24,
    -95,
    2,
    -32,
    0x402,
    -48,
    0x403,
    -32,
    0x403,
    -64,
    0x404,
    -64,
    0x401,
    32,
    1,
)


def test_layout_positions_match_the_live_idle_frame() -> None:
    got = fs.layout(IDLE, 0, 23)
    rows: dict[int, list[int]] = {}
    for x, y in got:
        rows.setdefault(y, []).append(x)
    assert sorted(rows) == [-95, -79, -63, -47, -31, -15]
    assert rows[-95] == [-24, -8, 8]
    assert rows[-63] == [-40, -24, -8, 8]
    assert rows[-15] == [-40, -24, 8, 24]  # gap at -8: the (32, 1) entry
    assert len(got) == 23


def test_frames_reads_runs_with_flips() -> None:
    base = 0x060A2C00
    data = bytearray(0x200)
    data[0x100 : 0x100 + len(IDLE)] = IDLE
    # total 23: cells 65-84 (20), cell 0x121 H-flipped (1), cells 9-10 (2).
    entry = struct.pack(">HHI6H", 23, 4, base + 0x100, 65, 19, 0x4121, 0, 9, 1)
    data[0x20 : 0x20 + len(entry)] = entry
    data[0x60 : 0x60 + len(entry)] = entry  # a repeat is one frame
    bad = struct.pack(">HHI2H", 23, 4, base + 0x100, 9000, 22)  # cell out of range
    data[0xA0 : 0xA0 + len(bad)] = bad
    cells = (*((c, 0) for c in range(65, 85)), (0x121, 1), (9, 0), (10, 0))
    assert fs.frames(bytes(data), base, cells=5920) == [(0x100, cells)]
