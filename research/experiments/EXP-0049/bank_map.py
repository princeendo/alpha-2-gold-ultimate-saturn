"""CRAM banks VDP1 uses, and banks zero in every state (EXP-0049 step 6).

usage: bank_map.py DUMP-GLOB

For each ``*.vdp1`` dump (``parts_leg.py``) and its ``.mc0`` state: the
16-colour banks any VDP1 part's pixels use (``frame_parts.banks_used``), and
the banks whose 16 CRAM words are zero in every state. VDP2 layers are not
parsed here: a zero bank is a candidate, not proven free.
"""

import glob
import struct
import sys
from importlib import import_module
from pathlib import Path

fp = import_module("research.experiments.EXP-0049.frame_parts")
draws = import_module("research.experiments.EXP-0040.trace_scene").draws
cram = import_module("research.experiments.EXP-0047.palette_live").cram


def main() -> None:
    dumps = sorted(Path(p) for p in glob.glob(sys.argv[1]))
    used, zero = set(), set(range(0, 0x800, 0x10))
    for d in dumps:
        v = d.read_bytes()
        used |= fp.banks_used(v, draws(v))
        words = struct.unpack(">2048H", cram(d.with_suffix(".mc0")))
        zero &= {b for b in range(0, 0x800, 0x10) if not any(words[b : b + 16])}
    fmt = lambda s: " ".join(f"{b:03X}" for b in sorted(s))  # noqa: E731
    print(f"dumps {len(dumps)}")
    print(f"VDP1 banks used ({len(used)}): {fmt(used)}")
    print(f"zero in every state ({len(zero)}): {fmt(zero)}")
    print(f"zero and not used by VDP1 ({len(zero - used)}): {fmt(zero - used)}")


if __name__ == "__main__":
    main()
