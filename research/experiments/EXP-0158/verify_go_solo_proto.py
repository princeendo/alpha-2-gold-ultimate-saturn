"""Verify Go Solo one-fight prototype in Mednafen (DRA-034, EXP-0158).

usage: verify_go_solo_proto.py {boot,controls,ko_p2_first,ko_third_first,ko_p1_loss} RUN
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

G, P1, P2, THIRD, MAIN = play.G, play.P1, play.P2, play.THIRD, play.MAIN
FIGHTING = (1, 2, 2, 1)


def rd16(p: play.Play, addr: int) -> int:
    return struct.unpack(">h", p.agent.bus_read(addr, 2))[0]


def rd_u32(p: play.Play, addr: int) -> int:
    return struct.unpack(">I", p.agent.bus_read(addr, 4))[0]


def set_life(p: play.Play, slot: int, value: int) -> None:
    p.agent.bus_write(slot + 0x5C, struct.pack(">2h", value, value))


def wait_fight(p: play.Play, name: str, first: bool = False) -> None:
    for t in range(450):
        now = p.words(MAIN, 4)
        if first and now[:2] == (1, 1) and t % 3 == 0:
            p.press("x", 10)
        if now == FIGHTING and (first or t > 10):
            break
        p.pad.advance(15)
    else:
        raise RuntimeError(f"{name}: fighting not reached: {p.state()}")
    p.pad.advance(5)


def ko_slot(
    p: play.Play,
    attacker_p1: bool,
    defender: int,
    pin_slots: list[tuple[int, int]],
    stop_on_round_end: bool = True,
) -> None:
    plan = "toward+x,-,toward+y,-,toward+a,-"
    attacker = P1 if attacker_p1 else P2
    for _ in range(100):
        if stop_on_round_end and p.words(MAIN, 4) != FIGHTING:
            return
        for slot, val in pin_slots:
            set_life(p, slot, val)
        if rd16(p, defender + 0x5C) > 1:
            set_life(p, defender, 1)
        # Keep attacker within strike range so a CPU standing behind the other
        # fighter or retreating off-screen can be hit cleanly.
        ax = rd16(p, attacker + 0x10)
        dx = rd16(p, defender + 0x10)
        if abs(dx - ax) > 64:
            target_x = ax + 48 if attacker_p1 else ax - 48
            p.agent.bus_write(defender + 0x10, struct.pack(">h", target_x))
        if attacker_p1:
            p.fight(20, plan, "-")
        else:
            p.fight(20, "-", plan)
        if not stop_on_round_end and rd16(p, defender + 0x5C) < 0:
            return
    raise RuntimeError(f"KO of {defender:#x} failed: {p.state()}")


def run_boot(p: play.Play) -> None:
    if (p.run / "menu.mc0").exists():
        p.load(p.run / "menu.mc0")
    else:
        p.menu()
    p.agent.command("bpmode log", f"bp pc {arcade.FAULTS}")
    p.agent.clear_events()
    p.row(6)  # Dramatic Battle
    p.until((1, 1, 2, 0), 3000, 20)
    p.pad.advance(60)
    # Pick Ryu (default cell) with X.
    p.press("x", 45)
    wait_fight(p, "solo-f1", first=True)
    p.save("fight1")
    p.snap("fight1")
    ids = (p.byte(P1 + 0xA2), p.byte(P2 + 0xA2), p.byte(THIRD + 0xA2))
    cpus = (p.byte(P1 + 0xC5), p.byte(P2 + 0xC5), p.byte(THIRD + 0xC5))
    xs = (rd16(p, P1 + 0x10), rd16(p, P2 + 0x10), rd16(p, THIRD + 0x10))
    print(
        f"[boot] ids={ids} cpus={cpus} xs={xs} exc={len(p.agent.events())}",
        flush=True,
    )
    assert ids == (0x00, 0x0A, 0x04), ids
    assert cpus == (0, 1, 1), cpus
    assert xs[0] < xs[1] and xs[0] < xs[2], xs
    assert len(p.agent.events()) == 0


def run_controls(p: play.Play) -> None:
    p.load(p.run / "fight1.mc0")
    p.agent.clear_events()
    p.pad.advance(45)
    x0 = (rd16(p, P1 + 0x10), rd16(p, P2 + 0x10), rd16(p, THIRD + 0x10))
    p.pad.hold("right", 20)
    p.pad.advance(30)
    x1 = (rd16(p, P1 + 0x10), rd16(p, P2 + 0x10), rd16(p, THIRD + 0x10))
    link = rd_u32(p, P1 + 0x40)
    p.snap("fight-mid")
    print(
        f"[controls] x0={x0} x1={x1} p1_link={link:#x} exc={len(p.agent.events())}",
        flush=True,
    )
    assert x1[0] != x0[0], (x0, x1)
    assert x1[1] != x0[1] or x1[2] != x0[2], (x0, x1)
    assert link in (P2, THIRD), hex(link)
    assert len(p.agent.events()) == 0


def run_ko_p2_first(p: play.Play) -> None:
    p.load(p.run / "fight1.mc0")
    p.agent.clear_events()
    ko_slot(p, True, P2, [(P1, 100), (THIRD, 60)], stop_on_round_end=False)
    p.pad.advance(40)
    now = p.words(MAIN, 4)
    link = rd_u32(p, P1 + 0x40)
    p.snap("ko-p2-down")
    print(f"[ko_p2_first:mid] main={now} link={link:#x}", flush=True)
    assert now == FIGHTING, now
    assert link == THIRD, hex(link)
    ko_slot(p, True, THIRD, [(P1, 100), (P2, -1)])
    p.pad.advance(30)
    p.snap("ko-p2-win")
    p1_wins = p.byte(P1 + mode.WINS)
    print(
        f"[ko_p2_first:end] p1_wins={p1_wins} exc={len(p.agent.events())}",
        flush=True,
    )
    assert p1_wins == 1
    assert len(p.agent.events()) == 0


def run_ko_third_first(p: play.Play) -> None:
    p.load(p.run / "fight1.mc0")
    p.agent.clear_events()
    ko_slot(p, True, THIRD, [(P1, 100), (P2, 60)], stop_on_round_end=False)
    p.pad.advance(40)
    now = p.words(MAIN, 4)
    link = rd_u32(p, P1 + 0x40)
    p.snap("ko-third-down")
    print(f"[ko_third_first:mid] main={now} link={link:#x}", flush=True)
    assert now == FIGHTING, now
    assert link == P2, hex(link)
    ko_slot(p, True, P2, [(P1, 100), (THIRD, -1)])
    p.pad.advance(30)
    p.snap("ko-third-win")
    p1_wins = p.byte(P1 + mode.WINS)
    print(
        f"[ko_third_first:end] p1_wins={p1_wins} exc={len(p.agent.events())}",
        flush=True,
    )
    assert p1_wins == 1
    assert len(p.agent.events()) == 0


def run_ko_p1_loss(p: play.Play) -> None:
    p.load(p.run / "fight1.mc0")
    p.agent.clear_events()
    ko_slot(p, False, P1, [(P2, 80), (THIRD, 80)])
    p.pad.advance(30)
    p2_wins = p.byte(P2 + mode.WINS)
    print(f"[ko_p1_loss] p2_wins={p2_wins} exc={len(p.agent.events())}", flush=True)
    assert p2_wins == 1
    assert len(p.agent.events()) == 0


def main() -> None:
    cmd, run = sys.argv[1], Path(sys.argv[2])
    p = play.Play(run)
    {
        "boot": run_boot,
        "controls": run_controls,
        "ko_p2_first": run_ko_p2_first,
        "ko_third_first": run_ko_third_first,
        "ko_p1_loss": run_ko_p1_loss,
    }[cmd](p)


if __name__ == "__main__":
    main()
