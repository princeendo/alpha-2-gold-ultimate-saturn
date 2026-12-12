"""Step a launch.sh run and log changes in the VDP1 draw commands.

usage: trace_scene.py RUN-DIR CHECKPOINT FRAMES [STEP]

Loads CHECKPOINT (.mc0), advances STEP frames at a time (default 10) and,
whenever the set of textured commands changes, prints them and saves
scene-fNNNNNN.png and scene-fNNNNNN-vdp1.bin in the run directory.
"""

import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/experiments/EXP-0025"))
import fight  # noqa: E402


def draws(vram: bytes) -> list[tuple]:
    address, stack, found = 0, [], []
    for _ in range(4096):
        words = struct.unpack_from(">14H", vram, address)
        ctrl = words[0]
        if ctrl & 0x8000:
            break
        jump = (ctrl >> 12) & 7
        if not jump & 4 and ctrl & 0xF < 4:
            size = words[5]
            xy = tuple(v - 0x10000 if v & 0x8000 else v for v in words[6:14])
            found.append(
                (
                    ctrl & 0xF,
                    words[2],
                    words[3],
                    words[4] * 8,
                    (size >> 8 & 0x3F) * 8,
                    size & 0xFF,
                    xy,
                )
            )
        if jump & 3 == 0:
            address += 32
        elif jump & 3 == 1:
            address = words[1] * 8
        elif jump & 3 == 2:
            stack.append(address + 32)
            address = words[1] * 8
        else:
            address = stack.pop()
    return found


def main() -> None:
    run = Path(sys.argv[1]).resolve()
    step = int(sys.argv[4]) if len(sys.argv) > 4 else 10
    pad = fight.Pad(run)
    agent = pad.agent
    agent.run()
    agent.loadstate(run / sys.argv[2])
    agent.pause()
    previous = None
    for _ in range(int(sys.argv[3]) // step):
        pad.advance(step)
        vram = agent.read("vdp1vram", 0, 0x80000)
        now = draws(vram)
        key = [(d[0], d[1], d[2], d[3], d[4], d[5]) for d in now]
        if key != previous:
            previous = key
            frame = int(agent.status()["frame"])
            print("frame", frame, "main", fight.snapshot(agent)["main"], flush=True)
            for kind, pmod, colr, src, w, h, xy in now:
                print(
                    f"  type={kind} pmod={pmod:04X} colr={colr:04X} "
                    f"src={src:05X} {w}x{h} xy={xy}"
                )
            agent.screenshot(run / f"scene-f{frame:06d}.png")
            (run / f"scene-f{frame:06d}-vdp1.bin").write_bytes(vram)


if __name__ == "__main__":
    main()
