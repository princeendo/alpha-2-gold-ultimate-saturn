"""Verify Linn's first-fight course-row fix (EXP-0152).

usage: verify_first_course.py {linn,row1,chunli,versus} RUN

Checks on ``build/EXP-0152/SFA2G-LIN-017/`` (4 MiB, ``-sound.volume 0``):
- ``linn``: pick Linn with Z. Verify all 16 course rows at ``0x0604A5EF`` already hold
  Linn's rows at Fight 1 (no ``0x03`` Charlie anywhere, row 1 starts with ``11`` Gen).
- ``row1``: force course-row index ``G+0x61 = 1`` right as ``0x060232C0`` starts after
  picking Linn with Z (exact trigger of Colin's report). Verify Fight 1 is Gen (``11``),
  and after winning Fight 1 the game advances cleanly to Fight 2 (``G+0x55 == 1``,
  Dhalsim ``0F``) and then Fight 3 (``G+0x55 == 2``, Birdie ``08``).
- ``chunli``: pre-dirty ``0x0604A5EF`` with Linn's rows, then pick stock Chun-Li
  (``SQUARE=04+0``). Verify Fight 1 restores stock Chun-Li's rows (row 1 starts with
  ``03`` Charlie).
- ``versus``: enter Versus mode and verify the guarded ``SELECT_COURSE_CALL`` leaves
  Versus working cleanly.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0135"))
import arcade

play = arcade.play
FAULTS = "06036EB4-06036ED3"
FIGHTING = (1, 2, 2, 1)
CHUN_LI_ROWS = 0x0604A3EF + 0x80 * 4
STOCK_ROW1 = bytes.fromhex("030f080d050e000a")
LINN_ROW1 = bytes.fromhex("110f080d050e000a")
CHARLIE, DHALSIM, BIRDIE, GEN = 3, 0xF, 8, 0x11


def wait_fight(p: play.Play, want_num: int) -> None:
    for _ in range(0, 6000, 10):
        if p.words(play.MAIN, 4) == FIGHTING and p.byte(play.G + 0x55) == want_num:
            return
        p.pad.advance(10)
    raise RuntimeError(f"fight {want_num + 1} not reached: {p.state()}")


def check_linn_z(p: play.Play) -> None:
    arcade.choose(p, False, "z")
    p.agent.command("bpmode log", f"bp pc {FAULTS}")
    p.agent.clear_events()
    rows = p.agent.bus_read(CHUN_LI_ROWS, 0x80)
    opp = p.byte(play.P2 + 0xA2)
    num = p.byte(play.G + 0x55)
    print(
        f"linn-z fight 1: count={num} opp={opp:02X} row1={rows[8:16].hex()}",
        flush=True,
    )
    assert bytes([CHARLIE]) not in rows, f"Charlie still in rows: {rows.hex()}"
    assert rows[8:16] == LINN_ROW1, rows[8:16].hex()
    assert opp != CHARLIE
    exc = len(p.agent.events())
    print(f"linn-z ok; exceptions: {exc}", flush=True)
    assert exc == 0


def check_row1(p: play.Play) -> None:
    # Force course-row offset G+0x61 = 0x08 (row 1: stock Charlie, Linn Gen).
    p.load(p.run / "menu.mc0")
    p.row(1)
    p.until((1, 1, 2, 0), 3000, 20)
    p.pad.advance(60)
    for move in range(48):
        if p.byte(play.P1 + 0xA2) == 4:
            break
        p.pad.hold("down" if move % 8 == 7 else "right", 6)
        p.pad.advance(14)
    else:
        raise RuntimeError("Chun-Li square not reached")
    for _ in range(3):
        p.press("start", 45)
    p.agent.command("bpmode log", f"bp pc {FAULTS}")
    p.agent.clear_events()
    p.agent.bus_write(play.G + 0x61, bytes([8]))
    p.press("z", 10)
    for _ in range(120):
        p.agent.bus_write(play.G + 0x61, bytes([8]))
        if p.words(play.MAIN, 2) == (1, 1):
            p.press("a", 15)
        elif p.words(play.MAIN, 4) == FIGHTING:
            break
        else:
            p.pad.advance(10)
    wait_fight(p, 0)
    assert p.byte(play.G + 0x61) == 8, f"G+0x61={p.byte(play.G + 0x61):02X}"
    for want_num, want_opp in ((0, GEN), (1, DHALSIM), (2, BIRDIE)):
        wait_fight(p, want_num)
        rows = p.agent.bus_read(CHUN_LI_ROWS, 0x80)
        opp = p.byte(play.P2 + 0xA2)
        num = p.byte(play.G + 0x55)
        print(
            f"row1 fight {want_num + 1}: count={num}"
            f" row_off={p.byte(play.G + 0x61):02X}"
            f" opp={opp:02X} row1={rows[8:16].hex()}",
            flush=True,
        )
        assert num == want_num, f"expected fight index {want_num}, got {num}"
        assert opp == want_opp, f"expected opp {want_opp:02X}, got {opp:02X}"
        assert rows[8:16] == LINN_ROW1
        if want_num < 2:
            p.win(12000, "toward+x,-,toward+y,-")
    exc = len(p.agent.events())
    print(f"row1 ok; exceptions: {exc}", flush=True)
    assert exc == 0


def check_chunli(p: play.Play) -> None:
    os.environ["SQUARE"] = "04+0"
    p.load(p.run / "menu.mc0")
    # Pre-dirty course table with Linn's rows to prove stock Chun-Li restores them.
    stock = p.agent.bus_read(CHUN_LI_ROWS, 0x80)
    dirty = stock.replace(bytes([CHARLIE]), bytes([GEN]))
    p.agent.bus_write(CHUN_LI_ROWS, dirty)
    p.row(1)
    p.until((1, 1, 2, 0), 3000, 20)
    p.pad.advance(60)
    for move in range(48):
        if p.byte(play.P1 + 0xA2) == 4:
            break
        p.pad.hold("down" if move % 8 == 7 else "right", 6)
        p.pad.advance(14)
    p.press("a", 60)
    for _ in range(12):
        if p.words(play.MAIN, 2) != (1, 1):
            break
        p.press("a", 40)
    p.until(FIGHTING, 6000, 10)
    rows = p.agent.bus_read(CHUN_LI_ROWS, 0x80)
    print(
        f"chunli fight 1: count={p.byte(play.G + 0x55)} "
        f"opp={p.byte(play.P2 + 0xA2):02X} row1={rows[8:16].hex()}",
        flush=True,
    )
    assert rows[8:16] == STOCK_ROW1, rows[8:16].hex()
    assert rows == stock
    print("chunli restored stock rows ok", flush=True)


def check_versus(p: play.Play) -> None:
    p.load(p.run / "menu.mc0")
    p.agent.command("bpmode log", f"bp pc {FAULTS}")
    p.agent.clear_events()
    p.row(2)
    p.until((1, 1, 1, 1), 3000, 20)
    p.pad.advance(30)
    # Up once from Ryu selects LINN (row 19).
    p.press("up", 20)
    p.press("a", 40)
    p.press("2a", 40)
    for _ in range(6):
        if p.words(play.MAIN, 2) != (1, 1):
            break
        p.press("a", 40)
        p.press("2a", 40)
    p.until(FIGHTING, 6000, 10)
    exc = len(p.agent.events())
    print(
        f"versus ok: P1={p.byte(play.P1 + 0xA2):02X} "
        f"P2={p.byte(play.P2 + 0xA2):02X} exc={exc}",
        flush=True,
    )
    assert exc == 0


def main() -> None:
    mode, run = sys.argv[1], Path(sys.argv[2])
    p = play.Play(run)
    for old in p.run.glob("*.png"):
        old.unlink()
    {
        "linn": check_linn_z,
        "row1": check_row1,
        "chunli": check_chunli,
        "versus": check_versus,
    }[mode](p)


if __name__ == "__main__":
    main()
