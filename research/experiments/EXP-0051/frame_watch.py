"""Which scripted moves show Cammy's uncovered beret frames (CAM-017 follow-up).

usage: frame_watch.py RUN-DIR LABEL

RUN-DIR is an EXP-0028 ``launch.sh`` run of ``build/EXP-0051/image``. Versus:
P1 classic Cammy (CAMMY row, one Start press), P2 fighter 09. Each scenario
steps one frame at a time and reads P1's animation record pointer
(object ``+0x18``) and the frame entry it names. Prints, per scenario, the
frames spent on a covered (relocated) entry, on an uncovered beret entry
(``uncovered.py`` index) and on other stock entries, and snaps the first
frame of each uncovered entry seen.
"""

import struct
import sys
from collections import Counter
from importlib import import_module
from pathlib import Path

legs = import_module("research.experiments.EXP-0048.built_legs")
un = import_module("research.experiments.EXP-0051.uncovered")
bh = import_module("research.experiments.EXP-0051.beret_hooks")
bm = import_module("research.experiments.EXP-0051.beret_masks")
sc = import_module("research.experiments.EXP-0049.set_census")
cp = legs.cp

ROOT = Path(__file__).resolve().parents[3]
BASE = bh.Z_BASES[0]
RECORD = 0x18  # object field: the current animation record (absolute)
CLOSE = 0x40


class Watch:
    def __init__(self, s, uncovered: dict[int, int], table: int):
        self.s, self.uncovered, self.table = s, uncovered, table
        self.seen: set[int] = set()
        self.stock: Counter = Counter()  # stock entries without masked cells

    def entry(self) -> int | None:
        rec = int.from_bytes(self.s.bus(cp.P1 + RECORD, 4), "big") - BASE
        if not bh.RECORDS[0] <= rec < bh.RECORDS[1]:
            return None
        rel = struct.unpack(">h", self.s.bus(BASE + rec + 4, 2))[0]
        return bh.FRAMES[0] + rel

    def step(self, counts: Counter, tag: str) -> None:
        at = self.entry()
        if at is None:
            counts["no record"] += 1
        elif at >= self.table:
            counts["covered"] += 1
        elif at in self.uncovered:
            k = self.uncovered[at]
            counts[f"uncovered #{k}"] += 1
            if k not in self.seen:
                self.seen.add(k)
                self.s.snap(f"{tag}-u{k:02d}")
        else:
            counts["stock, no beret"] += 1
            self.stock[at] += 1
        self.s.advance(1)

    def run(self, tag: str, script: list[tuple[str, int]], tail: int = 90) -> None:
        """script: (keys or 'wait', frames held); P2 keys carry the '2' prefix."""
        counts: Counter = Counter()
        for keys, frames in script:
            if keys != "wait":
                self.s.keys(self.resolve(keys), 1)
            for _ in range(frames):
                self.step(counts, tag)
            if keys != "wait":
                self.s.keys(self.resolve(keys), 0)
        for _ in range(tail):
            self.step(counts, tag)
        self.s.out(
            f"scenario {tag}: "
            + ", ".join(f"{k} {v}" for k, v in sorted(counts.items()))
        )

    def resolve(self, keys: str) -> str:
        x1, x2 = self.s.x_of(cp.P1), self.s.x_of(cp.P2)
        p1_toward = "right" if x2 > x1 else "left"
        p2_toward = "left" if x2 > x1 else "right"
        swap = {
            "toward": p1_toward,
            "away": {"right": "left", "left": "right"}[p1_toward],
            "2toward": "2" + p2_toward,
            "2away": "2" + {"right": "left", "left": "right"}[p2_toward],
        }
        return "+".join(swap.get(k, k) for k in keys.split("+"))

    def close(self, side: int = 2, near: int = CLOSE) -> None:
        for _ in range(60):
            if abs(self.s.x_of(cp.P1) - self.s.x_of(cp.P2)) <= near:
                break
            self.s.press(self.resolve("2toward" if side == 2 else "toward"), 4)
        self.s.advance(10)


def main() -> None:
    run, label = Path(sys.argv[1]).resolve(), sys.argv[2]
    files = ROOT / "build/EXP-0048/image-files"
    z, _cha, _tiles, _frames = sc.load(files)
    masks = bm.unpack((ROOT / "build/EXP-0051/masks/masks.bin").read_bytes(), bm.NCELLS)
    uncovered = {at: k for k, (at, _e, _r) in enumerate(un.uncovered(z, masks))}
    table = struct.unpack_from(">I", z, bh.DESCRIPTOR)[0] - BASE  # stock table start
    s = legs.Built(run, label, control=False)
    s.arm()
    cp.boot(s)
    legs.versus_list(s, "F")
    cp.to_row(s, 1, 0x1E)
    cp.to_row(s, 2, 0x09)
    s.presses(1, side=1)
    s.advance(30)
    s.check(
        "P1 classic Cammy",
        (s.byte(cp.P1 + cp.ID), s.byte(cp.P1 + cp.MARK)) == (0x1E, 1),
    )
    cp.versus_confirm(s)
    s.begin("F-fight", classic=1)
    s.check("live", s.until(cp.ACTIVE, 4000, 5))
    s.advance(20)
    w = Watch(s, uncovered, table)
    w.run("idle", [("wait", 120)], tail=0)
    for n in range(3):
        w.close()
        w.run(f"p2-sweep{n}", [("2down+2c", 6)], tail=120)
    for n in range(3):
        w.close(near=0x24)
        w.run(f"p2-throw{n}", [("2toward+2c", 6)], tail=150)
    for n in range(2):
        w.run(f"p2-jumpin{n}", [("2up+2toward", 4), ("wait", 12), ("2c", 6)], tail=120)
    for name, seq in cp.MOVES.items():
        steps = (i.partition(":") for i in seq.split(","))
        script = [(k, int(f)) for k, _, f in steps]
        w.run(f"p1-{name}", script, tail=120)
    for n in range(2):
        w.close(side=1)
        w.run(f"p1-throw{n}", [("toward+z", 6)], tail=150)
    w.run("p1-sweep", [("down+c", 6)], tail=90)
    w.run("p1-jump", [("up+toward", 4)], tail=60)
    w.run("p1-crouch-block", [("down+away", 60)], tail=30)
    s.route_write(cp.P1 + cp.LIFE, b"\0\x01\0\x01", "P1 life 1")
    w.close()
    w.run("p2-ko", [("2down+2c", 6)], tail=900)  # KO fall, lose, round 2 intro
    s.check("round 2 live", s.until(cp.ACTIVE, 1200, 5))
    s.route_write(cp.P2 + cp.LIFE, b"\0\x01\0\x01", "P2 life 1")
    w.close(side=1)
    w.run("p1-win", [("down+c", 6)], tail=900)  # P2 KO, Cammy's win pose
    s.out(f"uncovered entries seen: {sorted(w.seen)}")
    s.out(
        "stock entries seen: "
        + " ".join(f"{a:X}:{n}" for a, n in sorted(w.stock.items()))
    )
    s.end_phase()
    s.tsv.close()
    s.out(f"done frame {s.frame} failures {len(s.failures)}: {'; '.join(s.failures)}")


if __name__ == "__main__":
    main()
