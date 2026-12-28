"""Play inputs from a saved state and lay the pictures out as one sheet.

usage: strip.py RUN STATE OUT.png EVERY COLUMNS STEP...

RUN is a start.sh folder and STATE one of its saved states. A step is ``NAMES:FRAMES``,
with ``+`` between names and ``-`` for none. EVERY frames there is a picture, and a line
with both fighters' places, life, state and animation.
"""

import shutil
import subprocess
import sys
import tempfile
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "research/experiments/EXP-0093"))
play = import_module("play")


def line(p) -> str:
    out = []
    for slot in (play.P1, play.P2):
        x, y = p.words(slot + 0x10, 3)[::2]
        special = p.byte(slot + 0x152)
        life = p.words(slot + 0x5C, 1)[0]
        state = p.agent.bus_read(slot + 4, 4).hex()
        out.append(f"x{x:4d} y{y:4d} life{life:4d} {state} sp{special:X}")
    return "  |  ".join(out)


def main() -> None:
    run, state, out, every, columns = sys.argv[1:6]
    p = play.Play(Path(run))
    p.load(p.run / f"{state}.mc0")
    with tempfile.TemporaryDirectory() as folder:
        shots, n = 0, int(every)
        for step in sys.argv[6:]:
            names, _, count = step.partition(":")
            if names != "-":
                p.pad.keys(names, 1)
            for t in range(0, int(count), n):
                p.pad.advance(min(n, int(count) - t))
                p.agent.screenshot(Path(folder).resolve() / f"{shots:03d}.png")
                print(f"{shots:3d} {step:12} {line(p)}", flush=True)
                shots += 1
            if names != "-":
                p.pad.keys(names, 0)
        rows = -(-shots // int(columns))
        # -y: a sheet may be made again. Pictures can change size, so all get one.
        command = [shutil.which("ffmpeg") or "ffmpeg", "-loglevel", "error", "-y"]
        command += ["-i", f"{folder}/%03d.png", "-frames:v", "1", "-vf"]
        command += [f"scale=352:240,crop=352:180:0:50,tile={columns}x{rows}", out]
        subprocess.run(command, check=True)


if __name__ == "__main__":
    main()
