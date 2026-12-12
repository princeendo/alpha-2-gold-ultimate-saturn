"""Log which objects draw which ending layout records, scene by scene.

usage: picture_objects.py RUN-DIR CHECKPOINT FRAME [FRAME...]

Loads CHECKPOINT and, at each FRAME counted from it, logs one frame of the
layout reader: 0x060113F8 (R4 = object) and 0x060113FC (R4 = frame
descriptor, R0 = byte offset into the layout block at *0x0605E058). Prints
each object's first 0x40 bytes once.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/experiments/EXP-0025"))
import fight  # noqa: E402

run = Path(sys.argv[1]).resolve()
pad = fight.Pad(run)
agent = pad.agent
agent.run()
agent.loadstate(run / sys.argv[2])
agent.pause()
at, seen = 0, set()
for target in map(int, sys.argv[3:]):
    while at < target:
        pad.advance(min(300, target - at))
        at += min(300, target - at)
    agent.clear_events()
    agent.command("bpmode log", "bp pc 060113F8-060113F8 060113FC-060113FC")
    pad.advance(1)
    at = target + 1
    agent.command("bp pc")
    print(f"frame +{target}")
    for event in agent.events():
        print("  raw " + event[:150])
        reg = dict(re.findall(r"(PC|R0|R4)=([0-9A-F]{8})", event))
        if reg.get("PC") == "060113F8":
            obj = int(reg["R4"], 16)
            print(f"  object {obj:08X}")
            if obj not in seen and 0x06000000 <= obj < 0x06100000:
                seen.add(obj)
                print(
                    "    " + agent.read("workramh", obj - 0x06000000, 0x40).hex(" ", 2)
                )
        elif reg.get("PC") == "060113FC":
            print(f"    descriptor {reg['R4']} offset {reg['R0'][-4:]}")
