"""Small faces in the four tables of scores, full disc (LIN-026, EXP-0169).

usage: tables.py RUN STATE after PLACE SURVIVAL | tables.py RUN STATE title TABLE

STATE is a save between the end of a game and its tables. ``after`` shows both tables of
that mode with the player in PLACE (1 to 5); ``title`` waits for TABLE (0 to 3) in the
title's loop. Prints each table's rows as drawn, L for Linn and C for Chun-Li, to
compare with the picture in RUN.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0093"))
import play

MODE, STATE, SHOWN = 0x0604F384, 0x0604F364, 0x06063CC4
RANKING, ORDER = 0x06046314, 0x0609E879
ROWS = "LLCCL", "CLLCC", "LCCLC", "CCLCL"  # other rows in each table


def fill(p: play.Play) -> None:
    for table, rows in enumerate(ROWS):
        for i, who in enumerate(rows):
            at = RANKING + 80 * table + 16 * i + 8
            p.agent.bus_write(at, bytes([4, 0x20 * (who == "L")]))


def show(p: play.Play, table: int) -> None:
    order = p.agent.bus_read(ORDER - 1, 6)[1:]
    p.snap(f"table{table}")
    print("table", table, "rows", order.hex(), "".join(ROWS[table][r] for r in order))


def after(p: play.Play, place: int, survival: int) -> None:
    p.agent.bus_write(MODE + 0x33, bytes([survival]))
    for at in (0x120, 0x122):
        p.agent.bus_write(MODE + at, place.to_bytes(2, "big"))
    fill(p)
    for second in (0, 1):
        for _ in range(130):
            if p.words(STATE, 2) == (1, 7 + second):
                break
            p.pad.advance(20)
        else:
            raise AssertionError(p.state())
        p.pad.advance(440 if second else 620)
        show(p, 2 * survival + second)


def title(p: play.Play, table: int) -> None:
    for _ in range(500):
        fill(p)
        if p.words(STATE, 1) == (6,):
            p.pad.advance(240)
            show(p, table)
            return
        p.agent.bus_write(SHOWN, table.to_bytes(4, "big"))
        p.pad.advance(30)
    raise AssertionError(p.state())


if __name__ == "__main__":
    game = play.Play(Path(sys.argv[1]))
    game.load(Path(sys.argv[2]))
    {"after": after, "title": title}[sys.argv[3]](game, *map(int, sys.argv[4:]))
