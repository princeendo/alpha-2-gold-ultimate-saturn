"""Log which of Cammy's frames show while she is thrown (EXP-0069).

usage: thrown.py RUN-DIR LABEL FIGHTER [alpha]

RUN-DIR is an EXP-0028 ``launch.sh`` run. Versus: P1 is FIGHTER (hex ID), P2
classic Cammy (one Start press on the CAMMY row; ``alpha``: none). P2 does her
three standing kicks, then P1 walks up and throws her with each strong button,
both ways, twice. Prints each animation record P2 shows (object ``+0x18``), its
frame entry, how long it stayed and how many sprites used the overlay bank 0x51
on its last frame. A record held for four frames is saved once, at its fourth, as
LABEL-RECORD.png. Exits 1 if she was never thrown,
or if the game took an SH-2 exception, left the round or stood still at the end.
"""

import struct
import sys
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
legs = import_module("research.experiments.EXP-0048.built_legs")
bh = import_module("research.experiments.EXP-0051.beret_hooks")
fw = import_module("research.experiments.EXP-0051.frame_watch")
sprites = import_module("research.experiments.EXP-0067.portraits").sprites
cp = legs.cp
BASE = bh.Z_BASES[1]


def main() -> None:
    run, label, fighter = Path(sys.argv[1]).resolve(), sys.argv[2], int(sys.argv[3], 16)
    alpha = sys.argv[4:] == ["alpha"]
    if sys.argv[4:] and not alpha:
        raise SystemExit(__doc__)
    cp.hooks = list  # nothing is poked, so the EXP-0045 files are not needed
    s = cp.Session(run, label, poke=False)
    s.arm()
    cp.boot(s)
    legs.versus_list(s, "T")
    cp.to_row(s, 1, fighter)
    cp.to_row(s, 2, 0x1E)
    if not alpha:
        s.presses(1, side=2)
    s.advance(30)
    got = (s.byte(cp.P1 + cp.ID), s.byte(cp.P2 + cp.ID), s.byte(cp.P2 + cp.MARK))
    if got != (fighter, 0x1E, 0 if alpha else 1):
        raise SystemExit(f"wrong fighters {got}")
    cp.versus_confirm(s)
    if not s.until(cp.ACTIVE, 4000, 5):
        raise SystemExit("no live round")
    s.advance(20)
    s.set_pcs(dict.fromkeys(cp.EXCEPTIONS, "exception"))  # drain() exits on a hit
    watch = fw.Watch(s, {}, 0)
    shown: dict[int, list[int]] = {}  # record: [frames, most overlay sprites]
    saved: set[int] = set()
    last, held, red = -1, 0, 0

    def step(tag: str) -> None:
        nonlocal last, held, red
        record = int.from_bytes(s.bus(cp.P2 + fw.RECORD, 4), "big") - BASE
        if record != last:
            if held:
                s.out(
                    f"record {last:04X} entry {entry_of(last):05X} {held} f red {red}"
                )
                old = shown.setdefault(last, [0, 0])
                shown[last] = [old[0] + held, max(old[1], red)]
            known = bh.RECORDS[0] <= record < bh.RECORDS[1]
            last, held = record if known else -1, 0
            if known:
                s.out(f"{tag}:")
        if last >= 0:
            held += 1
            # The sprite list lags the record; the last frame's count is kept.
            drawn = sprites(s.agent.read("vdp1vram", 0, 0x80000))
            red = sum(bank == 0x51 for bank, *_ in drawn)
            if held == 4 and last not in saved:
                saved.add(last)
                s.agent.screenshot(run / f"{label}-{last:04X}.png")
        s.advance(1)

    def entry_of(record: int) -> int:
        return bh.FRAMES[0] + struct.unpack(">h", s.bus(BASE + record + 4, 2))[0]

    def act(tag: str, keys: str, rest: int) -> None:
        s.keys(keys, 1)
        for _ in range(6):
            step(tag)
        s.keys(keys, 0)
        for _ in range(rest):
            step(tag)

    for button in ("2a", "2b", "2c"):
        act(button, button, 60)
    for _ in range(2):
        for direction in ("toward", "away"):
            for button in ("z", "c"):
                watch.close(side=1, near=0x24)
                act(
                    f"{direction}+{button}", watch.resolve(f"{direction}+{button}"), 150
                )
                s.route_write(cp.P2 + cp.LIFE, bytes.fromhex("00900090"), "P2 life")
    table = {r: v for r, v in sorted(shown.items()) if 0x6A98 <= r <= 0x6E04}
    print("thrown poses (record: frames, red sprites):")
    print(" ".join(f"{r:04X}:{n},{most}" for r, (n, most) in table.items()))
    if not table:
        raise SystemExit("she was never thrown")
    if s.main() != cp.ACTIVE or last < 0 or held >= 120:
        raise SystemExit(f"stopped: main {s.main()}, {last:04X} for {held} frames")


if __name__ == "__main__":
    main()
