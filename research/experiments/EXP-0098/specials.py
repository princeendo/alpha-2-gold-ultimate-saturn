"""Let the partner do special moves, and count the game's loops (DRA-007).

usage: specials.py RUN-DIR STATE.mc0

RUN-DIR is a live run of EXP-0093's start.sh, STATE a fight's first frame from the
same image. Pad 2 does three motions six times. For each it prints the partner's
projectiles and saves a picture. Life is refilled, with the red end of the bar.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0093"))
import play as mode

MOTIONS = (
    (("down", "down+T", "T"), "x"),
    (("T", "down", "down+T"), "x"),
    (("down", "down+A", "A"), "b"),
)
SHOTS = range(0x06051404, 0x06051F04, 0xB0)


def main() -> None:
    play = mode.Play(Path(sys.argv[1]))
    agent, loops, total, count = play.agent, 0, 0, 0
    play.load(Path(sys.argv[2]))
    play.pad.advance(90)
    agent.command("bpmode log", "bp pc 06010300-06010300")

    def go(names: str, frames: int) -> None:
        nonlocal loops, total
        agent.clear_events()
        before = int(agent.status()["frame"])
        if names:
            play.pad.hold("+".join("2" + n for n in names.split("+")), frames)
        else:
            play.pad.advance(frames)
        total += int(agent.status()["frame"]) - before
        loops += len(agent.events())

    for _ in range(6):
        for slot in (mode.P1, mode.P2, mode.THIRD):
            agent.bus_write(slot + 0x5C, bytes([0, 0x90, 0, 0x90]))
        for motion, button in MOTIONS:
            x = [play.words(s + 0x10, 1)[0] for s in (mode.THIRD, mode.P2)]
            near, away = ("right", "left") if x[0] < x[1] else ("left", "right")
            steps = [s.replace("T", near).replace("A", away) for s in motion]
            for step in steps:
                go(step, 3)
            go(f"{steps[-1]}+{button}", 4)
            go("", 18)
            count += 1
            owner = mode.THIRD.to_bytes(4, "big")
            shots = [
                f"{at:08X}"
                for at in SHOTS
                if agent.bus_read(at, 2)[0] and agent.bus_read(at + 0x3C, 4) == owner
            ]
            play.snap(f"s{count:02}")
            print(count, button, "projectiles", shots, play.state(), flush=True)
            go("", 27)
    print(f"loops {loops} in {total} frames", flush=True)


if __name__ == "__main__":
    main()
