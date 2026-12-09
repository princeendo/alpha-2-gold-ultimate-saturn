"""Load a state, log one breakpoint kind over a bus range, print first events.

usage: watch.py RUN-DIR STATE FRAMES KIND RANGE [RANGE...]

KIND is ``read``, ``write`` or ``pc`` (agent ``bp`` kinds). Like EXP-0040
``watch_writes.py`` (unchanged) with the kind as an argument; prints up to 40
events of the first frame that has any.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/experiments/EXP-0028"))
import pads  # noqa: E402

run = Path(sys.argv[1]).resolve()
pad = pads.Pad(run)
agent = pad.agent
agent.run()
agent.command(f"loadstate {run / sys.argv[2]}", "pause")
agent.clear_events()
kind = sys.argv[4]
agent.command("bpmode log", f"bp {kind} " + " ".join(sys.argv[5:]))
for _ in range(int(sys.argv[3])):
    pad.advance(1)
    events = agent.events()
    if events:
        print("frame", agent.status()["frame"], "events", len(events))
        print("\n".join(e[:300] for e in events[:40]))
        break
agent.command(f"bp {kind}")
