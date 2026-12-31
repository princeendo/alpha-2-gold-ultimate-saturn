"""Start a fight with Linn in any mode of the roster: mode.py RUN ROW [KEY [SQUARE]]

RUN holds ``menu.mc0``. ROW is Mode Select's: 3 Training, 4 Survival, 5 Akuma, 6
Dramatic. SQUARE is the second choice, where there is one. Saves ``fight``.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0093"))
import play

LINN = "04+3"


def main() -> None:
    p = play.Play(Path(sys.argv[1]))
    for old in p.run.glob("*.png"):  # the emulator does not write over one
        old.unlink()
    row = int(sys.argv[2])
    key = sys.argv[3] if len(sys.argv) > 3 else "a"
    second = sys.argv[4] if len(sys.argv) > 4 else LINN
    p.load(p.run / "menu.mc0")
    p.row(row)
    p.until((1, 1, 2, 0), 3000, 20)
    p.pad.advance(60)
    for n, choice in enumerate([LINN, second][: 2 if row in (3, 6) else 1]):
        # Dramatic Battle's partner has the second cursor; Training's opponent too.
        slot = play.P2 if n else play.P1
        square, _, starts = choice.partition("+")
        for _ in range(40):
            if p.byte(slot + 0xA2) == int(square, 16):
                break
            p.pad.hold("right", 6)
            p.pad.advance(14)
        for _ in range(int(starts)):
            p.press("start", 45)
        p.snap(f"mode{row}-pick{n}")
        p.press(key, 90)
    for _ in range(12):
        if p.words(play.MAIN, 2) != (1, 1):
            break
        p.press("a", 40)
    if row == 3:  # its menu, on "normal mode"
        p.until((1, 2, 2, 0), 8000, 10)
        p.pad.advance(120)
        p.press("a", 60)
    p.until((1, 2, 2, 1), 8000, 10)
    p.pad.advance(60)
    p.save("fight")
    p.snap(f"mode{row}-fight")
    slots = [
        (f"{p.byte(s + 0xA2):02X}", p.byte(s + 0x11F))
        for s in (play.P1, play.P2, play.THIRD)
    ]
    print(row, slots, p.state())


if __name__ == "__main__":
    main()
