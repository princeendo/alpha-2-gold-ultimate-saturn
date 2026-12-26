"""Count the frames whose picture does not hold together, with the fighters walking.

usage: late.py RUN FRAMES STATE...   RUN is a run of EXP-0093's start.sh; each STATE is
a fight saved on the same build. For each it prints how many vertical blanks found

- "cut": the sprites' drawing was cut off, so the background moved without them,
- "late": the game's frame was not done, so the last picture stays,
- "lines alone": it was not done, but the line scroll table was copied anyway.
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0093"))

import play

FRAME, DRAWN, LINES = 0x0600F32A, 0x0600F33C, 0x06023D42
LIFE, FULL, HOLD = 0x5C, bytes([0, 144, 0, 144]), 12


def main() -> None:
    game = play.Play(Path(sys.argv[1]))
    agent = game.agent
    for name in sys.argv[3:]:
        game.load(Path(name))
        game.pad.advance(20)
        places = " ".join(f"{pc:08X}-{pc:08X}" for pc in (FRAME, DRAWN, LINES))
        agent.command("bpmode log", f"bp pc {places}")
        agent.clear_events()
        blanks = cut = late = alone = 0
        done = 1
        for step in range(int(sys.argv[2]) // 4):
            for slot in (play.P1, play.P2, play.THIRD):
                agent.bus_write(slot + LIFE, FULL)
            keys = ("left+2right", "right+2left")[step // HOLD % 2]
            game.pad.keys(keys, 1)
            game.pad.advance(4)
            game.pad.keys(keys, 0)
            for event in agent.events():
                at = dict(re.findall(r"(\w+)=([0-9A-Fa-f]+)", event))
                pc, value = int(at["PC"], 16), int(at["R0"], 16)
                if pc == FRAME:
                    blanks, done = blanks + 1, value
                    late += value != 1
                elif pc == DRAWN:
                    cut += value != 1
                else:
                    alone += done != 1
            agent.clear_events()
        agent.command("bp pc")
        print(name, game.state())
        print(
            f"  {blanks} blanks: cut {cut}, late {late}, lines alone {alone}",
            flush=True,
        )


if __name__ == "__main__":
    main()
