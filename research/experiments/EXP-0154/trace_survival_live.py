"""Live Mednafen trace of stock Survival Mode (DRA-033 Step 1, EXP-0154).

Runs on the untouched USA Gold disc (no cart, ``-sound.volume 0``, isolated profile):
- ``boot``: boot to Mode Select and save ``menu.mc0``, enter Survival (row 3) as P1
  Ryu, save ``fight1.mc0`` and ``fight1.png``.
- ``legs``: run Legs A (light damage, high timer), B (heavy damage, matched timer),
  C (lower timer, heavy damage), and D (loss) from ``fight1.mc0``. Captures recovery
  struct ``0x06053988..0x06053991``, pre/post life (``+0x5C/+0x5E/+0xF4``), meter
  (``+0xBE/+0xF6``), ``+0xC4``, ``+0x15F``, opponent IDs, tally, timer, end state,
  and screenshots.
"""

from __future__ import annotations

import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0093"))
import play

G = 0x0604F384
P1, P2 = 0x0604F584, 0x0604F984
MAIN = 0x0604F364
REC_STRUCT = 0x06053988
FIGHTING = (1, 2, 2, 1)
FAULTS = "06036EB4-06036ED3"


def rd16(p: play.Play, addr: int) -> int:
    return struct.unpack(">h", p.agent.bus_read(addr, 2))[0]


def rd_u16(p: play.Play, addr: int) -> int:
    return struct.unpack(">H", p.agent.bus_read(addr, 2))[0]


def snap_state(p: play.Play, tag: str) -> dict[str, object]:
    modes = p.agent.bus_read(G + 0x2F, 6).hex()
    rec = struct.unpack(">5H", p.agent.bus_read(REC_STRUCT, 10))
    info = {
        "main": p.words(MAIN, 4),
        "modes_2f_34": modes,
        "match_cnt_54": rd_u16(p, G + 0x54),
        "diff_49": p.byte(G + 0x49),
        "timer_66": rd_u16(p, G + 0x66),
        "surv_idx_1f5": p.byte(G + 0x1F5),
        "p1_id": f"{p.byte(P1 + 0xA2):02X}",
        "p2_id": f"{p.byte(P2 + 0xA2):02X}",
        "p1_life": (rd16(p, P1 + 0x5C), rd16(p, P1 + 0x5E)),
        "p1_saved_f4": rd16(p, P1 + 0xF4),
        "p1_meter_be": rd_u16(p, P1 + 0xBE),
        "p1_saved_f6": rd_u16(p, P1 + 0xF6),
        "p1_c4": p.byte(P1 + 0xC4),
        "p1_e9": p.byte(P1 + 0xE9),
        "p1_finish_15f": p.byte(P1 + 0x15F),
        "p1_wins_c6": p.byte(P1 + 0xC6),
        "p2_life": (rd16(p, P2 + 0x5C), rd16(p, P2 + 0x5E)),
        "rec_struct": rec,
        "queue_a4": p.byte(G + 0xA4),
        "queue_f2": p.agent.bus_read(G + 0xF2, 18).hex(),
    }
    print(f"[{tag}] {info}", flush=True)
    return info


def set_life(p: play.Play, slot: int, value: int) -> None:
    """Poke both +0x5C and +0x5E together per D-117."""
    p.agent.bus_write(slot + 0x5C, struct.pack(">2h", value, value))


def ko_with_attack(
    p: play.Play, attacker_p1: bool, pin_attacker: int | None = None
) -> None:
    """Walk/attack until one fighter falls (KO state leaves FIGHTING)."""
    plan = "toward+x,-,toward+y,-,toward+a,-"
    attacker = P1 if attacker_p1 else P2
    defender = P2 if attacker_p1 else P1
    for _ in range(80):
        if p.words(MAIN, 4) != FIGHTING:
            return
        if pin_attacker is not None:
            set_life(p, attacker, pin_attacker)
        if rd16(p, defender + 0x5C) > 1:
            set_life(p, defender, 1)
        if attacker_p1:
            p.fight(20, plan, "-")
        else:
            p.fight(20, "-", plan)


def run_win_leg(
    p: play.Play, name: str, p1_hp: int, wait_frames: int, p1_meter: int | None = None
) -> None:
    p.load(p.run / "fight1.mc0")
    p.agent.clear_events()
    if wait_frames:
        for _ in range(0, wait_frames, 60):
            set_life(p, P1, 144)
            set_life(p, P2, 144)
            p.pad.advance(min(60, wait_frames))
    set_life(p, P1, p1_hp)
    set_life(p, P2, 1)
    if p1_meter is not None:
        p.agent.bus_write(P1 + 0xBE, struct.pack(">H", p1_meter))
    snap_state(p, f"{name}-pre-ko")
    ko_with_attack(p, attacker_p1=True, pin_attacker=p1_hp)
    snap_state(p, f"{name}-after-ko")
    snapped_rec = False
    for t in range(400):
        now = p.words(MAIN, 4)
        if not snapped_rec and now == (1, 2, 2, 3):
            p.pad.advance(40)
            p.snap(f"{name}-recovery")
            snap_state(p, f"{name}-recovery")
            snapped_rec = True
        if now == FIGHTING and t > 10:
            break
        p.pad.advance(15)
    else:
        raise RuntimeError(f"{name}: fight 2 not reached: {p.state()}")
    p.pad.advance(30)
    p.snap(f"{name}-fight2")
    snap_state(p, f"{name}-fight2")
    exc = p.agent.events()
    print(f"[{name}] exceptions={len(exc)}", flush=True)


def run_loss_leg(p: play.Play, name: str, win_first: bool = False) -> None:
    p.load(p.run / "fight1.mc0")
    p.agent.clear_events()
    if win_first:
        set_life(p, P1, 120)
        set_life(p, P2, 1)
        ko_with_attack(p, attacker_p1=True, pin_attacker=120)
        for t in range(400):
            if p.words(MAIN, 4) == FIGHTING and t > 10:
                break
            p.pad.advance(15)
        else:
            raise RuntimeError(f"{name}: fight 2 not reached: {p.state()}")
        p.pad.advance(30)
    # Snapshot ranking/record tables before loss.
    before_6300 = p.agent.bus_read(0x06046300, 0x200)
    set_life(p, P1, 1)
    snap_state(p, f"{name}-pre-loss")
    ko_with_attack(p, attacker_p1=False, pin_attacker=144)
    states: list[tuple[int, ...]] = []
    snapped_res = False
    for step in range(500):
        now = p.words(MAIN, 4)
        if not states or states[-1] != now:
            states.append(now)
            print(f"[{name}] state -> {now}", flush=True)
        if not snapped_res and now[0] == 1 and now[1] >= 3:
            p.pad.advance(60)
            p.snap(f"{name}-results")
            snap_state(p, f"{name}-results")
            snapped_res = True
        if now[0] != 1 and len(states) > 2:
            break
        if now in ((1, 0, 0, 0), (1, 1, 0, 0)) and len(states) > 3:
            break
        if win_first and now[0] == 1 and now[1] >= 3 and step % 15 == 0:
            p.press("a", 12)
        else:
            p.pad.advance(20)
    after_6300 = p.agent.bus_read(0x06046300, 0x200)
    diffs = [
        f"+{i:03x}:{before_6300[i]:02x}->{after_6300[i]:02x}"
        for i in range(len(before_6300))
        if before_6300[i] != after_6300[i]
    ]
    print(f"[{name}] states={states}", flush=True)
    print(f"[{name}] 0x06046300 diffs ({len(diffs)}): {diffs[:40]}", flush=True)
    print(f"[{name}] exceptions={len(p.agent.events())}", flush=True)


def boot(p: play.Play) -> None:
    if (p.run / "menu.mc0").exists():
        p.load(p.run / "menu.mc0")
    else:
        p.menu()
    p.agent.command("bpmode log", f"bp pc {FAULTS}")
    p.agent.clear_events()
    p.snap("menu")
    # Stock menu.mc0 starts on row 1 (ARCADE MODE); Survival is row 4 (3x down).
    for _ in range(3):
        p.pad.hold("down", 6)
        p.pad.advance(20)
    p.snap("before-a")
    p.press("a", 120)
    print(
        f"[boot] after A: main={p.words(MAIN, 4)} G+0x33={p.byte(G + 0x33)} "
        f"cursor={p.byte(0x0604F375)}",
        flush=True,
    )
    p.snap("after-a")
    p.until((1, 1, 2, 0), 3000, 20)
    p.pad.advance(60)
    surv_flag = p.byte(G + 0x33)
    print(f"[boot] roster reached, G+0x33={surv_flag}", flush=True)
    if surv_flag != 1:
        raise RuntimeError(f"Expected Survival flag G+0x33==1, got {surv_flag}")
    p.snap("roster")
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
    p.save("fight1")
    p.snap("fight1")
    snap_state(p, "fight1")


def main() -> None:
    cmd, run = sys.argv[1], Path(sys.argv[2])
    p = play.Play(run)
    if cmd == "boot":
        boot(p)
    elif cmd == "legs":
        p.agent.command("bpmode log", f"bp pc {FAULTS}")
        run_win_leg(p, "legA", p1_hp=120, wait_frames=0, p1_meter=72)
        run_win_leg(p, "legB", p1_hp=30, wait_frames=0, p1_meter=72)
        run_win_leg(p, "legC", p1_hp=30, wait_frames=1200, p1_meter=72)
        run_loss_leg(p, "legD_loss0", win_first=False)
        run_loss_leg(p, "legE_win1_loss", win_first=True)
    else:
        raise SystemExit(f"unknown cmd {cmd!r}")


if __name__ == "__main__":
    main()
