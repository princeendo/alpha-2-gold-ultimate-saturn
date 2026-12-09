"""Log PC breakpoints for N frames from a state; print one line per hit.

usage: trace_pcs.py RUN-DIR STATE FRAMES KIND RANGE [RANGE ...]   (EXP-0051)

KIND is ``pc``, ``read`` or ``write``; RANGE is ``A`` or ``A-B`` (hex).

Like EXP-0049 ``watch.py pc`` but prints every frame's hits with R4-R6,
R8 and R12 (and an ASCII name at R4), so the order of calls inside a frame is visible.
"""

import re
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
ranges = [r if "-" in r else f"{r}-{r}" for r in sys.argv[5:]]
agent.command("bpmode log", f"bp {sys.argv[4]} " + " ".join(ranges))
seen = 0
keep = ("frame", "PC", "PR", "R4", "R5", "R6", "R8", "R12", "R15")
for _ in range(int(sys.argv[3])):
    pad.advance(1)
    events = agent.events()
    for line in events[seen:]:
        f = dict(re.findall(r"(\w+)=(\S+)", line))
        name = ""
        if "R4" in f and f["R4"].startswith("06"):  # a file name at R4?
            raw = agent.bus_read(int(f["R4"], 16), 16).split(b"\0")[0]
            if raw and all(32 < b < 127 for b in raw):
                name = " name=" + raw.decode()
        print(" ".join(f"{k}={f[k]}" for k in keep if k in f) + name, flush=True)
    seen = len(events)
