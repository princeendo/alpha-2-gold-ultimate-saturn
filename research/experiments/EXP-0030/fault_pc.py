"""Halt at the illegal-instruction entry and read the faulting context.

usage: fault_pc.py RUN-DIR CHECKPOINT [FRAMES]

Restores CHECKPOINT.mc0 in a launch.sh run and wins each round as
EXP-0026 ``observe.py win`` does, with a halting breakpoint on the four
SH-2 exception entries (``0x06036EB4..ECC``). On a halt it prints the
registers, the PC and SR the CPU stacked at ``@r15`` (the faulting
instruction), the stack words above them, and the object-list dispatcher
state (``0x06063EAC`` count, ``0x06063EB0`` list).
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/experiments/EXP-0025"))
import fight  # noqa: E402

ENTRIES = ("06036EB4", "06036EBC", "06036EC4", "06036ECC")


def main() -> None:
    run = Path(sys.argv[1]).resolve()
    budget = int(sys.argv[3]) if len(sys.argv) > 3 else 6000
    pad = fight.Pad(run)
    agent = pad.agent
    agent.run()
    agent.command(f"loadstate {run / (sys.argv[2] + '.mc0')}", "pause")
    agent.clear_events()
    agent.command("bpmode halt", "bp pc " + " ".join(f"{p}-{p}" for p in ENTRIES))
    done = set()
    start = fight.snapshot(agent)["frame"]
    while fight.snapshot(agent)["frame"] - start < budget:
        regs = agent.regs()
        if f"{regs.get('PC', 0):08X}" in ENTRIES:
            break
        state = fight.snapshot(agent)
        if state["main"] == (1, 2, 2, 1):
            key = (state["ids"], agent.read("workramh", 0x4F3C7, 1))
            if key not in done:
                done.add(key)
                agent.write("workramh", 0x4F9E0, bytes.fromhex("00010001"))
                agent.write("workramh", 0x4F3CD, b"\x01")
        try:
            pad.advance(15)
        except Exception as error:  # A halt inside the step ends it early.
            print("advance stopped:", error, flush=True)
    regs = agent.regs()
    print("state", fight.snapshot(agent))
    print("regs", " ".join(f"{k}={v:08X}" for k, v in sorted(regs.items())))
    sp = regs["R15"]
    stack = agent.bus_read(sp, 32)
    words = [int.from_bytes(stack[i : i + 4], "big") for i in range(0, 32, 4)]
    print("stacked PC", f"{words[0]:08X}", "SR", f"{words[1]:08X}")
    print("stack", " ".join(f"{w:08X}" for w in words))
    count = int.from_bytes(agent.bus_read(0x06063EAC, 2), "big")
    table = agent.bus_read(0x06063EB0, 4 * max(count, 1))
    print("objects", count, table.hex(" "))
    fault = words[0]
    try:
        print("bytes at fault", agent.bus_read(fault & ~1, 16).hex(" "))
    except Exception as error:
        print("fault address unreadable:", error)


if __name__ == "__main__":
    main()
