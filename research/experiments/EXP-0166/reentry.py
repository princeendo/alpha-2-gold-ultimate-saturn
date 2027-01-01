"""Replay the reported Linn / Classic Cammy Versus quit, one phase at a time."""

import sys
from importlib import import_module
from pathlib import Path

vs = import_module("research.experiments.EXP-0150.list")
play = vs.play


def select(p):
    p.agent.command("bpmode log", f"bp pc {vs.arcade.FAULTS}")
    p.agent.clear_events()
    for key in ("up+2up", "2up"):
        p.press(key, 20)
    p.snap("alpha")
    p.press("2start", 35)
    p.snap("classic")
    print("selected", vs.side(p))
    assert vs.side(p) == [(19, 4, 2), (18, 30, 1)]
    for key, delay in (
        ("a", 20),
        ("2a", 120),
        ("a", 20),
        ("2a", 20),
        ("a", 20),
        ("2a", 20),
        ("a", 60),
    ):
        p.pad.hold(key, 6)
        p.pad.advance(delay)
    p.until((1, 1, 3, 0), 600)
    p.snap("stage")
    print("stage cursor", p.byte(vs.LIST + 1))


def reenter(p):
    assert p.byte(vs.LIST + 1) == 0
    for key in ["right"] * 2 + ["down"] * 5:
        p.press(key, 20)
    assert p.byte(vs.LIST + 1) == 19
    p.snap("boss1")
    p.press("a")
    p.until(vs.arcade.FIGHTING, 6000, 20)
    p.pad.advance(60)
    print("fight", p.state(), vs.side(p))
    p.snap("fight")
    p.press("start", 30)
    p.press("b", 20)
    p.press("down", 20)
    p.press("down", 20)
    p.snap("quit")
    p.press("a")
    p.until((12, 2, 0, 0), 3000, 10)
    p.press("start")
    p.until((0, 1, 0, 0), 900, 5)
    p.pad.advance(60)
    p.snap("again")
    p.row(2)
    for _ in range(60):
        p.pad.advance(15)
        if p.agent.events():
            break
    p.snap("return")
    print("return", p.state(), vs.side(p), p.agent.events()[:3])


if __name__ == "__main__":
    p = play.Play(Path(sys.argv[1]))
    select(p)
    reenter(p)
