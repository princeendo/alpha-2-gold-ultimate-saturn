"""Capture the continue, GAME OVER and name-entry figure (EXP-0068).

usage: figures.py RUN-DIR LABEL CHECKPOINT (lose|win) [start FRAME]

Restores CHECKPOINT.mc0 (a live round) in a launch.sh run and decides every
round on time: the loser's life and the round timer set to 1, as EXP-0026
observe.py does. When the figure's palette routine 0x06022648 runs, it takes
LABEL-NNNN.png NNNN frames later, for the frames in SHOTS, while the main state
is 1.3 (continue) or 1.4 (GAME OVER, name entry); ``start FRAME`` presses Start
at that frame and adds shots right after it. For each shot it prints the state,
the human's ID, variant and classic mark, the CRAM shadow banks the figure uses
and the VDP1 sprites per bank. Exits 1 if no shot
shows state 1.4 or, with ``start``, the continue accepted (1.3.1.7), or if
``win`` reaches the continue screen (the match was lost).
"""

import sys
from collections import Counter
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "research/experiments/EXP-0025")]
import fight  # noqa: E402

sprites = import_module("research.experiments.EXP-0067.portraits").sprites
ACTIVE = (1, 2, 2, 1)
ROUTINE = "06022648"
SHOTS = (2, 10, 20, 40, 80, *range(160, 1441, 160), *range(1460, 1621, 20))
BANKS = (0x51, 0x60, 0x62, 0x63, 0x66, 0x67, 0x7A)
SCREENS = ((1, 3), (1, 4))
BUDGET = 25000


def main() -> None:
    run, label, checkpoint, result = Path(sys.argv[1]).resolve(), *sys.argv[2:5]
    life = {"lose": 0x4F5E0, "win": 0x4F9E0}[result]
    press = int(sys.argv[6]) if len(sys.argv) == 7 else 0
    if sys.argv[5:] and (sys.argv[5] != "start" or press <= 0):
        raise SystemExit(__doc__)
    pad = fight.Pad(run)
    agent = pad.agent
    agent.run()
    agent.command(f"loadstate {run / (checkpoint + '.mc0')}", "pause")
    agent.clear_events()
    agent.command("bpmode log", f"bp pc {ROUTINE}-{ROUTINE}")
    print("start", fight.snapshot(agent), flush=True)
    begin = fight.snapshot(agent)["frame"]
    won: set[tuple[int, int]] = set()
    while not any(f"PC={ROUTINE}" in line for line in agent.events()):
        state = fight.snapshot(agent)
        if state["frame"] - begin > BUDGET:
            raise SystemExit(f"no figure: {state}")
        turn = (agent.read("workramh", 0x4F3C7, 1)[0], state["ids"][1])
        if state["main"] == ACTIVE and turn not in won:
            won.add(turn)
            agent.write("workramh", life, bytes.fromhex("00010001"))
            agent.write("workramh", 0x4F3CD, b"\x01")
        pad.advance(1 if state["main"][1] in (3, 4) else 5)
    after = {press + n for n in (0, 6, 12, 20, 30, 45, 60, 90)} if press > 0 else set()
    at, late = 0, False
    # The press itself takes three frames, so a shot due in those is dropped.
    late_shots = {press + 1, press + 2, press + 3} if press else set()
    for frame in sorted({*SHOTS, *after} - late_shots):
        pad.advance(frame - at)
        at = frame
        state = fight.snapshot(agent)
        if state["main"][:2] not in SCREENS:
            break
        if result == "win" and state["main"][1] == 3:
            raise SystemExit(f"lost the match: {state}")
        if frame == press:
            pad.hold("start", 2)
            at += 3
            print("pressed Start at", frame, flush=True)
            continue
        path = run / f"{label}-{frame:04d}.png"
        path.unlink(missing_ok=True)
        agent.screenshot(path)
        late |= state["main"] == (1, 3, 1, 7) if press else state["main"][1] == 4
        slot = 0x4F584 + (0 if agent.read("workramh", 0x4F3AC, 1)[0] & 1 else 0x400)
        who = [agent.read("workramh", slot + o, 1).hex() for o in (0xA2, 0xCC, 0x11F)]
        print("shot", path.name, "main", *state["main"], "id variant mark", *who)
        drawn = Counter(b for b, *_ in sprites(agent.read("vdp1vram", 0, 0x80000)))
        print("drawn", {f"{bank:02X}": n for bank, n in sorted(drawn.items())})
        for bank in BANKS:
            row = agent.read("workramh", 0x53C0C + 32 * bank, 32)
            print(f"bank {bank:02X}", row.hex(), flush=True)
    print("end", fight.snapshot(agent), flush=True)
    if not late:
        raise SystemExit("the screen ended too early")


if __name__ == "__main__":
    main()
