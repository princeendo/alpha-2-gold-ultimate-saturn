"""Price the red-beret options for classic Cammy (CAM-016 Task 2, branch B).

usage: repaint_cost.py FILES-DIR

A census row is ``{"frame", "beret": {cell: pixels}, "other": {cell:
pixels}}``, with pixels as indices 0-255 in the cell's own (unflipped)
16x16 space; "other" is non-beret 8-C. Options:

- ``copy-to-D``: classic-only copies of the beret cells with beret pixels
  repainted to index D (the gauntlets' red, one shade), appended to the CHA
  and reached through a second cell-offset table that a classic-only hook in
  the cell decoder (``0x06013B4A``) selects. Alpha keeps the stock cells.
- ``repaint-in-place``: the same pixels repainted in the stock cells. No
  hook, but Alpha Cammy's beret turns red too (breaks the plan's constraint),
  and since most cells copy bytes from earlier cells, the whole CHA must be
  re-encoded and the offset table rewritten.
- ``second-sprite``: a beret-only part drawn over each frame with its own
  colour word into a bank with red in 8-C (needs a free CRAM bank and a
  draw-loop hook, ``0x06011D44``).

``conflicts`` counts cells with a pixel that is beret in one frame and other
8-C in another: a copy must then be per use, not per cell.
"""

import sys
from importlib import import_module
from pathlib import Path


def costs(rows: list[dict], cell_bytes: dict[int, int], reencode_delta: int) -> dict:
    """``cell_bytes``: self-contained re-encoded size of each repainted copy;
    ``reencode_delta``: CHA growth when every cell is re-encoded (in place)."""
    beret, other = {}, {}
    for row in rows:
        for cell, pix in row["beret"].items():
            beret.setdefault(cell, set()).update(pix)
        for cell, pix in row["other"].items():
            other.setdefault(cell, set()).update(pix)
    frames = sum(bool(row["beret"]) for row in rows)
    shared = {
        "frames": frames,
        "cells": len(beret),
        "pixels": sum(len(p) for p in beret.values()),
        "conflicts": sum(bool(p & other.get(c, set())) for c, p in beret.items()),
    }
    art = sum(cell_bytes[c] for c in beret)
    return {
        "copy-to-D": {
            **shared,
            "disc_bytes": art + 5 * len(beret),  # sparse remap: cell (2) + offset (3)
            "changes_alpha": False,
            "needs_free_bank": False,
            "hook": "classic-only cell-table switch in the decoder 0x06013B4A",
        },
        "repaint-in-place": {
            **shared,
            "disc_bytes": reencode_delta,
            "changes_alpha": True,
            "needs_free_bank": False,
            "hook": "none; the whole CHA re-encoded and its offset table rewritten",
        },
        "second-sprite": {
            **shared,
            "disc_bytes": art + 12 * frames,
            "changes_alpha": False,
            "needs_free_bank": True,
            "hook": "extra part per frame in the draw loop 0x06011D44, classic only",
        },
    }


def census_rows(z, tiles, frames, beret=None) -> list[dict]:
    sc = import_module("research.experiments.EXP-0049.set_census")
    beret = beret or sc.beret
    fs = import_module("research.experiments.EXP-0049.frame_set")
    rows = []
    for n, frame in enumerate(frames):
        offset, cells = frame
        pix, local = {}, {}
        for (cell, flip), (x, y) in zip(
            cells, fs.layout(z, offset, len(cells)), strict=True
        ):
            for i in range(256):
                b = tiles[cell][i // 2]
                p = b >> 4 if i % 2 == 0 else b & 15
                if not p:
                    continue
                dx, dy = i % 16, i // 16
                dx = 15 - dx if flip & 1 else dx
                dy = 15 - dy if flip & 2 else dy
                pix[(x + dx, y + dy)] = p
                local[(x + dx, y + dy)] = (cell, i)
        top = beret(pix)
        row = {"frame": n, "beret": {}, "other": {}}
        for q, p in pix.items():
            if 8 <= p <= 12:
                cell, i = local[q]
                row["beret" if q in top else "other"].setdefault(cell, set()).add(i)
        rows.append(row)
    return rows


def main() -> None:
    sc = import_module("research.experiments.EXP-0049.set_census")
    cc = import_module("research.experiments.EXP-0049.cha_codec")
    files = Path(sys.argv[1])
    z, cha, tiles, frames = sc.load(files)
    rows = census_rows(z, tiles, frames)
    beret = {}
    for row in rows:
        for cell, pix in row["beret"].items():
            beret.setdefault(cell, set()).update(pix)
    cell_bytes = {}
    for cell, pix in beret.items():  # repaint beret pixels to D, re-encode
        t = bytearray(tiles[cell])
        for i in pix:
            t[i // 2] = (
                (t[i // 2] & 0x0F | 0xD0) if i % 2 == 0 else (t[i // 2] & 0xF0 | 0xD)
            )
        cell_bytes[cell] = len(cc.encode_cell(bytes(t)))
    whole = sum(len(cc.encode_cell(t)) for t in tiles)
    print(f"stock CHA {len(cha)} self-contained re-encode of all cells {whole}")
    for name, option in costs(rows, cell_bytes, whole - len(cha)).items():
        print(name, " ".join(f"{k}={v}" for k, v in option.items()))


if __name__ == "__main__":
    main()
