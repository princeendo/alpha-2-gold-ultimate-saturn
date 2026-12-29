"""What every square and Versus row gives for 0 to 3 presses of Start (EXP-0134).

usage: roster.py RUN ROW

ROW is Mode Select's: 1 Arcade, 2 Versus, 3 Training, 4 Survival, 5 Akuma. RUN
holds that build's menu.mc0. Compare the output of two builds with diff. The squares 15
and 19 are random picks.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0093"))
import play


def main() -> None:
    p, row = play.Play(Path(sys.argv[1])), int(sys.argv[2])
    p.load(p.run / "menu.mc0")
    p.row(row)
    if row != 2:
        p.until((1, 1, 2, 0), 1500, 20)
    p.pad.advance(400 if row == 2 else 200)

    def now() -> str:
        return f"{p.byte(play.P1 + 0xA2):02X}/{p.byte(play.P1 + 0x11F)}"

    for i in range(19 if row == 2 else 20):
        got = [now()]
        for _ in range(3):
            p.press("start", 24)
            got.append(now())
        print(i, *got, flush=True)
        # A move sets the count back. In the roster, right goes round one row.
        if row == 2:
            p.press("down", 12)
        elif i % 5 == 4:
            p.press("right", 12)
            p.press("down", 12)
        else:
            p.press("right", 12)


if __name__ == "__main__":
    main()
