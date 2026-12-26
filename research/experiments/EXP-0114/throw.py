"""Each fighter's updates a frame during a throw of the partner, and its length.

usage: throw.py RUN STATE PLAN...   RUN is a run of EXP-0093's start.sh. STATE is a save
state from the frame a throw of the partner begins. PLAN is what pad 1 does, in turn:
"-" for nothing, or "a,-". A "!" before it puts the stock code back first.
"""

import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0093"))

import play

THROWN = 0x73
UPDATE = 0x0607614C  # r4 the slot
STOCK = {
    0x06075ECC: "62F2012C211889027F04A0CE",
    0x06075EF0: "62F2E073012C2118890A7F04",
}
NAMES = {play.P1: "P1", play.P2: "P2", play.THIRD: "partner"}


def main() -> None:
    game = play.Play(Path(sys.argv[1]))
    agent = game.agent
    for plan in sys.argv[3:]:
        game.load(Path(sys.argv[2]))
        if plan.startswith("!"):
            for at, code in STOCK.items():
                agent.bus_write(at, bytes.fromhex(code))
        keys = plan.lstrip("!").split(",")
        agent.command("bpmode log", f"bp pc {UPDATE:08X}-{UPDATE:08X}")
        agent.clear_events()
        start = int(agent.status()["frame"])
        frames: dict[int, Counter[str]] = defaultdict(Counter)
        for step in range(160):
            if keys[step % len(keys)] == "-":
                game.pad.advance(2)
            else:
                game.pad.hold(keys[step % len(keys)], 2)
            for event in agent.events():
                values = dict(re.findall(r"(\w+)=([0-9A-Fa-f]+)", event))
                slot = NAMES.get(int(values["R4"], 16), values["R4"])
                frames[int(values["frame"])][slot] += 1
            agent.clear_events()
            if not game.byte(play.THIRD + THROWN):
                break
        agent.command("bp pc")
        length = int(agent.status()["frame"]) - start
        rows = Counter(str(dict(sorted(c.items()))) for c in frames.values())
        print(plan, f"{length} frames", rows.most_common(5), flush=True)


if __name__ == "__main__":
    main()
