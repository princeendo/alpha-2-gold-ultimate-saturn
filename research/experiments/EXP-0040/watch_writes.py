"""Load a checkpoint, log writes to a bus range, and print the first events.

usage: watch_writes.py RUN-DIR CHECKPOINT FRAMES RANGE [RANGE...]
"""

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
agent.clear_events()
agent.command("bpmode log", "bp write " + " ".join(sys.argv[4:]))
for _ in range(int(sys.argv[3]) // 10):
    pad.advance(10)
    events = agent.events()
    if events:
        print("frame", agent.status()["frame"])
        print("\n".join(events[:12]))
        break
agent.command("bp write")
