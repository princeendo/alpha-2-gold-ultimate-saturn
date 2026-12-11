"""Poke the CAM-020 HUD blocks into a paused fight and dump the HUD (EXP-0060).

usage: hud_probe.py RUN-DIR STATE LABEL {stock,new} FRAMES

Loads ``RUN-DIR/STATE`` (an EXP-0025 ``launch.sh`` run), writes
``hud_beret.blocks()`` into work RAM for ``new``, advances FRAMES frames,
then saves ``LABEL.png`` and ``LABEL-vdp1.bin`` and prints every VDP1
command with y < 60 (CTRL, PMOD, COLR, SRCA, size, x, y).
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "EXP-0028"))
sys.path.insert(0, str(HERE.parent / "EXP-0025"))
sys.path.insert(0, str(HERE))
import hud_beret  # noqa: E402
import pads  # noqa: E402
import render_vdp1  # noqa: E402


def main() -> None:
    run, state, label, mode, frames = Path(sys.argv[1]).resolve(), *sys.argv[2:6]
    pad = pads.Pad(run)
    agent = pad.agent
    agent.run()
    agent.command(f"loadstate {run / state}", "pause")
    if mode == "new":
        for lo, code in hud_beret.blocks():
            agent.write("workramh", lo - 0x06000000, code)
    pad.advance(int(frames))
    agent.screenshot(run / f"{label}.png")
    vram = agent.read("vdp1vram", 0, 0x80000)
    (run / f"{label}-vdp1.bin").write_bytes(vram)
    for at, src, w, h, colr, pmod, x, y in render_vdp1.commands(vram):
        if y < 60:
            ctrl = int.from_bytes(vram[at : at + 2], "big")
            print(
                f"{at:05x} ctrl {ctrl:04x} pmod {pmod:04x} colr {colr:04x}",
                f"src {src:05x} {w}x{h} at {x},{y}",
            )
    print("lut", vram[0x432C0:0x43300].hex(" ", 2))


if __name__ == "__main__":
    main()
