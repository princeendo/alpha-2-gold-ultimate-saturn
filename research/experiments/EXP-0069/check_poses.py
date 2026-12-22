"""Check the pose overlays in built files (EXP-0069).

usage: check_poses.py STOCK-FILES CONTROL-FILES IMAGE-FILES SHEET.png

For both PL1E Z files and every animation record: the image's frame must draw
the same pixels as the stock one (an overlay repeats its part's pixels, so
Cammy without the classic mark is unchanged), and a record whose control frame
has an overlay must keep the same red pixels, except the ``CORRECTED`` frames.
Against the control, only the records' frame offsets and the cell table's
address may change before the table. Prints the records and frames that gain an
overlay, and draws those and the corrected ones with the overlay in red. Exits 1
if, in either file, there is a difference, a ``CORRECTED`` frame did not change,
or a record's frame has no overlay and is not in ``BARE``.
"""

import struct
import sys
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
bh = import_module("research.experiments.EXP-0051.beret_hooks")
mk = import_module("research.experiments.EXP-0049.mockup")
pal = import_module("research.experiments.EXP-0047.palette")
W, H, COLS, SCALE = 180, 125, 8, 2
# EXP-0051 overlays on a sleeve or the suit, or on a part of the beret.
CORRECTED = {0xC0CC, 0xC310, 0xC344, 0xCA04, 0xCABC, 0xCAD0, 0xCB10, 0xCB28}
CORRECTED |= {0xBE2C, 0xC31C, 0xC62C, 0xCC0C, 0xCE8C, 0xCEE4, 0xD180, 0xD4D0}
# Every frame without a beret in view: the coat's hood, then a hidden beret.
BARE = {0xBD14, 0xBD28, 0xBD44, 0xBD60, 0xBD80}
BARE |= {0xC590, 0xC8F8, 0xCAD0, 0xCB28, 0xD18C, 0xD1A0, 0xD234, 0xD26C}


class Files:
    """One build's Cammy frames, read the way the game does: through the cell
    table named by the descriptor."""

    def __init__(self, folder: Path, name: str, base: int):
        self.z, self.base = (folder / name).read_bytes(), base
        self.cha = (folder / "PL1E_CHA.BIN").read_bytes()
        at = struct.unpack_from(">I", self.z, bh.DESCRIPTOR)[0] - base
        count = (len(self.z) - at) // 3
        self.offsets = [
            int.from_bytes(self.z[at + 3 * k : at + 3 * k + 3], "big")
            for k in range(count)
        ]
        self.tiles: dict[int, bytes] = {}

    def tile(self, cell: int) -> bytes:
        if cell not in self.tiles:
            self.tiles[cell] = bh.cc.decode_cell(self.cha, self.offsets[cell])
        return self.tiles[cell]

    def frame(self, record: int) -> tuple[int, dict, set]:
        """(entry, {pixel: colour}, visible overlay pixels) of a record's frame."""
        at = bh.FRAMES[0] + struct.unpack_from(">h", self.z, record + 4)[0]
        entry = bh.parse_entry(self.z, at)
        spots = bh.fs.layout(self.z, entry.layout - self.base, entry.total)
        pixels, red = {}, set()
        for (cell, flip), (x, y) in zip(entry.cells, spots, strict=True):
            tile = self.tile(cell)
            for i in range(256):
                colour = tile[i // 2] >> 4 if i % 2 == 0 else tile[i // 2] & 15
                if colour:
                    dx = 15 - i % 16 if flip & 1 else i % 16
                    dy = 15 - i // 16 if flip & 2 else i // 16
                    pixels[x + dx, y + dy] = colour
                    if cell >= bh.FIRST_NEW:
                        red.add((x + dx, y + dy))
                    else:
                        red.discard((x + dx, y + dy))
        return at, pixels, red


def sheet(frames: dict[int, tuple[dict, set]], words, path: Path) -> None:
    from PIL import Image, ImageDraw  # not in the test environment

    rows = -(-len(frames) // COLS)
    image = Image.new("RGB", (COLS * W * SCALE, rows * H * SCALE), (90, 60, 90))
    draw = ImageDraw.Draw(image)
    for n, (entry, (pixels, red)) in enumerate(sorted(frames.items())):
        left, top = n % COLS * W * SCALE, n // COLS * H * SCALE
        x0, y0 = min(x for x, _ in pixels), min(y for _, y in pixels) - 8
        for (x, y), colour in pixels.items():
            px, py = left + (x - x0) * SCALE, top + (y - y0) * SCALE
            word = mk.R2[colour - 8] if (x, y) in red else words[colour]
            box = (px, py, px + SCALE - 1, py + SCALE - 1)
            draw.rectangle(box, fill=tuple(pal.rgb888(word)))
        draw.text((left + 2, top), f"{entry:04X} {len(red)}", fill="white")
    image.save(path)


def main() -> None:
    stock, control, image = (Path(p) for p in sys.argv[1:4])
    bad, gained, corrected = 0, {}, {}
    for name, base in zip(("PL1E0.Z", "PL1E1.Z"), bh.Z_BASES, strict=True):
        old, was, new = (Files(p, name, base) for p in (stock, control, image))
        entries = bh.parse_entries(old.z)
        records = bh.find_records(
            old.z, base, set(entries), bh.FRAMES[0], bh.RECORDS, bh.POSES_LIMIT
        )
        added, fixed, bare = [], set(), set()
        for record in records:
            entry, pixels, _ = old.frame(record)
            _, _, red_was = was.frame(record)
            _, new_pixels, red = new.frame(record)
            problems = []
            if new_pixels != pixels:
                problems.append("pixels differ from stock")
            if red_was and red != red_was and entry in CORRECTED:
                corrected[entry] = (new_pixels, red)
                fixed.add(entry)
            elif red_was and red != red_was:
                problems.append("overlay differs from the control")
            if not all(8 <= pixels.get(q, 0) <= 12 for q in red):
                problems.append("overlay outside colours 8-C")
            if problems:
                bad += 1
                print(f"{name} record {record:04X} entry {entry:04X}: {problems}")
            if not red:
                bare.add(entry)
            if red and not red_was:
                added.append(record)
                gained[entry] = (new_pixels, red)
        # Everything before the cell table except the records' frame offsets.
        at = {r + 4 + k for r in records for k in (0, 1)}
        at |= set(range(bh.DESCRIPTOR, bh.DESCRIPTOR + 4))
        other = [
            k for k in range(bh.cc.TABLE_OFFSET) if was.z[k] != new.z[k] and k not in at
        ]
        bad += len(other)
        for what, seen, want in (
            ("without an overlay", bare, BARE),
            ("corrected", fixed, CORRECTED),
        ):
            if seen != want:
                bad += 1
                wrong = " ".join(f"{a:04X}" for a in sorted(seen ^ want))
                print(f"{name}: frames {what} differ from the list: {wrong}")
        poses = [r for r in added if 0x6A98 <= r <= 0x6E04]
        print(
            f"{name}: {len(records)} records, {len(added)} gain an overlay"
            f" ({len(poses)} in 6A98-6E04); other bytes changed: {len(other)};"
            f" largest frame {max(e.total for e in entries.values())} parts stock"
        )
        most = 0
        for r in added:
            place = bh.FRAMES[0] + struct.unpack_from(">h", new.z, r + 4)[0]
            most = max(most, bh.parse_entry(new.z, place).total)
        print(f"{name}: largest gaining frame {most} parts")
    print(f"{len(gained)} frames: " + " ".join(f"{a:04X}" for a in sorted(gained)))
    print("corrected: " + " ".join(f"{a:04X}" for a in sorted(corrected)))
    z = (stock / "PL1E0.Z").read_bytes()
    words = list(pal.words(z[mk.BODY_OFFSET : mk.BODY_OFFSET + 32]))
    words[8:13] = mk.SUIT
    if gained:
        sheet(gained | corrected, words, Path(sys.argv[4]))
    if bad:
        raise SystemExit(f"{bad} differences")
    print("all records draw the stock pixels")


if __name__ == "__main__":
    main()
