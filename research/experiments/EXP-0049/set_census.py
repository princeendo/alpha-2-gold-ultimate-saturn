"""Validate the frame-set walker on live dumps, then census the whole set.

usage: set_census.py FILES-DIR DUMP-GLOB...

FILES-DIR holds the built image's files (``PL1E0.Z``, ``PL1E_CHA.BIN``).
Each ``*.vdp1`` dump (``parts_leg.py``) must equal one walked frame: the same
cells, positions relative to the first cell, and per-cell flips (facing XOR
the run's flip). Then, for every frame: cells, body (8-C) pixels, and the
beret candidate (``beret``: the 8-C component with the largest share of
pixels next to hair index E or F).
"""

import glob
import hashlib
import sys
from importlib import import_module
from pathlib import Path

cc = import_module("research.experiments.EXP-0049.cha_codec")
fs = import_module("research.experiments.EXP-0049.frame_set")
fp = import_module("research.experiments.EXP-0049.frame_parts")
pl = import_module("research.experiments.EXP-0049.parts_leg")

BASE, CELLS = 0x060A2C00, 5920
MIN_BERET = 8
MAX_BERET = 150
HAIR = (0xE, 0xF)


def load(files: Path):
    return from_bytes(
        (files / "PL1E0.Z").read_bytes(), (files / "PL1E_CHA.BIN").read_bytes()
    )


def from_bytes(z: bytes, cha: bytes):
    offsets = cc.cell_offsets(z[cc.TABLE_OFFSET :], CELLS)
    tiles = [cc.decode_cell(cha, o) for o in offsets]
    return z, cha, tiles, fs.frames(z, BASE, CELLS)


def nibbles(tile: bytes, flip: int) -> list[list[int]]:
    rows = [
        [b >> s & 15 for b in tile[r * 8 : r * 8 + 8] for s in (4, 0)]
        for r in range(16)
    ]
    rows = [r[::-1] for r in rows] if flip & 1 else rows
    return rows[::-1] if flip & 2 else rows


def frame_pixels(z, tiles, frame) -> tuple[dict, dict]:
    """Pixel -> index, and pixel -> cell number that draws it (later wins)."""
    offset, cells = frame
    pix, owner = {}, {}
    for (cell, flip), (x, y) in zip(
        cells, fs.layout(z, offset, len(cells)), strict=True
    ):
        for dy, row in enumerate(nibbles(tiles[cell], flip)):
            for dx, p in enumerate(row):
                if p:
                    pix[(x + dx, y + dy)] = p
                    owner[(x + dx, y + dy)] = cell
    return pix, owner


def beret(pix: dict[tuple[int, int], int]) -> set:
    """The 8-C component (MIN_BERET..MAX_BERET px) with the largest share of
    pixels next to hair (E-F); empty if none touches hair."""
    body = {q for q, p in pix.items() if 8 <= p <= 12}
    best, score = set(), 0.0
    for comp in fp.components(body):
        if not MIN_BERET <= len(comp) <= MAX_BERET:
            continue
        near = sum(
            any(
                pix.get((x + a, y + b)) in HAIR
                for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))
            )
            for x, y in comp
        )
        if near / len(comp) > score:
            best, score = comp, near / len(comp)
    return best


def validate(z, tiles, frames, dumps: list[Path]) -> int:
    index = {}
    for i, t in enumerate(tiles):
        index.setdefault(t, []).append(i)
    ok = 0
    for d in dumps:
        v = d.read_bytes()
        parts, flips, _ = pl.body_parts(v)
        live = [
            (v[p[3] : p[3] + 128], p[6][0], p[6][1], f)
            for p, f in zip(parts, flips, strict=True)
        ]
        hit = None
        for frame in frames:
            offset, cells = frame
            if len(cells) != len(live):
                continue
            lay = fs.layout(z, offset, len(cells))
            facing = live[0][3] ^ cells[0][1]
            x0, y0 = lay[0]
            if all(
                tiles[c] == t
                and f == facing ^ cf
                and (x - live[0][1]) == ((x0 - lx) if facing & 1 else (lx - x0))
                and y - live[0][2] == ly - y0
                for (c, cf), (lx, ly), (t, x, y, f) in zip(
                    cells, lay, live, strict=True
                )
            ):
                hit = frame
                break
        ok += hit is not None
        print(
            f"dump {d.parent.name}/{d.name}: "
            f"{'frame ' + hex(hit[0]) if hit else 'NO MATCH'}"
        )
    return ok


def main() -> None:
    files = Path(sys.argv[1])
    dumps = sorted(Path(p) for g in sys.argv[2:] for p in glob.glob(g))
    z, cha, tiles, frames = load(files)
    print(
        f"PL1E0.Z {hashlib.sha256(z).hexdigest()} "
        f"PL1E_CHA.BIN {hashlib.sha256(cha).hexdigest()}"
    )
    used = {c for _, cells in frames for c, _ in cells}
    print(
        f"frames {len(frames)} layouts {len({o for o, _ in frames})} "
        f"cells used {len(used)} of {CELLS}"
    )
    ok = validate(z, tiles, frames, dumps)
    print(f"dumps matched {ok} of {len(dumps)}")
    census(z, tiles, frames)


def census(z, tiles, frames) -> None:
    role = {}  # cell -> set of roles it plays: "beret", "body" (other 8-C)
    with_beret = beret_px = 0
    for n, frame in enumerate(frames):
        pix, owner = frame_pixels(z, tiles, frame)
        top = beret(pix)
        body = [q for q, p in pix.items() if 8 <= p <= 12 and q not in top]
        bcells = {owner[q] for q in top}
        mixed = {owner[q] for q in body} & bcells
        for c in bcells:
            role.setdefault(c, set()).add("beret")
        for q in body:
            role.setdefault(owner[q], set()).add("body")
        with_beret += bool(top)
        beret_px += len(top)
        print(
            f"frame {n} layout {frame[0]:05X} cells {len(frame[1])} "
            f"body {len(body) + len(top)}"
            f" beret {len(top)} beret-cells {sorted(bcells)} mixed {sorted(mixed)}"
        )
    bc = {c for c, r in role.items() if "beret" in r}
    shared = {c for c in bc if "body" in role[c]}
    print(
        f"total frames {len(frames)} with beret {with_beret} beret pixels {beret_px}"
        f" beret cells {len(bc)} of which also draw other 8-C pixels {len(shared)}"
    )


if __name__ == "__main__":
    main()
