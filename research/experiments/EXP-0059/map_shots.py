"""Count red beret pixels on every next-battle map shot of a cammy_checks run.

usage: map_shots.py SHEET.png RUN-DIR LOG [RUN-DIR LOG ...]

Map shots are the ``clear`` shots taken while the main state is
``1.2.4.8`` (EXP-0026 ``observe.py`` names them by state number or frame).
In each, pixels in the figure's head box (BOX) with red > 150 and green and
blue < 80 are counted: classic's R2 beret gives about 38 (EXP-0059 Task 2),
a green or blue beret none. One crop per map goes on SHEET, a row per run.
"""

import ast
import re
import sys
from pathlib import Path

from PIL import Image

BOX = (36, 108, 72, 136)  # screenshot pixels round the beret (Task 2: 47,120-57,126)
MAP = (1, 2, 4, 8)


def map_shots(run: Path, log: Path) -> list[Path]:
    states = []
    for line in log.read_text().splitlines():
        m = re.match(r"state (\d+) (\{.*\})", line)
        if m and "'frame'" in m[2]:
            d = ast.literal_eval(m[2])
            states.append((int(m[1]), d["frame"], tuple(d["main"])))
    spans = [
        (frame, states[i + 1][1] if i + 1 < len(states) else 10**9, n)
        for i, (n, frame, main) in enumerate(states)
        if main == MAP
    ]
    shots = []
    for start, end, n in spans:
        group = [p for p in [run / f"clear-{n:03d}.png"] if p.exists()]
        for p in sorted(run.glob("clear-f*.png")):
            if start <= int(p.stem[7:]) < end:
                group.append(p)
        shots.append(group)
    return shots


def red(path: Path) -> int:
    crop = Image.open(path).convert("RGB").crop(BOX)
    return sum(
        1 for r, g, b in crop.get_flattened_data() if r > 150 and g < 80 and b < 80
    )


def main() -> None:
    sheet_path, pairs = Path(sys.argv[1]), sys.argv[2:]
    rows = []
    for run, log in zip(pairs[::2], pairs[1::2], strict=True):
        shots = map_shots(Path(run), Path(log))
        counts = [[red(p) for p in group] for group in shots]
        print(Path(run).name, "maps", len(shots), "red per shot", counts)
        rows.append([group[-1] for group in shots if group])
    w, h = BOX[2] - BOX[0], BOX[3] - BOX[1]
    sheet = Image.new("RGB", (4 * w * max(map(len, rows)), 4 * h * len(rows)))
    for y, row in enumerate(rows):
        for x, path in enumerate(row):
            crop = (
                Image.open(path)
                .convert("RGB")
                .crop(BOX)
                .resize((4 * w, 4 * h), Image.NEAREST)
            )
            sheet.paste(crop, (x * 4 * w, y * 4 * h))
    sheet.save(sheet_path)


if __name__ == "__main__":
    main()
