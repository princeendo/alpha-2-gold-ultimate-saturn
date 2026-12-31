"""Start a Versus fight with buttons only (LIN-008, EXP-0134).

usage: versus.py RUN NAME P1 P2 [BUTTON1 [BUTTON2]]

RUN's Mode Select is menu.mc0. P1 and P2 are ROW+STARTS: the row from the top, from 0,
and presses of Start. Linn is 4+3 and Chun-Li 4+0. A button is what each side picks
with, and so the costume. Saves the fight as NAME.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0093"))
import play


def main() -> None:
    p = play.Play(Path(sys.argv[1]))
    name, sides = sys.argv[2], sys.argv[3:5]
    buttons = [*sys.argv[5:7], "a", "a"]
    p.load(p.run / "menu.mc0")
    p.row(2)
    p.pad.advance(400)
    for port, side in zip(("", "2"), sides, strict=True):
        row, starts = map(int, side.split("+"))
        for _ in range(row):
            p.press(f"{port}down", 12)
        for _ in range(starts):
            p.press(f"{port}start", 30)
    p.press(f"{buttons[0]}+2{buttons[1]}", 60)
    p.press("a+2a", 40)
    p.press("a", 40)
    p.press("start", 120)
    p.press("a+2a")
    p.wait(3000)
    p.pad.advance(30)
    p.save(name)
    p.snap(name)
    slots = [(f"{p.byte(s + 0xA2):02X}", p.byte(s + 0x11F)) for s in (play.P1, play.P2)]
    print(name, slots, p.state())


if __name__ == "__main__":
    main()
