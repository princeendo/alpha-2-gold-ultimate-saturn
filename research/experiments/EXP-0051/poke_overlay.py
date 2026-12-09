"""RAM proof of the beret overlay without a build (CAM-017 Task 4 Step 5).

usage: poke_overlay.py RUN-DIR STATE GROWN-DIR [STEP ...]

Loads STATE (in RUN-DIR, a P1 Cammy Training state) paused and plays STEP
(``hold NAME FRAMES``, ``idle FRAMES``, ``snap``; default ``hold down 20
snap idle 40 snap hold x 12 snap``) twice: unpoked (``ctl-N.png``), then
with the overlay poked (``poke-N.png``). Pokes, each logged: the two
``0.BIN`` hooks, the CHA tail at P1's CHA base + 404,000, every byte of the
grown ``PL1E0.Z`` that differs from P1's loaded copy (``0x060A2C00``; the
runtime-mutable ``0x533F``-``0x5356`` excepted) and its tail, the table
pointer copy ``0x0600C06C``, the P1 mark ``+0x11F`` = 1,
and R2 in bank 510 colours 8-C (shadow and copy, every frame, as H2b does
once per round). Prints changed pixels per snap and their bounding box.
"""

import sys
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/experiments/EXP-0028"))
sys.path.insert(0, str(ROOT / "research/experiments/EXP-0041"))
import pads  # noqa: E402
from text_extent import read_png  # noqa: E402

bh = import_module("research.experiments.EXP-0051.beret_hooks")
f = import_module("research.experiments.EXP-0051.facts")
dh = import_module("research.experiments.EXP-0047.design_hooks")

Z_P1 = 0x060A2C00
Z_BYTES = 83_803
MUTABLE = range(0x533F, 0x5357)
TABLE_P1 = 0x0600C06C
DEFAULT = [
    "hold",
    "down",
    "20",
    "snap",
    "idle",
    "40",
    "snap",
    "hold",
    "x",
    "12",
    "snap",
]


def diff_box(a, b, bpp: int) -> tuple[int, tuple | None]:
    n, box = 0, None
    for y, (ra, rb) in enumerate(zip(a, b, strict=True)):
        for x in range(0, len(ra), bpp):
            if ra[x : x + 3] != rb[x : x + 3]:
                n += 1
                px = x // bpp
                x0, y0, x1, y1 = box or (px, y, px, y)
                box = (min(x0, px), min(y0, y), max(x1, px), max(y1, y))
    return n, box


def main() -> None:
    run, state, grown = Path(sys.argv[1]).resolve(), sys.argv[2], Path(sys.argv[3])
    steps = sys.argv[4:] or DEFAULT
    pad = pads.Pad(run)
    agent = pad.agent
    cha = (grown / "PL1E_CHA.BIN").read_bytes()
    z0 = (grown / "PL1E0.Z").read_bytes()
    beret = b"".join(w.to_bytes(2, "big") for w in dh.BERET)

    def write(address: int, data: bytes, why: str, log: bool = True) -> None:
        for at in range(0, len(data), 2048):
            agent.bus_write(address + at, data[at : at + 2048])
        if log:
            print(f"poke {address:08X} {len(data)} bytes: {why}", flush=True)

    def play(poke: bool, tag: str) -> list:
        agent.run()
        agent.command(f"loadstate {run / state}", "pause")
        if poke:
            ids = agent.bus_read(f.P1_OBJECT + 0xA2, 1)[0]
            base = int.from_bytes(agent.bus_read(f.CHA_BASES, 4), "big")
            print(f"P1 id {ids:02X} CHA base {base:08X}", flush=True)
            assert ids == 0x1E and agent.bus_read(Z_P1, 16) == z0[:16]
            for title, _file, address, stock, new in bh.hooks():
                assert agent.bus_read(address, len(stock)) == stock, title
                write(address, new, title)
            write(base + f.CHA_BYTES, cha[f.CHA_BYTES :], "CHA tail")
            ram = agent.bus_read(Z_P1, Z_BYTES)
            x = 0
            while x < Z_BYTES:
                if ram[x] == z0[x] or x in MUTABLE:
                    x += 1
                    continue
                end = x
                while end < Z_BYTES and ram[end] != z0[end] and end not in MUTABLE:
                    end += 1
                write(Z_P1 + x, z0[x:end], "PL1E0.Z change", log=False)
                x = end
            write(Z_P1 + Z_BYTES, z0[Z_BYTES:], "PL1E0.Z tail")
            write(TABLE_P1, z0[bh.DESCRIPTOR : bh.DESCRIPTOR + 4], "table pointer")
            write(f.P1_OBJECT + 0x11F, b"\x01", "P1 mark (classic)")
        shots = []
        i = 0
        while i < len(steps):
            step = steps[i]
            if step == "snap":
                shot = run / f"{tag}-{len(shots)}.png"
                shot.unlink(missing_ok=True)  # mednafen refuses to overwrite
                agent.screenshot(shot)
                shots.append(read_png(shot))
                i += 1
                continue
            name, frames = (
                (steps[i + 1], int(steps[i + 2]))
                if step == "hold"
                else (
                    None,
                    int(steps[i + 1]),
                )
            )
            i += 3 if step == "hold" else 2
            if name:
                pad.keys(name, 1)
            for _ in range(frames):
                if poke:
                    write(dh.BANK510, beret, "", log=False)
                    write(dh.BANK510_COPY, beret, "", log=False)
                pad.advance(1)
            if name:
                pad.keys(name, 0)
        return shots

    ctl = play(False, "ctl")
    poked = play(True, "poke")
    for k, (a, b) in enumerate(zip(ctl, poked, strict=True)):
        n, box = diff_box(a[3], b[3], a[2])
        print(f"snap {k} changed {n} box {box}", flush=True)


if __name__ == "__main__":
    main()
