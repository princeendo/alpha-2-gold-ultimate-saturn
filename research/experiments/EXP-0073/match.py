"""Find each captured still in the decoded pack pictures (EXP-0073).

usage: match.py DISC-FILES-DIR [ENDING-ID ...]

Reads build/endings/stills and index.csv (EXP-0063 stills.py). For each
still:

1. Each pattern page and each sprite record is placed twice: by shape (the
   position where pixel pairs agree most often on "same index" against "same
   colour" in the still) and by colour (the position where the pack's own
   palette gives the most sampled pixels). The better result of step 3 wins.
2. The colours the still shows for each palette bank are searched for in the
   pack's palette chunk and in ENDING.Z (scene routines load palettes from
   there). Banks that follow each other in one block vote for its address.
3. The layer is drawn again with the palettes found on the disc and
   compared with the still exactly.

Writes build/endings/match.csv: the share of each still that disc data
reproduces exactly, the layers and palette blocks used, and the CRAM banks
behind the reproduced pixels. Writes each still to build/endings/rebuilt/
(only the pixels disc data gives) and unmatched/ (only the others); the rest
is magenta.
"""

import csv
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import decode

OUT = Path("build/endings")
PAIRS = 160
rng = np.random.default_rng(73)


def key(rgb: np.ndarray) -> np.ndarray:
    v = rgb.astype(np.int32)
    return v[..., 0] << 16 | v[..., 1] << 8 | v[..., 2]


def key555(words: np.ndarray) -> np.ndarray:
    """15-bit colour words as capture colour keys (each channel << 3)."""
    w = words.astype(np.int32)
    return (w & 31) << 19 | (w >> 5 & 31) << 11 | (w >> 10 & 31) << 3


def pairs(shape: tuple[int, int], pick, same) -> list[tuple[int, int, int, int, bool]]:
    """Nearby pixel pairs, half with same(a, b) true and half false."""
    want, out, tries = [PAIRS // 2, PAIRS // 2], [], 0
    while sum(want) and tries < 40 * PAIRS:
        tries += 1
        y, x = pick()
        y2 = min(shape[0] - 1, max(0, y + int(rng.integers(-6, 7))))
        x2 = min(shape[1] - 1, max(0, x + int(rng.integers(-6, 7))))
        s = bool(same(y, x, y2, x2))
        if want[s]:
            want[s] -= 1
            out.append((y, x, y2, x2, s))
    return out


def sampler(todo: np.ndarray):
    """A function that picks a random (y, x) among the true pixels of TODO."""
    ys, xs = np.nonzero(todo)

    def pick() -> tuple[int, int]:
        k = int(rng.integers(len(ys)))
        return int(ys[k]), int(xs[k])

    return pick


def place_plane(
    still: np.ndarray, plane: np.ndarray, todo: np.ndarray
) -> tuple[int, int]:
    """Wrapped scroll (x, y) of a plane that fits the still's shapes best."""
    votes = np.zeros(plane.shape, np.int32)
    for y, x, y2, x2, same in pairs(
        still.shape,
        sampler(todo),
        lambda y, x, y2, x2: still[y, x] == still[y2, x2],
    ):
        a = np.roll(plane, (-y, -x), (0, 1))
        votes += (a == np.roll(plane, (-y2, -x2), (0, 1))) == same
    oy, ox = np.unravel_index(votes.argmax(), votes.shape)
    return int(ox), int(oy)


def place_sprite(still: np.ndarray, sprite: np.ndarray) -> tuple[int, int]:
    """Position (x, y) of a record that fits the still's shapes best."""
    h, w = still.shape
    sh, sw = sprite.shape
    ys, xs = np.nonzero(sprite)
    pad = np.full((h + 2 * sh, w + 2 * sw), -1, np.int32)
    pad[sh : sh + h, sw : sw + w] = still
    votes = np.zeros((h + sh, w + sw), np.int32)

    def pick() -> tuple[int, int]:
        k = int(rng.integers(len(ys)))
        return int(ys[k]), int(xs[k])

    for y, x, y2, x2, same in pairs(
        sprite.shape,
        pick,
        lambda y, x, y2, x2: sprite[y2, x2] and sprite[y, x] == sprite[y2, x2],
    ):
        if not sprite[y2, x2]:
            continue
        a = pad[y : y + h + sh, x : x + w + sw]
        votes += (a == pad[y2 : y2 + h + sh, x2 : x2 + w + sw]) == same
    vy, vx = np.unravel_index(votes.argmax(), votes.shape)
    return int(vx) - sw, int(vy) - sh


def colour_plane(
    still: np.ndarray, plane: np.ndarray, todo: np.ndarray
) -> tuple[int, int]:
    """Wrapped scroll (x, y) where a plane of colour keys gives most samples."""
    votes = np.zeros(plane.shape, np.int32)
    pick = sampler(todo)
    for _ in range(PAIRS):
        y, x = pick()
        votes += np.roll(plane == still[y, x], (-y, -x), (0, 1))
    oy, ox = np.unravel_index(votes.argmax(), votes.shape)
    return int(ox), int(oy)


def colour_sprite(still: np.ndarray, sprite: np.ndarray) -> tuple[int, int]:
    """Position (x, y) where a record of colour keys gives most samples."""
    h, w = still.shape
    sh, sw = sprite.shape
    ys, xs = np.nonzero(sprite >= 0)
    votes = np.zeros((h + sh, w + sw), np.int32)
    for k in rng.choice(len(ys), min(PAIRS, len(ys)), replace=False):
        py, px = int(ys[k]), int(xs[k])
        votes[sh - py : sh - py + h, sw - px : sw - px + w] += still == sprite[py, px]
    vy, vx = np.unravel_index(votes.argmax(), votes.shape)
    return int(vx) - sw, int(vy) - sh


def window(sprite: np.ndarray, ox: int, oy: int, shape: tuple[int, int]) -> np.ndarray:
    """The record's indices as seen through a still at (ox, oy); 0 elsewhere."""
    h, w = shape
    view = np.zeros(shape, np.int32)
    y0, y1 = max(oy, 0), min(oy + sprite.shape[0], h)
    x0, x1 = max(ox, 0), min(ox + sprite.shape[1], w)
    if y0 < y1 and x0 < x1:
        view[y0:y1, x0:x1] = sprite[y0 - oy : y1 - oy, x0 - ox : x1 - ox]
    return view


def palettes(
    view: np.ndarray, still: np.ndarray, blobs: dict
) -> tuple[np.ndarray, str]:
    """Colour keys per CRAM index from the disc blocks that fit, and their names.

    A bank keeps the pack's own colours unless another block fits the still
    better: parts hidden behind another layer must not unseat them.
    """
    learned: dict[int, dict[int, int]] = {}
    for index in np.unique(view[view > 0]):
        values, counts = np.unique(still[view == index], return_counts=True)
        if counts.max() >= 4:
            learned.setdefault(int(index) >> 4, {})[int(index) & 15] = int(
                values[counts.argmax()]
            )
    stock = blobs["PAK"]
    table = stock.copy()
    names = ["PAK+0"]
    for bank, known in list(learned.items()):
        good = sum(stock[bank * 16 + i] == c for i, c in known.items())
        if good >= 0.8 * len(known):
            del learned[bank]
    todo = {b: known for b, known in learned.items() if len(known) >= 2}
    for _ in range(4):
        votes: Counter = Counter()
        for bank, known in todo.items():
            for name, keys in blobs.items():
                ok = np.ones(len(keys) - 16, bool)
                for i, colour in known.items():
                    ok &= keys[i : len(keys) - 16 + i] == colour
                for at in np.nonzero(ok)[0][:64]:
                    # The pack's palette is CRAM as loaded: whole banks only.
                    if name != "PAK" or at % 16 == 0:
                        votes[name, int(at) - bank * 16] += len(known)
        if not votes:
            break
        (name, base), _ = votes.most_common(1)[0]
        keys = blobs[name]
        for bank, known in list(todo.items()):
            at = base + bank * 16
            if at >= 0 and at + 16 <= len(keys):
                good = sum(keys[at + i] == c for i, c in known.items())
                if good >= 0.8 * len(known):
                    table[bank * 16 : bank * 16 + 16] = keys[at : at + 16]
                    del todo[bank]
        names.append(f"{name}+{base * 2:X}" if base >= 0 else f"{name}-{-base * 2:X}")
    return table, "/".join(names)


def check() -> None:
    plane = rng.integers(1, 200, (1024, 1024)).astype(np.int32)
    colour = rng.permutation(4096)[:0x800].astype(np.int32)
    still = colour[np.roll(plane, (-700, -1000), (0, 1))[:112, :192]]
    assert place_plane(still, plane, still >= 0) == (1000, 700)
    sprite = np.zeros((48, 64), np.int32)
    sprite[8:40, 8:56] = rng.integers(0x600, 0x6FF, (32, 48))
    still[30:62, 100:148] = colour[sprite[8:40, 8:56]] + 5000
    assert place_sprite(still, sprite) == (92, 22)
    view = window(sprite, 92, 22, still.shape)
    table, name = palettes(view, still, {"PAK": colour, "Z": colour + 5000})
    assert name == "PAK+0/Z+0" and (table[view[view > 0]] == still[view > 0]).all(), (
        name
    )


def main() -> None:
    check()
    disc = Path(sys.argv[1])
    only = {int(a, 16) for a in sys.argv[2:]}
    ending = (disc / "ENDING.Z").read_bytes()
    spans = decode.blocks(disc)
    rows = []
    loaded: dict[int, tuple] = {}
    for row in csv.DictReader((OUT / "index.csv").open()):
        fighter = int(row["ending"], 16)
        if only and fighter not in only:
            continue
        if fighter not in loaded:
            pack = decode.Pack(disc, fighter)
            start, end = spans[fighter]
            sprites = {}
            for at in decode.headers(ending, start, end):
                tiles = decode.record(ending, at)
                places = decode.placement(ending, at, len(tiles))
                sprites[at - start] = decode.draw(pack, tiles, places)[0]
            planes = {f"page{p}": pack.plane(p) for p in range(decode.PAGES)}
            planes["page0/8"] = pack.plane(0, 8)
            blobs = {
                "PAK": key555(pack.palette),
                "Z": key555(np.frombuffer(ending[: len(ending) & ~1], ">u2")),
            }
            loaded[fighter] = (planes, sprites, blobs)
        planes, sprites, blobs = loaded[fighter]
        still = key(np.asarray(Image.open(OUT / "stills" / row["file"]).convert("RGB")))
        area = still.size
        height, width = still.shape
        done = np.zeros(still.shape, bool)
        bank = np.zeros(still.shape, np.int32)  # CRAM bank behind each pixel
        used = []
        # Two sweeps: the second samples only what the first left, so a
        # layer mostly hidden behind others is still found.
        for page, plane in [*planes.items(), *planes.items()]:
            todo = ~done
            if not plane.any() or todo.sum() < 0.01 * area:
                continue
            stock = np.where(plane, blobs["PAK"][plane], -1)
            best = None
            for ox, oy in (
                place_plane(still, plane, todo),
                colour_plane(still, stock, todo),
            ):
                view = np.roll(plane, (-oy, -ox), (0, 1))[:height, :width]
                table, name = palettes(view, still, blobs)
                hit = (view > 0) & (table[view] == still)
                if best is None or (hit & todo).sum() > (best[0] & todo).sum():
                    best = (hit, ox, oy, name)
            hit, ox, oy, name = best
            if (hit & todo).sum() >= 0.01 * area:
                bank[hit & todo] = view[hit & todo] >> 4
                done |= hit
                used.append(f"{page}@{ox},{oy}[{name}]:{100 * hit.sum() // area}%")
        from_pages = done.sum()
        for offset, sprite in sprites.items():
            if not sprite.any():
                continue
            stock = np.where(sprite, blobs["PAK"][sprite], -1)
            best = None
            for ox, oy in (place_sprite(still, sprite), colour_sprite(still, stock)):
                view = window(sprite, ox, oy, still.shape)
                table, name = palettes(view, still, blobs)
                hit = (view > 0) & (table[view] == still)
                if best is None or hit.sum() > best[0].sum():
                    best = (hit, ox, oy, name, (view > 0).sum())
            hit, ox, oy, name, seen = best
            shades = len(np.unique(still[hit]))
            if hit.sum() >= 48 and hit.sum() >= 0.5 * seen and shades >= 3:
                gain = (hit & ~done).sum()
                bank[hit & ~done] = view[hit & ~done] >> 4
                done |= hit
                used.append(f"{offset:04X}@{ox},{oy}[{name}]:{hit.sum()}+{gain}")
        share = round(100 * done.sum() / area, 1)
        shot = np.asarray(Image.open(OUT / "stills" / row["file"]).convert("RGB"))
        for folder, mask in (("unmatched", done), ("rebuilt", ~done)):
            picture = shot.copy()
            picture[mask] = (255, 0, 255)
            (OUT / folder).mkdir(exist_ok=True)
            Image.fromarray(picture).save(OUT / folder / row["file"])
        banks = np.unique(bank[done])
        rows.append(
            [
                row["file"],
                share,
                round(100 * from_pages / area, 1),
                len(used),
                len(banks),
                int((banks < decode.SPRITE_BANK).sum()),
                int((banks >= decode.SPRITE_BANK).sum()),
                " ".join(used),
            ]
        )
        print(*rows[-1], flush=True)
    with (OUT / "match.csv").open("w", newline="") as stream:
        sheet = csv.writer(stream)
        sheet.writerow(
            [
                "file",
                "explained_pct",
                "pages_pct",
                "layers",
                "banks",
                "page_banks",
                "sprite_banks",
                "sources",
            ]
        )
        sheet.writerows(rows)
    shares = [r[1] for r in rows]
    print(len(rows), "stills; explained median", np.median(shares), "min", min(shares))
    print("at 99% or more:", sum(s >= 99 for s in shares))
    print("at 90% or more:", sum(s >= 90 for s in shares))
    for label, col in (
        ("layers", 3),
        ("banks", 4),
        ("page banks", 5),
        ("sprite banks", 6),
    ):
        values = [r[col] for r in rows if r[1] >= 99]
        print(
            label,
            "in stills at 99%+: min",
            min(values),
            "median",
            np.median(values),
            "max",
            max(values),
        )


if __name__ == "__main__":
    main()
