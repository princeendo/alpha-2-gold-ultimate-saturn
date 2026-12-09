"""Find a VDP1 record's work-RAM copy and log who writes its colour word.

usage: colour_writer.py RUN-DIR STATE PMOD COLR SRCA [FRAMES [PC...]]

CAM-016 (EXP-0049) Task 1 step 4. Loads STATE (paused), searches work RAM H
(1 MiB) and low (1 MiB) for the 6 bytes PMOD COLR SRCA (hex words, as the
VDP1 command words 2-4), prints each hit, then sets a logging write watch on
the colour word of every hit and runs FRAMES frames (default 4), printing
each write (frame, PC, PR, R0-R14). Each PC (hex) is also logged as an
execute breakpoint in the same run, with the 64 bytes at its R11.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/experiments/EXP-0028"))
import pads  # noqa: E402


def main() -> None:
    run, state = Path(sys.argv[1]).resolve(), sys.argv[2]
    key = b"".join(int(w, 16).to_bytes(2, "big") for w in sys.argv[3:6])
    frames = int(sys.argv[6]) if len(sys.argv) > 6 else 4
    pad = pads.Pad(run)
    agent = pad.agent
    agent.run()
    agent.command(f"loadstate {run / state}", "pause")
    hits = []
    for space, base in (("workramh", 0x06000000), ("workraml", 0x00200000)):
        data = agent.read(space, 0, 0x100000)
        at = data.find(key)
        while at >= 0:
            hits.append(base + at)
            print(f"hit {space} {base + at:08X} record {data[at - 4 : at + 28].hex()}")
            at = data.find(key, at + 1)
    if not hits:
        raise SystemExit("no work-RAM copy found")
    spec = " ".join(f"{a + 2:08X}-{a + 3:08X}" for a in hits)
    agent.clear_events()
    pcs = [int(a, 16) for a in sys.argv[7:]]
    agent.command("bpmode log", f"bp write {spec}")
    if pcs:
        agent.command("bp pc " + " ".join(f"{a:08X}-{a:08X}" for a in pcs))
    pad.advance(frames)
    for line in agent.events():
        f = dict(i.split("=", 1) for i in line.split() if "=" in i)
        regs = " ".join(f"R{n}={f.get(f'R{n}')}" for n in range(15))
        kind = "exec" if int(f.get("PC", "0"), 16) in pcs else "write"
        print(f"{kind} f{f.get('frame')} PC={f.get('PC')} PR={f.get('PR')} {regs}")
        if kind == "exec" and f.get("R11", "0").startswith("06"):
            r11 = int(f["R11"], 16)
            obj = agent.read("workramh", r11 - 0x06000000, 64)
            print(f"  R11 {r11:08X}: {obj.hex()}")
    agent.command("bp write")
    if pcs:
        agent.command("bp pc")


if __name__ == "__main__":
    main()
