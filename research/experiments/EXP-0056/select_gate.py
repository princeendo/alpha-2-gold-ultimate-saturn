"""Drive P1 and P2 through the Bison cell's presses (CAM-018 gate, EXP-0056).

usage: select_gate.py RUN-DIR LABEL [--poke SELECT.Z]

From ``RUN-DIR/roster.mc0`` (the Arcade roster; run under EXP-0028
``launch.sh``, which binds port 2): unlock (``0xCC3A``), move
P1 to the Bison cell, join P2 and move it there, then press Start on each
side and move P1's cursor away and back. After each step it saves
``LABEL-STEP-N.png`` at 0, 20 and 40 frames, so a small-sprite animation
phase is seen more than once. Every input is frame-stepped, so two runs from
one save state see the same frames.

``--poke`` writes a built ``SELECT.Z`` over the resident one first, except
its variables ``0x0608B2A8..0x0608B2C3`` (stock values kept): run from a
stock image's save state, it differs from the stock run only by the patch.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0028"))
import pads

BASE, VARS, VARS_END = 0x66000, 0x8B2A8, 0x8B2C4  # work RAM H offsets
FIGHTER = {1: 0x4F626, 2: 0x4F984 + 0xA2}
MARK = {1: 0x4F6A3, 2: 0x4F984 + 0x11F}


def main() -> None:
    run, label = Path(sys.argv[1]).resolve(), sys.argv[2]
    pad = pads.Pad(run)
    agent = pad.agent
    agent.run()
    agent.command(f"loadstate {run / 'roster.mc0'}", "pause")
    pad.advance(1)
    if "--poke" in sys.argv:
        data = Path(sys.argv[sys.argv.index("--poke") + 1]).read_bytes()
        agent.write("workramh", BASE, data[: VARS - BASE])
        agent.write("workramh", VARS_END, data[VARS_END - BASE :])
    agent.write("workramh", 0xCC3A, b"\xff")

    def shots(step: str) -> None:
        ids = [agent.read("workramh", FIGHTER[s], 1).hex() for s in (1, 2)]
        marks = [agent.read("workramh", MARK[s], 1).hex() for s in (1, 2)]
        print(step, "ids", *ids, "marks", *marks, flush=True)
        for n in range(3):
            path = run / f"{label}-{step}-{n}.png"
            path.unlink(missing_ok=True)
            agent.screenshot(path)
            pad.advance(20)

    for key in ("right", "right", "down", "down", "down"):
        pad.hold(key, 6)
        pad.advance(20)
    bison = agent.read("workramh", FIGHTER[1], 1)[0]
    pad.hold("2start", 6)
    pad.advance(60)
    for key in ("2left", "2left", "2down", "2down", "2down"):  # from Ken's cell
        pad.hold(key, 6)
        pad.advance(14)
    if agent.read("workramh", FIGHTER[2], 1)[0] != bison:
        raise RuntimeError("P2's cursor is not on the Bison cell")
    pad.advance(30)
    shots("hover")
    for side, key in ((1, "start"), (2, "2start")):
        for press in (1, 2, 3):
            pad.hold(key, 6)
            pad.advance(4)
            shots(f"p{side}-{press}")
    for press in (4, 5, 6):  # P1 cycles on: Bison, Cammy, classic again
        pad.hold("start", 6)
        pad.advance(4)
        shots(f"p1-{press}")
    for step, key in (("left", "left"), ("back", "right")):
        pad.hold(key, 6)
        pad.advance(14)
        shots(f"p1-{step}")


if __name__ == "__main__":
    main()
