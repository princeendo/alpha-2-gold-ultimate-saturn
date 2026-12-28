"""Play the 18 normals and forward with HP, to hit, be blocked and miss (EXP-0130).

usage: measure.py RUN STATE SIDE [NAME ...]

STATE is a fight where the two stand as a round starts. SIDE 1 or 2 attacks. For each
move: the frame the other is first touched, the life it costs, how long the attacker's
animation stands still (hitstop), and the frames until the attacker is free.
"""

import struct
import sys
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "research/experiments/EXP-0093"))
play = import_module("play")

PUNCH, KICK = {"LP": "x", "MP": "y", "HP": "z"}, {"LK": "a", "MK": "b", "HK": "c"}
MOVES = {
    f"{pose}{name}": (pose, key)
    for pose in ("", "c", "j")
    for name, key in (PUNCH | KICK).items()
}
MOVES["F+HP"] = ("f", "z")
JUMP = 20  # frames from the jump to the button, so that it is out on the way down


class Side:
    def __init__(self, p, number: int, right: bool) -> None:
        self.slot = (play.P1, play.P2)[number - 1]
        self.pad, self.mark = p.pad, "" if number == 1 else "2"
        self.forward, self.back = ("right", "left") if right else ("left", "right")

    def hold(self, on: int, *names: str) -> None:
        if names:
            self.pad.keys("+".join(self.mark + n for n in names), on)


def step(p, me: Side, other: Side) -> tuple[dict[str, int], dict[str, int]]:
    """One frame, then both sides, in one exchange with the emulator."""
    agent, out = p.agent, (p.run / "slots.bin").resolve()
    agent.frames(1)
    ask = f"read workramh {play.P1 - 0x06000000:X} 2048 {out}"
    while "halted=1" not in agent.command("status", ask, "status")[0]:
        pass
    data = out.read_bytes()
    return tuple(parse(data[s.slot - play.P1 :]) for s in (me, other))


def read(p, side: Side) -> dict[str, int]:
    return parse(p.agent.bus_read(side.slot, 0x160))


def parse(data: bytes) -> dict[str, int]:
    state, x, y = data[4:8], *struct.unpack_from(">h2xh", data, 0x10)
    life, count = (struct.unpack_from(">H", data, at)[0] for at in (0x5C, 0x38))
    step = struct.unpack_from(">I", data, 0x18)[0]
    return dict(
        state=int.from_bytes(state, "big"),
        x=x,
        y=y,
        life=life,
        count=count,
        step=step,
        special=data[0x152],
        dim=data[0x15D],
    )


def trial(p, me: Side, other: Side, pose: str, key: str, way: str) -> str:
    """``way`` is hit, block or miss."""
    if way != "miss":
        me.hold(1, me.forward)
        p.pad.advance(70)
        me.hold(0, me.forward)
        p.pad.advance(12)
    if pose == "j":
        me.hold(1, "up")
        p.pad.advance(4)
        me.hold(0, "up")
        p.pad.advance(JUMP)
    ground = read(p, me)["y"] if pose != "j" else 216
    held = {"c": ["down"], "f": [me.forward]}.get(pose, [])
    guard = [other.back, *(["down"] if pose == "c" else [])] if way == "block" else []
    me.hold(1, *held)
    p.pad.advance(8 if pose == "c" else 1)
    if guard and pose == "j":
        other.hold(1, *guard)
    before = read(p, other)
    me.hold(1, key)
    if guard and pose != "j":
        other.hold(1, *guard)
    touched = free = None
    still, last, hits = 0, None, 0
    life = before["life"]
    for frame in range(1, 110):
        a, b = step(p, me, other)
        if frame == 4:
            me.hold(0, key)
            if pose == "f":
                me.hold(0, *held)
        kind = b["state"] >> 16 & 0xFF
        if touched is None and kind:
            touched = frame
        if b["life"] < life:
            life, hits = b["life"], hits + 1
        now = (a["step"], a["count"], a["x"], a["y"])
        still = still + 1 if now == last and touched and not free else still
        last = now
        action = a["state"] >> 8 & 0xFF
        busy = action in (5, 7) or (action == 3)
        if free is None and frame > 3 and not busy and a["y"] >= ground:
            free = frame
        if free and frame > free + 25:
            break
    me.hold(0, *held)
    other.hold(0, *guard)
    lost = before["life"] - life
    return f"{way} touch {touched} hits {hits} life {lost} still {still} free {free}"


def main() -> None:
    run, state, number = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3])
    p = play.Play(run)
    me, other = Side(p, number, number == 1), Side(p, 3 - number, number == 2)
    for name in sys.argv[4:] or MOVES:
        out = []
        for way in ("hit", "block", "miss"):
            p.load(p.run / f"{state}.mc0")
            out.append(trial(p, me, other, *MOVES[name], way))
        print(f"P{number} {name:5}", " | ".join(out), flush=True)


if __name__ == "__main__":
    main()
