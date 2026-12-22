"""Screenshot an ending frame by frame, counted from the start of its scenes.

usage: frames.py RUN-DIR CHECKPOINT START COUNT [START COUNT...]

Restores CHECKPOINT.mc0 (main state 1.5.0.1) in a launch.sh run, steps to the
first frame of the scenes (1.5.1.1) and saves frame-NNNN.png for COUNT frames
from each START on (START frames after that first frame, in rising order).
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/experiments/EXP-0025"))
import fight  # noqa: E402


def main() -> None:
    run, checkpoint = Path(sys.argv[1]).resolve(), sys.argv[2]
    numbers = [int(a) for a in sys.argv[3:]]
    pad = fight.Pad(run)
    agent = pad.agent
    agent.run()
    agent.command(f"loadstate {run / (checkpoint + '.mc0')}", "pause")
    for _ in range(600):
        pad.advance(1)
        if fight.snapshot(agent)["main"] == (1, 5, 1, 1):
            break
    else:
        raise SystemExit("the scenes did not start")
    at = 0
    for start, count in zip(numbers[::2], numbers[1::2], strict=True):
        for frame in range(start, start + count):
            if frame > at:
                pad.advance(frame - at)
                at = frame
            agent.screenshot(run / f"frame-{frame:04d}.png")
        print(start, count, fight.snapshot(agent), flush=True)


if __name__ == "__main__":
    main()
