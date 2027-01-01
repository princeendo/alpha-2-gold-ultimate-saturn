"""EXP-0161 Mednafen driver. Use a matching menu checkpoint."""

import sys
from importlib import import_module
from pathlib import Path

v = import_module("research.experiments.EXP-0160.verify_go_solo_integration")
d = v.v157
m = v.mode
P1, P2, THIRD, G = v.P1, v.P2, v.THIRD, v.G


def fight(p, solo, index):
    ids = tuple(p.byte(slot + m.FIGHTER) for slot in (P1, P2, THIRD))
    controls = tuple(p.byte(slot + 0xC5) for slot in (P1, P2, THIRD))
    print(
        p.state(),
        ids,
        controls,
        d.surv_state(p),
        p.byte(G + 0x1F5),
        v.rd16(p, v.MATCH),
        p.agent.bus_read(G + 0xF2, 12).hex(),
        len(p.agent.events()),
    )
    p.save(f"fight{index}")
    p.snap(f"fight{index}")
    assert v.rd16(p, v.MATCH) == index
    if solo:
        assert controls == (0, 1, 1)
        assert ids[2] == (index + (ids[1] == index)) % 18
    assert not p.agent.events()


def start(p, solo):
    v.enter_menu(p)
    d.goto_row4(p)
    p.press("a", 30)
    if solo:
        p.pad.hold("up", 6)
    else:
        p.pad.advance(6)
    p.pad.advance(25)
    print("menu", v.menu_state(p))
    p.snap("menu-choice")
    assert v.menu_state(p) == (1, 2 if solo else 0, 0, 0)
    p.press("a", 120)
    p.until((1, 1, 2, 0), 3000, 20)
    p.pad.advance(60)
    print("select", p.byte(G + m.SURVIVAL), p.state())
    assert p.byte(G + m.SURVIVAL) == (3 if solo else 1)
    p.press("x", 90)
    d.wait_fight(p, "first", first=True)
    fight(p, solo, 0)


def finish(p, solo, before):
    for _ in range(400):
        now = p.words(v.MAIN, 4)
        if now[0] != 1:
            break
        if now[1] >= 3:
            p.press("a", 12)
        else:
            p.pad.advance(20)
    after = p.agent.bus_read(0x06046300, 512)
    print(
        "exit",
        p.state(),
        "record changes",
        sum(x != y for x, y in zip(before, after, strict=True)),
        "exceptions",
        len(p.agent.events()),
    )
    assert p.words(v.MAIN, 4)[0] != 1
    if solo:
        assert before == after
    assert not p.agent.events()


def play_leg(p, leg):
    solo = leg not in ("control", "seed-classic")
    p.load(p.run / "fight0.mc0")
    p.agent.command("bpmode log", f"bp pc {v.arcade.FAULTS}")
    p.agent.clear_events()
    before = p.agent.bus_read(0x06046300, 512)
    if leg == "idle":
        prev = p.byte(0x0604F37C)
        loops = 0
        for _ in range(10):
            p.pad.advance(30)
            cur = p.byte(0x0604F37C)
            loops += (cur - prev) & 255
            prev = cur
        print("loops in 300", loops, p.state())
        p.snap("idle")
        finish(p, solo, before)
        return
    if leg == "throws":
        combat = import_module("research.experiments.EXP-0159.verify_go_solo_combat")
        combat.ko_natural(p, P2, THIRD)
        assert v.rd16(p, P2 + m.LIFE) < 0 and p.words(v.MAIN, 4) == v.FIGHTING
        combat.ko_natural(p, THIRD, P2)
        print("throws", p.state())
    elif leg in ("lead", "third"):
        a, b = (P2, THIRD) if leg == "lead" else (THIRD, P2)
        v.v158.ko_slot(p, True, a, [(P1, 100), (b, 144)], False)
        print("one down", p.state())
        assert p.words(v.MAIN, 4) == v.FIGHTING and v.rd16(p, v.MATCH) == 0
        assert v.rd16(p, b + m.LIFE) > 0
        p.snap("one-down")
        v.v158.ko_slot(p, True, b, [(P1, 100)])
    else:
        if leg == "last":
            table = v.rd_u32(p, 0x0604B428 + 4 * p.byte(G + 0x1F5))
            last = p.byte(table + 17)
            p.agent.bus_write(G + 0x50, (0x3FFFF ^ (1 << last)).to_bytes(4, "big"))
        for slot in (P2, THIRD) if solo else (P2,):
            v.set_life(p, slot, 10)
        v.set_life(p, P1, 70)
        p.agent.bus_write(v.TIMER, b"\x01")
    if leg.startswith("seed"):
        p.agent.command("bpmode halt", "bp pc 06023128-06023128")
        p.pad.advance(1200)
        print("calculator", p.agent.status(), p.state())
        assert p.agent.status()["pc"] == "06023128"
        assert len(p.agent.events()) == 1
        assert p.byte(v.TIMER) == 0
        v.set_life(p, P1, 70)
        p.agent.bus_write(G + 0x1E, bytes.fromhex("1234"))
        p.agent.command("bpmode log", f"bp pc {v.arcade.FAULTS}")
        p.agent.clear_events()
        p.pad.advance(15)
        print("recovery", p.state(), p.words(0x06053988, 5))
        assert p.words(0x06053988, 5) == (35, 0, 0, 35, 4)
        p.snap("recover")
    else:
        p.until((1, 2, 2, 3), 3000, 10)
        p.pad.advance(40)
        p.snap("recover")
    d.wait_fight(p, "next")
    fight(p, solo, 17 if leg == "last" else 1)
    if leg.startswith("seed"):
        assert v.rd16(p, P1 + m.LIFE) == 105
        assert p.byte(P2 + m.FIGHTER) == 3
    if leg == "last":
        assert p.byte(P2 + m.FIGHTER) == last
        v.round_timeout(p, "clear", 1)
    else:
        v.set_life(p, P1, 1)
    finish(p, solo, before)


if __name__ == "__main__":
    leg = sys.argv[1]
    if leg not in {
        "classic",
        "solo",
        "seed-classic",
        "seed-solo",
        "lead",
        "third",
        "throws",
        "idle",
        "last",
        "control",
        "timeout",
    }:
        raise SystemExit(f"unknown leg: {leg}")
    p = v.play.Play(Path(sys.argv[2]))
    if leg in ("classic", "solo"):
        start(p, leg == "solo")
    else:
        play_leg(p, leg)
