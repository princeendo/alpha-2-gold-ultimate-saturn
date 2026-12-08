"""Pause a launch.sh run and list the VDP1 sprite commands of the current frame.

usage: dump_scene.py RUN-DIR LABEL

Saves LABEL.png and LABEL-vdp1.bin and prints each sprite
command: source, size, colour word, mode word and position.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/experiments/EXP-0025"))
import fight  # noqa: E402
from render_vdp1 import commands  # noqa: E402

run, label = Path(sys.argv[1]).resolve(), sys.argv[2]
agent = fight.Pad(run).agent
agent.pause()
print(agent.spaces())
agent.screenshot(run / f"{label}.png")
space = next(name for name in agent.spaces() if "vdp1" in name.lower())
vram = agent.read(space, 0, 0x80000)
(run / f"{label}-vdp1.bin").write_bytes(vram)
for command in commands(vram):
    _, src, w, h, colr, pmod, x, y = command
    print(f"src={src:05X} {w}x{h} colr={colr:04X} pmod={pmod:04X} at {x},{y}")
