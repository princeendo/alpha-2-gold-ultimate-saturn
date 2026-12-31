"""Linn's row on the score ranking after one won and one lost Arcade fight, then the
title: rank.py RUN KEY"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shots

arcade, play = shots.arcade, shots.play


def main() -> None:
    p = play.Play(Path(sys.argv[1]))
    p.agent.command("bpmode log", f"bp pc {arcade.FAULTS}")
    arcade.choose(p, False, sys.argv[2])
    p.agent.clear_events()
    p.win(12000, shots.PLAN)
    for t in range(0, 12000, 20):
        now = p.words(play.MAIN, 4)
        if now[0] == 2:
            break
        if now == arcade.FIGHTING and not p.byte(play.P1 + 0x5C) & 0x80:
            p.agent.bus_write(play.P1 + 0x5C, bytes([0, 1, 0, 0x90]))
        if now[1] > 2 and t % 100 == 0:
            p.press("a", 4)  # the count, faster, and the initials
            p.snap(f"rank{t:05d}")
        p.pad.advance(20)
    print(p.state(), "exceptions", len(p.agent.events()), flush=True)


if __name__ == "__main__":
    main()
