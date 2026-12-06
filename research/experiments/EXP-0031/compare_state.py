"""Record stage-object state from one checkpoint, for image comparison.

usage: compare_state.py RUN-DIR CHECKPOINT FRAMES [POKE-OFFSET HEX]

Restores CHECKPOINT.mc0 in a launch.sh run, optionally writes HEX at
work-RAM-high POKE-OFFSET, then wins each round as EXP-0026 ``observe.py
win`` does. Every 15 frames it prints the frame, the main state, the stage
word, and SHA-256 prefixes of the ST07 object tables
(``0x06067B80..0x06067C80``: the list source at ``0x06067B88``, the count
at ``0x06067BF4`` and the per-object words at ``0x06067BF6`` and
``0x06067BFE``) and of the dispatcher count and list
(``0x06063EAC..0x06063F2C``). Running it on two images from the same
checkpoint and diffing the output shows whether their stage code builds
the same object lists.
"""

import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/experiments/EXP-0025"))
import fight  # noqa: E402


def digest(agent, address: int, length: int) -> str:
    return hashlib.sha256(agent.bus_read(address, length)).hexdigest()[:12]


def main() -> None:
    run = Path(sys.argv[1]).resolve()
    budget = int(sys.argv[3])
    pad = fight.Pad(run)
    agent = pad.agent
    agent.run()
    agent.command(f"loadstate {run / (sys.argv[2] + '.mc0')}", "pause")
    if len(sys.argv) > 5:
        agent.write("workramh", int(sys.argv[4], 16), bytes.fromhex(sys.argv[5]))
    done = set()
    start = fight.snapshot(agent)["frame"]
    while (frame := fight.snapshot(agent)["frame"]) - start < budget:
        state = fight.snapshot(agent)
        stage = agent.read("workramh", 0x4F3C4, 2).hex()
        tables = digest(agent, 0x06067B80, 0x100)
        objects = digest(agent, 0x06063EAC, 0x80)
        main_state = ".".join(map(str, state["main"]))
        print(frame - start, main_state, stage, tables, objects, flush=True)
        if state["main"] == (1, 2, 2, 1):
            key = (state["ids"], agent.read("workramh", 0x4F3C7, 1))
            if key not in done:
                done.add(key)
                agent.write("workramh", 0x4F9E0, bytes.fromhex("00010001"))
                agent.write("workramh", 0x4F3CD, b"\x01")
        pad.advance(15)


if __name__ == "__main__":
    main()
