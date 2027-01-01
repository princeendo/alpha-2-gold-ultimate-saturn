"""Verify integrated Go Solo Dramatic Battle in Mednafen (DRA-034, EXP-0160).

usage: verify_go_solo_integration.py SUBCMD RUN
Subcommands:
  submenu, gosolo_course, teamup_regression, survival_regression,
  linn_gosolo, linn_off, cart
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
v157 = import_module("research.experiments.EXP-0157.verify_dramatic_survival")
v158 = import_module("research.experiments.EXP-0158.verify_go_solo_proto")

G, P1, P2, THIRD, MAIN = play.G, play.P1, play.P2, play.THIRD, play.MAIN
FIGHTING = (1, 2, 2, 1)
TIMER = G + 0x49
DEFEATED_MASK = G + mode.DEFEATED_MASK
COURSE_LIST = G + mode.COURSE_LIST
MATCH = G + mode.SURV_MATCH


def rd16(p: play.Play, addr: int) -> int:
    return int(struct.unpack(">h", p.agent.bus_read(addr, 2))[0])


def rd_u32(p: play.Play, addr: int) -> int:
    return int(struct.unpack(">I", p.agent.bus_read(addr, 4))[0])


def set_life(p: play.Play, slot: int, value: int) -> None:
    p.agent.bus_write(slot + mode.LIFE, struct.pack(">2h", value, value))


def resnap(p: play.Play, name: str) -> None:
    path = p.run / f"{name}.png"
    if path.exists():
        path.unlink()
    p.snap(name)


def menu_state(p: play.Play) -> tuple[int, ...]:
    return tuple(p.agent.bus_read(mode.SURV_STATE + 8, 4))


def solo_cache(p: play.Play) -> tuple[int, int, int, int, int]:
    raw = p.agent.bus_read(mode.SOLO_CACHE, 8)
    mask = struct.unpack_from(">I", raw, 0)[0]
    return mask, raw[4], raw[5], raw[6], raw[7]


def enter_menu(p: play.Play) -> None:
    if (p.run / "menu.mc0").exists():
        p.load(p.run / "menu.mc0")
    else:
        p.menu()
        p.save("menu")
    p.agent.command("bpmode log", f"bp pc {arcade.FAULTS}")
    p.agent.clear_events()


def win_round_timeout(p: play.Play, name: str) -> None:
    for _ in range(180):
        if p.words(MAIN, 4) == FIGHTING and p.byte(mode.TIME_OVER) == 0:
            break
        p.pad.advance(5)
    else:
        raise RuntimeError(f"{name}: fight not active: {p.state()}")
    prev_wins = p.byte(P1 + mode.WINS)
    set_life(p, P1, 144)
    set_life(p, P2, 100)
    set_life(p, THIRD, 100)
    p.agent.bus_write(TIMER, bytes([1]))
    for _ in range(90):
        p.pad.advance(5)
        if p.byte(mode.TIME_OVER) != 0 or p.byte(P1 + mode.WINS) > prev_wins:
            break
    else:
        raise RuntimeError(
            f"{name}: timeout win failed: {p.state()} "
            f"timer={p.byte(TIMER)} time_over={p.byte(mode.TIME_OVER)} "
            f"p1_wins={p.byte(P1 + mode.WINS)} p2_wins={p.byte(P2 + mode.WINS)}"
        )
    p.pad.advance(15)


def lose_round_timeout(p: play.Play, name: str) -> None:
    for _ in range(180):
        if p.words(MAIN, 4) == FIGHTING and p.byte(mode.TIME_OVER) == 0:
            break
        p.pad.advance(5)
    else:
        raise RuntimeError(f"{name}: fight not active: {p.state()}")
    prev_wins = p.byte(P2 + mode.WINS)
    set_life(p, P1, 100)
    set_life(p, P2, 144)
    set_life(p, THIRD, 144)
    p.agent.bus_write(TIMER, bytes([1]))
    for _ in range(90):
        p.pad.advance(5)
        if p.byte(mode.TIME_OVER) != 0 or p.byte(P2 + mode.WINS) > prev_wins:
            break
    else:
        raise RuntimeError(
            f"{name}: timeout loss failed: {p.state()} "
            f"timer={p.byte(TIMER)} time_over={p.byte(mode.TIME_OVER)} "
            f"p1_wins={p.byte(P1 + mode.WINS)} p2_wins={p.byte(P2 + mode.WINS)}"
        )
    p.pad.advance(15)


def open_drama_submenu(p: play.Play) -> None:
    p.row(6)  # Opens Dramatic Battle submenu (TEAM UP highlighted)
    p.pad.advance(25)


def run_submenu(p: play.Play) -> None:
    enter_menu(p)
    open_drama_submenu(p)
    assert menu_state(p) == (2, 0, 0, 0), menu_state(p)
    resnap(p, "submenu-teamup")

    p.pad.hold("down", 6)
    p.pad.advance(25)
    assert menu_state(p) == (2, 1, 0, 0), menu_state(p)
    resnap(p, "submenu-gosolo")

    # Cancel back to Row 6.
    p.pad.hold("b", 6)
    p.pad.advance(25)
    assert menu_state(p) == (0, 0, 0, 0), menu_state(p)
    resnap(p, "submenu-cancel")

    # Re-open Row 6 -> Go Solo -> fighter select -> backtrack with B -> Row 4.
    p.pad.hold("a", 6)
    p.pad.advance(25)
    assert menu_state(p) == (2, 0, 0, 0), menu_state(p)
    p.pad.hold("down", 6)
    p.pad.advance(20)
    p.pad.hold("a", 6)
    p.until((1, 1, 2, 0), 3000, 20)
    assert p.byte(mode.G + mode.FLAG) == mode.GO_SOLO
    p.pad.advance(40)
    p.pad.hold("b", 6)
    p.pad.advance(60)
    # Re-enter Row 4 cleanly from Mode Select if B returned there.
    enter_menu(p)
    p.row(4)
    p.pad.advance(25)
    assert menu_state(p) == (1, 0, 0, 0), menu_state(p)
    p.pad.hold("b", 6)
    p.pad.advance(25)
    assert menu_state(p) == (0, 0, 0, 0), menu_state(p)
    print(f"[submenu] PASS exc={len(p.agent.events())}")
    assert len(p.agent.events()) == 0


def expected_second(course: list[int], m: int, lead: int) -> int:
    for k in range(1, 8):
        cand = course[(m + k) & 7]
        if cand != lead:
            return cand
    return (lead + 1) & 0x0F


def wait_talk_or_fight(p: play.Play, name: str, snap_talk: str | None = None) -> None:
    saw_talk = False
    for t in range(450):
        now = p.words(MAIN, 4)
        if now[:2] == (1, 1) and t % 3 == 0:
            p.press("x", 10)
        elif now == FIGHTING and t > 5:
            p.pad.advance(8)
            return
        elif now[:2] == (1, 2):
            if snap_talk and not saw_talk:
                rec = rd_u32(p, mode.RECORDS)
                if rec >= mode.EXTRA:
                    p.pad.advance(45)
                    resnap(p, snap_talk)
                    saw_talk = True
                    print(
                        f"[{name}] snapped talk at {p.words(MAIN, 4)} records={rec:#x}",
                        flush=True,
                    )
                    p.press("x", 10)
            else:
                p.press("x", 10)
        p.pad.advance(12)
    raise RuntimeError(f"{name}: fight not reached: {p.state()}")


def run_gosolo_course(p: play.Play) -> None:
    enter_menu(p)
    open_drama_submenu(p)
    p.pad.hold("down", 6)
    p.pad.advance(20)
    p.pad.hold("a", 6)
    p.until((1, 1, 2, 0), 3000, 20)
    p.pad.advance(60)
    assert p.byte(mode.G + mode.FLAG) == mode.GO_SOLO
    # Reset RECORDS pointer so talk detection cannot match a stale address.
    p.agent.bus_write(mode.RECORDS, bytes(4))
    # Pick Ryu (default cell) with X -> zero partner prompt!
    p.press("x", 45)
    wait_talk_or_fight(p, "gosolo-f1", snap_talk="gosolo-talk")
    assert p.byte(mode.G + mode.HUMAN) == 1
    course = list(p.agent.bus_read(COURSE_LIST, 8))
    print(f"[gosolo] course={course}", flush=True)

    for m in range(8):
        lead = p.byte(P2 + mode.FIGHTER)
        third = p.byte(THIRD + mode.FIGHTER)
        match_now = struct.unpack(">H", p.agent.bus_read(MATCH, 2))[0]
        want_th = expected_second(course, match_now, lead)
        stage_now = struct.unpack(">H", p.agent.bus_read(mode.G + mode.STAGE, 2))[0]
        want_stage = p.byte(mode.STAGES + lead)
        # Verify Pad 2 cannot take over THIRD.
        cpus = (p.byte(P1 + 0xC5), p.byte(P2 + 0xC5), p.byte(THIRD + 0xC5))
        p.pad.hold("2a", 4)
        p.pad.advance(8)
        cpus_after = (p.byte(P1 + 0xC5), p.byte(P2 + 0xC5), p.byte(THIRD + 0xC5))
        print(
            f"[gosolo:f{m + 1}] match={match_now} ids=({p.byte(P1 + mode.FIGHTER)},"
            f"{lead},{third}) want_th={want_th} stage={stage_now}/{want_stage} "
            f"cpus={cpus}->{cpus_after}",
            flush=True,
        )
        assert match_now == m, (m, match_now)
        assert third == want_th, (m, lead, third, want_th)
        assert stage_now == want_stage or m == 7, (m, stage_now, want_stage)
        assert cpus == (0, 1, 1) and cpus_after == (0, 1, 1), (cpus, cpus_after)
        if m == 0:
            resnap(p, "gosolo-f1")
            (p.run / "f1_lead.txt").write_text(str(lead))
        if m == 1:
            # Test loss -> Continue -> retry exact cached pair & stage!
            cached_before = (lead, third, stage_now)
            lose_round_timeout(p, "f2-l1")
            v158.wait_fight(p, "f2-r2", first=False)
            lose_round_timeout(p, "f2-l2")
            # Wait for continue screen (major != 1 or step == continue).
            for _ in range(180):
                p.pad.advance(10)
                if p.words(MAIN, 4)[0] != 1 or p.words(MAIN, 4)[1] == 3:
                    break
            p.pad.advance(30)
            resnap(p, "gosolo-continue")
            # Press Start to continue, then X to re-select Ryu.
            for _ in range(80):
                now = p.words(MAIN, 4)
                if now[:2] == (1, 1):
                    break
                p.press("start", 12)
                p.pad.advance(12)
            p.until((1, 1, 2, 0), 3000, 20)
            p.pad.advance(45)
            p.press("x", 45)
            wait_talk_or_fight(p, "gosolo-f2-retry")
            retry_pair = (
                p.byte(P2 + mode.FIGHTER),
                p.byte(THIRD + mode.FIGHTER),
                struct.unpack(">H", p.agent.bus_read(mode.G + mode.STAGE, 2))[0],
            )
            print(
                f"[gosolo:continue] before={cached_before} retry={retry_pair} "
                f"cache={solo_cache(p)}",
                flush=True,
            )
            assert retry_pair == cached_before, (cached_before, retry_pair)
        if m == 7:
            resnap(p, "gosolo-f8")

        # Win both rounds cleanly via timeout.
        win_round_timeout(p, f"f{m + 1}-r1")
        v158.wait_fight(p, f"f{m + 1}-r2", first=False)
        win_round_timeout(p, f"f{m + 1}-r2")
        if m < 7:
            for _ in range(180):
                p.pad.advance(10)
                if p.words(MAIN, 4) != FIGHTING:
                    break
            wait_talk_or_fight(p, f"gosolo-f{m + 2}")
        else:
            # Wait for ALL CLEAR / ending screen.
            for _ in range(240):
                p.pad.advance(10)
                now = p.words(MAIN, 4)
                if now != FIGHTING and (
                    now[:2] != (1, 2)
                    or now[0] != 1
                    or now[:3] in ((1, 2, 3), (1, 5, 0))
                ):
                    break
            p.pad.advance(90)
            resnap(p, "gosolo-clear")
            print(
                f"[gosolo:clear] main={p.words(MAIN, 4)} exc={len(p.agent.events())}",
                flush=True,
            )
    assert len(p.agent.events()) == 0


def run_teamup_regression(p: play.Play) -> None:
    enter_menu(p)
    open_drama_submenu(p)
    p.pad.hold("a", 6)  # Confirm TEAM UP (default choice 0)
    p.until((1, 1, 2, 0), 3000, 20)
    p.pad.advance(60)
    assert p.byte(mode.G + mode.FLAG) == mode.DRAMATIC
    # Pick Ryu (0x00) then Chun-Li (0x04) with partner cursor.
    p.press("x", 45)
    p.pad.advance(30)
    v157.move_to(p, P2, 0x04)
    p.press("x", 45)
    wait_talk_or_fight(p, "teamup-f1")
    lead = p.byte(P2 + mode.FIGHTER)
    resnap(p, "teamup-f1")
    f1_file = p.run / "f1_lead.txt"
    want = int(f1_file.read_text()) if f1_file.exists() else lead
    third_id = p.byte(THIRD + mode.FIGHTER)
    print(
        f"[teamup] ids=({p.byte(P1 + mode.FIGHTER)},{lead},{third_id}) "
        f"want_lead={want} exc={len(p.agent.events())}"
    )
    assert p.byte(THIRD + mode.FIGHTER) == 0x04
    assert lead == want, (lead, want)
    assert len(p.agent.events()) == 0


def run_survival_regression(p: play.Play) -> None:
    # Classic Survival
    enter_menu(p)
    p.row(4)
    p.pad.advance(25)
    assert menu_state(p) == (1, 0, 0, 0)
    p.pad.hold("a", 6)
    p.until((1, 1, 2, 0), 3000, 20)
    p.pad.advance(60)
    assert p.byte(mode.G + mode.SURVIVAL) == 1
    p.press("x", 45)
    wait_talk_or_fight(p, "surv-classic")
    assert p.byte(THIRD + 0xC5) == 0 or p.byte(THIRD + mode.FIGHTER) != 0xFF
    print(f"[survival:classic] main={p.words(MAIN, 4)} exc={len(p.agent.events())}")

    # Dramatic Survival
    enter_menu(p)
    p.row(4)
    p.pad.advance(25)
    p.pad.hold("down", 6)
    p.pad.advance(20)
    p.pad.hold("a", 6)
    p.until((1, 1, 2, 0), 3000, 20)
    p.pad.advance(60)
    assert p.byte(mode.G + mode.SURVIVAL) == mode.SURV_DRAMATIC
    p.press("x", 45)
    p.pad.advance(30)
    v157.move_to(p, P2, 0x04)
    p.press("x", 45)
    wait_talk_or_fight(p, "surv-dramatic")
    print(f"[survival:dramatic] main={p.words(MAIN, 4)} exc={len(p.agent.events())}")
    assert len(p.agent.events()) == 0


def run_linn_gosolo(p: play.Play) -> None:
    enter_menu(p)
    open_drama_submenu(p)
    p.pad.hold("down", 6)
    p.pad.advance(20)
    p.pad.hold("a", 6)
    p.until((1, 1, 2, 0), 3000, 20)
    p.pad.advance(60)
    v157.pick_fighter(p, P1, (0x04, 2, mode.LINN), "x", "linn-gosolo")
    wait_talk_or_fight(p, "linn-gosolo-f1")
    resnap(p, "gosolo-linn")
    print(
        f"[linn_gosolo] ids=({p.byte(P1 + mode.FIGHTER)},{p.byte(P2 + mode.FIGHTER)},"
        f"{p.byte(THIRD + mode.FIGHTER)}) classic={p.byte(P1 + mode.CLASSIC)} "
        f"exc={len(p.agent.events())}"
    )
    assert p.byte(P1 + mode.FIGHTER) == 0x04
    assert p.byte(P1 + mode.CLASSIC) == mode.LINN
    assert len(p.agent.events()) == 0


def run_linn_off(p: play.Play) -> None:
    enter_menu(p)
    open_drama_submenu(p)
    p.pad.hold("down", 6)
    p.pad.advance(20)
    p.pad.hold("a", 6)
    p.until((1, 1, 2, 0), 3000, 20)
    p.pad.advance(60)
    p.press("x", 45)
    wait_talk_or_fight(p, "linn-off-f1")
    print(
        f"[linn_off] ids=({p.byte(P1 + mode.FIGHTER)},{p.byte(P2 + mode.FIGHTER)},"
        f"{p.byte(THIRD + mode.FIGHTER)}) exc={len(p.agent.events())}"
    )
    assert len(p.agent.events()) == 0


def run_cart(p: play.Play) -> None:
    enter_menu(p)
    p.row(6)  # Dramatic Battle locked without 4 MiB
    p.pad.advance(60)
    assert menu_state(p) == (0, 0, 0, 0)
    assert p.words(MAIN, 4) != (1, 1, 2, 0)
    # Re-load Mode Select cleanly (row 6 refusal leaves cursor elsewhere).
    enter_menu(p)
    v157.goto_row4(p)  # Survival goes directly to fighter select without submenu
    p.press("a", 120)
    p.until((1, 1, 2, 0), 3000, 20)
    assert p.byte(mode.G + mode.SURVIVAL) == 1
    print(f"[cart] locked row 6, direct classic survival exc={len(p.agent.events())}")
    assert len(p.agent.events()) == 0


def main() -> None:
    cmd, run = sys.argv[1], Path(sys.argv[2])
    p = play.Play(run)
    {
        "submenu": run_submenu,
        "gosolo_course": run_gosolo_course,
        "teamup_regression": run_teamup_regression,
        "survival_regression": run_survival_regression,
        "linn_gosolo": run_linn_gosolo,
        "linn_off": run_linn_off,
        "cart": run_cart,
    }[cmd](p)


if __name__ == "__main__":
    main()
