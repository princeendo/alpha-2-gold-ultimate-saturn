"""Dump display state at a fixed point in the Arcade credits.

usage: credits_dump.py RUN-DIR STATE LABEL FRAMES [OFFSET=HEX...]

Loads STATE.mc0 from the run directory, applies each work-RAM-high write
(``2FA44=0601AD08``), advances 15 frames at a time until the main-state
words read ``(1,5,4,1)`` (credits), then FRAMES more. It saves
LABEL.png, LABEL-vdp2.bin (all 512 KiB of VDP2 VRAM), and
LABEL-wramh.bin (1 MiB of work RAM high).
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/experiments/EXP-0025"))
import fight  # noqa: E402

CREDITS = (1, 5, 4, 1)


def main() -> None:
    run = Path(sys.argv[1]).resolve()
    state, label, frames = sys.argv[2], sys.argv[3], int(sys.argv[4])
    pad = fight.Pad(run)
    agent = pad.agent
    agent.run()
    agent.command(f"loadstate {run / (state + '.mc0')}", "pause")
    for poke in sys.argv[5:]:
        offset, data = poke.split("=")
        agent.write("workramh", int(offset, 16), bytes.fromhex(data))
    for _ in range(2000):
        if fight.snapshot(agent)["main"] == CREDITS:
            break
        pad.advance(15)
    else:
        raise SystemExit("credits did not start")
    print("credits", fight.snapshot(agent), flush=True)
    pad.advance(frames)
    print("dump", fight.snapshot(agent), flush=True)
    agent.screenshot(run / f"{label}.png")
    agent.command(f"read vdp2vram 0 524288 {run / (label + '-vdp2.bin')}")
    agent.command(f"read workramh 0 1048576 {run / (label + '-wramh.bin')}")


if __name__ == "__main__":
    main()
