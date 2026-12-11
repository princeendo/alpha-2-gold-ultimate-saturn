"""Count red beret pixels in the timer portrait on every fight shot (EXP-0060).

usage: hud_shots.py SHEET.png RUN-DIR LOG [RUN-DIR LOG ...]

Fight shots are the ``clear`` shots taken while the main state starts
``1.2.2`` (EXP-0026 ``observe.py`` names them by state number or frame).
In each, pixels in P1's portrait beret box (BOX) that are pure red
(green = blue = 0, red >= 80: the R2 bank ``0x51`` entries 8-C) are counted.
Classic's red beret gives about 58 behind the timer digits (EXP-0060 RAM
proof); a green or blue beret gives none. One crop per fight goes on SHEET,
a row per run.
"""

import ast
import re
import sys
from pathlib import Path

from PIL import Image

BOX = (148, 4, 176, 24)  # screenshot pixels round P1's beret (RAM proof: 155,10-167,18)
FIGHT = (1, 2, 2)


def fight_shots(run: Path, log: Path) -> list[list[Path]]:
    states = []
    for line in log.read_text().splitlines():
        m = re.match(r"state (\d+) (\{.*\})", line)
        if m and "'frame'" in m[2]:
            d = ast.literal_eval(m[2])
            states.append((int(m[1]), d["frame"], tuple(d["main"])))
    shots = []
    for i, (n, start, main) in enumerate(states):
        if main[:3] != FIGHT:
            continue
        end = states[i + 1][1] if i + 1 < len(states) else 10**9
        group = [p for p in [run / f"clear-{n:03d}.png"] if p.exists()]
        group += [
            p
            for p in sorted(run.glob("clear-f*.png"))
            if start <= int(p.stem[7:]) < end
        ]
        shots.append(group)
    return shots


def red(path: Path) -> int:
    crop = Image.open(path).convert("RGB").crop(BOX)
    return sum(1 for r, g, b in crop.get_flattened_data() if r >= 80 and g == 0 == b)


def main() -> None:
    sheet_path, pairs = Path(sys.argv[1]), sys.argv[2:]
    rows = []
    for run, log in zip(pairs[::2], pairs[1::2], strict=True):
        shots = [p for group in fight_shots(Path(run), Path(log)) for p in group]
        counts = [red(p) for p in shots]
        hit = sum(1 for c in counts if c)
        print(
            Path(run).name,
            "fight shots",
            len(counts),
            "with red",
            hit,
            "min/max",
            min(counts, default=0),
            max(counts, default=0),
        )
        rows.append(shots[:: max(1, len(shots) // 12)][:12])
    w, h = BOX[2] - BOX[0], BOX[3] - BOX[1]
    sheet = Image.new("RGB", (w * 4 * 12, h * 4 * len(rows)), "white")
    for r, row in enumerate(rows):
        for c, p in enumerate(row):
            crop = Image.open(p).convert("RGB").crop(BOX).resize((w * 4, h * 4))
            sheet.paste(crop, (c * w * 4, r * h * 4))
    sheet.save(sheet_path)


if __name__ == "__main__":
    main()
