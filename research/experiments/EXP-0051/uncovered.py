"""Beret frame entries the overlay build does not cover (CAM-017 follow-up).

usage: uncovered.py FILES-DIR MASKS-BIN OUT-DIR

FILES-DIR holds the stock ``PL1E0.Z`` and ``PL1E_CHA.BIN``. Prints each frame
entry of ``PL1E0.Z`` that holds a masked (beret) cell but gets no overlay copy
from ``beret_hooks.grow_z``, with its flag, whether an animation record reaches
it, and the Z offsets of any other 16-bit offset or absolute long naming it.
Writes ``uncovered.png``: those frames in R2 (masked pixels red), in printed
order, 20 per row.
"""

import struct
import sys
from importlib import import_module
from pathlib import Path

bh = import_module("research.experiments.EXP-0051.beret_hooks")
bm = import_module("research.experiments.EXP-0051.beret_masks")
sc = import_module("research.experiments.EXP-0049.set_census")
mk = import_module("research.experiments.EXP-0049.mockup")
pal = import_module("research.experiments.EXP-0047.palette")

BASE = bh.Z_BASES[0]


def entries(z: bytes) -> dict:
    out, at = {}, bh.FRAMES[0]
    while at < bh.FRAMES[1]:
        out[at] = bh.parse_entry(z, at)
        at += out[at].size
    return out


def uncovered(z: bytes, masks: dict) -> list[tuple[int, object, bool]]:
    """(offset, entry, reached by a record) for beret entries without an overlay."""
    es = entries(z)
    recs = bh.find_records(z, BASE, set(es), bh.FRAMES[0], bh.RECORDS)
    reached = {bh.FRAMES[0] + struct.unpack_from(">h", z, r + 4)[0] for r in recs}
    out = []
    for at, e in es.items():
        if not any(c in masks for c, _ in e.cells):
            continue
        if at in reached and e.flag & 0xFF == 4:
            continue  # grow_z copies it
        out.append((at, e, at in reached))
    return out


def references(z: bytes, at: int) -> list[str]:
    rel = struct.pack(">h", at - bh.FRAMES[0])
    absolute = (BASE + at).to_bytes(4, "big")
    hits = [f"abs@{x:X}" for x in range(0, len(z) - 3, 2) if z[x : x + 4] == absolute]
    hits += [f"rel@{x:X}" for x in range(0, bh.FRAMES[0], 2) if z[x : x + 2] == rel]
    return hits


def main() -> None:
    files, masks_bin, out = (Path(a) for a in sys.argv[1:4])
    out.mkdir(parents=True, exist_ok=True)
    z, _cha, tiles, _frames = sc.load(files)
    masks = bm.unpack(masks_bin.read_bytes(), bm.NCELLS)
    rows = uncovered(z, masks)
    for k, (at, e, reached) in enumerate(rows):
        beret = sum(c in masks for c, _ in e.cells)
        refs = " ".join(references(z, at)[:6]) or "-"
        print(
            f"{k:2d} Z+{at:05X} flag {e.flag:04X} cells {e.total:2d} beret {beret} "
            f"record {'yes' if reached else 'no '} refs {refs}"
        )
    flags = {}
    for _at, e, reached in rows:
        key = (f"{e.flag:04X}", reached)
        flags[key] = flags.get(key, 0) + 1
    print("by (flag, reached):", dict(sorted(flags.items())))
    stock = list(pal.words(z[mk.BODY_OFFSET : mk.BODY_OFFSET + 32]))
    words = stock[:8] + list(mk.SUIT) + stock[13:]
    frames = [(e.layout - BASE, e.cells) for _at, e, _r in rows]
    (out / "uncovered.png").write_bytes(bm.contact(z, tiles, frames, masks, words))


if __name__ == "__main__":
    main()
