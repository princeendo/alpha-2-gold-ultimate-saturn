"""Play a fight on with random moves, winning now and then (LIN-008, EXP-0134).

usage: monkey.py RUN STATE SECONDS SEED [PORTS]

PORTS is "1", or "12" when pad 2 plays too. A gauge is filled now and then. With
two pads both sides stay alive, for the match would end in a menu. Prints a
line for each new match, and stops with an error if the game stands still or resets.
The states last0 and last1 are from up to 40 turns before that.
"""

import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0093"))
import play

MOTIONS = (  # what each of her specials, and Chun-Li's, needs; F and B by side
    ("down", "down+F", "F"),
    ("down", "down+B", "B"),
    ("F", "down", "down+F"),
    ("down", "down+F", "F", "down", "down+F", "F"),
    ("down", "down+B", "B", "down", "down+B", "B"),
    ("B", "down+B", "down", "down+F", "F"),
    ("down", "down", "up"),
)
COUNTER = play.G + 0x1C
BUTTONS = "a", "b", "c", "x", "y", "z", "a+x", "b+y", "c+z", "x+y", "a+b"
WAYS = "F", "F", "B", "down", "up", "up+F", "down+B"


def main() -> None:
    p = play.Play(Path(sys.argv[1]))
    ports = sys.argv[5] if len(sys.argv) > 5 else "1"
    chance = random.Random(int(sys.argv[4]))
    if sys.argv[2] != "-":
        p.load(p.run / f"{sys.argv[2]}.mc0")
    end = time.monotonic() + float(sys.argv[3])
    seen, still, clock, shots = None, 0, None, 0
    turn, before = 0, []
    while time.monotonic() < end:
        now = p.words(play.MAIN, 4)
        ids = tuple(
            (f"{p.byte(s + 0xA2):02X}", p.byte(s + 0x11F))
            for s in (play.P1, play.P2, play.THIRD)
        )
        if now[:2] == (1, 2) and now[2] == 2 and ids != seen:
            seen = ids
            print(int(p.agent.status()["frame"]), ids, now, flush=True)
            shots += 1
            name = f"monkey{sys.argv[4]}-{shots}"
            (p.run / f"{name}.png").unlink(missing_ok=True)
            p.snap(name)
        if now[0] != 1:
            raise SystemExit(f"left the game: {p.state()}")
        if now != (1, 2, 2, 1):
            still = still + 1 if now == clock else 0
            clock = now
            if still > 150:
                raise SystemExit(f"stands still: {p.state()}")
            p.press("start" if now[2] > 2 else "a", 20)
            continue
        still, clock = 0, None
        turn += 1
        if turn % 20 == 0:
            # The programs of a crashed game do not return to the main loop, which
            # counts its frames here.
            before = [*before[-1:], p.agent.bus_read(COUNTER, 4)]
            if len(before) == 2 and before[0] == before[1]:
                raise SystemExit(f"crashed: {p.agent.status()} {p.state()}")
            p.save(f"last{turn // 20 % 2}")
        if chance.random() < 0.05:
            for slot in (play.P1, play.P2):
                p.agent.bus_write(slot + 0xBE, b"\0\x90")
        if (
            chance.random() < (0.04 if ports == "1" else 0.5)
            and not p.byte(play.P2 + 0x5C) & 0x80
        ):
            left = 1 if ports == "1" else 0x90
            p.agent.bus_write(play.P2 + 0x5C, bytes([0, left, 0, 0x90]))
            p.agent.bus_write(play.P1 + 0x5C, bytes([0, 0x90, 0, 0x90]))
        x1, x2 = (p.words(s + 0x10, 1)[0] for s in (play.P1, play.P2))
        near, away = ("right", "left") if x1 < x2 else ("left", "right")
        moves = []
        for _ in ports:
            motion = chance.choice(MOTIONS) if chance.random() < 0.5 else ()
            steps = [*motion, chance.choice(WAYS)]
            steps[-1] = f"{steps[-1] if not motion else motion[-1]}+" + chance.choice(
                BUTTONS
            )
            moves.append([s.replace("F", near).replace("B", away) for s in steps])
        for i in range(max(map(len, moves))):
            names = [
                pad + n
                for port, steps in zip(ports, moves, strict=True)
                if i < len(steps)
                for pad in ("2" if port == "2" else "",)
                for n in steps[i].split("+")
            ]
            p.pad.hold("+".join(names), 3)
        p.pad.advance(chance.choice((4, 12, 25)))
    print("end", p.state())


if __name__ == "__main__":
    main()
