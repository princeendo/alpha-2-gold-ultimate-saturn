"""Compare the bar on screen with the life of the partner it should show (DRA-008).

usage: bars.py RUN-DIR STATE.mc0

Leaves both partners idle for 1,080 frames and prints whose life the bar fits.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0093"))
import play as mode

CELLS, FULL, EMPTY = 0x060FD504, 0x39B2, 0x399F  # 18 cells, the last to empty first


def main() -> None:
    play = mode.Play(Path(sys.argv[1]))
    agent, hit = play.agent, "p1"
    play.load(Path(sys.argv[2]))
    play.pad.advance(90)
    old: dict[str, int] = {}
    good = 0
    for step in range(270):
        play.pad.advance(4)
        data = agent.bus_read(CELLS, 72)
        cells = [int.from_bytes(data[i + 2 : i + 4]) for i in range(68, -1, -4)]
        full = next((i for i, c in enumerate(cells) if c != FULL), 18)
        empty = next(i for i in range(19) if all(c == EMPTY for c in cells[i:]))
        fits, now = [], {}
        for name, slot in (("p1", mode.P1), ("partner", mode.THIRD)):
            life, end = (
                int.from_bytes(agent.bus_read(slot + at, 2), signed=True)
                for at in (0x5C, 0x5E)
            )
            now[name] = life
            if life < old.get(name, life):
                hit = name
            if full == max(life, 0) // 8 and empty in (end // 8, (end + 7) // 8):
                fits.append(name)
        old = now
        good += hit in fits
        if hit not in fits or step % 30 == 0:
            print(step, now, "last hit", hit, "bar fits", fits, full, empty, flush=True)
    print(f"{good} of 270 samples fit the last one hit", flush=True)


if __name__ == "__main__":
    main()
