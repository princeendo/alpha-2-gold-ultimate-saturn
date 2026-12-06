"""Shift the timeline of one checkpoint and record which shifts fault.

usage: race_sweep.py RUN-DIR CHECKPOINT FIRST LAST [POKE-OFFSET HEX]

For each delay D from FIRST to LAST frames, in one emulator session:
restore CHECKPOINT.mc0, optionally write HEX at work-RAM-high POKE-OFFSET
(EXP-0030 uses 0x49993, the cue-table entry for stage 07), advance D
frames with no input, then win each round as EXP-0026 ``observe.py win``
does. Breakpoints log (``bpmode log``) the stage music request
``0x0601F8F2`` and the four SH-2 exception entries. A delay passes when
240 frames after the next stage music request go by without an exception,
and faults on the first exception hit. Each delay prints one line.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/experiments/EXP-0025"))
import fight  # noqa: E402

REQUEST = "0601F8F2"
EXCEPTIONS = ("06036EB4", "06036EBC", "06036EC4", "06036ECC")
BUDGET = 4000


def hits(agent, seen: int) -> tuple[list[dict], int]:
    lines = agent.events()
    found = [
        dict(i.split("=", 1) for i in line.split() if "=" in i) for line in lines[seen:]
    ]
    return found, len(lines)


def trial(pad, checkpoint: Path, delay: int, poke) -> str:
    agent = pad.agent
    agent.run()
    agent.command(f"loadstate {checkpoint}", "pause")
    if poke:
        agent.write("workramh", poke[0], poke[1])
    _, seen = hits(agent, 0)
    if delay:
        pad.advance(delay)
    start = fight.snapshot(agent)["frame"]
    request = None
    done = set()
    while True:
        found, seen = hits(agent, seen)
        for f in found:
            pc = f.get("PC", "")
            if pc in EXCEPTIONS:
                where = f"frame {f.get('frame')} PR {f.get('PR')}"
                return f"fault {pc} {where} request {request}"
            if pc == REQUEST and request is None:
                request = f"{f.get('frame')} R5 {f.get('R5')}"
        frame = fight.snapshot(agent)["frame"]
        if request and frame - int(request.split()[0]) > 240:
            return f"pass request {request}"
        if frame - start > BUDGET:
            return f"budget request {request}"
        state = fight.snapshot(agent)
        if state["main"] == (1, 2, 2, 1):
            key = (state["ids"], agent.read("workramh", 0x4F3C7, 1))
            if key not in done:
                done.add(key)
                agent.write("workramh", 0x4F9E0, bytes.fromhex("00010001"))
                agent.write("workramh", 0x4F3CD, b"\x01")
        pad.advance(15)


def main() -> None:
    run = Path(sys.argv[1]).resolve()
    checkpoint = run / (sys.argv[2] + ".mc0")
    first, last = int(sys.argv[3]), int(sys.argv[4])
    poke = (
        (int(sys.argv[5], 16), bytes.fromhex(sys.argv[6]))
        if len(sys.argv) > 6
        else None
    )
    pad = fight.Pad(run)
    pad.agent.run()
    pad.agent.command(
        "bpmode log", "bp pc " + " ".join(f"{p}-{p}" for p in (REQUEST, *EXCEPTIONS))
    )
    for delay in range(first, last + 1):
        print(f"delay {delay:3d}", trial(pad, checkpoint, delay, poke), flush=True)


if __name__ == "__main__":
    main()
