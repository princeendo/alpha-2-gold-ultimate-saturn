"""Inspect how the next-opponent map draws Cammy's figure (CAM-019).

usage: map_draw.py RUN-DIR find FRAMES       from map-pre.mc0: a shot and the
                                             main state every 15 frames
       map_draw.py RUN-DIR save FRAMES       map.mc0 = the current state + FRAMES
                                             (after EXP-0026 observe.py stops)
       map_draw.py RUN-DIR commands          VDP1 parts by colour word, and
                                             the builder calls of one frame
       map_draw.py RUN-DIR paint BANK...     paint CRAM banks (hex) red, shoot
       map_draw.py RUN-DIR poke LABEL ADDR=HEX...  bus writes on map.mc0, then
                                             a shot 3 frames later
       map_draw.py RUN-DIR shots STATE LABEL N STEP [ADDR=HEX...]
                                             load STATE, write, then N shots
                                             STEP frames apart (LABEL-NN.png)

RUN-DIR is an EXP-0025 ``launch.sh`` run holding ``map-pre.mc0`` (EXP-0055
saves taken as the fight before the map ends). Parts are VDP1 normal sprites
(EXP-0025 ``render_vdp1.py``). ``0x0601193C`` is the general object sprite
builder (EXP-0056): R4/R5 at its entry name the part list and the object.
"""

import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "EXP-0028"))
sys.path.insert(0, str(HERE / "EXP-0025"))
sys.path.insert(0, str(HERE / "EXP-0056"))
import fight  # noqa: E402
import pads  # noqa: E402
import render_vdp1  # noqa: E402
from select_draw import SHADOWS, UPLOAD  # noqa: E402

BUILDER = 0x0601193C


def load(agent, run, name):
    agent.run()
    agent.command(f"loadstate {run / name}", "pause")


def find(agent, pad, run):
    for step in range(int(sys.argv[3]) // 15):
        pad.advance(15)
        agent.screenshot(run / f"find-{step:03d}.png")
        print(step, fight.snapshot(agent)["main"], flush=True)


def save(agent, pad, run):
    pad.advance(int(sys.argv[3]))
    agent.run()
    agent.savestate(run / "map.mc0")
    agent.pause()
    agent.screenshot(run / "map.png")


def commands(agent, pad, run):
    load(agent, run, "map.mc0")
    vram = agent.read("vdp1vram", 0, 0x80000)
    groups = defaultdict(list)
    for _, src, w, h, colr, pmod, x, y in render_vdp1.commands(vram):
        groups[(colr, pmod & 0x38)].append((src, w, h, x, y))
    for (colr, mode), items in sorted(groups.items()):
        srcs = [i[0] for i in items]
        print(
            f"colr {colr:04x} mode {mode:02x} parts {len(items)}"
            f" src {min(srcs):05x}..{max(srcs):05x}"
            f" x {min(i[3] for i in items)}..{max(i[3] for i in items)}"
            f" y {min(i[4] for i in items)}..{max(i[4] for i in items)}"
            f" sizes {sorted({(i[1], i[2]) for i in items})}"
        )
    agent.clear_events()
    agent.command("bpmode log", f"bp pc {BUILDER:08X}-{BUILDER:08X}")
    pad.advance(1)
    for line in agent.events():
        f = dict(i.split("=", 1) for i in line.split() if "=" in i)
        print(
            "builder",
            f.get("frame"),
            "R4",
            f.get("R4"),
            "R5",
            f.get("R5"),
            "PR",
            f.get("PR"),
        )


def paint(agent, pad, run):
    load(agent, run, "map.mc0")
    pad.advance(1)
    for bank in sys.argv[3:]:
        for offset in SHADOWS:
            agent.write("workramh", offset + int(bank, 16) * 32, b"\x80\x1f" * 16)
    agent.write("workramh", UPLOAD, b"\x01")
    pad.advance(5)
    agent.screenshot(run / f"paint-{'-'.join(sys.argv[3:])}.png")


def poke(agent, pad, run):
    load(agent, run, "map.mc0")
    for item in sys.argv[4:]:
        address, data = item.split("=")
        agent.bus_write(int(address, 16), bytes.fromhex(data))
    pad.advance(3)
    agent.screenshot(run / f"poke-{sys.argv[3]}.png")


def shots(agent, pad, run):
    state, label, count, step = (
        sys.argv[3],
        sys.argv[4],
        int(sys.argv[5]),
        int(sys.argv[6]),
    )
    load(agent, run, state)
    for item in sys.argv[7:]:
        address, data = item.split("=")
        agent.bus_write(int(address, 16), bytes.fromhex(data))
    for shot in range(count):
        pad.advance(step)
        agent.screenshot(run / f"{label}-{shot:02d}.png")


def main():
    run, mode = Path(sys.argv[1]).resolve(), sys.argv[2]
    pad = pads.Pad(run)
    agent = pad.agent
    if mode == "find":
        load(agent, run, "map-pre.mc0")
    {
        "find": find,
        "save": save,
        "commands": commands,
        "paint": paint,
        "poke": poke,
        "shots": shots,
    }[mode](agent, pad, run)


if __name__ == "__main__":
    main()
