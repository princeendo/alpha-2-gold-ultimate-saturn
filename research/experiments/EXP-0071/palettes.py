"""Compare the palette buffers during Cammy's ending with the pack's stock banks.

usage: palettes.py RUN-DIR CHECKPOINT ENDING0A.PAK

Restores CHECKPOINT.mc0 (main state 1.5.0.1, before the ending's pack loads) in a
launch.sh run and steps to 60 frames into the scenes (1.5.1.1). Prints the first
frame at which the 18 bytes after the palette buffer (0x06054C0C, the start of
the second buffer) change, and then, for each bank that Cammy's panels do not use
and the ending does not animate, whether the first buffer (0x06053C0C) holds the
pack's stock colours.
"""

import sys
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "research/experiments/EXP-0025")]
import fight  # noqa: E402

ending = import_module("research.experiments.EXP-0054.ending")
STOCK = 0x1D000  # the stock palette chunk in the pack
FIRST, SECOND = 0x53C0C, 0x54C0C  # offsets in work RAM high
SCENES = (1, 5, 1, 1)


def main() -> None:
    run, checkpoint = Path(sys.argv[1]).resolve(), sys.argv[2]
    stock = Path(sys.argv[3]).read_bytes()[STOCK : STOCK + 0x1000]
    pad = fight.Pad(run)
    agent = pad.agent
    agent.run()
    agent.command(f"loadstate {run / (checkpoint + '.mc0')}", "pause")
    print("start", fight.snapshot(agent), flush=True)
    before = agent.read("workramh", SECOND, 18)
    for _ in range(600):
        pad.advance(1)
        state = fight.snapshot(agent)
        now = agent.read("workramh", SECOND, 18)
        if now != before:
            print(
                "second buffer", state["frame"], state["main"], before.hex(), now.hex()
            )
            before = now
        if state["main"] == SCENES:
            break
    else:
        raise SystemExit("the scenes did not start")
    pad.advance(60)
    print("scenes", fight.snapshot(agent), flush=True)
    agent.screenshot(run / "palettes.png")
    shadow = agent.read("workramh", FIRST, 0x1000)
    used = ending.FREE_BANKS[: 3 * ending.PANEL_PALETTES]
    for bank in range(128):
        at = bank * 32
        if bank not in used and bank not in ending.ANIMATED:
            same = shadow[at : at + 32] == stock[at : at + 32]
            print(f"bank {bank:02X}", "stock" if same else "differs")


if __name__ == "__main__":
    main()
