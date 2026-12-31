"""Verify Dramatic Battle partner Cammy fix and Linn super meter (EXP-0153).

usage: verify_dramatic_cammy.py MODE RUN

Checks on ``build/EXP-0153/SFA2G-DRA-033/`` (4 MiB, ``-sound.volume 0``):
- ``linn-alpha``: P1 Linn (04+3) + partner Alpha Cammy (0A+1, mark 0). Verifies the
  match starts cleanly with 0 faults, ``0x06076560`` points to ``PARTNER_SLOTS[suit]``,
  and Linn's hits/actions fill the shared super meter.
- ``linn-classic``: P1 Linn (04+3) + partner Classic Cammy (0A+2, mark 1). Verifies
  0 faults and Classic Cammy keeps her green suit and red beret.
- ``rose-alpha``: P1 Rose (09+0, PL090.Z > 0x1AA78) + partner Alpha Cammy (0A+1).
  Verifies 0 faults for stock fighters that overwrite ``0x060BD678``.
- ``classic-linn``: P1 Classic Cammy (0A+2, mark 1) + partner Linn (04+3, mark 2).
  Verifies 0 faults, P1 keeps her classic colours, and ``SHOW_METER`` is active.
"""

from __future__ import annotations

import struct
import sys
from importlib import import_module
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0135"))
import arcade

play = arcade.play
mode = import_module("research.experiments.EXP-0093.dramatic")
FIGHTING = (1, 2, 2, 1)
METER = 0xBE
# Grid coordinates (col, row) via right/down moves on the 5x4 roster.
# (square_id, starts, target_mark)
PAIRS: dict[str, tuple[tuple[int, int, int], tuple[int, int, int]]] = {
    "linn-alpha": ((0x04, 3, 2), (0x1E, 1, 0)),
    "linn-classic": ((0x04, 3, 2), (0x1E, 2, 1)),
    "rose-alpha": ((0x09, 0, 0), (0x1E, 1, 0)),
    "classic-linn": ((0x1E, 2, 1), (0x04, 3, 2)),
}


def move_to(p: play.Play, slot: int, target: int) -> None:
    """Move ``slot``'s cursor to fighter ``target`` (0x1E via Bison 0x0A)."""
    want = 0x0A if target == 0x1E else target
    for step in range(48):
        if p.byte(slot + 0xA2) == want:
            return
        btn = "down" if step % 5 == 4 else "right"
        p.pad.hold(btn, 6)
        p.pad.advance(14)
    raise RuntimeError(f"cursor did not reach {want:02X}, at {p.byte(slot + 0xA2):02X}")


def pick(p: play.Play, slot: int, spec: tuple[int, int, int], name: str) -> None:
    target, starts, mark = spec
    move_to(p, slot, target)
    for _ in range(max(starts, 6)):
        if (p.byte(slot + 0xA2), p.byte(slot + 0x11F)) == (target, mark):
            break
        p.press("start", 45)
    got = (p.byte(slot + 0xA2), p.byte(slot + 0x11F))
    assert got == (target, mark), f"{name}: got {got}, want {(target, mark)}"
    p.snap(f"{name}-picked")
    p.press("a", 90)


def run_pair(name: str, p: play.Play) -> None:
    p1_spec, third_spec = PAIRS[name]
    p.agent.command("bpmode log", f"bp pc {arcade.FAULTS}")
    p.load(p.run / "menu.mc0")
    p.agent.clear_events()
    p.row(6)  # Dramatic Battle
    p.until((1, 1, 2, 0), 3000, 20)
    p.pad.advance(60)
    pick(p, play.P1, p1_spec, f"{name}-p1")
    pick(p, play.P2, third_spec, f"{name}-p2")
    for t in range(450):
        now = p.words(play.MAIN, 4)
        if now == FIGHTING:
            break
        if now[:2] == (1, 1) and t % 3 == 0:
            p.press("a", 10)
        p.pad.advance(10)
    else:
        raise RuntimeError(f"{name}: fight not reached: {p.state()}")

    suit_ptr = int.from_bytes(p.agent.bus_read(mode.SUIT_LITERAL, 4), "big")
    want_suit = mode.PARTNER_SLOTS["suit"]
    assert suit_ptr == want_suit, f"{name}: SUIT={suit_ptr:08X} != {want_suit:08X}"

    ids = (
        (p.byte(play.P1 + 0xA2), p.byte(play.P1 + 0x11F)),
        (p.byte(play.P2 + 0xA2), p.byte(play.P2 + 0x11F)),
        (p.byte(play.THIRD + 0xA2), p.byte(play.THIRD + 0x11F)),
    )
    print(f"{name}: fighting ids={ids} state={p.state()}", flush=True)
    assert ids[0] == (p1_spec[0], p1_spec[2]), ids
    assert ids[2] == (third_spec[0], third_spec[2]), ids

    # Let the round start banner clear and verify live combat without faults.
    p.pad.advance(90)
    p.snap(f"{name}-start")

    if name == "classic-linn":
        for at, (_old, new) in mode.SHOW_METER.items():
            got = struct.unpack(">I", p.agent.bus_read(at, 4))[0]
            assert got == new, f"{name}: {at:08X}={got:08X} != {new:08X}"
        print(f"{name}: SHOW_METER active", flush=True)

    m_before = int.from_bytes(p.agent.bus_read(play.P1 + METER, 2), "big")
    p.fight(180, "toward,toward+x,-,toward+y,-", "-")
    p.snap(f"{name}-fight")
    m_after = int.from_bytes(p.agent.bus_read(play.P1 + METER, 2), "big")

    exc = p.agent.events()
    print(
        f"{name}: meter {m_before} -> {m_after}; exceptions={len(exc)}",
        flush=True,
    )
    if name == "linn-alpha":
        assert m_after > m_before, f"Linn meter did not fill: {m_before} -> {m_after}"
    assert len(exc) == 0, f"{name}: faults={exc[:3]}"


def main() -> None:
    name, run = sys.argv[1], Path(sys.argv[2])
    if name not in PAIRS:
        raise SystemExit(f"unknown mode {name!r}; expected one of {sorted(PAIRS)}")
    run_pair(name, play.Play(run))


if __name__ == "__main__":
    main()
