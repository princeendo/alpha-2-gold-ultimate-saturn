"""Read the WINNER portrait banks from a saved state (EXP-0065).

usage: winner_banks.py RUN-DIR STATE [--p2]

Loads STATE.mc0 in a launch.sh run, advances 5 frames and prints the
16 colour words of banks 0x6B-0x6F (``--p2``: 0x70-0x74, a P2-side winner)
from both CRAM shadows (``0x06053C0C``, ``0x06054C0C``; EXP-0056) and
whether the two hook banks (base + 3 and + 4) equal base + 1.
"""

import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "EXP-0025"))
import fight  # noqa: E402

SHADOWS = (0x53C0C, 0x54C0C)


def main() -> None:
    if len(sys.argv) < 3 or sys.argv[3:] not in ([], ["--p2"]):
        raise SystemExit(__doc__)
    run, state = Path(sys.argv[1]).resolve(), sys.argv[2]
    base = 0x70 if sys.argv[3:] == ["--p2"] else 0x6B
    pad = fight.Pad(run)
    agent = pad.agent
    agent.run()
    agent.command(f"loadstate {run / (state + '.mc0')}", "pause")
    pad.advance(5)
    for shadow in SHADOWS:
        banks = {}
        for bank in range(base, base + 5):
            raw = agent.read("workramh", shadow + bank * 32, 32)
            banks[bank] = struct.unpack(">16H", raw)
            print(f"{shadow:05X} {bank:02X}", " ".join(f"{w:04X}" for w in banks[bank]))
        m, beret, eye = base + 1, base + 3, base + 4
        print(
            f"{shadow:05X} {beret:02X}=={m:02X} {banks[beret] == banks[m]}",
            f"{eye:02X}=={m:02X} {banks[eye] == banks[m]}",
        )


if __name__ == "__main__":
    main()
