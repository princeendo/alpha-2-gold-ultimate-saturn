"""Hold one live Arcade round for a fixed number of frames (CAM-004 loop check).

usage: long_round.py RUN-DIR FRAMES

Starts from a halted launch.sh run in a live round. Every 20 frames it
writes both fighters' actual and displayed life words (``0x0604F5E0`` and
``0x0604F9E0``) back to 144 and the timer (``0x0604F3CD``) back to 99, so
the round neither ends nor times out. Every 180 frames P1 enters one of
four motions in turn: Spiral Arrow and Cannon Spike facing right, then
both facing left (EXP-0025 inputs; the wrong-facing pair gives a normal
kick). The CPU opponent fights normally. Each action prints its frame, so
the SCSP key-on trace and the recording can be read against it. The
writes touch only fight state, not music or sound state.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0028"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0025"))
import fight
import pads

MOTIONS = (
    ("spiral-right", "down/down+right/right/right+c", 4),
    ("cannon-right", "right/down/down+right/down+right+c", 3),
    ("spiral-left", "down/down+left/left/left+c", 4),
    ("cannon-left", "left/down/down+left/down+left+c", 3),
)
FULL = bytes.fromhex("00900090")


def refill(agent) -> None:
    agent.write("workramh", 0x4F5E0, FULL)
    agent.write("workramh", 0x4F9E0, FULL)
    agent.write("workramh", 0x4F3CD, b"\x63")


def main() -> None:
    run = Path(sys.argv[1]).resolve()
    budget = int(sys.argv[2])
    pad = pads.Pad(run)
    agent = pad.agent
    state = fight.snapshot(agent)
    if state["main"] != (1, 2, 2, 1):
        raise SystemExit(f"not in a live round: {state}")
    start = state["frame"]
    print("long-start", state, flush=True)
    step = 0
    while (frame := fight.snapshot(agent)["frame"]) - start < budget:
        refill(agent)
        if (frame - start) % 180 < 20 and frame - start >= 60:
            name, groups, hold = MOTIONS[step % len(MOTIONS)]
            step += 1
            print("action", frame, name, flush=True)
            for group in groups.split("/"):
                pad.keys(group, 1)
                pad.advance(hold)
                pad.keys(group, 0)
            pad.advance(1)
            refill(agent)
            pad.advance(20 - len(groups.split("/")) * hold - 1)
        else:
            pad.advance(20)
        if (frame - start) % 600 < 20:
            print("long", fight.snapshot(agent), flush=True)
    state = fight.snapshot(agent)
    if state["main"] != (1, 2, 2, 1):
        raise SystemExit(f"round left the live state: {state}")
    print("long-end", state, flush=True)


if __name__ == "__main__":
    main()
