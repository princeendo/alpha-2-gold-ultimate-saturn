"""Cold-boot Go Solo Survival. Never load a checkpoint or skip a fight."""

import sys
from importlib import import_module
from pathlib import Path

q = import_module("research.experiments.EXP-0161.verify")
v, d, m = q.v, q.d, q.m
P1, P2, THIRD, G = q.P1, q.P2, q.THIRD, q.G


def run(p, plan):
    if plan not in ("assist", "spin", "sweep"):
        raise ValueError(plan)
    p.menu()
    p.agent.command("bpmode log", f"bp pc {v.arcade.FAULTS}")
    p.agent.clear_events()
    p.row(4)
    p.pad.advance(25)
    p.pad.hold("up", 6)
    p.pad.advance(25)
    assert v.menu_state(p) == (1, 2, 0, 0)
    p.press("a", 120)
    p.until((1, 1, 2, 0), 3000, 20)
    p.pad.advance(60)
    assert p.byte(G + m.SURVIVAL) == 3
    if plan == "spin":
        d.move_to(p, P1, 16)
    p.press("x", 90)
    d.wait_fight(p, "first", first=True)
    records = p.agent.bus_read(0x06046300, 512)
    leads = []
    for n in range(18):
        print(
            "fight",
            n + 1,
            p.state(),
            "match",
            v.rd16(p, v.MATCH),
            "mask",
            hex(v.rd_u32(p, G + 0x50)),
            "exc",
            len(p.agent.events()),
        )
        p.snap(f"start{n + 1:02}")
        lead = p.byte(P2 + m.FIGHTER)
        assert lead not in leads
        assert v.rd_u32(p, G + 0x50) == sum(1 << previous for previous in leads)
        leads.append(lead)
        assert v.rd16(p, v.MATCH) == n
        assert p.byte(THIRD + m.FIGHTER) == (n + (lead == n)) % 18
        assert tuple(p.byte(s + 0xC5) for s in (P1, P2, THIRD)) == (0, 1, 1)
        assert not p.agent.events()
        if plan == "assist":
            a, b = (P2, THIRD) if n % 2 == 0 else (THIRD, P2)
            v.v158.ko_slot(p, True, a, [(P1, 100), (b, 144)], False)
            assert p.words(v.MAIN, 4) == v.FIGHTING
            v.v158.ko_slot(p, True, b, [(P1, 100)])
        else:
            for i in range(1200):
                if p.words(v.MAIN, 4) != v.FIGHTING:
                    break
                key = "x+y+z" if plan == "spin" else "down+c"
                p.pad.hold(key, 6)
                if i % 100 == 99:
                    print(i, p.state())
        print("result", p.state(), p.byte(m.RESULT))
        p.snap(f"end{n + 1:02}")
        if p.byte(m.RESULT) != 1:
            raise RuntimeError(f"{plan} did not win fight {n + 1}: {p.state()}")
        assert all(v.rd16(p, slot + m.LIFE) < 0 for slot in (P2, THIRD))
        if n < 17:
            p.until((1, 2, 2, 3), 3000, 10)
            p.pad.advance(45)
            print("results phase", p.state())
            d.wait_fight(p, "next")
    q.finish(p, True, records)
    print("complete", leads)


if __name__ == "__main__":
    game = v.play.Play(Path(sys.argv[1]))
    try:
        run(game, sys.argv[2])
    except Exception:
        print(game.state(), game.agent.events()[:3])
        game.snap("failure")
        raise
