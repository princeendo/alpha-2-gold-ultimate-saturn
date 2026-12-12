"""Per-cell beret masks for the classic overlay (CAM-017 Task 2).

usage: beret_masks.py FILES-DIR OUT-DIR

A mask is a 32-byte bitmap per CHA cell (bit i = pixel i, row-major, MSB
first, unflipped): pixels that are beret (``top_beret``) in some frame
and never another 8-C pixel in any frame. Writes ``masks.bin`` (``pack``)
and ``contact-R2.png``: every frame with the SUIT body and the masked pixels
in R2, as the game would draw them (40 frames per row block, contact.py's
layout).
"""

import sys
from importlib import import_module
from pathlib import Path

rc = import_module("research.experiments.EXP-0049.repaint_cost")
sc = import_module("research.experiments.EXP-0049.set_census")
fs = import_module("research.experiments.EXP-0049.frame_set")
mk = import_module("research.experiments.EXP-0049.mockup")
pal = import_module("research.experiments.EXP-0047.palette")
fp = import_module("research.experiments.EXP-0049.frame_parts")

NCELLS = 5920
W, H, COLS = 144, 176, 20


def top_beret(pix: dict[tuple[int, int], int]) -> set:
    """The highest 8-C component (``sc.MIN_BERET``..``MAX_BERET`` px) touching
    hair (E-F). EXP-0049's ``sc.beret`` (largest hair share) picks a collar or
    thigh stripe beside a braid in some frames (Task 6)."""
    body = {q for q, p in pix.items() if 8 <= p <= 12}
    best: tuple[int, set] | None = None
    for comp in fp.components(body):
        if not sc.MIN_BERET <= len(comp) <= sc.MAX_BERET:
            continue
        if not any(
            pix.get((x + a, y + b)) in sc.HAIR
            for x, y in comp
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))
        ):
            continue
        top = min(y for _, y in comp)
        if best is None or top < best[0]:
            best = (top, comp)
    return best[1] if best else set()


def frame_masks(cells, pos, tiles, beret=top_beret) -> dict[int, bytes]:
    """Part index -> 32-byte mask (cell space) of this frame's ``beret``
    pixels. A later part covers an earlier one, as the game draws them."""
    pix, own = {}, {}
    for k, ((cell, flip), (x, y)) in enumerate(zip(cells, pos, strict=True)):
        for i in range(256):
            b = tiles[cell][i // 2]
            p = b >> 4 if i % 2 == 0 else b & 15
            if not p:
                continue
            dx, dy = i % 16, i // 16
            dx = 15 - dx if flip & 1 else dx
            dy = 15 - dy if flip & 2 else dy
            pix[(x + dx, y + dy)] = p
            own[(x + dx, y + dy)] = (k, i)
    out: dict[int, bytearray] = {}
    for q in beret(pix):
        k, i = own[q]
        out.setdefault(k, bytearray(32))[i // 8] |= 0x80 >> (i % 8)
    return {k: bytes(v) for k, v in sorted(out.items())}


def _sets(rows, key: str) -> dict[int, set]:
    out: dict[int, set] = {}
    for row in rows:
        for cell, pix in row[key].items():
            out.setdefault(cell, set()).update(pix)
    return out


def masks(rows) -> dict[int, bytes]:
    other = _sets(rows, "other")
    out = {}
    for cell, pix in sorted(_sets(rows, "beret").items()):
        keep = pix - other.get(cell, set())
        if keep:
            bits = bytearray(32)
            for i in keep:
                bits[i // 8] |= 0x80 >> (i % 8)
            out[cell] = bytes(bits)
    return out


def conflicts(rows) -> int:
    other = _sets(rows, "other")
    return sum(1 for c, p in _sets(rows, "beret").items() if p & other.get(c, set()))


def pack(masks: dict[int, bytes], ncells: int) -> bytes:
    index = [0xFFFF] * ncells
    for n, cell in enumerate(sorted(masks)):
        index[cell] = n
    head = b"".join(v.to_bytes(2, "big") for v in index)
    return head + b"".join(masks[c] for c in sorted(masks))


def unpack(data: bytes, ncells: int) -> dict[int, bytes]:
    index = [int.from_bytes(data[2 * c : 2 * c + 2], "big") for c in range(ncells)]
    at = 2 * ncells
    return {
        c: data[at + 32 * n : at + 32 * n + 32]
        for c, n in enumerate(index)
        if n != 0xFFFF
    }


def contact(z, tiles, frames, m: dict[int, bytes], words: list[int]) -> bytes:
    rows = -(-len(frames) // COLS)
    w = W * COLS
    rgb = bytearray(w * H * rows * 3)
    for k, (offset, cells) in enumerate(frames):
        bx, by = (k % COLS) * W, (k // COLS) * H
        for (cell, flip), (x, y) in zip(
            cells, fs.layout(z, offset, len(cells)), strict=True
        ):
            mask = m.get(cell, bytes(32))
            for i in range(256):
                b = tiles[cell][i // 2]
                p = b >> 4 if i % 2 == 0 else b & 15
                if not p:
                    continue
                dx, dy = i % 16, i // 16
                dx = 15 - dx if flip & 1 else dx
                dy = 15 - dy if flip & 2 else dy
                sx, sy = 72 + x + dx, 160 + y + dy
                if not (0 <= sx < W and 0 <= sy < H):
                    continue
                red = 8 <= p <= 12 and mask[i // 8] & (0x80 >> (i % 8))
                word = mk.R2[p - 8] if red else words[p]
                at = ((by + sy) * w + bx + sx) * 3
                rgb[at : at + 3] = bytes(pal.rgb888(word))
    mcs = import_module("research.experiments.EXP-0047.palette_live").mcs
    return mcs.encode_png(w, H * rows, bytes(rgb))


def main() -> None:
    files, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    z, _cha, tiles, frames = sc.load(files)
    rows = rc.census_rows(z, tiles, frames, top_beret)
    m = masks(rows)
    (out / "masks.bin").write_bytes(pack(m, NCELLS))
    stock = list(pal.words(z[mk.BODY_OFFSET : mk.BODY_OFFSET + 32]))
    words = stock[:8] + list(mk.SUIT) + stock[13:]
    (out / "contact-R2.png").write_bytes(contact(z, tiles, frames, m, words))
    print("frames", len(frames), "masks", len(m), "conflicts", conflicts(rows))
    print("masks.bin", (out / "masks.bin").stat().st_size, "bytes")


if __name__ == "__main__":
    main()
