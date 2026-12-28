"""Play Linn's specials and supers at each strength or level (LIN-005, EXP-0131).

usage: measure_specials.py RUN STATE SIDE [NAME ...]

STATE is as for EXP-0130's measure.py, with both gauges full for the supers. Each move
is played from where the two stand, or some steps nearer, and hits or is blocked.
Printed: hits, life lost, the frame of the first touch, the frames until the attacker is
free, and how far it went.
"""

import sys
from importlib import import_module
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0130"))
normals = import_module("measure")
play, Side, read, step = normals.play, normals.Side, normals.read, normals.step

QCF, QCB = ("d", "df", "f"), ("d", "db", "b")
P, K = ("x", "y", "z"), ("a", "b", "c")
MOVES = {
    "pistol": (QCF, P, 0),
    "anti-air": (("f", "d", "df"), P, 1),
    "senkuu": (QCB, P, 2),
    "cyclone": (QCB, K, 3),
    "knee": (QCF, K, 12),
    "barrage": (QCF * 2, P, 6),
    "hyper": (QCB * 2, P, 5),
    "rush": (QCF * 2, K, 4),
}
WALK = {"senkuu": 30, "cyclone": 30, "knee": 24}  # frames, to where it can hit
SUPERS = ("barrage", "hyper", "rush")


def trial(p, me, other, name: str, strength: int, block: bool) -> str:
    motion, buttons, number = MOVES[name]
    names = {"d": ("down",), "f": (me.forward,), "b": (me.back,)}
    names |= {"df": ("down", me.forward), "db": ("down", me.back)}
    keys = buttons[: strength + 1] if name in SUPERS else (buttons[strength],)
    if name in WALK:
        me.hold(1, me.forward)
        p.pad.advance(WALK[name])
        me.hold(0, me.forward)
        p.pad.advance(12)
    if name == "anti-air":  # the other jumps in, and cannot block
        other.hold(1, other.forward)
        p.pad.advance(8)
        other.hold(1, "up")
        p.pad.advance(4)
        other.hold(0, "up", other.forward)
        p.pad.advance(2)
    for way in motion:
        me.hold(1, *names[way])
        p.pad.advance(3)
        me.hold(0, *names[way])
    start, life = read(p, me)["x"], read(p, other)["life"]
    before, hits, touched, free, seen = life, 0, None, None, False
    held = names[motion[-1]]
    me.hold(1, *held, *keys)
    if block:
        other.hold(1, other.back, *(["down"] if name == "cyclone" else []))
    for frame in range(1, 320):
        a, b = step(p, me, other)
        if frame == 4:
            me.hold(0, *held, *keys)
        doing = a["state"] >> 8 & 0xFF in (7, 8)
        seen |= doing and a["special"] == number
        if touched is None and b["state"] >> 16 & 0xFF:
            touched = frame
        if b["life"] < life:
            life, hits = b["life"], hits + 1
        if free is None and seen and not doing:
            free, end = frame, a["x"]
        if free and frame > free + 40:
            break
    other.hold(0, other.back, "down")
    if not free:
        return "did not start" if not seen else "did not end"
    way = "block" if block else "hit"
    return (
        f"{way} touch {touched} hits {hits} life {before - life} free {free}"
        f" went {abs(end - start)}"
    )


def main() -> None:
    run, state, number = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3])
    p = play.Play(run)
    me, other = Side(p, number, number == 1), Side(p, 3 - number, number == 2)
    for name in sys.argv[4:] or MOVES:
        for strength in range(3):
            out = []
            for block in (False, True):
                p.load(p.run / f"{state}.mc0")
                out.append(trial(p, me, other, name, strength, block))
            print(f"P{number} {name:8} {strength + 1}", " | ".join(out), flush=True)


if __name__ == "__main__":
    main()
