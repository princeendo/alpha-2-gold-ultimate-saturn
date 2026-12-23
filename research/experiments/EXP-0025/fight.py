"""Frame-stepped P1 checks in an active round of a launch.sh run.

usage: fight.py RUN-DIR LABEL STEP...

The emulator stays halted between steps. Steps:
``hold NAME[+NAME] FRAMES`` presses the buttons, advances FRAMES frames,
and releases them; ``seq G/G/... FRAMES`` holds each press group for
FRAMES frames in turn; ``idle FRAMES`` advances with no input;
``snap`` saves a numbered screenshot; ``state`` prints the round state;
``load NAME`` restores NAME.mc0 and halts before the next frame;
``save NAME`` writes NAME.mc0 (the agent saves only while running).
"""

import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import drive

P1 = 0x4F584
P2 = 0x4F984


def snapshot(agent) -> dict:
    ram = agent.read("workramh", 0x4F364, 0x700)
    at = lambda address: address - 0x4F364  # noqa: E731
    word = lambda address: struct.unpack_from(">H", ram, at(address))[0]  # noqa: E731
    return {
        "frame": int(agent.status()["frame"]),
        "main": struct.unpack_from(">4H", ram),
        "timer": ram[at(0x4F3CD)],
        "ids": (ram[at(P1 + 0xA2)], ram[at(P2 + 0xA2)]),
        "life": (word(0x4F5E0), word(0x4F9E0)),
    }


class Pad:
    def __init__(self, run: Path):
        self.agent = drive.connect(run)
        # Ask first: without Mednafen this times out, but the open blocks forever.
        halted = self.agent.halted()
        self.pipe = (run / "keys.fifo").open("wb", buffering=0)
        if not halted:
            self.agent.pause()

    def advance(self, frames: int) -> None:
        self.agent.frames(frames)
        # Host seconds. 600 frames took over 30 s on a loaded host (EXP-0084).
        self.agent.wait_halted(timeout=300)

    def keys(self, names: str, pressed: int) -> None:
        for name in names.split("+"):
            self.pipe.write(struct.pack("=ii", drive.PAD[name], pressed))

    def hold(self, names: str, frames: int) -> None:
        self.keys(names, 1)
        self.advance(frames)
        self.keys(names, 0)
        self.advance(1)


def main() -> None:
    run = Path(sys.argv[1]).resolve()
    label = sys.argv[2]
    pad = Pad(run)
    shots = len(list(run.glob(f"{label}-*.png")))
    for step in sys.argv[3:]:
        words = step.split()
        if words[0] == "hold":
            pad.hold(words[1], int(words[2]))
        elif words[0] == "seq":
            for group in words[1].split("/"):
                pad.keys(group, 1)
                pad.advance(int(words[2]))
                pad.keys(group, 0)
            pad.advance(1)
        elif words[0] == "idle":
            pad.advance(int(words[1]))
        elif words[0] == "snap":
            shots += 1
            pad.agent.screenshot(run / f"{label}-{shots:02d}.png")
        elif words[0] == "load":
            pad.agent.run()
            pad.agent.command(f"loadstate {run / (words[1] + '.mc0')}", "pause")
        elif words[0] == "save":
            pad.agent.run()
            pad.agent.savestate(run / f"{words[1]}.mc0")
            pad.agent.pause()
        elif words[0] != "state":
            raise ValueError(f"unknown step {step!r}")
        print(f"{step!r:28} {snapshot(pad.agent)}", flush=True)


if __name__ == "__main__":
    main()
