"""Set each fighter's life, play on, and print every change (DRA-008).

usage: outs.py RUN-DIR STATE.mc0 P1 THIRD OPPONENT TIME FRAMES [KEYS]

RUN-DIR is a live run of EXP-0093's start.sh, STATE a fight's first frame from the
same image. "-" leaves a life or the time as it is; an opponent's life after "=" is set
once a partner is out. KEYS are pad 2's, in turn, with T for "toward the opponent":
T,T+a. Without them the CPU plays the partner. Saves a picture every 64 frames.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0093"))
import play as mode

G, SLOTS = 0x0604F384, (mode.P1, mode.THIRD, mode.P2)


def main() -> None:
    play = mode.Play(Path(sys.argv[1]))
    agent = play.agent
    play.load(Path(sys.argv[2]))
    play.pad.advance(90)
    for slot, value in zip(SLOTS, sys.argv[3:6], strict=True):
        if value != "-" and value[0] != "=":  # both ends of the bar, as EXP-0094 found
            agent.bus_write(slot + 0x5C, bytes([0, int(value)] * 2))
    if sys.argv[6] != "-":
        agent.bus_write(G + 0x49, bytes([int(sys.argv[6])]))
    keys = sys.argv[8].split(",") if len(sys.argv) > 8 else []
    later = sys.argv[5][1:] if sys.argv[5][0] == "=" else ""
    last = None
    for frame in range(8, int(sys.argv[7]) + 1, 8):
        if keys and frame % 24 == 0:
            x = [play.words(s + 0x10, 1)[0] for s in (mode.THIRD, mode.P2)]
            near = "right" if x[0] < x[1] else "left"
            names = keys[frame // 24 % len(keys)].split("+")
            play.pad.hold("+".join("2" + (near if n == "T" else n) for n in names), 6)
            play.pad.advance(2)
        else:
            play.pad.advance(8)
        lives = [
            int.from_bytes(agent.bus_read(s + 0x5C, 2), signed=True) for s in SLOTS
        ]
        if later and min(lives[:2]) < 0:
            agent.bus_write(mode.P2 + 0x5C, bytes([0, int(later)] * 2))
            later = ""
        row = (
            play.state().split(" life")[0],
            lives,
            [agent.bus_read(s + 4, 2).hex() for s in SLOTS],
            "result",
            agent.bus_read(G + 0x4C, 1).hex(),
            "wins",
            [agent.bus_read(s + 0xC6, 1).hex() for s in (mode.P1, mode.P2)],
        )
        if row != last:
            print(frame, *row, flush=True)
            last = row
        if frame % 64 == 0:
            play.snap(f"s{frame:04}")


if __name__ == "__main__":
    main()
