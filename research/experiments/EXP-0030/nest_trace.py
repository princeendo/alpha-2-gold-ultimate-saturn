"""Log VBlank-IN handler and stage-hook entries with R15 and SR.

usage: nest_trace.py RUN-DIR CHECKPOINT FRAMES [POKE-OFFSET HEX] [--pc PC...]

Restores CHECKPOINT.mc0 in a launch.sh run, optionally writes HEX at
work-RAM-high POKE-OFFSET, then wins each round as EXP-0026 ``observe.py
win`` does while logging (``bpmode log``) the VBlank-IN handler entry
``0x0600F308``, the object dispatcher ``0x0602E004`` and its count reset
``0x0602E044``, the stage hook ``0x06066BCC``, its count increment
``0x06066BF8`` and list store ``0x06066C70``, the stage music request
``0x0601F8F2`` and the four SH-2 exception entries. Each hit prints the
frame, PC, R15, SR and PR. A handler entry on a lower R15 before the
previous hook has finished is a nested handler. ``--pc`` replaces the
logged PCs (EXP-0031 uses it for the moved instructions of the fixed
overlay); the exception entries are always added.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/experiments/EXP-0025"))
import fight  # noqa: E402

PCS = (
    "0600F308",
    "0602E004",
    "0602E044",
    "06066BCC",
    "06066BF8",
    "06066C70",
    "0601F8F2",
    "06036EB4",
    "06036EBC",
    "06036EC4",
    "06036ECC",
)


def main() -> None:
    args = sys.argv[1:]
    pcs = PCS
    if "--pc" in args:
        at = args.index("--pc")
        pcs = (*args[at + 1 :], *PCS[-4:])
        args = args[:at]
    run = Path(args[0]).resolve()
    budget = int(args[2])
    pad = fight.Pad(run)
    agent = pad.agent
    agent.run()
    agent.command(f"loadstate {run / (args[1] + '.mc0')}", "pause")
    if len(args) > 4:
        agent.write("workramh", int(args[3], 16), bytes.fromhex(args[4]))
    agent.clear_events()
    agent.command("bpmode log", "bp pc " + " ".join(f"{p}-{p}" for p in pcs))
    done = set()
    start = fight.snapshot(agent)["frame"]
    seen = 0
    while fight.snapshot(agent)["frame"] - start < budget:
        events = agent.events()
        stop = False
        for line in events[seen:]:
            f = dict(i.split("=", 1) for i in line.split() if "=" in i)
            print(
                f.get("frame"),
                f.get("PC"),
                "R15",
                f.get("R15"),
                "SR",
                f.get("SR"),
                "PR",
                f.get("PR"),
                "R0",
                f.get("R0"),
                "R5",
                f.get("R5"),
                flush=True,
            )
            stop |= f.get("PC", "").startswith("06036E")
        seen = len(events)
        if stop:
            print("exception; stop", flush=True)
            return
        state = fight.snapshot(agent)
        if state["main"] == (1, 2, 2, 1):
            key = (state["ids"], agent.read("workramh", 0x4F3C7, 1))
            if key not in done:
                done.add(key)
                agent.write("workramh", 0x4F9E0, bytes.fromhex("00010001"))
                agent.write("workramh", 0x4F3CD, b"\x01")
        pad.advance(15)
    print("budget reached", flush=True)


if __name__ == "__main__":
    main()
