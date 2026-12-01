"""Temporarily ask P2 Lariat to play the smaller relocated Zangief tone."""

import argparse
import struct
import time
from importlib import import_module
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("agent_dir", type=Path)
    args = parser.parse_args()
    import_module("research.experiments.EXP-0011.overlay")
    agent = import_module("agent").Agent(args.agent_dir)
    for _ in range(120):
        record = agent.read("scspram", 0x520, 16)
        base, _, address, size = struct.unpack(">4I", record)
        if base >> 24 == 2 and size & 0xFFFFF == 0x8B6:
            break
        time.sleep(0.025)
    else:
        raise ValueError("expected Zangief's live P2 sequence region")
    sequence_base = address & 0xFFFFF
    sequence = agent.read("scspram", sequence_base, size & 0xFFFFF)
    writes = []
    for selector in (19, 41):
        offset = struct.unpack_from(">I", sequence, 2 + 4 * selector)[0]
        for position in (28, 44):
            note = offset + position
            if sequence[note : note + 2] != b"\x50\x7f":
                raise ValueError(f"unexpected Lariat note at {note:#x}")
            writes.append(f"write scspram {sequence_base + note:X} 4e")
    agent.command(*writes)
    print(f"probe uses note 0x4E in both Lariat sequences at {sequence_base:#x}")


if __name__ == "__main__":
    main()
