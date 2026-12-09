"""Log the writers of chosen work RAM H bytes from the roster to a live round.

usage: watch_leg.py RUN-DIR CHECKPOINT PRESSES ADDR[-END] [ADDR[-END] ...]

CAM-014 Task 1 review (EXP-0047). RUN-DIR is an EXP-0028 ``launch.sh``
run; CHECKPOINT.mc0 is a Training roster with P1's cursor on its cell. The
leg sets a logging write watch on each range (hex bus addresses), presses
Start PRESSES times (6 frames, 45 idle), then confirms as ``press_trace.py``
does (X six times, 70 frames apart; Training menu; A; P1 control plus 30
frames). After each step it prints each write event (frame, PC, PR, R0-R4)
and the current bytes of every range.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/experiments/EXP-0028"))
import pads  # noqa: E402

fight = pads.fight
TRAINING_MENU = (1, 2, 2, 0)
ACTIVE = (1, 2, 2, 1)


def main() -> None:
    if len(sys.argv) < 5:
        raise SystemExit(__doc__.split("\n\n")[1])
    run = Path(sys.argv[1]).resolve()
    checkpoint, presses = sys.argv[2], int(sys.argv[3])
    ranges = []
    for text in sys.argv[4:]:
        first, _, last = text.partition("-")
        ranges.append((int(first, 16), int(last or first, 16)))
    pad = pads.Pad(run)
    agent = pad.agent

    def report(step: str) -> None:
        for line in agent.events():
            f = dict(i.split("=", 1) for i in line.split() if "=" in i)
            regs = " ".join(f"R{n}={f.get(f'R{n}')}" for n in range(5))
            print(f"  write f{f.get('frame')} PC={f.get('PC')} PR={f.get('PR')} {regs}")
        agent.clear_events()
        now = " ".join(
            f"{a:08X}:{agent.read('workramh', a - 0x06000000, b - a + 1).hex()}"
            for a, b in ranges
        )
        state = fight.snapshot(agent)
        print(
            f"{step:14} frame {state['frame']} main {state['main']} {now}", flush=True
        )

    def tap(name: str, rest: int) -> None:
        pad.hold(name, 6)
        pad.advance(rest)

    agent.run()
    agent.command(f"loadstate {run / (checkpoint + '.mc0')}", "pause")
    pad.advance(2)
    agent.clear_events()
    spec = " ".join(f"{a:08X}-{b:08X}" for a, b in ranges)
    agent.command("bpmode log", "bp pc", f"bp write {spec}")
    report("loaded")
    for n in range(1, presses + 1):
        tap("start", 45)
        report(f"press {n}")
    for n in range(1, 7):
        tap("x", 70)
        report(f"x {n}")
    for _ in range(0, 3000, 15):
        if fight.snapshot(agent)["main"] == TRAINING_MENU:
            break
        pad.advance(15)
    report("menu")
    pad.advance(120)
    tap("a", 120)
    report("a")
    for _ in range(0, 1200, 5):
        if fight.snapshot(agent)["main"] == ACTIVE:
            break
        pad.advance(5)
    pad.advance(30)
    report("live")
    agent.command("bp write")


if __name__ == "__main__":
    main()
