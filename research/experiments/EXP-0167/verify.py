"""Live checks of the DRA-035 hardware reports on a muted 4 MiB Mednafen.

usage: verify.py RUN reentry [TIMES] | turn STATE | cost STATE | damage STATE
RUN is a folder of EXP-0093/start.sh. STATE is a checkpoint in it, saved by this same
build as a Go Solo round starts. Life, places and meters are set for a check and named.
"""

import struct
import sys
from importlib import import_module
from pathlib import Path

sys.path.insert(0, ".")
q = import_module("research.experiments.EXP-0161.verify")
vs = import_module("research.experiments.EXP-0150.list")
quit_ = import_module("research.experiments.EXP-0166.reentry")
v, P1, P2, THIRD = q.v, q.P1, q.P2, q.THIRD
X, LIFE, FACING, METER, LINK = 0x10, 0x5C, 0x150, 0xBE, 0x40
NAMES = {P1: "P1", P2: "P2", THIRD: "THIRD"}


def word(p, at):
    return struct.unpack(">h", p.agent.bus_read(at, 2))[0]


def put(p, at, value):
    p.agent.bus_write(at, struct.pack(">h", value))


def watch(p):
    p.agent.command("bpmode log", f"bp pc {v.arcade.FAULTS}")
    p.agent.clear_events()


def reentry(p, times="3"):
    """LIN-019: quit to the title and back to the list, then finish a match"""
    if not (p.run / "menu.mc0").exists():
        p.menu()
    p.load(p.run / "menu.mc0")
    p.row(2)
    p.pad.advance(480)
    watch(p)
    quit_.select(p)
    snap = p.snap
    for n in range(int(times)):
        p.snap = lambda name, n=n: snap(f"{name}-{n + 1}")  # never over another
        quit_.reenter(p)
        assert not p.agent.events()
        for prefix, (row, _, mark), side in (
            ("", (19, 4, 2), 0),
            ("2", (18, 30, 1), 1),
        ):
            for _ in range(20):
                if vs.side(p)[side][0] == row:
                    break
                p.press(prefix + "up", 20)
            for _ in range(3):
                if vs.side(p)[side][2] == mark:
                    break
                p.press(prefix + "start", 35)
        print("again", n + 1, vs.side(p), flush=True)
        assert vs.side(p) == [(19, 4, 2), (18, 30, 1)]
        for key, delay in (("a", 20), ("2a", 120), *[("a", 20), ("2a", 20)] * 2):
            p.pad.hold(key, 6)
            p.pad.advance(delay)
        p.press("a", 60)
        p.until((1, 1, 3, 0), 600)
        print("stage cursor", p.byte(vs.LIST + 1), "set to 0")  # it is remembered
        p.agent.bus_write(vs.LIST + 1, b"\0")
    p.press("a")
    p.until(vs.arcade.FIGHTING, 6000, 20)
    p.pad.advance(60)
    rounds = 0
    for _ in range(900):
        now = p.words(v.MAIN, 4)
        if now[:2] != (1, 2):
            break
        if now == v.FIGHTING and word(p, P2 + LIFE) > 1:
            put(p, P2 + LIFE, 0)
            put(p, P1 + X, word(p, P2 + X) - 40)
            p.press("x", 20)
            rounds += 1
        p.press("a", 12)
    snap("after-match")
    print("match over", p.state(), "hits", rounds, "faults", p.agent.events()[:2])
    assert p.words(v.MAIN, 4)[:2] != (1, 2) and not p.agent.events()


def turn(p, state):
    """DRA-038: does each CPU face P1, and does the second one's attack land?"""
    for lead_down in (False, True):
        for place in ("left", "right", "left corner", "right corner"):
            p.load(p.run / f"{state}.mc0")
            watch(p)
            p.pad.advance(20)
            if lead_down:
                v.v158.ko_slot(p, True, P2, [(P1, 100), (THIRD, 144)], False)
                p.pad.advance(60)
            right = place.startswith("left")  # P1 is left of them: they look left
            for _ in range(3):
                if "corner" in place:
                    put(p, P1 + X, 330 if right else 980)
                    p.pad.advance(30)
                x = word(p, P1 + X)
                put(p, THIRD + X, x + (90 if right else -90))
                if not lead_down:
                    put(p, P2 + X, x + (150 if right else -150))
                p.pad.advance(30)
            count = {P2: [0, 0], THIRD: [0, 0]}
            hits = 0
            for _ in range(200):
                v.set_life(p, P1, 140)  # with the life shown, or the bar crashes
                p.pad.advance(3)
                hits += word(p, P1 + LIFE) < 140
                for slot in (P2, THIRD):
                    gap = word(p, slot + X) - word(p, P1 + X)
                    if abs(gap) > 24:  # not as they pass each other
                        count[slot][p.byte(slot + FACING) != (gap < 0)] += 1
            assert p.words(v.MAIN, 4) == v.FIGHTING
            link = p.agent.bus_read(THIRD + LINK, 4).hex()
            how = "lead down" if lead_down else "both up"
            print(
                how,
                f"P1 {place}:",
                *(f"{NAMES[s]} faces P1 {a}, away {b};" for s, (a, b) in count.items()),
                f"hits {hits} link {link} faults {len(p.agent.events())}",
                flush=True,
            )


def cost(p, state):
    """DRA-041: quarter circles twice and 1, 2 or 3 punches, with 1, 2 or 3 bars"""
    for level, keys in ((1, "x"), (2, "x+y"), (3, "x+y+z")):
        for bars in range(level, 4):
            p.load(p.run / f"{state}.mc0")
            p.pad.advance(8)
            for step in ("down", "down+right", "right") * 2:
                p.pad.hold(step, 3)
            put(p, P1 + METER, 48 * bars)
            p.pad.hold("right+" + keys, 4)
            seen = [word(p, P1 + METER)]
            for _ in range(20):
                p.pad.advance(2)
                seen.append(word(p, P1 + METER))
            paid = 48 * bars - min(seen)
            print(f"level {level} at {bars} bars: cost {paid}", flush=True)
            assert paid == 48 * level


def damage(p, state):
    """DRA-042: P1's jab and fierce on each CPU, from the same places and waits"""
    for target, other in ((P2, THIRD), (THIRD, P2)):
        for key in ("x", "z"):
            out = []
            for wait in (4, 8, 12, 16, 20, 24):
                p.load(p.run / f"{state}.mc0")
                p.pad.advance(wait)
                x = word(p, P1 + X)
                put(p, target + X, x + 60)
                put(p, other + X, x + 230)
                before = word(p, target + LIFE)
                p.pad.hold(key, 4)
                p.pad.advance(24)
                out.append(before - word(p, target + LIFE))
            print(NAMES[target], f"{p.byte(target + 0xA2):02X}", key, out, flush=True)
    for slot, name in NAMES.items():
        print(
            name, "life", word(p, slot + LIFE), f"difficulty {p.byte(slot + 0xC7):02X}"
        )


if __name__ == "__main__":
    check = {"reentry": reentry, "turn": turn, "cost": cost, "damage": damage}
    check[sys.argv[2]](v.play.Play(Path(sys.argv[1])), *sys.argv[3:])
