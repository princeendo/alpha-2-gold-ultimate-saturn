"""Every picture of Linn's fighter file, and ten poses in her six costumes (EXP-0132).

usage: contact.py PL04-FOLDER AVSP_ZIP OUT-FOLDER

Writes ``poses.png`` and ``costumes.png`` as the game would draw them. Over a pose is
its place in the stock file. It stops on a frame entry that shows nothing but should.
"""

import csv
import struct
import sys
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
linn = import_module("research.experiments.EXP-0129.linn")
moves = import_module("research.experiments.EXP-0130.moves")
avsp = linn.avsp
MANIFEST = ROOT / "research/experiments/EXP-0127/manifest.tsv"
WIDE, HIGH, COLUMNS = 150, 130, 16
SHOWN = 10  # poses of the costume sheet


def rgb(word: int) -> bytes:
    return bytes((word >> n & 31) * 255 // 31 for n in (0, 5, 10))


def show(sheet, place: int, columns: int, art, row, name: str) -> None:
    x0, y0 = place % columns * WIDE + WIDE // 2, place // columns * HIGH + HIGH - 22
    sheet.label(x0 - WIDE // 2 + 2, y0 - HIGH + 24, name)
    for x, y, pen in art:
        if -WIDE // 2 <= x < WIDE // 2 and 22 - HIGH <= y < 22:
            sheet.dot(x0 + x, y0 + y, rgb(row[pen]))


def main() -> None:
    disc, arcade, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    files = {n: (disc / n).read_bytes() for n in ("PL040.Z", "PL041.Z")}
    one, _, art, *_ = linn.build(files, arcade)
    cha = bytes(art.data)
    words = struct.iter_unpack(">16H", linn.colours(avsp.load(arcade)[0]))
    rows = list(words)
    body = rows[: len(linn.COSTUMES)]
    effects = {0: body[0]} | {n: rows[len(body) + n - 1] for n in range(1, 5)}
    fighter = moves.Fighter(one)
    poses, seen = [], set()
    with MANIFEST.open() as source:
        for line in csv.DictReader(source, delimiter="\t"):
            entry = int(line["stock_entry"], 16)
            art = fighter.pixels(cha, entry)
            if not art and line["kind"] != "empty":
                raise SystemExit(f"{entry:05X} shows nothing")
            if art and tuple(art) not in seen:
                seen.add(tuple(art))
                # An entry has its colour row, counted from the body's.
                poses.append((f"{entry:05X}", art, one[entry + 2]))
    out.mkdir(parents=True, exist_ok=True)
    sheet = avsp.Sheet(COLUMNS, -(-len(poses) // COLUMNS), (WIDE, HIGH))
    for i, (name, art, row) in enumerate(poses):
        show(sheet, i, COLUMNS, art, effects.get(row, body[0]), name)
    avsp.png(out / "poses.png", *sheet.size, bytes(sheet.rgb))
    some = [p for p in poses if p[2] == 0][:: max(1, len(poses) // SHOWN)][:SHOWN]
    sheet = avsp.Sheet(SHOWN, len(body), (WIDE, HIGH))
    for j, row in enumerate(body):
        for i, (name, art, _) in enumerate(some):
            show(sheet, j * SHOWN + i, SHOWN, art, row, name)
    avsp.png(out / "costumes.png", *sheet.size, bytes(sheet.rgb))
    print(len(poses), "different pictures")


if __name__ == "__main__":
    main()
