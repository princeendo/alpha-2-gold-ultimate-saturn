"""Print the human mask of a saved state (EXP-0065).

usage: human_mask.py RUN-DIR STATE

Loads STATE.mc0 in a launch.sh run and prints ``0x0604F39F`` (bit 0 P1
human, bit 1 P2 human; 3 in Versus) and each slot's ``+0x00B`` byte (printed as
``human``, but its meaning is not established: it does not mark a human side).
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "EXP-0025"))
import fight  # noqa: E402

MASK, SLOTS = 0x4F39F, (0x4F584, 0x4F984)


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    run, state = Path(sys.argv[1]).resolve(), sys.argv[2]
    agent = fight.Pad(run).agent
    agent.run()
    agent.command(f"loadstate {run / (state + '.mc0')}", "pause")
    print(f"mask {agent.read('workramh', MASK, 1)[0]}")
    for side, slot in enumerate(SLOTS, 1):
        print(f"P{side} human {agent.read('workramh', slot + 0x0B, 1)[0]}")


if __name__ == "__main__":
    main()
