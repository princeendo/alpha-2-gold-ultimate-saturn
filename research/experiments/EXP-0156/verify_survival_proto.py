"""Verify Dramatic Survival two-fight prototype in Mednafen (DRA-033, EXP-0156).

usage: verify_survival_proto.py {boot,legs} RUN-DIR

On ``build/EXP-0156/proto/`` (4 MiB, icache on, ``-sound.volume 0``):
- ``boot``: Mode Select -> Survival (``G+0x33 = 2``), pick Ryu (``00``), verify
  Fight 1 loads Ryu (P1) + Chun-Li (THIRD=04) vs Ken (P2=01) on stage ``0x13``,
  save ``fight1.mc0``, snap ``fight1.png``.
- ``legs``:
  - ``leg1``: Both survive Fight 1 -> Fight 2 Charlie, both keep recovered HP & meter.
  - ``leg2``: Partner KO'd, P1 survives -> Fight 2 solo Ryu vs Charlie.
  - ``leg3``: P1 KO'd, CPU partner survives -> Fight 2 Chun-Li promoted to P1 under
    pad 1 control (30 idle frames with no AI movement, then distinct pad-1 move).
  - ``leg4``: Double KO in Fight 1 -> run ends cleanly with no Fight 2 / no Continue.
"""

from __future__ import annotations

import struct
import sys
from importlib import import_module
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0093"))
import play

mode = import_module("research.experiments.EXP-0093.dramatic")
G, P1, P2, THIRD, MAIN = play.G, play.P1, play.P2, play.THIRD, play.MAIN
FIGHTING = (1, 2, 2, 1)
FAULTS = "06036EB4-06036ED3"
CHUN_LI = 0x04


def rd16(p: play.Play, addr: int) -> int:
    return struct.unpack(">h", p.agent.bus_read(addr, 2))[0]


def rd_u16(p: play.Play, addr: int) -> int:
    return struct.unpack(">H", p.agent.bus_read(addr, 2))[0]


def set_life(p: play.Play, slot: int, value: int) -> None:
    p.agent.bus_write(slot + 0x5C, struct.pack(">2h", value, value))


def surv_state(p: play.Play) -> tuple[int, int, int, int, int]:
    raw = p.agent.bus_read(mode.SURV_STATE, 8)
    return (raw[0], raw[1], raw[2], raw[3], struct.unpack(">h", raw[6:8])[0])


def ko(
    p: play.Play,
    attacker_p1: bool,
    pin_slots: list[tuple[int, int]] | None = None,
    defender_slot: int | None = None,
) -> None:
    plan = "toward+x,-,toward+y,-,toward+a,-"
    defender = defender_slot or (P2 if attacker_p1 else P1)
    for _ in range(90):
        if p.words(MAIN, 4) != FIGHTING:
            return
        if pin_slots:
            for slot, val in pin_slots:
                set_life(p, slot, val)
        if rd16(p, defender + 0x5C) > 1:
            set_life(p, defender, 1)
        if attacker_p1:
            p.fight(20, plan, "-")
        else:
            p.fight(20, "-", plan)
    raise RuntimeError(f"KO not achieved: {p.state()}")


def wait_fight2(p: play.Play, name: str) -> tuple[int, int]:
    """Wait until Fight 2 starts, returning (p1_pre_rec, third_pre_rec) sampled at
    the lowest frame before recovery starts (so post-KO hits in flight are captured)."""
    p1_pre = rd16(p, P1 + 0x5C)
    third_pre = rd16(p, THIRD + 0x5C)
    saw_rec = False
    for t in range(450):
        now = p.words(MAIN, 4)
        if now == (1, 2, 2, 3):
            saw_rec = True
        elif not saw_rec and now[0] == 1 and now[1] == 2 and now[2] == 2:
            p1_pre = rd16(p, P1 + 0x5C)
            third_pre = rd16(p, THIRD + 0x5C)
        if now == FIGHTING and t > 10:
            break
        p.pad.advance(15)
    else:
        raise RuntimeError(f"{name}: fight 2 not reached: {p.state()}")
    p.pad.advance(5)
    return p1_pre, third_pre


def boot(p: play.Play) -> None:
    p.menu()
    p.agent.command("bpmode log", f"bp pc {FAULTS}")
    p.agent.clear_events()
    # On patched 0.BIN with Dramatic Battle row, Survival is row 4 (3x down).
    for _ in range(3):
        p.pad.hold("down", 6)
        p.pad.advance(20)
    p.press("a", 120)
    p.until((1, 1, 2, 0), 3000, 20)
    p.pad.advance(60)
    flag = p.byte(G + mode.SURVIVAL)
    print(f"[boot] G+0x33={flag}", flush=True)
    assert flag == 2, f"Expected G+0x33==2, got {flag}"
    p.press("a", 90)  # Ryu
    for _ in range(120):
        now = p.words(MAIN, 4)
        if now == FIGHTING:
            break
        if now[:2] == (1, 1):
            p.press("a", 20)
        else:
            p.pad.advance(15)
    else:
        raise RuntimeError(f"fight 1 not reached: {p.state()}")
    p.pad.advance(60)
    ids = (p.byte(P1 + 0xA2), p.byte(P2 + 0xA2), p.byte(THIRD + 0xA2))
    stage = rd_u16(p, G + 0x40)
    print(f"[boot] fight1 ids={[hex(i) for i in ids]} stage={stage:#x}", flush=True)
    assert ids == (0x00, 0x01, CHUN_LI), ids
    assert stage == 0x13, stage
    p.save("fight1")
    p.snap("fight1")


def leg1_both_survive(p: play.Play) -> None:
    p.load(p.run / "fight1.mc0")
    p.agent.clear_events()
    p.agent.bus_write(P1 + 0xBE, struct.pack(">H", 72))
    ko(p, True, pin_slots=[(P1, 40), (THIRD, 70)])
    p1_ko, third_ko = rd16(p, P1 + 0x5C), rd16(p, THIRD + 0x5C)
    p1_pre, third_pre = wait_fight2(p, "leg1")
    total = rd_u16(p, mode.RECOVER_TOTAL)
    p1_f2, third_f2 = rd16(p, P1 + 0x5C), rd16(p, THIRD + 0x5C)
    p1_f4 = rd16(p, P1 + 0xF4)
    st = surv_state(p)
    ids = (p.byte(P1 + 0xA2), p.byte(P2 + 0xA2), p.byte(THIRD + 0xA2))
    print(
        f"[leg1] ids={ids} match={rd_u16(p, G + 0x54)} total={total} "
        f"p1={p1_ko}/pre={p1_pre}->{p1_f2}(f4={p1_f4}) "
        f"third={third_ko}/pre={third_pre}->{third_f2} "
        f"meter={rd_u16(p, P1 + 0xBE)} state={st} exc={len(p.agent.events())}",
        flush=True,
    )
    p.snap("leg1-fight2")
    assert rd_u16(p, G + 0x54) == 1
    assert ids == (0x00, 0x03, CHUN_LI)
    assert st[1:4] == (0, 0, 0)
    assert p1_f4 == min(144, p1_pre + total)
    assert p1_f2 == min(144, p1_pre + total)
    assert third_f2 == min(144, third_pre + total)
    assert len(p.agent.events()) == 0


def leg2_partner_ko(p: play.Play) -> None:
    p.load(p.run / "fight1.mc0")
    p.agent.clear_events()
    # Mark THIRD KO'd directly before KOing P2 with P1 Ryu.
    set_life(p, THIRD, -1)
    ko(p, True, pin_slots=[(P1, 60), (THIRD, -1)])
    p1_ko = rd16(p, P1 + 0x5C)
    p1_pre, _ = wait_fight2(p, "leg2")
    total = rd_u16(p, mode.RECOVER_TOTAL)
    p1_f2 = rd16(p, P1 + 0x5C)
    st = surv_state(p)
    ids = (p.byte(P1 + 0xA2), p.byte(P2 + 0xA2))
    print(
        f"[leg2] ids={ids} match={rd_u16(p, G + 0x54)} total={total} "
        f"p1={p1_ko}/pre={p1_pre}->{p1_f2} state={st} third_active={p.byte(THIRD)} "
        f"exc={len(p.agent.events())}",
        flush=True,
    )
    p.snap("leg2-fight2-solo-p1")
    assert ids == (0x00, 0x03)
    assert st[1:4] == (0, 1, 0)
    assert p1_f2 == min(144, p1_pre + total)
    assert len(p.agent.events()) == 0


def leg3_p1_ko_handoff(p: play.Play) -> None:
    p.load(p.run / "fight1.mc0")
    p.agent.clear_events()
    # Mark P1 KO'd and let partner Chun-Li stay at 50 HP while finishing Ken.
    set_life(p, P1, -1)
    set_life(p, THIRD, 50)
    p.agent.bus_write(P1 + 0xBE, struct.pack(">H", 72))
    ko(p, True, pin_slots=[(P1, -1), (THIRD, 50)])
    wait_fight2(p, "leg3")
    total = rd_u16(p, mode.RECOVER_TOTAL)
    p1_f2 = rd16(p, P1 + 0x5C)
    st = surv_state(p)
    ids = (p.byte(P1 + 0xA2), p.byte(P2 + 0xA2))
    cpu_flag = p.byte(P1 + 0xC5)
    p.snap("leg3-fight2-handoff")
    # Prove pad-1 control & zero simultaneous AI: idle 30 frames, then walk + attack.
    x0 = rd16(p, P1 + 0x10)
    p.pad.advance(30)
    x_idle = rd16(p, P1 + 0x10)
    p.pad.hold("right", 20)
    p.pad.hold("x", 6)
    p.pad.advance(10)
    x_move = rd16(p, P1 + 0x10)
    p.snap("leg3-handoff-move")
    print(
        f"[leg3] ids={ids} cpu={cpu_flag} match={rd_u16(p, G + 0x54)} total={total} "
        f"p1_hp={p1_f2} meter={rd_u16(p, P1 + 0xBE)} state={st} "
        f"x=({x0},{x_idle},{x_move}) exc={len(p.agent.events())}",
        flush=True,
    )
    assert ids == (CHUN_LI, 0x03)
    assert cpu_flag == 0
    assert st[1:4] == (1, 0, 0)
    assert p1_f2 == min(144, 50 + total)
    assert x_idle == x0, f"unexpected AI movement while idle: {x0} -> {x_idle}"
    assert x_move != x_idle, f"pad-1 failed to move Chun-Li: {x_idle} -> {x_move}"
    assert len(p.agent.events()) == 0


def leg4_double_ko(p: play.Play) -> None:
    p.load(p.run / "fight1.mc0")
    p.agent.clear_events()
    set_life(p, P1, 1)
    set_life(p, THIRD, -1)
    ko(p, False, pin_slots=[(THIRD, -1)], defender_slot=P1)
    states: list[tuple[int, ...]] = []
    for _ in range(400):
        now = p.words(MAIN, 4)
        if not states or states[-1] != now:
            states.append(now)
        if now[0] != 1 and len(states) > 2:
            break
        p.pad.advance(20)
    print(
        f"[leg4] states={states} match={rd_u16(p, G + 0x54)} "
        f"exc={len(p.agent.events())}",
        flush=True,
    )
    assert rd_u16(p, G + 0x54) == 0
    assert all(s != FIGHTING for s in states)
    assert len(p.agent.events()) == 0


def main() -> None:
    cmd, run = sys.argv[1], Path(sys.argv[2])
    p = play.Play(run)
    if cmd == "boot":
        boot(p)
    elif cmd == "legs":
        p.agent.command("bpmode log", f"bp pc {FAULTS}")
        errors: list[str] = []
        for fn in (
            leg1_both_survive,
            leg2_partner_ko,
            leg3_p1_ko_handoff,
            leg4_double_ko,
        ):
            try:
                fn(p)
            except Exception as exc:
                print(f"[{fn.__name__}] FAILED: {exc!r}", flush=True)
                errors.append(f"{fn.__name__}: {exc!r}")
        if errors:
            raise SystemExit("; ".join(errors))
    else:
        raise SystemExit(f"unknown cmd {cmd!r}")


if __name__ == "__main__":
    main()
