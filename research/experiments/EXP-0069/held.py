"""Hold single animation records of P1 Cammy on screen (EXP-0069).

usage: held.py RUN-DIR CHECKPOINT RECORD...

RUN-DIR is an EXP-0025 ``launch.sh`` run with CHECKPOINT.mc0, a live round with
Cammy as P1. For each RECORD (hex offset in ``PL1E0.Z``) it restores the
checkpoint, writes the address of the record before it to her object's ``+0x18``
and 1 to its frame countdown ``+0x39``, lets the game step to RECORD (it loads a
frame's cells only on a step) and keeps the countdown at 16 for 12 frames. Saves
held-RECORD.png and prints the frame entry the record names and how many sprites
use the overlay bank 0x51. The game does not show the records this way: this is
evidence for how a frame is drawn, not for when. Exits 1 if P1 is not Cammy or
the game is not on RECORD at the end.
"""

import struct
import sys
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
portraits = import_module("research.experiments.EXP-0067.portraits")
bh = import_module("research.experiments.EXP-0051.beret_hooks")
BASE = bh.Z_BASES[0]
P1, RAM = 0x4F584, 0x06000000


def main() -> None:
    if len(sys.argv) < 4:
        raise SystemExit(__doc__)
    run, checkpoint = Path(sys.argv[1]).resolve(), sys.argv[2]
    pad = portraits.fight.Pad(run)
    agent = pad.agent
    for word in sys.argv[3:]:
        record = int(word, 16)
        agent.run()  # a halted game cannot load a state
        agent.command(f"loadstate {run / (checkpoint + '.mc0')}", "pause")
        fighter = agent.read("workramh", P1 + 0xA2, 1)[0]
        mark = agent.read("workramh", P1 + 0x11F, 1)[0]
        want = (BASE + record).to_bytes(4, "big")
        before = (BASE + record - 12).to_bytes(4, "big")
        agent.write("workramh", P1 + 0x18, before)
        agent.write("workramh", P1 + 0x39, b"\1")
        for _ in range(12):
            pad.advance(1)
            agent.write("workramh", P1 + 0x39, b"\x10")
        if fighter != 0x1E or agent.read("workramh", P1 + 0x18, 4) != want:
            raise SystemExit(f"{word}: fighter {fighter:02X} or not on the record")
        offset = agent.read("workramh", BASE - RAM + record + 4, 2)
        drawn = portraits.sprites(agent.read("vdp1vram", 0, 0x80000))
        red = sum(bank == 0x51 for bank, *_ in drawn)
        path = run / f"held-{record:04X}.png"
        path.unlink(missing_ok=True)
        agent.screenshot(path)
        entry = bh.FRAMES[0] + struct.unpack(">h", offset)[0]
        print(
            f"record {record:04X} entry {entry:05X} mark {mark} red {red}", flush=True
        )


if __name__ == "__main__":
    main()
