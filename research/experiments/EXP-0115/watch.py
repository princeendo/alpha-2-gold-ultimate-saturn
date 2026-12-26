"""What the partner's own AI does with nobody at the pads.

usage: watch.py RUN P1 PARTNER FRAMES   RUN is a run of EXP-0093's start.sh; the
fighters are as in its play.py. Prints the life the opponent and the partner lost, and
how often the partner was in each state: 5 is a normal move and 7 a special one.
"""

import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0093"))

import play

LIFE, STATE, FULL = 0x5C, 0x06, 144
SLOTS = (play.P1, play.THIRD, play.P2)


def main() -> None:
    game = play.Play(Path(sys.argv[1]))
    agent = game.agent

    def lives() -> list[int]:
        return [
            int.from_bytes(agent.bus_read(slot + LIFE, 2), signed=True)
            for slot in SLOTS
        ]

    game.menu()
    game.row(6)
    game.press("start", 30)
    game.pick("a", *sys.argv[2:4])
    game.until((1, 2, 2, 1), 4000, 20)
    game.save("fight")
    print(game.state(), flush=True)
    states: Counter[int] = Counter()
    dealt = taken = before = 0
    last = [FULL] * 3
    for frame in range(0, int(sys.argv[4]), 3):
        game.pad.advance(3)
        now = lives()
        dealt += max(0, last[2] - now[2])
        taken += max(0, last[1] - now[1])
        last = now
        state = agent.bus_read(play.THIRD + STATE, 1)[0]
        if state != before:
            states[state] += 1
            if state == 7 and states[7] < 9:
                game.snap(f"special{states[7]}")
        before = state
        if min(now) < 60:  # nobody is to go down
            for slot in SLOTS:
                agent.bus_write(slot + LIFE, bytes([0, FULL, 0, FULL]))
            last = [FULL] * 3
        if frame % 300 == 0:
            print(frame, "dealt", dealt, "taken", taken, flush=True)
    print("states", dict(states), "dealt", dealt, "taken", taken)


if __name__ == "__main__":
    main()
