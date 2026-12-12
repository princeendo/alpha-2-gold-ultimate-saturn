"""Send live pad inputs and agent commands to a launch.sh run.

Each argument is one step: ``key NAME[+NAME] HOLD REST`` presses port-1
buttons together for HOLD seconds then waits REST seconds; ``wait S``
sleeps; anything else is sent to the agent unchanged.
"""

import struct
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT.parent / "night_warriors_deluxe/tools/mednafen"))


# Port 1 bindings in local/mednafen/gold-us/mednafen.cfg (SDL scancodes).
PAD = {
    "a": 13,
    "b": 90,
    "c": 91,
    "x": 24,
    "y": 93,
    "z": 94,
    "l": 95,
    "r": 97,
    "start": 40,
    "up": 26,
    "down": 22,
    "left": 4,
    "right": 7,
}


def press(pipe, names: str, hold: float, rest: float) -> None:
    codes = [PAD[name] for name in names.split("+")]
    for code in codes:
        pipe.write(struct.pack("=ii", code, 1))
    time.sleep(hold)
    for code in codes:
        pipe.write(struct.pack("=ii", code, 0))
    time.sleep(rest)


def connect(run: Path):
    from agent import Agent

    return Agent(run / "agent", timeout=30)


def main() -> None:
    run = Path(sys.argv[1]).resolve()
    agent = connect(run)
    with (run / "keys.fifo").open("wb", buffering=0) as pipe:
        for step in sys.argv[2:]:
            if step.startswith("key "):
                _, names, hold, rest = step.split()
                press(pipe, names, float(hold), float(rest))
            elif step.startswith("wait "):
                time.sleep(float(step.split()[1]))
            else:
                for line in agent.command(step):
                    print(line, flush=True)


if __name__ == "__main__":
    main()
