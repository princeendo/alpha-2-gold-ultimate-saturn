"""Cammy's sprite frames from her move code (CAM-016, EXP-0049).

A frame entry in ``PL1E0.Z`` (loaded at ``0x060A2C00``) is the cell total,
a flag word (``0004``, ``0104`` or ``0204``; ignored here), a pointer
to a cell layout, then runs of two words until the runs add up to the
total: ``w`` (cell number
``w & 0x3FFF`` of ``PL1E_CHA.BIN``; bit 14 flips horizontally, bit 15
vertically, as the draw loop at ``0x06011D44`` reads them) and the run
length minus 1 (cells ``w & 0x3FFF`` onward). A layout is ``x0, y0`` and a count
word, then ``dx, count word`` pairs; a count word adds ``w >> 6`` (signed) to
y and draws ``(w & 0x3F) + 1`` cells 16 px apart; each later row starts ``dx``
from the previous row's last cell. Positions are for an unflipped sprite.
"""

import struct

LIMIT = 256  # a layout coordinate beyond this is not a real layout


def layout(data: bytes, at: int, count: int) -> list[tuple[int, int]]:
    x, y, w = struct.unpack_from(">3h", data, at)
    at += 6
    out = []
    while True:
        y += w >> 6
        for _ in range((w & 0x3F) + 1):
            out.append((x, y))
            if len(out) == count:
                return out
            x += 16
        dx, w = struct.unpack_from(">2h", data, at)
        at += 4
        x += dx - 16
        if abs(x) > LIMIT or abs(y) > LIMIT:
            raise ValueError("not a layout")


Cells = tuple[tuple[int, int], ...]  # (cell number, flip: 1 = H, 2 = V)


def frames(data: bytes, base: int, cells: int) -> list[tuple[int, Cells]]:
    """Distinct ``(layout file offset, cells)`` frame entries, found by shape."""
    found = []
    for at in range(0, len(data) - 11, 2):
        total, _word, ptr = struct.unpack_from(">HHI", data, at)
        offset = ptr - base
        if not (0 < total <= 64 and 0 <= offset < len(data) - 6):
            continue
        run_at, got = at + 8, []
        while len(got) < total and run_at + 4 <= len(data):
            w, last = struct.unpack_from(">HH", data, run_at)
            run_at += 4
            first = w & 0x3FFF
            if first + last + 1 > cells:
                break
            got += [(c, w >> 14) for c in range(first, first + last + 1)]
        if len(got) != total:
            continue
        try:
            layout(data, offset, total)
        except (ValueError, struct.error):
            continue
        if (offset, tuple(got)) not in found:
            found.append((offset, tuple(got)))
    return found
