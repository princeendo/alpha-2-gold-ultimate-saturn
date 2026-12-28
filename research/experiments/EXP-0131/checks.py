"""What else must hold while Linn uses her specials and supers (LIN-005, EXP-0131).

usage: checks.py RUN STATE SIDE [CHECK ...]

STATE is as for measure_specials.py: both gauges full. For each super at its third
level: the peak of the list of drawing commands, the dimming and the count of her shots
at the end, and what a K.O. by it arms. Then a Custom Combo with specials in it, an
Alpha Counter, and a throw each way. Last, two minutes with the CPU on both sides, and
the moves it chose.
"""

import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import measure_specials as measure

play, Side = measure.play, measure.Side
LIST, FIRST, LAST = 0x06056038, 300, 1022  # 32 bytes a command
MARK = b"\xde\xad\xbe\xef"
SHOTS, DIM, METER, LIFE, CPU = 0x238, 0x15D, 0xBE, 0x5C, 0xC5


def mark_list(p) -> None:
    """Mark the commands from ``FIRST`` on; ``peak`` finds the first still marked."""
    p.agent.bus_write(LIST + 32 * FIRST, MARK.ljust(32, b"\0") * (LAST - FIRST))


def peak(p) -> int:
    data = p.agent.bus_read(LIST + 32 * FIRST, 32 * (LAST - FIRST))
    used = [i for i in range(LAST - FIRST) if data[32 * i :][:4] != MARK]
    return FIRST + used[-1] + 1 if used else FIRST


def do(p, side, motion, *buttons: str) -> None:
    ways = {"d": ("down",), "f": (side.forward,), "b": (side.back,)}
    ways |= {"df": ("down", side.forward), "db": ("down", side.back)}
    for way in motion:
        side.hold(1, *ways[way])
        p.pad.advance(3)
        side.hold(0, *ways[way])
    side.hold(1, *ways[motion[-1]] if motion else (), *buttons)
    p.pad.advance(4)
    side.hold(0, *ways[motion[-1]] if motion else (), *buttons)


def clean(p, side) -> str:
    return f"dim {p.byte(side.slot + DIM)} shots {p.byte(side.slot + SHOTS)}"


def life(p, side) -> int:
    return p.words(side.slot + LIFE, 1)[0]


def supers(p, me, other, state: Path) -> None:
    for name in measure.SUPERS:
        motion, buttons, _ = measure.MOVES[name]
        p.load(state)
        mark_list(p)
        do(p, me, motion, *buttons)
        dims = set()
        for _ in range(70):
            p.pad.advance(5)
            dims.add(p.byte(me.slot + DIM))
        print(f"{name}: peak {peak(p)} commands, dimmed {dims}, then {clean(p, me)}")
        p.load(state)
        p.agent.bus_write(other.slot + LIFE, b"\0\3")
        do(p, me, motion, *buttons)
        armed = 0
        for _ in range(40):
            p.pad.advance(5)
            armed = max(armed, p.byte(play.G + 0x64))
        print(f"{name}: K.O. arms {armed:X}", flush=True)


def custom(p, me, other, state: Path) -> None:
    p.load(state)
    me.hold(1, me.forward)
    p.pad.advance(30)
    me.hold(0, me.forward)
    mark_list(p)
    before, meter = life(p, other), p.words(me.slot + METER, 1)[0]
    do(p, me, (), "z", "c")  # HP and HK, as for stock Chun-Li
    p.pad.advance(30)
    for motion, button in ((measure.QCF, "x"), (measure.QCB, "z"), (measure.QCB, "c")):
        do(p, me, motion, button)
        p.pad.advance(30)
    p.pad.advance(240)
    print(
        f"custom combo: meter {meter} to {p.words(me.slot + METER, 1)[0]}, life"
        f" {before} to {life(p, other)}, peak {peak(p)}, then {clean(p, me)}"
    )


def counter(p, me, other, state: Path) -> None:
    """The other walks in and strikes; we block, then back, down-back, down and P."""
    p.load(state)
    other.hold(1, other.forward)
    p.pad.advance(66)
    other.hold(0, other.forward)
    p.pad.advance(6)
    me.hold(1, me.back)
    other.hold(1, "z")
    seen, meter = set(), p.words(me.slot + METER, 1)[0]
    for _ in range(60):
        p.pad.advance(1)
        if measure.read(p, me)["state"] >> 16 & 0xFF:
            break
    other.hold(0, "z")
    p.pad.advance(4)
    before = life(p, other)
    me.hold(0, me.back)
    do(p, me, ("b", "db", "d"), "z")
    for _ in range(80):
        p.pad.advance(1)
        seen.add(measure.read(p, me)["special"])
    print(
        f"alpha counter: specials {seen}, meter {meter} to"
        f" {p.words(me.slot + METER, 1)[0]}, life {before} to {life(p, other)}"
    )


def throws(p, me, other, state: Path) -> None:
    for a, b, who in ((me, other, "she throws"), (other, me, "she is thrown")):
        p.load(state)
        a.hold(1, a.forward)
        p.pad.advance(70)
        before = life(p, b)
        a.hold(1, "z")
        p.pad.advance(5)
        a.hold(0, "z", a.forward)
        p.pad.advance(200)
        print(f"{who}: life {before} to {life(p, b)}, {p.state()}", flush=True)


def cpu(p, me, other, state: Path, frames: int = 7200) -> None:
    p.load(state)
    mark_list(p)
    used, last = Counter(), {}
    for side in (me, other):
        p.agent.bus_write(side.slot + CPU, b"\1")
    for frame in range(frames):
        if frame % 300 == 0:
            for side in (me, other):
                # The life bar's end too, or the console resets (D-117).
                p.agent.bus_write(side.slot + LIFE, b"\0\x90\0\x90")
                p.agent.bus_write(side.slot + METER, b"\0\x90")
        for name, a in zip(
            ("she", "the other"), measure.step(p, me, other), strict=True
        ):
            move = a["state"] >> 8 & 0xFF, a["special"]
            if move[0] in (7, 8) and last.get(name) != move:
                used[name, *move] += 1
            last[name] = move
    print(f"CPU: peak {peak(p)}, {p.state()}, then {clean(p, me)}, {clean(p, other)}")
    for (name, kind, number), times in sorted(used.items()):
        print(
            f"  {name}: {'super' if kind == 8 else 'special'} {number}, {times} times"
        )


def main() -> None:
    p, number = play.Play(Path(sys.argv[1])), int(sys.argv[3])
    me, other = Side(p, number, number == 1), Side(p, 3 - number, number == 2)
    state = p.run / f"{sys.argv[2]}.mc0"
    checks = (supers, custom, counter, throws, cpu)
    for check in [c for c in checks if c.__name__ in sys.argv[4:] or not sys.argv[4:]]:
        check(p, me, other, state)


if __name__ == "__main__":
    main()
