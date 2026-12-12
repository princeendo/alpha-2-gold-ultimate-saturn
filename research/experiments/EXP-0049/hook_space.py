"""Candidate homes for a CAM-017 hook (CAM-016, EXP-0049 Task 1 step 7).

usage: hook_space.py FILES-DIR STATE

Lists runs of at least MIN bytes of one fill byte (``FF`` or ``00``) in the
built ``0.BIN``, ``PLAYER.Z`` and ``PL1E0.Z`` (skipping ``0x0600B98C..BFFF``),
the branch-shaped words (``bra``/``bsr``/``bt``/``bf``, as
EXP-0047 ``design_hooks.scan``) and 4-aligned literal-shaped longs anywhere in
those files that point into each run, and whether the run still holds its
fill byte in work RAM H of STATE (a live round: not used as data).
"""

import sys
from importlib import import_module
from pathlib import Path

MIN = 64
BASES = {"0.BIN": 0x06008000, "PLAYER.Z": 0x06075C00, "PL1E0.Z": 0x060A2C00}
RESERVED = (0x0600B98C, 0x0600BFFF)


def runs(data: bytes, minimum: int) -> list[tuple[int, int, int]]:
    """(start, end exclusive, fill byte) of FF/00 runs of at least ``minimum``."""
    out, at = [], 0
    while at < len(data):
        end = at
        while end < len(data) and data[end] == data[at]:
            end += 1
        if data[at] in (0x00, 0xFF) and end - at >= minimum:
            out.append((at, end, data[at]))
        at = end
    return out


def references(data: bytes, base: int, first: int, end: int) -> list[tuple]:
    """Branch-shaped words and aligned literal longs that point into
    ``first..end`` (file offsets); addresses are bus addresses."""
    lo, hi, out = base + first, base + end, []
    for off in range(0, len(data) - 1, 2):
        op = int.from_bytes(data[off : off + 2], "big")
        if op >> 12 in (0xA, 0xB):
            disp = (op & 0xFFF) - (0x1000 if op & 0x800 else 0)
        elif op >> 8 in (0x89, 0x8B, 0x8D, 0x8F):
            disp = (op & 0xFF) - (0x100 if op & 0x80 else 0)
        else:
            disp = None
        if disp is not None and not first <= off < end:
            target = base + off + 4 + 2 * disp
            if lo <= target < hi:
                out.append(("branch", base + off, target))
        if off % 4 == 0 and off + 4 <= len(data):
            value = int.from_bytes(data[off : off + 4], "big")
            if lo <= value < hi:
                out.append(("literal", base + off, value))
    return out


def main() -> None:
    files, state = Path(sys.argv[1]), Path(sys.argv[2])
    mcs = import_module("research.experiments.EXP-0047.palette_live").mcs
    st = mcs.parse_state(state.read_bytes())
    ram = st.sections["MAIN"]["WorkRAMH"]
    ram = ram if st.header.big_endian_data else mcs.swap_elements(ram, 2)
    blobs = {name: (files / name).read_bytes() for name in BASES}
    for name, data in blobs.items():
        base = BASES[name]
        for first, end, fill in runs(data, MIN):
            lo, hi = base + first, base + end
            if lo <= RESERVED[1] and hi > RESERVED[0]:
                continue
            refs = [
                r
                for other, d in blobs.items()
                for r in references(
                    d, BASES[other], lo - BASES[other], hi - BASES[other]
                )
            ]
            live = ram[lo - 0x06000000 : hi - 0x06000000]
            same = live == bytes([fill]) * len(live)
            print(
                f"{name} {lo:08X}-{hi - 1:08X} {end - first} bytes fill {fill:02X}"
                f" refs {len(refs)} live-unchanged {same}"
                + "".join(f"\n  {k} {a:08X} -> {t:08X}" for k, a, t in refs[:6])
            )


if __name__ == "__main__":
    main()
