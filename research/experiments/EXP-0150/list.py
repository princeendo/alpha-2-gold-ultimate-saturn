"""The Versus list with Linn's row (LIN-015, EXP-0150): list.py RUN [WINNER ...]

RUN's Mode Select is menu.mc0. Without a WINNER it moves both cursors around the list
and takes pictures. With them it plays one fight for each, Linn on the winning side: 1
for P1, 2 for P2, ``m`` for P1 against another Linn. ``c`` is Chun-Li as P1, and ``k``
Ken as P2 against Linn. After each it prints the counts."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0135"))
import arcade

play = arcade.play
LIST, COUNTS, TALLY = 0x060635A6, 0x0600BC74, 0x06046454


def side(p: "play.Play") -> list[tuple[int, int, int]]:
    return [(p.byte(LIST + 16 * s + 3), p.byte(at + 0xA2), p.byte(at + 0x11F))
            for s, at in enumerate((play.P1, play.P2))]  # fmt: skip


def counts(p: "play.Play") -> str:
    out = []
    for s in range(2):
        at = TALLY + 64 * s
        chun = p.byte(at + 6), p.byte(at + 37)
        hers = tuple(p.byte(COUNTS + 4 * s + i) for i in range(3))
        out.append(f"P{s + 1} total {p.byte(at)}-{p.byte(at + 1)}"
                   f" chun {chun} linn {hers}")  # fmt: skip
    return "; ".join(out)


def look(p: "play.Play") -> None:
    p.snap("list0")
    rows = p.byte(0x06015113)
    print("last row", rows, "start", side(p))
    for n, keys in enumerate(
        ("up", "2up", "start", "up", "down", "down", "2up", "2down", "2down", "up")
    ):
        p.press(keys, 14)
        print(keys, side(p))
        if n in (0, 1, 3, 4, 5, 9):
            p.snap(f"list{n + 1}")
    p.press("down", 14)
    for _ in range(4):
        p.press("down", 14)
    for n in range(4):  # Chun-Li's own versions
        p.press("start", 20)
        print("chun start", n + 1, side(p))


def fight(p: "play.Play", who: str, n: int) -> None:
    for s, row in enumerate(
        {"1": (19, 1), "2": (0, 19), "c": (4, 1), "k": (19, 1), "m": (19, 19)}[who]
    ):
        while p.byte(LIST + 16 * s + 3) != row:
            p.press("2down" if s else "down", 14)
    print(who, "picked", side(p))
    p.press("a+2b", 60)
    p.snap(f"picked{n}{who}")
    p.press("a+2a", 40)
    p.press("a", 40)
    p.press("start", 120)
    p.press("a+2a")
    p.until(arcade.FIGHTING, 6000, 20)
    p.pad.advance(30)
    p.snap(f"fight{n}{who}")
    print("fight", side(p), counts(p))
    loser = play.P1 if who in "2k" else play.P2
    for _ in range(400):  # the other side punches; the loser has no life left
        now = p.words(play.MAIN, 4)
        if now[:2] != arcade.FIGHTING[:2]:
            break
        if now == arcade.FIGHTING and not p.byte(loser + 0x5C) & 0x80:
            p.agent.bus_write(loser + 0x5C, bytes([0, 1, 0, 1]))
        pad = "2" if who in "2k" else ""
        p.pad.hold(pad + ("left" if who in "2k" else "right"), 14)
        p.press(pad + "x", 10)
    print("over", p.state(), counts(p))


def main() -> None:
    p = play.Play(Path(sys.argv[1]))
    p.agent.command("bpmode log", f"bp pc {arcade.FAULTS}")
    p.load(p.run / "menu.mc0")
    p.agent.clear_events()
    p.row(2)
    p.pad.advance(400)
    if len(sys.argv) == 2:
        look(p)
    for n, who in enumerate(sys.argv[2:]):
        fight(p, who, n)
        for _ in range(60):
            if p.byte(LIST + 4) == p.byte(LIST + 20) == 0 and p.byte(0x0604F36B) == 1:
                break
            p.press("start+2start", 40)
        p.pad.advance(120)
        p.snap(f"after{n}{who}")
        print("after", p.state(), side(p), counts(p))
    print("exceptions", len(p.agent.events()), flush=True)


if __name__ == "__main__":
    main()
