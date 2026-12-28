"""List the sounds a fight asks for while pads are played (LIN-007, EXP-0133).

usage: asks.py RUN STATE STEP...

A STEP is NAMES:FRAMES, as for EXP-0129's strip.py. For each sound: the frame, its
number, its side, and where the call returns to.
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0093"))
import play

ASK = 0x06017260  # r4 sound, r5 1 with a place on screen, r6 the place, r7 the side


def main() -> None:
    p = play.Play(Path(sys.argv[1]))
    p.load(p.run / f"{sys.argv[2]}.mc0")
    p.agent.command("bpmode log", f"bp pc {ASK:08X}-{ASK:08X}")
    p.agent.clear_events()
    start = int(p.agent.status()["frame"])
    out = []
    for step in sys.argv[3:]:
        names, _, count = step.partition(":")
        if names != "-":
            p.pad.keys(names, 1)
        p.pad.advance(int(count))
        if names != "-":
            p.pad.keys(names, 0)
        for event in p.agent.events():
            value = dict(re.findall(r"(\w+)=([0-9A-Fa-f]+)", event))
            r = [int(value[f"R{n}"], 16) for n in (4, 7)]
            out.append(f"{int(value['frame']) - start}:{r[0]:02X}/{r[1]}")
        p.agent.clear_events()
    p.agent.command("bp pc")
    print(" ".join(out))


if __name__ == "__main__":
    main()
