"""Extract VDP2 colour RAM from a Mednafen 1.32.1 Saturn savestate.

usage: state_cram.py STATE.mc0 OUT.bin

The agent cannot read CRAM, but the gzip savestate stores it as the
4096-byte variable ``CRAM`` (little-endian 16-bit words). The output holds
the same 2048 words big-endian, as the SH-2 sees them.
"""

import gzip
import sys
from pathlib import Path


def cram(state: bytes) -> bytes:
    data = gzip.decompress(state)
    marker = b"\x04CRAM" + (4096).to_bytes(4, "little")
    start = data.find(marker)
    if start < 0 or data.find(marker, start + 1) >= 0:
        raise ValueError("expected exactly one 4096-byte CRAM variable")
    words = data[start + len(marker) : start + len(marker) + 4096]
    return b"".join(words[i + 1 : i + 2] + words[i : i + 1] for i in range(0, 4096, 2))


if __name__ == "__main__":
    Path(sys.argv[2]).write_bytes(cram(Path(sys.argv[1]).read_bytes()))
