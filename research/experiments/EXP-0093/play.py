"""Drive Dramatic Battle from a start.sh run, one step at a time.

usage: play.py RUN-DIR STEP...

``menu``         from power-on or the title to Mode Select, saved as menu.mc0
``row N``        move the cursor to row N (1 is ARCADE MODE) and confirm
``pick ID[,ID] [KEY]``  choose this fighter with KEY: its number in hexadecimal,
                 ``+N`` for N presses of Start there, or ``cammy`` or ``classic``;
                 the second is the partner
``wait MAX``     until a fight's first frame of play
``fight N P1 P2`` play N frames; P1 and P2 are lists of holds as in EXP-0091's
                 watch.py, ``-`` for none
``speed N P1 P2`` the same, counting the game's main loops against frames
``until MAJOR.STEP MAX``  until that main state
``weak SIDE``    leave Bison (2) or the partners (1) one point of life
``win MAX P1``   play until the match is over, P1's side full, P2 at one point
``course P1``    win every match until the title, with a state, a picture and the
                 speed of each; what comes between is logged as ``watch`` does
``watch N``      N frames without input: each new main state, and a picture of it
``as ID``        make P1 this fighter, before a fight loads
``poke ADDR HEX`` write bytes; ADDR may be ``p1+N`` or ``p2+N``, N hexadecimal
``hooks``        print five of the addresses the mode changes in a fight
``idle N``, ``press NAMES``, ``snap NAME``, ``save NAME``, ``load NAME``, ``state``
"""

import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0028"))
import pads

MAIN, G, P1, P2, THIRD = 0x0604F364, 0x0604F384, 0x0604F584, 0x0604F984, 0x0609FB10
FLAG = 52


class Play:
    def __init__(self, run: Path) -> None:
        self.run = run.resolve()
        self.pad = pads.Pad(self.run)
        self.agent = self.pad.agent

    def words(self, at: int, count: int) -> tuple[int, ...]:
        return struct.unpack(f">{count}H", self.agent.bus_read(at, 2 * count))

    def byte(self, at: int) -> int:
        return self.agent.bus_read(at & ~1, 2)[at & 1]

    def state(self) -> str:
        life = [self.words(s + 0x5C, 1)[0] for s in (P1, P2, THIRD)]
        ids = [self.byte(s + 0xA2) for s in (P1, P2, THIRD)]
        return (
            f"main {self.words(MAIN, 4)} life {life} ids "
            + " ".join(f"{i:02X}" for i in ids)
            + f" flag {self.byte(G + 52)} stage {self.words(G + 0x40, 1)[0]:X}"
        )

    def snap(self, name: str) -> None:
        self.agent.screenshot(self.run / f"{name}.png")

    def save(self, name: str) -> None:
        self.agent.run()
        self.agent.savestate(self.run / f"{name}.mc0")
        self.agent.pause()

    def load(self, path: Path) -> None:
        self.agent.run()
        self.agent.command(f"loadstate {path.resolve()}", "pause")

    def press(self, names: str, rest: int = 20) -> None:
        self.pad.hold(names, 4)
        self.pad.advance(rest)

    def menu(self) -> None:
        """Mode Select runs 0x06027EDC every frame."""
        self.agent.command("bpmode log", "bp pc 06027EDC-06027EDC")
        self.agent.clear_events()
        for _ in range(80):
            self.press("start", 40)
            if self.agent.events():
                break
        else:
            raise RuntimeError("no Mode Select")
        self.agent.command("bp pc")
        self.pad.advance(30)
        self.save("menu")

    def row(self, want: int) -> None:
        # The cursor starts where it last was, and nothing keeps its place.
        for _ in range((want - self.byte(0x0604F375)) % 8):
            self.press("down", 12)
        self.press("a")

    def until(self, main: tuple[int, ...], limit: int, step: int = 5) -> int:
        for t in range(0, limit, step):
            if self.words(MAIN, len(main)) == main:
                return t
            self.pad.advance(step)
        raise RuntimeError(f"{main} not reached: {self.state()}")

    def wait(self, limit: int) -> None:
        self.until((1, 2, 2, 1), limit, 10)

    def pick(self, key: str, *names: str) -> None:
        """P1's fighter, and the partner where the mode asks for one (EXP-0101)."""
        self.until((1, 1, 2, 0), 1500, 20)
        self.pad.advance(40)
        for i, name in enumerate(names):
            code = {"cammy": "0A+2", "classic": "0A+3"}.get(name, name)
            square, _, starts = code.partition("+")
            fighter = int(square, 16)
            # The partner is picked with the second cursor since EXP-0143.
            slot = P2 if self.byte(G + 7) & 2 else P1
            if self.byte(G + 0x30):  # Training: P2's comes after P1's
                slot = P2 if self.byte(G + 27) & 1 else P1
            for move in range(48):
                if self.byte(slot + 0xA2) == fighter:
                    break
                self.pad.hold("down" if move % 8 == 7 else "right", 6)
                self.pad.advance(14)
            else:
                raise RuntimeError(f"{name} not reached")
            for _ in range(int(starts or 0)):
                self.press("start", 45)
            self.agent.screenshot(self.run / f"pick{i}-{name}.png")
            self.press(key, 60)
        for _ in range(12):  # style and speed
            if self.words(MAIN, 2) != (1, 1):
                break
            self.press("a", 40)
        self.until((1, 2), 300)

    def fight(self, frames: int, first: str, second: str) -> None:
        plans = [[] if p == "-" else p.split(",") for p in (first, second)]
        for t in range(frames // 12):
            x = [self.words(s + 0x10, 1)[0] for s in (P1, P2, THIRD)]
            names = []
            for port, at, plan in (("", 0, plans[0]), ("2", 2, plans[1])):
                if plan and plan[t % len(plan)] != "-":
                    near = "right" if x[at] < x[1] else "left"
                    away = "left" if near == "right" else "right"
                    step = plan[t % len(plan)].replace("toward", near)
                    names += [port + n for n in step.replace("away", away).split("+")]
            if names:
                self.pad.hold("+".join(names), 11)
            else:
                self.pad.advance(12)

    def win(self, limit: int, plan: str) -> None:
        for _ in range(0, limit, 48):
            now = self.words(MAIN, 4)
            if now[:2] != (1, 2) or now[2] > 2:
                break
            # Life for a beaten opponent, before the game has seen it, hangs the round.
            beaten = self.byte(P2 + 0x5C) & 0x80
            if now == (1, 2, 2, 1) and not beaten:
                for slot, life in ((P1, 0x90), (P2, 1), (THIRD, 0x90)):
                    if slot != THIRD or self.byte(G + FLAG) == 2:
                        # The bar's red end, +0x5E, must not be below life, or the
                        # stock bar code reads past its table and resets.
                        self.agent.bus_write(slot + 0x5C, bytes([0, life, 0, 0x90]))
            self.fight(48, plan, "-")

    def speed(self, frames: int, first: str, second: str) -> None:
        """0x0600E65C runs once in every main loop, just after its wait for the
        blank. An interrupt at the watched instruction can log it twice (EXP-0118)."""
        loops = total = 0
        self.agent.command("bpmode log", "bp pc 0600E65C-0600E65C")
        for _ in range(0, frames, 60):
            self.agent.clear_events()
            before = int(self.agent.status()["frame"])
            self.fight(60, first, second)
            total += int(self.agent.status()["frame"]) - before
            loops += len(self.agent.events())
        self.agent.command("bp pc")
        print(f"loops {loops} in {total} frames", flush=True)

    def course(self, plan: str) -> None:
        for number in range(1, 12):
            last: tuple[int, ...] = ()
            for _ in range(900):
                now = self.words(MAIN, 4)
                if now == (1, 2, 2, 1) or now[0] == 4:
                    break
                if now[:3] != last:
                    last = now[:3]
                    print(f"  {self.state()}", flush=True)
                    self.pad.advance(40)
                    self.snap(f"before{number}-" + "".join(f"{v:X}" for v in last))
                self.pad.advance(10)
            print(f"fight {number}: {self.state()}", flush=True)
            if now != (1, 2, 2, 1):
                break
            self.save(f"fight{number}")
            self.speed(300, plan, "-")
            self.snap(f"fight{number}")
            self.win(12000, plan)

    def watch(self, frames: int) -> None:
        last, t = (), 0
        while t < frames:
            self.pad.advance(30)
            t += 30
            if (now := self.words(MAIN, 3)) != last:
                last = now
                self.pad.advance(60)
                t += 60
                print(t, self.state(), flush=True)
                self.snap(f"watch{t:05d}")


def main() -> None:
    play = Play(Path(sys.argv[1]))
    words = [step.split() for step in sys.argv[2:]]
    for name, *rest in words:
        if name == "menu":
            play.menu()
        elif name == "row":
            play.row(int(rest[0]))
        elif name == "pick":
            play.pick(rest[1] if len(rest) > 1 else "a", *rest[0].split(","))
        elif name == "wait":
            play.wait(int(rest[0]))
        elif name == "until":
            play.until(tuple(int(v) for v in rest[0].split(".")), int(rest[1]))
        elif name == "fight":
            play.fight(int(rest[0]), rest[1], rest[2])
        elif name == "course":
            play.course(rest[0])
        elif name == "speed":
            play.speed(int(rest[0]), rest[1], rest[2])
        elif name == "idle":
            play.pad.advance(int(rest[0]))
        elif name == "press":
            play.press(rest[0])
        elif name == "snap":
            play.snap(rest[0])
        elif name == "save":
            play.save(rest[0])
        elif name == "load":
            path = Path(rest[0])
            play.load(path if path.suffix else play.run / f"{rest[0]}.mc0")
        elif name == "weak":  # one hit from losing: 1 is P1 and partner, 2 Bison
            for slot in (P1, THIRD) if rest[0] == "1" else (P2,):
                play.agent.bus_write(slot + 0x5C, b"\0\1")
        elif name == "win":
            play.win(int(rest[0]), rest[1])
        elif name == "watch":
            play.watch(int(rest[0]))
        elif name == "as":
            play.agent.bus_write(P1 + 0xA2, bytes([int(rest[0], 16)]))
        elif name == "poke":
            slot, _, field = rest[0].rpartition("+")
            at = {"": 0, "p1": P1, "p2": P2}[slot] + int(field, 16)
            play.agent.bus_write(at, bytes.fromhex(rest[1]))
        elif name == "hooks":  # the literals the mode changes in a fight
            at = (0x0600E720, 0x0601F558, 0x060107AC, 0x0601BDB8, 0x0600BBBC)
            print(" ".join(play.agent.bus_read(a, 4).hex() for a in at), flush=True)
        elif name == "state":
            print(play.state(), flush=True)
        else:
            raise ValueError(name)


if __name__ == "__main__":
    main()
