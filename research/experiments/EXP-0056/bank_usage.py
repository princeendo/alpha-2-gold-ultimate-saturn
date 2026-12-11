"""Which CRAM banks the Arcade select screen uses, P1 and P2 (CAM-018, EXP-0056).

usage: bank_usage.py RUN-DIR

From ``RUN-DIR/roster.mc0`` (EXP-0028 ``launch.sh`` run, port 2 bound):
unlock, then a fixed session: P1 walks every roster cell, P2 joins and walks
every cell, both go to the Bison cell and press Start six times each. Every
other frame it reads the VDP1 command list and records each sprite's bank
(``COLR`` bits 4-10), printing the bank set per phase and in all. Then, from
saved states at three moments (P1 only, P2 joined, both on Cammy), it paints
each bank not seen in VDP1 red in both CRAM shadows (upload flag set),
waits 5 frames and compares the screen with an unpainted run, which catches
VDP2 layer use.
"""

import sys
from pathlib import Path

from PIL import Image, ImageChops

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "EXP-0028"))
sys.path.insert(0, str(HERE / "EXP-0025"))
import pads  # noqa: E402
import render_vdp1  # noqa: E402

SHADOWS, UPLOAD = (0x53C0C, 0x54C0C), 0x53C07


def main() -> None:
    run = Path(sys.argv[1]).resolve()
    pad = pads.Pad(run)
    agent = pad.agent
    used: dict[str, set[int]] = {}
    phase = "p1"

    def sample(frames: int) -> None:
        for _ in range(frames // 2):
            pad.advance(2)
            vram = agent.read("vdp1vram", 0, 0x80000)
            for command in render_vdp1.commands(vram):
                used.setdefault(phase, set()).add((command[4] & 0x7F0) >> 4)

    def hold(key: str, rest: int) -> None:
        pad.hold(key, 6)
        sample(rest)

    def save(name: str) -> None:
        agent.run()
        (run / f"{name}.mc0").unlink(missing_ok=True)
        agent.savestate(run / f"{name}.mc0")
        agent.pause()

    agent.run()
    agent.command(f"loadstate {run / 'roster.mc0'}", "pause")
    agent.write("workramh", 0xCC3A, b"\xff")
    for _row in range(4):
        for _ in range(5):
            hold("right", 14)
        hold("down", 14)
    save("bank-p1")
    phase = "p2-join"
    hold("2start", 60)
    save("bank-join")
    for _row in range(4):
        for _ in range(5):
            hold("2right", 14)
        hold("2down", 14)
    phase = "presses"

    def goto(prefix: str, at: int, want: int = 0x0A) -> str:
        for move in range(48):
            if agent.read("workramh", at, 1)[0] == want:
                return f"{want:02x}"
            hold(prefix + ("down" if move % 8 == 7 else "right"), 14)
        raise RuntimeError(f"{prefix or '1'}P cursor never reached {want:02x}")

    p1, p2 = goto("", 0x4F626), goto("2", 0x4FA26)
    print("cells before presses", p1, p2, flush=True)
    for _ in range(2):
        hold("start", 30)
        hold("2start", 30)
    save("bank-cammy")
    for _ in range(4):
        hold("start", 30)
        hold("2start", 30)
    every = set().union(*used.values())
    for name, banks in used.items():
        print(name, " ".join(f"{b:02x}" for b in sorted(banks)))
    print("vdp1 all", " ".join(f"{b:02x}" for b in sorted(every)), flush=True)

    for state in ("bank-p1", "bank-join", "bank-cammy"):

        def load(state=state) -> None:
            agent.run()
            agent.command(f"loadstate {run / (state + '.mc0')}", "pause")
            pad.advance(1)

        def shot(name: str) -> Image.Image:
            path = run / f"{name}.png"
            path.unlink(missing_ok=True)
            agent.screenshot(path)
            image = Image.open(path).convert("RGB")
            path.unlink()
            return image

        load()
        pad.advance(5)
        base = shot("base")
        free = []
        for bank in range(0x80):
            if bank in every:
                continue
            load()
            for offset in SHADOWS:
                agent.write("workramh", offset + bank * 32, b"\x80\x1f" * 16)
            agent.write("workramh", UPLOAD, b"\x01")
            pad.advance(5)
            if ImageChops.difference(base, shot("paint")).getbbox() is None:
                free.append(bank)
        print(state, "free", " ".join(f"{b:02x}" for b in free), flush=True)


if __name__ == "__main__":
    main()
