"""What the game asks to be played after a won round, with one partner out or none.

usage: round_end.py RUN STATE CASE...   RUN is a run of EXP-0093's start.sh, STATE a
save state of a Dramatic Battle. CASE is who is out (n, 1 or 3), then who wins (1 or 3).
"You win" is sound 148.
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0093"))

import play

LIFE = 0x5C
FULL = bytes([0, 144, 0, 144])
LAST = bytes([0, 1, 0, 144])
SLOTS = {"1": (play.P1, ""), "3": (play.THIRD, "2")}
ASKS = "06019112-06019112 06019160-06019160"  # r4 the slot, r6 the sound


def main() -> None:
    game = play.Play(Path(sys.argv[1]))
    agent = game.agent

    def word(at: int) -> int:
        return int.from_bytes(agent.bus_read(at, 2), signed=True)

    def frame() -> int:
        return int(agent.status()["frame"])

    def step(who: str, turn: int) -> None:
        slot, pad = SLOTS[who]
        near = "right" if word(slot + 0x10) < word(play.P2 + 0x10) else "left"
        keys = (pad + near, f"{pad}{near}+{pad}b", f"{pad}down+{pad}c")[turn % 3]
        game.pad.hold(keys, 8)

    for case in sys.argv[3:]:
        out, winner = case
        game.load(Path(sys.argv[2]))
        game.pad.advance(60)
        for slot in (play.P1, play.THIRD, play.P2):
            agent.bus_write(slot + LIFE, FULL)
        if out != "n":
            agent.bus_write(SLOTS[out][0] + LIFE, LAST)
            for _ in range(500):
                if word(SLOTS[out][0] + LIFE) < 0:
                    break
                step(out, 0)
                agent.bus_write(SLOTS[winner][0] + LIFE, FULL)
            game.pad.advance(90)
        agent.bus_write(play.P2 + LIFE, LAST)
        agent.command("bpmode log", f"bp pc {ASKS}")
        for turn in range(700):
            if word(play.P2 + LIFE) < 0:
                break
            step(winner, turn)
            if word(SLOTS[winner][0] + LIFE) >= 0:
                agent.bus_write(SLOTS[winner][0] + LIFE, FULL)
        agent.clear_events()
        start = frame()
        print(case, "knockout at", start, game.state(), flush=True)
        while frame() - start < 400:
            game.pad.advance(8)
            for event in agent.events():
                values = dict(re.findall(r"(\w+)=([0-9A-Fa-f]+)", event))
                sound = int(values["R6"], 16) & 0xFFF
                if sound != 0x43:  # the score's counting
                    at = int(values["frame"]) - start
                    print(f"  {at} slot {values['R4']} asks {sound:03X}", flush=True)
            agent.clear_events()
        agent.command("bp pc")


if __name__ == "__main__":
    main()
