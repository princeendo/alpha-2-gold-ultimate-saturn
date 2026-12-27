"""Every fighter's place, throw flag and target, frame by frame, as the partner throws.

usage: partner_throw.py RUN STATE FILES P1-KEYS [NAME=X ...] [shots]

RUN is a run of EXP-0093's start.sh, STATE a save state in a fight and FILES the disc's
files, since the debugger cannot read the cartridge, where the partner's are. Pad 2
walks the partner up to the opponent and throws. P1-KEYS is what pad 1 does meanwhile, a
frame each: "-" for nothing, or "a,-". P1=X, P2=X and P3=X place the fighters first.
``by1`` has P1 throw instead. ``shots`` saves a picture every four frames of the throw.
The last column is how far the held opponent is from the place that the thrower's own
table gives.
"""

import itertools
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0093"))

import play

SLOTS = {"P1": play.P1, "P2": play.P2, "P3": play.THIRD}
NAMES = {address: name for name, address in SLOTS.items()}
THROW, LINK, CAMERA = 0x73, 0x40, 0x06053548
P1_TABLE, PARTNER_TABLE, PLACES = 0x0600C000, 0x0609FFC0, 0x24
P1_CODE, CART = 0x060A2C00, 0x02480000


def off(game: play.Play, files: Path, thrower: int, table: int) -> tuple[int, int]:
    """0x0607A620: six bytes a pose for each opponent, x and y first."""
    agent = game.agent
    name = f"PL{game.byte(thrower + 0xA2):02X}0.Z"
    code = (files / name).read_bytes()

    def read(at: int, size: int) -> bytes:
        if at >> 24 == 2:  # the third's, moved from P1_CODE
            return code[at - CART :][:size]
        return bytes(agent.bus_read(at, size))

    def long(at: int) -> int:
        value = int(struct.unpack(">I", read(at, 4))[0])
        moved = at >> 24 == 2 and P1_CODE <= value < P1_CODE + len(code)
        return value + CART - P1_CODE if moved else value

    rows = long(long(table + PLACES) + 4 * game.byte(play.P2 + 0xA2))
    pose = read(long(thrower + 0x88) + 8, 1)[0]
    dx, dy = struct.unpack(">2h", read(rows + 6 * pose, 4))
    if game.byte(thrower + 0x0B):
        dx = -dx
    x, y, px, py = (
        struct.unpack(">h", agent.bus_read(slot + at, 2))[0]
        for slot in (thrower, play.P2)
        for at in (0x10, 0x14)
    )
    return px - x - dx, py - y + dy


def main() -> None:
    run = Path(sys.argv[1])
    game = play.Play(run)
    agent = game.agent
    game.load(Path(sys.argv[2]))
    keys = sys.argv[4].split(",")
    for word in sys.argv[5:]:
        if "=" in word:
            name, x = word.split("=")
            agent.bus_write(SLOTS[name] + 0x10, struct.pack(">h", int(x)))
    who, port = (0, "") if "by1" in sys.argv else (2, "2")
    thrower, table = (play.THIRD, PARTNER_TABLE) if who else (play.P1, P1_TABLE)
    after = began = checked = wrong = start = length = 0
    last = ""
    cameras: list[int] = []
    for t in range(400):
        x = [game.words(s + 0x10, 1)[0] for s in SLOTS.values()]
        near = "right" if x[who] < x[1] else "left"
        held = [k for k in keys[t % len(keys)].split("+") if k != "-"]
        if not began:
            held += [port + near] + ([port + "c"] if t % 6 < 2 else [])
        if held:
            game.pad.hold("+".join(held), 1)
        else:
            game.pad.advance(1)
        row: list[str] = []
        for name, slot in SLOTS.items():
            raw = agent.bus_read(slot, 0x160)
            px, py = struct.unpack_from(">h2xh", raw, 0x10)
            link = NAMES.get(struct.unpack_from(">I", raw, LINK)[0], "?")
            life = struct.unpack_from(">h", raw, 0x5C)[0]
            row.append(
                f"{name} {px:4} {py:4} {raw[4:8].hex()}"
                f" {raw[THROW]:02X}>{link} {life:3}"
            )
        flag = game.byte(play.P2 + THROW) == 0xFF and game.words(
            play.P2 + LINK, 2
        ) == divmod(thrower, 0x10000)
        if flag and not began:
            began, start = t, int(agent.status()["frame"])
        if began:
            after = 0 if flag else after + 1
            (cam,) = game.words(CAMERA, 1)
            cameras.append(cam)
            now = " | ".join(row) + f" | camera {cam}"
            if flag:
                away = off(game, Path(sys.argv[3]), thrower, table)
                length = int(agent.status()["frame"]) - start + 1
                checked, wrong = checked + 1, wrong + (away != (0, 0))
                now += f" | off {away}"
            if now != last:
                print(t - began, now, flush=True)
            last = now
            if "shots" in sys.argv and (t - began) % 4 == 0:
                game.snap(f"throw{t - began:03d}")
            if after > 25:
                break
    print(
        f"{wrong} of {checked} looks in the wrong place, held for {length} frames",
        flush=True,
    )
    steps = [b - a for a, b in itertools.pairwise(cameras)]
    turns = sum(a * b < 0 for a, b in itertools.pairwise(filter(None, steps)))
    print(f"camera steps {min(steps)} to {max(steps)}, turned round {turns} times")


if __name__ == "__main__":
    main()
