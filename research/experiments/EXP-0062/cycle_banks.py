"""Dump the select screen's colours after each Start press on the Bison cell.

usage: cycle_banks.py RUN-DIR PRESSES [p2]

RUN-DIR holds ``roster.mc0`` (Arcade roster from EXP-0025 ``arcade_run.py``)
under an ``EXP-0028/launch.sh`` emulator. As EXP-0061 ``press_sounds.py``, it
unlocks the roster and moves to the Bison cell (P2 with ``p2``, after
pressing its Start to join), then presses Start PRESSES times (6 frames
held, 60 idle). After each press it saves ``shadow-NN.bin``, both CRAM
shadows (``0x06053C0C`` and ``+0x1000``, 4 KiB each), and ``press-NN.png``,
``cmds-NN.txt``, the VDP1 sprite commands (address, source, size, COLR,
PMOD, x, y), and prints the slot's fighter byte and classic mark.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0028"))
import pads

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0025"))
import render_vdp1

SHADOW, SIZE = 0x53C0C, 0x2000
SLOTS = {"p1": 0x4F584, "p2": 0x4F984}  # P1 / P2 state (+0xA2 fighter, +0x11F mark)


def main() -> None:
    run, presses = Path(sys.argv[1]).resolve(), int(sys.argv[2])
    side = "p2" if "p2" in sys.argv[3:] else "p1"
    pad = pads.Pad(run)
    agent = pad.agent
    agent.run()
    agent.command(f"loadstate {run / 'roster.mc0'}", "pause")
    agent.write("workramh", 0xCC3A, b"\xff")
    prefix = "2" if side == "p2" else ""
    if side == "p2":
        pad.hold("2start", 6)
        pad.advance(60)
    route = ("left", "left") if side == "p2" else ("right", "right")  # P2 joins on Ken
    for direction in (*route, "down", "down", "down"):
        pad.hold(prefix + direction, 6)
        pad.advance(20)
    pad.advance(30)
    slot = SLOTS[side]
    for press in range(presses + 1):
        if press:
            pad.hold(prefix + "start", 6)
            pad.advance(60)
        fighter = agent.read("workramh", slot + 0xA2, 1).hex()
        mark = agent.read("workramh", slot + 0x11F, 1).hex()
        (run / f"shadow-{press:02d}.bin").write_bytes(
            agent.read("workramh", SHADOW, SIZE)
        )
        agent.screenshot(run / f"press-{press:02d}.png")
        vram = agent.read("vdp1vram", 0, 0x80000)
        with open(run / f"cmds-{press:02d}.txt", "w") as out:
            for at, src, w, h, colr, pmod, x, y in render_vdp1.commands(vram):
                print(
                    f"{at:05x} {src:05x} {w}x{h} {colr:04x} {pmod:04x} {x} {y}",
                    file=out,
                )
        print(f"press {press} id {fighter} mark {mark}", flush=True)


if __name__ == "__main__":
    main()
