"""Which WINNER pack's data chunk is in low work RAM (EXP-0065).

usage: winner_chunk.py RUN-DIR FILES-DIR[,FILES-DIR...] STATE...

For each STATE.mc0 of a launch.sh run, loads it and compares the 0x800 bytes
at ``0x002EB800`` (where the RAM-mode WINNER branch puts a ``CDMWUSxx.PAK``
data chunk) with the last 2,048-byte sector of every ``CDMWUS*.PAK`` in each
FILES-DIR (an extracted image). Prints the matching packs as
``FILES-DIR-NAME/PACK``, or ``none``.
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "EXP-0025"))
import fight  # noqa: E402

CHUNK, SIZE = 0x002EB800, 0x800


def main() -> None:
    if len(sys.argv) < 4:
        raise SystemExit(__doc__)
    run = Path(sys.argv[1]).resolve()
    packs = {}
    for files in map(Path, sys.argv[2].split(",")):
        found = sorted(files.glob("CDMWUS*.PAK"))
        if not found:
            raise SystemExit(f"no CDMWUS*.PAK in {files}")
        packs |= {f"{files.name}/{p.name}": p.read_bytes()[-SIZE:] for p in found}
    agent = fight.Pad(run).agent
    for state in sys.argv[3:]:
        agent.run()  # loadstate is refused while halted.
        agent.command(f"loadstate {run / (state + '.mc0')}", "pause")
        chunk = agent.bus_read(CHUNK, SIZE)
        hits = [name for name, tail in packs.items() if tail == chunk]
        print(state, " ".join(hits) or "none", flush=True)


if __name__ == "__main__":
    main()
