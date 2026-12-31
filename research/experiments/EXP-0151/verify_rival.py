"""Verify Linn's cropped dialogue portrait and standard rival rules (EXP-0151).

usage: verify_rival.py {nosuper,super,chunli} RUN [KEY]

RUN is a start.sh run directory containing ``menu.mc0``.
- ``nosuper``: full P1 Linn Arcade clear with normal moves only. Asserts ``+0xE4`` stays
  0, Charlie (``03``) never appears, and fight 7 is Ryu (``00``), fight 8 is Bison
  (``0A``). Saves screenshots of Bison's pre-final exchange.
- ``super``: P1 Linn Arcade clear winning rounds with *Pulse Barrage* (unpoked
  ``+0xE4``, ``+0xD3``, ``G+0x1C``) until ``+0xE4 == 5``, then normal moves. Asserts
  Charlie (``03``) triggers once as an inserted rival with his dialogue, and the course
  resumes to Bison with no second Charlie fight. Saves screenshots of both exchanges.
- ``chunli``: P1 stock Chun-Li Arcade check verifying rival table ``0x11`` (Gen) and
  stock course rows after ``LINS.Z`` loads.
"""

from __future__ import annotations

import os
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0135"))
import arcade

play = arcade.play
FAULTS = "06036EB4-06036ED3"
FIGHTING = (1, 2, 2, 1)
STAGE = play.G + 0x54
SCENE = play.G + 0x8B
DEMO_FLAG = play.G + 0xA9
SUPER_WINS = play.P1 + 0xE4
LOST = play.P1 + 0xD3
CONTINUES = play.G + 0x1C
METER = play.P1 + 0xBE
RIVAL_ENTRY = 0x0604B5B0 + 4
CHUN_LI_ROWS = 0x0604A3EF + 0x80 * 4
CHUN_LI, CHARLIE, RYU, BISON, GEN = 4, 3, 0, 0xA, 0x11


def super_barrage(p: play.Play) -> None:
    """Execute Linn's QCFx2 + P Pulse Barrage facing P2."""
    x1, x2 = p.words(play.P1 + 0x10, 1)[0], p.words(play.P2 + 0x10, 1)[0]
    fwd = "right" if x1 <= x2 else "left"
    for way in ("down", f"down+{fwd}", fwd) * 2:
        p.pad.hold(way, 3)
    p.pad.hold(f"{fwd}+x+y+z", 4)
    p.pad.advance(4)


def win_with_supers(p: play.Play, target_e4: int) -> None:
    """Win the current fight using Pulse Barrage until ``P1+0xE4 >= target_e4``."""
    last_e4 = p.byte(SUPER_WINS)
    last_round = p.byte(play.G + 0x55)
    for step in range(400):
        now = p.words(play.MAIN, 4)
        if now[:2] != (1, 2) or now[2] > 2:
            break
        beaten = p.byte(play.P2 + 0x5C) & 0x80
        e4 = p.byte(SUPER_WINS)
        rnd = p.byte(play.G + 0x55)
        if e4 != last_e4 or rnd != last_round:
            print(
                f"  round update: round={rnd} P1+0xE4={e4} P1+0xD3={p.byte(LOST)}",
                flush=True,
            )
            last_e4, last_round = e4, rnd
        if now == FIGHTING and not beaten:
            if e4 >= target_e4:
                p.agent.bus_write(play.P1 + 0x5C, bytes([0, 0x90, 0, 0x90]))
                p.agent.bus_write(play.P2 + 0x5C, bytes([0, 1, 0, 0x90]))
                p.fight(48, "toward+x,-,toward+y,-", "-")
                continue
            p.agent.bus_write(play.P1 + 0x5C, bytes([0, 0x90, 0, 0x90]))
            p.agent.bus_write(METER, struct.pack(">H", 0x90))
            # 20 HP survives blocked level-3 Barrage (15 chip) for clean KOs only.
            p.agent.bus_write(play.P2 + 0x5C, bytes([0, 0x14, 0, 0x90]))
            if step % 2 == 0:
                super_barrage(p)
                p.pad.advance(40)
            else:
                # Close in slightly if the opponent jumped or moved out of range.
                p.pad.advance(20)
        else:
            p.pad.advance(20)


def wait_next_fight(
    p: play.Play, number: int, capture_prefix: str
) -> tuple[bool, int, int]:
    """Advance until the next fight or title, snapping dialogue states."""
    over = False
    snap_count = 0
    for t in range(0, 24000, 20):
        now = p.words(play.MAIN, 4)
        if now == FIGHTING:
            return False, p.byte(SCENE), p.byte(DEMO_FLAG)
        over |= now[:2] == (1, 5) or now[0] != 1
        if over and now[0] == 2:
            p.snap("title")
            return True, p.byte(SCENE), p.byte(DEMO_FLAG)
        # Capture pre-fight talk/demo frames (state 1.2.1.x or whenever scene flag != 0)
        if not over and (p.byte(SCENE) != 0 or now[:3] == (1, 2, 1)) and t % 80 == 0:
            p.snap(f"{capture_prefix}-{number}-t{snap_count:03d}")
            snap_count += 1
        elif not over and p.byte(play.G + 0x54) >= 6 and t % 120 == 0:
            p.snap(f"{capture_prefix}-{number}-w{snap_count:03d}")
            snap_count += 1
        elif over and t % 360 == 0:
            p.snap(f"end-{snap_count:03d}")
            snap_count += 1
        p.pad.advance(20)
    raise RuntimeError(f"stopped at {p.state()}")


def run_arcade(p: play.Play, use_supers: bool, key: str) -> None:
    arcade.choose(p, False, key)
    p.agent.command("bpmode log", f"bp pc {FAULTS}")
    p.agent.clear_events()
    seen_opps: list[tuple[int, int, int, int]] = []
    for number in range(1, 13):
        stage = p.byte(STAGE)
        opp = p.byte(play.P2 + 0xA2)
        scene = p.byte(SCENE)
        demo = p.byte(DEMO_FLAG)
        e4 = p.byte(SUPER_WINS)
        d3 = p.byte(LOST)
        cont = p.byte(CONTINUES)
        print(
            f"fight {number}: stage={stage} opp={opp:02X} scene={scene:02X} "
            f"demo={demo:02X} E4={e4} D3={d3} cont={cont}",
            flush=True,
        )
        seen_opps.append((stage, opp, scene, demo))
        p.snap(f"fight{number}")
        if use_supers and e4 < 5:
            win_with_supers(p, 5)
        else:
            p.win(12000, "toward+x,-,toward+y,-")
        print(
            f"  after fight {number}: E4={p.byte(SUPER_WINS)} D3={p.byte(LOST)} "
            f"cont={p.byte(CONTINUES)}",
            flush=True,
        )
        prefix = "talk-sup" if use_supers else "talk-nosup"
        done, next_scene, next_demo = wait_next_fight(p, number, prefix)
        if done:
            break
        if next_scene or next_demo:
            print(
                f"  next pre-fight had scene={next_scene:02X} demo={next_demo:02X}",
                flush=True,
            )
        p.pad.advance(30)
    exc = len(p.agent.events())
    print(f"title reached; exceptions: {exc}", flush=True)
    if exc:
        raise RuntimeError(f"exceptions occurred: {exc}")
    charlie_fights = [x for x in seen_opps if x[1] == CHARLIE]
    if not use_supers:
        assert not charlie_fights, f"Charlie appeared without supers: {seen_opps}"
        assert seen_opps[-1][1] == BISON, seen_opps
        before_bison = [x for x in seen_opps if x[1] != 0x14]
        assert before_bison[-2][1] == RYU and before_bison[-1][1] == BISON, seen_opps
        assert p.byte(SUPER_WINS) == 0, f"E4 unexpectedly nonzero: {p.byte(SUPER_WINS)}"
    else:
        assert len(charlie_fights) == 1, (
            f"Expected 1 Charlie rival fight, got {charlie_fights} in {seen_opps}"
        )
        assert charlie_fights[0][3] == 1, (
            f"Charlie fight did not have rival demo flag 1: {charlie_fights[0]}"
        )
        assert seen_opps[-1][1] == BISON, seen_opps


def run_chunli(p: play.Play) -> None:
    os.environ["SQUARE"] = "04+0"
    arcade.choose(p, False, "a")
    p.agent.command("bpmode log", f"bp pc {FAULTS}")
    p.agent.clear_events()
    rival = p.byte(RIVAL_ENTRY)
    rows = p.agent.bus_read(CHUN_LI_ROWS, 0x80)
    print(
        f"Chun-Li fight 1: rival_entry={rival:02X} opp={p.byte(play.P2 + 0xA2):02X} "
        f"rows[0:8]={rows[:8].hex()} rows[6:8]={rows[6:8].hex()}",
        flush=True,
    )
    assert rival == GEN, f"Expected Chun-Li rival GEN (0x11), got {rival:02X}"
    assert all(rows[i + 6 : i + 8] == bytes([RYU, BISON]) for i in range(0, 0x80, 8))
    p.win(12000, "toward+x,-,toward+y,-")
    p.pad.advance(60)
    exc = len(p.agent.events())
    print(f"Chun-Li fight 1 won; exceptions: {exc}", flush=True)
    assert exc == 0, f"exceptions: {exc}"


def main() -> None:
    mode = sys.argv[1]
    run = Path(sys.argv[2])
    key = sys.argv[3] if len(sys.argv) > 3 else "a"
    p = play.Play(run)
    for old in p.run.glob("*.png"):
        old.unlink()
    if mode == "nosuper":
        run_arcade(p, False, key)
    elif mode == "super":
        run_arcade(p, True, key)
    elif mode == "chunli":
        run_chunli(p)
    else:
        raise ValueError(f"unknown mode: {mode}")


if __name__ == "__main__":
    main()
