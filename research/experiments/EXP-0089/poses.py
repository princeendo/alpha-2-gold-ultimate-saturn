"""Does a new animation pose explain the heavy frames? (DRA-002)

usage: poses.py RUN-DIR STOCK-STATE.mc0

RUN-DIR is a live run started as in run.sh. Plays measure.py's input on a
probe.py ``stock`` state one frame at a time. Prints spare time by how many of
the two fighters moved to a new pose (slot +0x88) in the frame before, and in
the same frame.
"""

import struct
import sys
from itertools import pairwise
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import measure  # noqa: E402
import probe  # noqa: E402

FRAMES = 200


def main() -> None:
    run = Path(sys.argv[1]).resolve()
    pad = measure.pads.Pad(run)
    agent = pad.agent
    agent.run()
    agent.command(f"loadstate {Path(sys.argv[2]).resolve()}", "pause")
    seen = []
    for frame in range(FRAMES):
        key = measure.KEYS[frame // measure.STEP % len(measure.KEYS)]
        if key and frame % measure.STEP in (0, measure.STEP - 1):
            pad.keys(key, int(frame % measure.STEP == 0))
        pad.advance(1)
        both = agent.bus_read(probe.P1, 2 * probe.SLOT)
        poses = tuple(both[at + 0x88 : at + 0x8C] for at in (0, probe.SLOT))
        count = struct.unpack(">I", agent.bus_read(probe.COUNT, 4))[0]
        seen.append((count, poses))
    log = agent.bus_read(probe.LOG, 16 * count)
    spare = [
        struct.unpack_from(">H", log, 16 * i)[0] / measure.TICKS * 100
        for i in range(count)
    ]
    for lag in (-1, 0, 1):
        groups: dict[int, list[float]] = {0: [], 1: [], 2: []}
        for (_, old), (row, new) in pairwise(seen):
            if 2 < row + lag < count:
                changed = sum(a != b for a, b in zip(old, new, strict=True))
                groups[changed].append(spare[row + lag])
        print(f"row {lag:+d}", end="")
        for changed, values in groups.items():
            if values:
                print(
                    f" | {changed} new: {len(values)} frames,"
                    f" spare median {median(values):.1f} lowest {min(values):.1f}",
                    end="",
                )
        print(flush=True)


if __name__ == "__main__":
    main()
