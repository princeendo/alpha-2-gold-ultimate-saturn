"""Report the game state stored in Mednafen checkpoints.

usage: state_check.py RUN-DIR STATE.mc0...

RUN-DIR is a running EXP-0025 launch.sh agent session for the same image
and cart. Each state is loaded, paused, and read: the four main-state words
at 0x0604F364, the round timer, both fighter IDs, and both life words
(EXP-0025 fight.snapshot). Screenshots from replay captures can show an
older frame, so checkpoints are judged by this instead.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0025"))
import fight


def main() -> None:
    run = Path(sys.argv[1]).resolve()
    agent = fight.Pad(run).agent
    for state in sys.argv[2:]:
        agent.run()
        agent.command(f"loadstate {Path(state).resolve()}", "pause")
        print(Path(state).parent.parent.parent.name, fight.snapshot(agent), flush=True)


if __name__ == "__main__":
    main()
