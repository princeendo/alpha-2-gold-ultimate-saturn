"""Dump VDP2 state at frames of the stock Bison ending.

usage: vdp2_scenes.py RUN-DIR CHECKPOINT FRAME [FRAME...]

At each FRAME (counted from CHECKPOINT) writes fNNNN-regs.bin (the VDP2
register shadow 0x060539C0, 0x120 bytes), fNNNN-vram.bin, fNNNN-cram.bin
and fNNNN.png in the run directory.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/experiments/EXP-0025"))
import fight  # noqa: E402

run = Path(sys.argv[1]).resolve()
pad = fight.Pad(run)
agent = pad.agent
agent.run()
agent.loadstate(run / sys.argv[2])
agent.pause()
at = 0
for target in map(int, sys.argv[3:]):
    while at < target:
        step = min(300, target - at)
        pad.advance(step)
        at += step
    tag = run / f"f{target:04d}"
    Path(f"{tag}-regs.bin").write_bytes(agent.read("workramh", 0x539C0, 0x120))
    Path(f"{tag}-vram.bin").write_bytes(agent.read("vdp2vram", 0, 0x80000))
    Path(f"{tag}-cram.bin").write_bytes(agent.read("workramh", 0x53C0C, 0x1000))
    agent.screenshot(Path(f"{tag}.png"))
    print(target, "main", fight.snapshot(agent)["main"])
