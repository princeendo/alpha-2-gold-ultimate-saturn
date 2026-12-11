"""Dump a fight HUD frame for CAM-020 (EXP-0060).

usage: hud_dump.py RUN-DIR

From ``RUN-DIR/fight1-active.mc0`` (an EXP-0025 ``launch.sh`` run), advance
one frame and save ``hud.png``, ``vdp1vram.bin`` and ``workramh.bin``, then
print the VDP1 parts with y < 60 by COLR (the faces and the timer).
"""

import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "EXP-0028"))
sys.path.insert(0, str(HERE / "EXP-0025"))
import pads  # noqa: E402
import render_vdp1  # noqa: E402


def main() -> None:
    run = Path(sys.argv[1]).resolve()
    pad = pads.Pad(run)
    agent = pad.agent
    agent.run()
    agent.command(f"loadstate {run / 'fight1-active.mc0'}", "pause")
    pad.advance(1)
    agent.screenshot(run / "hud.png")
    vram = agent.read("vdp1vram", 0, 0x80000)
    (run / "vdp1vram.bin").write_bytes(vram)
    (run / "workramh.bin").write_bytes(agent.read("workramh", 0, 0x100000))
    groups = defaultdict(list)
    for _, src, w, h, colr, _, x, y in render_vdp1.commands(vram):
        if y < 60:
            groups[colr].append((src, w, h, x, y))
    for colr, items in sorted(groups.items()):
        print(
            f"colr {colr:04x}",
            " ".join(f"{s:05x}:{w}x{h}@{x},{y}" for s, w, h, x, y in items),
        )


if __name__ == "__main__":
    main()
