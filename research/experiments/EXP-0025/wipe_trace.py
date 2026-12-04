"""Log the WINNER-to-map wipe colour choice from a savestate.

usage: wipe_trace.py RUN-DIR STATE.mc0 LABEL [RNG-WORD-HEX]

Loads STATE into a launch.sh run, optionally replaces the stock random
word at ``0x0604F3A2``, and logs the return of the random call at
``0x002ECC4E`` (``CLDEMOW.Z``) and the palette load at ``0x0601B500``. It
saves LABEL-NNNN.png every 10 frames for 760 frames. The wipe palette is
``0x002F6FF8 + 0x20 * (r0 & 3)``: blue, pink, green, or orange.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fight

PALETTES = ("blue", "pink", "green", "orange")


def main() -> None:
    run = Path(sys.argv[1]).resolve()
    state = Path(sys.argv[2]).resolve()
    label = sys.argv[3]
    pad = fight.Pad(run)
    agent = pad.agent
    agent.run()
    agent.command(f"loadstate {state}", "pause")
    if len(sys.argv) > 4:
        print("rng before", agent.read("workramh", 0x4F3A2, 2).hex())
        agent.write("workramh", 0x4F3A2, bytes.fromhex(sys.argv[4]))
    agent.clear_events()
    agent.command("bpmode log", "bp pc 002ECC4E-002ECC4E 0601B500-0601B500")
    for step in range(0, 760, 10):
        agent.screenshot(run / f"{label}-{step:04d}.png")
        pad.advance(10)
    agent.command("bp pc")
    for line in agent.events():
        fields = dict(item.split("=", 1) for item in line.split() if "=" in item)
        if fields.get("PC") == "002ECC4E":
            index = int(fields["R0"], 16) & 3
            print("random", fields["R0"], "index", index, PALETTES[index])
        elif fields.get("PC") == "0601B500" and fields.get("PR") == "002ECC66":
            print("palette", fields["R4"], "bank", fields["R5"], fields["R6"])


if __name__ == "__main__":
    main()
