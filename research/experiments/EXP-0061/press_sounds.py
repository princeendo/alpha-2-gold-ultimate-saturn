"""Log the sound requests of each Start press on the Bison cell (CAM-024).

usage: press_sounds.py RUN-DIR PRESSES [REST] [poke]

RUN-DIR is an EXP-0025 ``launch.sh`` run holding ``roster.mc0`` (the Arcade
roster from ``arcade_run.py``). As EXP-0055 ``select_probe.py``, it unlocks
the roster, moves P1 to the Bison cell, then presses Start PRESSES times
(6 frames held, REST idle frames, default 60). A log-mode write watch on the
sound ring's write index (``0x060494A8``; 32 six-byte records at
``0x06062984``, EXP-0047) records every request. After each press it prints
P1's fighter byte (``0x0604F626``), the classic mark (``0x0604F6A3``), the
Start-press count byte, each request's frame, PC and PR, and the new ring
records, and saves ``press-NN.png``. With ``poke`` it first applies
``start_cue.build`` to the ``SELECT.Z`` in RAM (the CAM-024 fix).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0028"))
import pads

sys.path.insert(0, str(Path(__file__).resolve().parent))
import start_cue

RING, WRITE = 0x62984, 0x494A8


def main() -> None:
    run, presses = Path(sys.argv[1]).resolve(), int(sys.argv[2])
    rest = int(sys.argv[3]) if len(sys.argv) > 3 else 60
    poke = "poke" in sys.argv[4:]
    pad = pads.Pad(run)
    agent = pad.agent
    agent.run()
    agent.command(f"loadstate {run / 'roster.mc0'}", "pause")
    agent.write("workramh", 0xCC3A, b"\xff")
    if poke:
        lo = start_cue.BASE - 0x06000000
        select = agent.read("workramh", lo, start_cue.GROWN_SIZE)
        built = start_cue.build(select)
        at = start_cue.site(select) - 0x06000000
        agent.write("workramh", at, built[at - lo : at - lo + 6])
        agent.write("workramh", lo + len(select), built[len(select) :])
    for direction in ("right", "right", "down", "down", "down"):
        pad.hold(direction, 6)
        pad.advance(20)
    pad.advance(30)
    agent.screenshot(run / "press-00.png")

    def state() -> tuple[str, str, str, int]:
        fighter = agent.read("workramh", 0x4F626, 1).hex()
        mark = agent.read("workramh", 0x4F6A3, 1).hex()
        count = agent.read("workramh", 0x51198, 1).hex()
        return fighter, mark, count, agent.read("workramh", WRITE, 1)[0]

    fighter, mark, count, index = state()
    print(f"press 0 id {fighter} mark {mark} count {count} index {index}", flush=True)
    agent.clear_events()
    agent.command("bpmode log", "bp write 060494A8-060494A8")
    for press in range(1, presses + 1):
        pad.hold("start", 6)
        pad.advance(rest)
        requests = []
        for line in agent.events():
            f = dict(i.split("=", 1) for i in line.split() if "=" in i)
            requests.append(f"{f.get('frame')}:{f.get('PC')}/{f.get('PR')}")
        agent.clear_events()
        old = index
        fighter, mark, count, index = state()
        ring = agent.read("workramh", RING, 32 * 6)
        new = [
            ring[6 * (i % 32) : 6 * (i % 32) + 6].hex()
            for i in range(old, old + (index - old) % 32)
        ]
        print(
            f"press {press} id {fighter} mark {mark} count {count} index {index}"
            f" requests {requests} records {new}",
            flush=True,
        )
        agent.screenshot(run / f"press-{press:02d}.png")


if __name__ == "__main__":
    main()
