"""Check that ENDING.Z is fully in RAM before the pack loader reads its tables.

usage: load_order.py RUN-DIR CHECKPOINT ENDING.Z FIRST LAST

Loads CHECKPOINT, logs the pack-loader read 0x0600E46A, and from frame FIRST
to LAST (counted from the checkpoint) prints each frame whether the last
1 KiB of ENDING.Z (at 0x06066000) and its first 1 KiB match the file.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/experiments/EXP-0025"))
import fight  # noqa: E402

run = Path(sys.argv[1]).resolve()
ending = Path(sys.argv[3]).read_bytes()
first, last = int(sys.argv[4]), int(sys.argv[5])
pad = fight.Pad(run)
agent = pad.agent
agent.run()
agent.loadstate(run / sys.argv[2])
agent.pause()
agent.clear_events()
agent.command("bpmode log", "bp pc 0600E46A-0600E46A")
pad.advance(first)
for frame in range(first, last + 1):
    head = agent.read("workramh", 0x66000, 1024) == ending[:1024]
    tail = agent.read("workramh", 0x66000 + len(ending) - 1024, 1024) == ending[-1024:]
    hits = [e for e in agent.events() if "0600E46A" in e.upper()]
    print(f"frame +{frame} head {head} tail {tail} loader-hits {len(hits)}")
    pad.advance(1)
agent.command("bp pc")
