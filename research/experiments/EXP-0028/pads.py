"""Frame-stepped two-pad steps for a launch.sh run (EXP-0025 fight.py syntax).

usage: pads.py RUN-DIR LABEL STEP...

Steps as in EXP-0025 ``fight.py``: ``hold NAME[+NAME] FRAMES``, ``idle
FRAMES``, ``snap``, ``state``, ``load NAME``, ``save NAME``. Port 2 names
carry a ``2`` prefix (``2a``, ``2start``, ``2up``...). ``watch A-B`` logs
writes to work RAM H bus range A-B; ``pc A B...`` logs those PCs; ``events``
prints and clears the agent event log; ``read ADDR LEN`` prints bytes from
work RAM H; ``until W.X.Y.Z MAX`` advances 15 frames at a time until the
main state equals W.X.Y.Z or MAX frames pass; ``roster MAX`` presses Start
every 90 frames until SELECT.Z is resident (EXP-0025 ``arcade_run.py``);
``pick SIDE ID`` moves that side's Versus list cursor down until its fighter
byte equals ID (hex); ``stage N`` moves P1's STAGE SELECT cursor
(``0x060635A7``; 3 columns of 7, AUTO = 0, GEN = 0x12) to N (hex) and
checks it. ``cell ID`` moves the Arcade roster cursor (P1 fighter byte
``0x0604F626``) right along each row, then down a row, until it reads ID.
``events`` adds the name at R4 for the file loaders.
"""

import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0025"))
import drive
import fight

PAD = dict(drive.PAD)
PAD.update(
    {
        "2a": 14,
        "2b": 16,
        "2c": 17,
        "2x": 19,
        "2y": 12,
        "2z": 11,
        "2l": 15,
        "2start": 44,
        "2up": 82,
        "2down": 81,
        "2left": 80,
        "2right": 79,
    }
)


class Pad(fight.Pad):
    def keys(self, names: str, pressed: int) -> None:
        for name in names.split("+"):
            self.pipe.write(struct.pack("=ii", PAD[name], pressed))


def main() -> None:
    run = Path(sys.argv[1]).resolve()
    label = sys.argv[2]
    pad = Pad(run)
    agent = pad.agent
    shots = len(list(run.glob(f"{label}-*.png")))
    for step in sys.argv[3:]:
        words = step.split()
        if words[0] == "hold":
            pad.hold(words[1], int(words[2]))
        elif words[0] == "idle":
            pad.advance(int(words[1]))
        elif words[0] == "snap":
            shots += 1
            agent.screenshot(run / f"{label}-{shots:02d}.png")
        elif words[0] == "load":
            agent.run()
            agent.command(f"loadstate {run / (words[1] + '.mc0')}", "pause")
        elif words[0] == "save":
            agent.run()
            agent.savestate(run / f"{words[1]}.mc0")
            agent.pause()
        elif words[0] == "watch":
            agent.command("bpmode log", "bp write " + " ".join(words[1:]))
        elif words[0] == "pc":
            agent.command(
                "bpmode log", "bp pc " + " ".join(f"{p}-{p}" for p in words[1:])
            )
        elif words[0] == "events":
            for line in agent.events():
                fields = dict(i.split("=", 1) for i in line.split() if "=" in i)
                note = ""
                if fields.get("PC") in ("060169FE", "06016BF0"):
                    raw = agent.bus_read(int(fields["R4"], 16), 16)
                    note = raw.split(b"\0")[0].decode("ascii", "replace")
                print(
                    "  event",
                    fields.get("frame"),
                    fields.get("PC"),
                    "R4",
                    fields.get("R4"),
                    "R5",
                    fields.get("R5"),
                    note,
                )
            agent.clear_events()
        elif words[0] == "pick":
            side, want = int(words[1]), int(words[2], 16)
            name = "down" if side == 1 else "2down"
            for _ in range(20):
                if fight.snapshot(agent)["ids"][side - 1] == want:
                    break
                pad.hold(name, 6)
                pad.advance(12)
            else:
                raise RuntimeError(f"P{side} cursor never reached {want:02x}")
        elif words[0] == "cell":
            want = int(words[1], 16)
            for move in range(48):
                if agent.read("workramh", 0x4F626, 1)[0] == want:
                    break
                pad.hold("down" if move % 8 == 7 else "right", 6)
                pad.advance(14)
            else:
                raise RuntimeError(f"roster cursor never reached {want:02x}")
        elif words[0] == "stage":
            want = int(words[1], 16)
            have = agent.read("workramh", 0x635A7, 1)[0]
            for count, key in (
                (want // 7 - have // 7, "right"),
                (want % 7 - have % 7, "down"),
            ):
                for _ in range(abs(count)):
                    pad.hold(
                        key if count > 0 else {"right": "left", "down": "up"}[key], 6
                    )
                    pad.advance(12)
            have = agent.read("workramh", 0x635A7, 1)[0]
            if have != want:
                raise RuntimeError(f"stage cursor {have:02x}, wanted {want:02x}")
        elif words[0] == "read":
            data = agent.read("workramh", int(words[1], 16) - 0x06000000, int(words[2]))
            print("  read", words[1], data.hex(" "))
        elif words[0] == "until":
            want = tuple(int(v) for v in words[1].split("."))
            limit = int(words[2])
            for _ in range(0, limit, 15):
                if fight.snapshot(agent)["main"] == want:
                    break
                pad.advance(15)
        elif words[0] == "roster":
            for _ in range(0, int(words[1]), 90):
                if agent.read("workramh", 0x66000, 4) == bytes.fromhex("D03DD23E"):
                    break
                pad.hold("start", 6)
                pad.advance(83)
        elif words[0] != "state":
            raise ValueError(f"unknown step {step!r}")
        print(f"{step!r:28} {fight.snapshot(agent)}", flush=True)


if __name__ == "__main__":
    main()
