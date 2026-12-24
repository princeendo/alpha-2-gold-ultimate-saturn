"""Does Cammy guard Ryu's Hadouken in the air? (CAM-026)

usage: airguard.py RUN-DIR [-v] DELAY...   after versus.sh

Each trial loads live.mc0. Ryu throws a fireball at frame 0 and Cammy jumps
straight up DELAY frames later, once holding away from him in the air and once
with no input. Prints her life, height and state words at the first contact:
the first frame her life falls or her main state leaves the jump.
"""

import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0028"))
import pads

SLOT = 0x4F584
THROW = {0: ("2down", 4), 4: ("2down+2left", 4), 8: ("2left+2x", 4)}
FRAMES = 110


def trial(pad: pads.Pad, delay: int, hold: str, verbose: bool) -> str:
    agent = pad.agent
    agent.run()
    agent.command(f"loadstate {pad.run / 'live.mc0'}", "pause")
    down: set[str] = set()
    first = ""
    for t in range(0, FRAMES, 2):
        want: set[str] = set()
        for at, (names, length) in THROW.items():
            if at <= t < at + length:
                want |= set(names.split("+"))
        if delay <= t < delay + 6:
            want.add("up")
        elif t >= delay + 6 and hold != "-":
            want.add(hold)
        for name in down - want:
            pad.keys(name, 0)
        for name in want - down:
            pad.keys(name, 1)
        down = want
        pad.advance(2)
        slot = agent.read("workramh", SLOT, 0x60)
        life = struct.unpack_from(">H", slot, 0x5C)[0]
        height = struct.unpack_from(">h", slot, 0x14)[0]
        state = slot[4:8].hex()
        if verbose:
            print(t, life, height, state, slot[8:0x10].hex(), flush=True)
        if not first and life < 144:
            first = f"t={t} life={life} height={height} state={state}"
            agent.screenshot(pad.run / f"air-{delay:02d}-{hold}.png")
    for name in down:
        pad.keys(name, 0)
    return (first or "no contact") + f" final={life}"


def main() -> None:
    run = Path(sys.argv[1]).resolve()
    rest = sys.argv[2:]
    verbose = "-v" in rest
    pad = pads.Pad(run)
    pad.run = run
    for delay in (int(d) for d in rest if d != "-v"):
        for hold in ("left", "-"):
            print(delay, hold, trial(pad, delay, hold, verbose), flush=True)


if __name__ == "__main__":
    main()
