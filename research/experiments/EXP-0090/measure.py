"""Play probe.py's states, time the third's drawing, take pictures (DRA-003).

usage: measure.py RUN-DIR STATE.mc0 [STATE.mc0 ...]

RUN-DIR is a live run started by run.sh. Same 300 frames of input as EXP-0089's
measure.py, and the same units (% of a frame): highest or lowest, then median.
"draw" includes waiting for the second CPU; "after" is the time from the start of
the third's drawing to the end of the main loop.
"""

import struct
import sys
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "EXP-0089"), str(HERE.parent / "EXP-0028")]
import measure as base  # noqa: E402
import pads  # noqa: E402
import probe  # noqa: E402

SHOTS = range(5, 60, 6)


def main() -> None:
    run = Path(sys.argv[1]).resolve()
    pad = pads.Pad(run)
    agent = pad.agent
    for name in sys.argv[2:]:
        state = Path(name).resolve()
        agent.run()
        agent.command(f"loadstate {state}", "pause")
        for step in range(base.FRAMES // base.STEP):
            key = base.KEYS[step % len(base.KEYS)]
            if key:
                pad.keys(key, 1)
            pad.advance(base.STEP - 1)
            if key:
                pad.keys(key, 0)
            pad.advance(1)
            if step in SHOTS:
                agent.screenshot(run / f"{state.stem}-{step:02}.png")
        (count,) = struct.unpack(">I", agent.bus_read(probe.COUNT, 4))
        raw = agent.bus_read(probe.LOG, count * 16)
        (run / f"{state.stem}.log").write_bytes(raw)
        rows = list(struct.iter_unpack(">8H", raw))[2:]  # the first straddle the load
        spare, third, draw = (
            [r[i] / base.TICKS * 100 for r in rows] for i in (0, 3, 5)
        )
        # The loop's end is the end of its wait less the wait itself.
        after = [((r[4] - r[0] - r[6]) & 0xFFFF) / base.TICKS * 100 for r in rows]
        print(
            f"{state.stem}: loops {count}/{base.FRAMES}",
            f"spare {min(spare):.1f} {median(spare):.1f}",
            f"third {max(third):.1f} {median(third):.1f}",
            f"draw {max(draw):.1f} {median(draw):.1f}",
            f"after {min(after):.1f} {median(after):.1f}",
            flush=True,
        )


if __name__ == "__main__":
    main()
