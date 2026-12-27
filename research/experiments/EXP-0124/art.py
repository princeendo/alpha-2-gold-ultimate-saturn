"""Write title.json, the drawn part of the "ULTIMATE" title (ULT-001).

usage: uv run --no-project --with pillow python art.py SPRITES

SPRITES is the sprites.bin of ../EXP-0123/title.py: the stock badge's sprites. In
title.json are the badge of option C, and what to put behind the stock one: "M", the
logo's own pixel mirrored from the left, "R" and "W", the bars of the "2" run on to the
right, and "." for no change. No pixel of the disc is in it.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0123"))
import badge
import plates

HERE = Path(__file__).resolve().parent
END_OF_2 = 226
BARS = (range(177, 182), range(184, 189))
RIM = 189  # below the "2"


def rows(cells: dict[tuple[int, int], str]) -> dict[str, object]:
    left, top = (min(p[i] for p in cells) for i in (0, 1))
    right, bottom = (max(p[i] for p in cells) for i in (0, 1))
    lines = [
        "".join(cells.get((x, y), ".") for x in range(left, right + 1))
        for y in range(top, bottom + 1)
    ]
    return {"left": left, "top": top, "rows": lines}


def main() -> None:
    word = {
        (int(x), int(y)): f"{n:X}" for (x, y), n in badge.badge("ULTIMATE", "c").items()
    }
    under = {}
    for x, y in plates.covered(Path(sys.argv[1]).read_bytes()):
        y -= plates.TOP
        own = 147 <= y < RIM and x <= END_OF_2
        red = any(y in bar for bar in BARS)
        under[x, y] = "M" if not own else "R" if red else "W"
    text = json.dumps({"badge": rows(word), "behind": rows(under)}, indent=1)
    (HERE / "title.json").write_text(text + "\n")


if __name__ == "__main__":
    main()
