"""Verify full Dramatic Survival integration in Mednafen (DRA-033, EXP-0157).

usage: verify_dramatic_survival.py {no4mb,submenu,mixed,mirror,drama} RUN-DIR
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
fc = import_module("research.experiments.EXP-0086.fight_colours")
drawing = mode.drawing

G, P1, P2, THIRD, MAIN = play.G, play.P1, play.P2, play.THIRD, play.MAIN
FIGHTING = (1, 2, 2, 1)
PARTNER_ROW = drawing.PALETTE + 32 * mode.PARTNER_BANK
ALPHA_A = struct.pack(">6H", 0xBBD2, 0x9B0E, 0x9A8A, 0x9206, 0x8942, 0x80DE)
CLASSIC_A = struct.pack(">6H", *fc.CLASSIC[1])
CHUN_A_GREEN = bytes.fromhex("81c68146810480c2801e8016")


def rd16(p: play.Play, addr: int) -> int:
    return struct.unpack(">h", p.agent.bus_read(addr, 2))[0]


def rd_u16(p: play.Play, addr: int) -> int:
    return struct.unpack(">H", p.agent.bus_read(addr, 2))[0]


def set_life(p: play.Play, slot: int, value: int) -> None:
    p.agent.bus_write(slot + 0x5C, struct.pack(">2h", value, value))


def surv_state(p: play.Play) -> tuple[int, ...]:
    return tuple(p.agent.bus_read(mode.SURV_STATE, 12))


def pick_addr(p: play.Play) -> int:
    return mode.resident(
        course=True, choose=True, talk=True, gallery=True, survival=True
    )[1]["pick"]


def move_to(p: play.Play, slot: int, target: int) -> None:
    want = 0x0A if target == 0x1E else target
    for step in range(48):
        if p.byte(slot + 0xA2) == want:
            return
        btn = "down" if step % 5 == 4 else "right"
        p.pad.hold(btn, 6)
        p.pad.advance(14)
    raise RuntimeError(f"cursor did not reach {want:02X}, at {p.byte(slot + 0xA2):02X}")


def pick_fighter(
    p: play.Play, slot: int, spec: tuple[int, int, int], key: str, name: str
) -> None:
    target, starts, mark = spec
    move_to(p, slot, target)
    for _ in range(max(starts, 6)):
        if (p.byte(slot + 0xA2), p.byte(slot + 0x11F)) == (target, mark):
            break
        p.press("start", 45)
    got = (p.byte(slot + 0xA2), p.byte(slot + 0x11F))
    assert got == (target, mark), f"{name}: got {got}, want {(target, mark)}"
    p.press(key, 45)


def goto_row4(p: play.Play) -> None:
    if (p.run / "menu.mc0").exists():
        p.load(p.run / "menu.mc0")
    else:
        p.menu()
    for _ in range(3):
        p.pad.hold("down", 6)
        p.pad.advance(20)


def ko(
    p: play.Play,
    attacker_p1: bool,
    pin_slots: list[tuple[int, int]] | None = None,
    defender_slot: int | None = None,
) -> None:
    plan = "toward+x,-,toward+y,-,toward+a,-"
    defender = defender_slot or (P2 if attacker_p1 else P1)
    for _ in range(100):
        if p.words(MAIN, 4) != FIGHTING:
            return
        if pin_slots:
            for slot, val in pin_slots:
                set_life(p, slot, val)
        if rd16(p, defender + 0x5C) > 1:
            set_life(p, defender, 1)
        p.fight(20, plan, "-") if attacker_p1 else p.fight(20, "-", plan)
    raise RuntimeError(f"KO not achieved: {p.state()}")


def wait_fight(p: play.Play, name: str, first: bool = False) -> tuple[int, int]:
    p1_pre = rd16(p, P1 + 0x5C)
    third_pre = rd16(p, THIRD + 0x5C)
    saw_rec = False
    for t in range(450):
        now = p.words(MAIN, 4)
        if first and now[:2] == (1, 1) and t % 3 == 0:
            p.press("x", 10)
        if now == (1, 2, 2, 3):
            saw_rec = True
        elif not saw_rec and now[:3] == (1, 2, 2):
            p1_pre = rd16(p, P1 + 0x5C)
            third_pre = rd16(p, THIRD + 0x5C)
        if now == FIGHTING and (first or t > 10):
            break
        p.pad.advance(15)
    else:
        raise RuntimeError(f"{name}: fighting not reached: {p.state()}")
    p.pad.advance(5)
    return p1_pre, third_pre


def run_no4mb(p: play.Play) -> None:
    goto_row4(p)
    p.agent.command("bpmode log", f"bp pc {arcade.FAULTS}")
    p.agent.clear_events()
    # 1 press on Survival enters Classic Survival directly (no submenu).
    p.press("a", 120)
    p.until((1, 1, 2, 0), 3000, 20)
    p.pad.advance(60)
    flag = p.byte(G + mode.SURVIVAL)
    sub = surv_state(p)[8:11]
    print(f"[no4mb] G+0x33={flag} sub={sub} exc={len(p.agent.events())}", flush=True)
    assert flag == 1, flag
    assert sub == (0, 0, 0), sub
    assert len(p.agent.events()) == 0


def run_submenu(p: play.Play) -> None:
    goto_row4(p)
    p.agent.command("bpmode log", f"bp pc {arcade.FAULTS}")
    p.agent.clear_events()
    # Open Survival submenu.
    p.press("a", 30)
    sub0 = surv_state(p)[8:11]
    p.snap("submenu-classic")
    # Toggle to DRAMATIC.
    p.pad.hold("down", 6)
    p.pad.advance(25)
    sub1 = surv_state(p)[8:11]
    p.snap("submenu-dramatic")
    # Cancel with B back to Mode Select row 4.
    p.press("b", 35)
    sub_b = surv_state(p)[8:11]
    p.snap("submenu-cancel")
    print(f"[submenu] open={sub0} down={sub1} cancel={sub_b}", flush=True)
    assert sub0 == (1, 0, 0), sub0
    assert sub1 == (1, 1, 0), sub1
    assert sub_b == (0, 0, 0), sub_b

    # Re-open and pick CLASSIC -> solo Fight 1 -> win Fight 1 -> lose Fight 2
    # to confirm Classic Survival still writes 0x06046404 records!
    p.press("a", 30)
    p.press("a", 120)
    p.until((1, 1, 2, 0), 3000, 20)
    p.pad.advance(60)
    assert p.byte(G + mode.SURVIVAL) == 1
    p.press("a", 90)
    wait_fight(p, "classic-f1", first=True)
    print(
        f"[classic-f1] p1={p.byte(P1 + 0xA2):#x} playing={p.byte(G + mode.PLAYING)}",
        flush=True,
    )
    assert p.byte(P1 + 0xA2) == 0x00
    before = p.agent.bus_read(0x06046300, 0x200)
    ko(p, True, pin_slots=[(P1, 100)])
    wait_fight(p, "classic-f2")
    ko(p, False, defender_slot=P1)
    for _ in range(400):
        now = p.words(MAIN, 4)
        if now[0] != 1:
            break
        if now[0] == 1 and now[1] >= 3:
            p.press("a", 12)
        else:
            p.pad.advance(20)
    after = p.agent.bus_read(0x06046300, 0x200)
    diffs = sum(1 for a, b in zip(before, after, strict=True) if a != b)
    print(
        f"[classic-regression] record_diffs={diffs} exc={len(p.agent.events())}",
        flush=True,
    )
    assert diffs > 0, "Classic Survival stopped writing ranking records!"
    assert len(p.agent.events()) == 0


def run_mixed(p: play.Play) -> None:
    goto_row4(p)
    p.agent.command("bpmode log", f"bp pc {arcade.FAULTS}")
    p.agent.clear_events()
    p.press("a", 30)  # open submenu
    p.pad.hold("down", 6)
    p.pad.advance(20)
    p.press("a", 120)  # confirm DRAMATIC
    p.until((1, 1, 2, 0), 3000, 20)
    p.pad.advance(60)
    assert p.byte(G + mode.SURVIVAL) == 2

    # Pick Ryu (P1) and Chun-Li (eligible Survival fighter, button A colour).
    pick_fighter(p, P1, (0x00, 0, 0), "x", "mixed-p1")
    p.pad.advance(20)
    p.snap("select-partner")
    pick_fighter(p, P2, (0x04, 0, 0), "a", "mixed-partner")
    pk = p.agent.bus_read(pick_addr(p), 4)
    print(f"[mixed] pick={list(pk)} PLAYING={p.byte(G + mode.PLAYING)}", flush=True)
    assert pk[2] == 0x04 and pk[3] != 0, list(pk)
    # Wait for P2+0xA2 opponent overwrite to confirm nameplate freeze.
    locked_snapped = False
    for t in range(180):
        now = p.words(MAIN, 4)
        if now == FIGHTING:
            break
        if now[:2] == (1, 1):
            if not locked_snapped and p.byte(P2 + 0xA2) != 0x04:
                p.snap("select-locked")
                locked_snapped = True
            if t % 3 == 0:
                p.press("x", 10)
        p.pad.advance(10)
    wait_fight(p, "mixed-f1", first=True)
    ids = (p.byte(P1 + 0xA2), p.byte(P2 + 0xA2), p.byte(THIRD + 0xA2))
    stage = rd_u16(p, G + 0x40)
    p.snap("mixed-fight1")
    p.save("mixed-fight1")
    print(
        f"[mixed-f1] ids={[hex(i) for i in ids]} stage={stage:#x} "
        f"locked_snapped={locked_snapped} exc={len(p.agent.events())}",
        flush=True,
    )
    assert ids[0] == 0x00 and ids[2] == 0x04 and 0 <= ids[1] < 0x1F, ids
    assert stage == 0x13, stage
    assert CHUN_A_GREEN in p.agent.bus_read(PARTNER_ROW, 32), p.agent.bus_read(
        PARTNER_ROW, 32
    ).hex()

    # Leg A: both survive Fight 1 -> Fight 2 carry-over.
    p.agent.bus_write(P1 + 0xBE, struct.pack(">H", 72))
    ko(p, True, pin_slots=[(P1, 40), (THIRD, 70)])
    p1_pre, third_pre = wait_fight(p, "mixed-f2")
    total = rd_u16(p, mode.RECOVER_TOTAL)
    p1_f2, third_f2 = rd16(p, P1 + 0x5C), rd16(p, THIRD + 0x5C)
    p1_f4 = rd16(p, P1 + 0xF4)
    p.snap("mixed-fight2")
    ids2 = (p.byte(P1 + 0xA2), p.byte(P2 + 0xA2), p.byte(THIRD + 0xA2))
    print(
        f"[mixed-f2] ids={ids2} "
        f"total={total} p1={p1_pre}->{p1_f2}(f4={p1_f4}) third={third_pre}->{third_f2} "
        f"meter={rd_u16(p, P1 + 0xBE)} exc={len(p.agent.events())}",
        flush=True,
    )
    assert p1_f4 == min(144, p1_pre + total)
    assert third_f2 == min(144, third_pre + total)

    # Leg B: P1 KO handoff -> Chun-Li promoted with chosen A colour preserved.
    p.load(p.run / "mixed-fight1.mc0")
    p.agent.clear_events()
    set_life(p, P1, -1)
    set_life(p, THIRD, 50)
    ko(p, True, pin_slots=[(P1, -1), (THIRD, 50)])
    wait_fight(p, "mixed-handoff")
    p1_meta = (
        p.byte(P1 + 0xA2),
        p.byte(P1 + mode.CLASSIC),
        p.byte(P1 + mode.VARIANT),
        p.byte(P1 + mode.COLOUR),
        p.byte(P1 + 0xC5),
    )
    p.snap("mixed-handoff")
    p1_pal = p.agent.bus_read(mode.contact.P1_ROW, 32)
    assert CHUN_A_GREEN in p1_pal, p1_pal.hex()
    p.pad.advance(45)
    x0 = rd16(p, P1 + 0x10)
    p.pad.advance(15)
    x_idle = rd16(p, P1 + 0x10)
    p.pad.hold("right", 20)
    x_move = rd16(p, P1 + 0x10)
    print(
        f"[mixed-handoff] meta={p1_meta} pick={list(pk)} "
        f"x=({x0},{x_idle},{x_move}) exc={len(p.agent.events())}",
        flush=True,
    )
    assert p1_meta[0] == 0x04 and p1_meta[4] == 0
    assert (p1_meta[2], p1_meta[1], p1_meta[3]) == (pk[0], pk[1], pk[3]), (p1_meta, pk)
    assert x_idle == x0 and x_move > x_idle + 5

    # Leg C: timeout win -> Fight 2 reached cleanly.
    p.load(p.run / "mixed-fight1.mc0")
    p.agent.clear_events()
    set_life(p, P1, 100)
    set_life(p, THIRD, 100)
    set_life(p, P2, 10)
    p.agent.bus_write(G + 0x49, bytes([1]))
    wait_fight(p, "mixed-timeout")
    print(
        f"[mixed-timeout] match={rd_u16(p, G + 0x54)} exc={len(p.agent.events())}",
        flush=True,
    )
    assert rd_u16(p, G + 0x54) == 1

    # Leg D: loss & Classic Survival record isolation (0x06046300..0x06046500).
    p.load(p.run / "mixed-fight1.mc0")
    p.agent.clear_events()
    before = p.agent.bus_read(0x06046300, 0x200)
    ko(p, True, pin_slots=[(P1, 80), (THIRD, 80)])
    wait_fight(p, "mixed-iso-f2")
    set_life(p, P1, 1)
    set_life(p, THIRD, -1)
    ko(p, False, pin_slots=[(THIRD, -1)], defender_slot=P1)
    for _ in range(400):
        now = p.words(MAIN, 4)
        if now[0] != 1:
            break
        if now[0] == 1 and now[1] >= 3:
            p.press("a", 12)
        else:
            p.pad.advance(20)
    after = p.agent.bus_read(0x06046300, 0x200)
    diffs = sum(1 for a, b in zip(before, after, strict=True) if a != b)
    print(
        f"[mixed-isolation] end_main={p.words(MAIN, 4)} record_diffs={diffs} "
        f"exc={len(p.agent.events())}",
        flush=True,
    )
    assert diffs == 0, f"Dramatic Survival wrote {diffs} bytes into ranking area!"

    # Leg E: 18-fight Survival course boundary (G+0x50 bitmask -> last opp -> title).
    p.load(p.run / "mixed-fight1.mc0")
    p.agent.clear_events()
    perm_idx = p.byte(G + 0x1F5)
    perm_ptr = struct.unpack(">I", p.agent.bus_read(0x0604B428 + 4 * perm_idx, 4))[0]
    last_opp = p.byte(perm_ptr + 17)
    p.agent.bus_write(G + 0x50, struct.pack(">I", 0x0003FFFF ^ (1 << last_opp)))
    ko(p, True, pin_slots=[(P1, 100), (THIRD, 100)])
    wait_fight(p, "mixed-match17")
    print(
        f"[mixed-match17] match={rd_u16(p, G + 0x54)} "
        f"ids={(p.byte(P1 + 0xA2), p.byte(P2 + 0xA2), p.byte(THIRD + 0xA2))} "
        f"last_opp={last_opp} exc={len(p.agent.events())}",
        flush=True,
    )
    assert rd_u16(p, G + 0x54) == 17
    assert p.byte(P2 + 0xA2) == last_opp
    assert len(p.agent.events()) == 0
    before = p.agent.bus_read(0x06046300, 0x200)
    ko(p, True, pin_slots=[(P1, 100), (THIRD, 100)])
    for _ in range(400):
        now = p.words(MAIN, 4)
        if now[0] != 1:
            break
        if now[0] == 1 and now[1] >= 3:
            p.press("a", 12)
        else:
            p.pad.advance(20)
    after = p.agent.bus_read(0x06046300, 0x200)
    diffs = sum(1 for a, b in zip(before, after, strict=True) if a != b)
    print(
        f"[mixed-cycle] end_main={p.words(MAIN, 4)} record_diffs={diffs} "
        f"exc={len(p.agent.events())}",
        flush=True,
    )
    assert p.words(MAIN, 4) == (2, 1, 0, 0), p.words(MAIN, 4)
    assert diffs == 0
    assert len(p.agent.events()) == 0

    # Leg F: pad2 solo handoff -> P1 promoted with pad 2 (P1+2 == 1).
    p.load(p.run / "mixed-fight1.mc0")
    p.agent.clear_events()
    p.agent.bus_write(mode.JOINED, b"\x01")
    set_life(p, P1, -1)
    set_life(p, THIRD, 50)
    ko(p, True, pin_slots=[(P1, -1), (THIRD, 50)])
    wait_fight(p, "mixed-pad2-handoff")
    p1_id = p.byte(P1 + 0xA2)
    p1_pad = p.byte(P1 + 2)
    print(
        f"[mixed-pad2-handoff] p1_id={p1_id:#x} p1_pad={p1_pad} "
        f"exc={len(p.agent.events())}",
        flush=True,
    )
    assert p1_id == 0x04
    assert p1_pad == 1
    assert len(p.agent.events()) == 0


def run_mirror(p: play.Play) -> None:
    goto_row4(p)
    p.agent.command("bpmode log", f"bp pc {arcade.FAULTS}")
    p.agent.clear_events()
    p.press("a", 30)
    p.pad.hold("down", 6)
    p.pad.advance(20)
    p.press("a", 120)
    p.until((1, 1, 2, 0), 3000, 20)
    p.pad.advance(60)
    pick_fighter(p, P1, (0x00, 0, 0), "x", "mirror-p1")
    p.pad.advance(20)
    pick_fighter(p, P2, (0x00, 0, 0), "x", "mirror-partner")
    wait_fight(p, "mirror-f1", first=True)
    p.snap("mirror-fight1")
    ids = (p.byte(P1 + 0xA2), p.byte(P2 + 0xA2), p.byte(THIRD + 0xA2))
    print(f"[mirror] ids={ids} exc={len(p.agent.events())}", flush=True)
    assert ids[0] == 0x00 and ids[2] == 0x00 and 0 <= ids[1] < 0x1F, ids
    assert len(p.agent.events()) == 0


def run_drama(p: play.Play) -> None:
    if (p.run / "menu.mc0").exists():
        p.load(p.run / "menu.mc0")
    else:
        p.menu()
    p.agent.command("bpmode log", f"bp pc {arcade.FAULTS}")
    p.agent.clear_events()
    p.row(6)  # Dramatic Battle
    p.until((1, 1, 2, 0), 3000, 20)
    p.pad.advance(60)
    assert p.byte(G + mode.FLAG) == 2 and p.byte(G + mode.SURVIVAL) == 0
    pick_fighter(p, P1, (0x00, 0, 0), "x", "drama-p1")
    p.pad.advance(20)
    pick_fighter(p, P2, (0x1E, 0, 0), "x", "drama-partner")
    wait_fight(p, "drama-f1", first=True)
    p.snap("dra-regression")
    ids = (p.byte(P1 + 0xA2), p.byte(P2 + 0xA2), p.byte(THIRD + 0xA2))
    print(f"[drama-regression] ids={ids} exc={len(p.agent.events())}", flush=True)
    assert ids[0] == 0x00 and ids[2] == 0x1E
    assert len(p.agent.events()) == 0


def main() -> None:
    cmd, run = sys.argv[1], Path(sys.argv[2])
    p = play.Play(run)
    {
        "no4mb": run_no4mb,
        "submenu": run_submenu,
        "mixed": run_mixed,
        "mirror": run_mirror,
        "drama": run_drama,
    }[cmd](p)


if __name__ == "__main__":
    main()
