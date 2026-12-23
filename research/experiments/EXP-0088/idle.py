"""Count frame-wait loops per frame in live fights (DRA-001).

usage: idle.py RUN-DIR STATE.mc0 [STATE.mc0 ...]

RUN-DIR is a live EXP-0028 launch.sh run. Each state plays 100 frames of
scripted P1 input, logging every fifth. The game waits for the next frame in
loops that read ``0x060536F0`` or ``0x060536F2``; the debugger logs one line per
read. A round of the loop is four instructions, taken as 7 cycles, against
477,700 cycles in a frame. That makes the percentage an estimate; the counts are
measured.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0028"))
import pads

KEYS = (
    *("x", "", "right", "right", "a", "", "down+right", "x", "b", ""),
    *("up+right", "", "c", "a", "", "z", "left", "x", "", ""),
)


def main() -> None:
    run = Path(sys.argv[1]).resolve()
    pad = pads.Pad(run)
    agent = pad.agent
    log = run / "agent" / "events.log"
    for state in sys.argv[2:]:
        agent.run()
        agent.command(f"loadstate {Path(state).resolve()}", "pause")
        pad.advance(3)
        agent.clear_events()
        counts = []
        for frame in range(100):
            key = KEYS[frame // 5]
            if key and frame % 5 in (0, 3):
                pad.keys(key, int(frame % 5 == 0))
            if frame % 5 != 4:
                pad.advance(1)
                continue
            agent.command("bpmode log", "bp read 060536F0-060536F3")
            pad.advance(1)
            agent.command("bp read")
            counts.append(log.read_text().count("\n") if log.exists() else 0)
            agent.clear_events()
        shot = pads.fight.snapshot(agent)
        order = sorted(counts)
        idle = [round(order[i] * 7 / 4777) for i in (0, 5, 10)]
        name = f"{Path(state).parent.name}/{Path(state).name}"
        print(name, "ids", shot["ids"], "life", shot["life"])
        print(
            "  loops min/quartile/median",
            order[0],
            order[5],
            order[10],
            "idle %",
            *idle,
        )


if __name__ == "__main__":
    main()
