"""The public disc never gives Linn, and its modes still work (LIN-021, EXP-0168).

usage: verify.py RUN CHECK [MARK]

CHECK is a mode: arcade, training, akuma, teamup, gosolo, survival, survdrama, survsolo.
It presses Start three times on Chun-Li for each fighter that the pad picks, asks for
MARK there (0, or 2 on the full disc) and in the fight, and plays the match to its end.
Or: ``loads``, three select screens in a row and the packs each loads; ``rank``, the
score table with rows of Linn's as the full disc writes them; ``save``, and ``restore``
with that run in place of MARK, a backup of such a table. RUN holds its menu.mc0.
"""

import re
import struct
import sys
import time
from importlib import import_module
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0160"))
import verify_go_solo_integration as solo

play, arcade = solo.play, solo.arcade
choose = import_module("research.experiments.EXP-0134.choose")
P1, P2, THIRD, MAIN, FIGHTING = solo.P1, solo.P2, solo.THIRD, solo.MAIN, solo.FIGHTING
CHUN_LI, FIGHTER, MARK = 4, 0xA2, 0x11F
SELECT = (1, 1, 2, 0)
# Mode Select's row, the line of its submenu, whether the pad picks a partner too
MODES = {
    "arcade": (1, None, False),
    "training": (3, None, True),
    "akuma": (5, None, False),
    "survival": (4, 0, False),
    "survdrama": (4, 1, True),
    "survsolo": (4, 2, False),
    "teamup": (6, 0, True),
    "gosolo": (6, 1, False),
}
LOADER = 0x060169FE
RANKING = 0x06046314  # five rows of 16 bytes: fighter at 8, costume at 9 (D-183)


def enter(p: play.Play, name: str) -> None:
    row, line, _ = MODES[name]
    p.row(row)
    if line is not None:
        p.pad.advance(25)
        for _ in range(line):
            p.pad.hold("down", 6)
            p.pad.advance(20)
        p.pad.hold("a", 6)
    p.until(SELECT, 3000, 20)
    p.pad.advance(60)


def pick(p: play.Play, slot: int, want: int, name: str) -> None:
    solo.v157.move_to(p, slot, CHUN_LI)
    seen = []
    for _ in range(3):
        p.press("start", 45)
        seen.append((p.byte(slot + FIGHTER), p.byte(slot + MARK)))
    print(name, "after each Start", seen, flush=True)
    p.snap(name)
    assert seen[-1] == (CHUN_LI, want), (name, seen)
    p.press("x", 45)


def mode(p: play.Play, name: str, want: int) -> None:
    enter(p, name)
    pick(p, P1, want, f"{name}-p1")
    if MODES[name][2]:
        p.pad.advance(30)
        pick(p, P2, want, f"{name}-partner")
    solo.wait_talk_or_fight(p, name)
    slots = [P1, *([P2] if name == "training" else [THIRD] if MODES[name][2] else [])]
    got = [(p.byte(s + solo.mode.FIGHTER), p.byte(s + MARK)) for s in slots]
    assert got == [(CHUN_LI, want)] * len(slots), (name, got)
    p.snap(f"{name}-fight")
    foe = p.byte(P2 + solo.mode.FIGHTER)
    if name == "training":
        p.fight(900, "toward+x,-,toward+y,-", "-")
        print("training", p.state())
        return
    for _ in range(3):  # rounds
        if name.endswith("solo"):
            solo.round_timeout(p, name, 1)
        else:
            for _ in range(20):
                p.win(240, "toward+x,-,toward+y,-")
                beaten = p.byte(P2 + 0x5C) & 0x80 or p.words(MAIN, 4) != FIGHTING
                if beaten or p.byte(P2 + solo.mode.FIGHTER) != foe:
                    break
        for _ in range(600):
            now = p.words(MAIN, 4)
            over = now[:2] != (1, 2) or p.byte(P2 + solo.mode.FIGHTER) != foe
            if over or (now == FIGHTING and not p.byte(solo.mode.TIME_OVER)):
                break
            p.pad.advance(5)
        if over:
            break
    assert over, (name, "no end", p.state())
    print(name, f"over, foe was {foe:02X}:", p.state(), flush=True)
    if name == "akuma":  # one fight, and then its own end
        p.pad.advance(600)
        return
    solo.wait_talk_or_fight(p, name)  # and the next one starts
    print(name, "next fight", p.state(), f"foe {p.byte(P2 + solo.mode.FIGHTER):02X}")


def loads(p: play.Play) -> None:
    for n in range(3):
        p.agent.command("bpmode log", f"bp pc {LOADER:08X}-{LOADER:08X}")
        p.agent.clear_events()
        enter(p, "arcade")
        p.pad.advance(120)
        names = []
        for event in p.agent.events():
            at = int(re.search(r"R4=([0-9A-Fa-f]+)", event)[1], 16)
            names.append(p.agent.bus_read(at, 12).split(b"\0")[0].decode("latin1"))
        print(f"select screen {n + 1} loads", names, flush=True)
        if n < 2:  # the console's own way back, which leaves the cartridge as it is
            p.pad.hold("a+b+c+start", 10)
            p.pad.advance(120)
            assert p.words(MAIN, 2) != (1, 1), p.state()
            p.menu()


def rank(p: play.Play, want: int) -> None:
    """After one won and one lost fight. Rows 1 and 2 are Linn's, 3 is Chun-Li's."""
    enter(p, "arcade")
    pick(p, P1, want, "rank-pick")
    solo.wait_talk_or_fight(p, "rank")
    for row, costume in ((0, choose.HERS | 1), (1, choose.HERS), (2, 0)):
        at = RANKING + 16 * row
        p.agent.bus_write(at, struct.pack(">I", 900_000 - 100_000 * row))
        p.agent.bus_write(at + 8, bytes([CHUN_LI, costume]))
    for row, score in ((3, 2), (4, 1)):  # or the player's does not enter the table
        p.agent.bus_write(RANKING + 16 * row, struct.pack(">I", score))
    p.fight(600, "toward+x,-,toward+y,-", "-")
    for t in range(0, 14000, 20):
        now = p.words(MAIN, 4)
        if now[0] == 2:
            break
        if now == FIGHTING and not p.byte(P1 + 0x5C) & 0x80:
            p.agent.bus_write(P1 + 0x5C, bytes([0, 1, 0, 0x90]))
        if now[1] > 2 and t % 60 == 0:
            p.snap(f"rank{t:05d}")
            p.press("a", 4)
        p.pad.advance(20)
    assert now[0] == 2, p.state()
    print(p.state(), p.agent.bus_read(RANKING, 80).hex(" ", 16))


def backup(p: play.Play, line: int) -> None:
    """Mode Select's last row: line 0 saves, 1 loads"""
    for _ in range(8):
        p.press("down", 20)
    p.press("a", 200)
    for _ in range(line):
        p.press("down", 20)
    p.press("a", 120)
    p.snap(f"backup{line}-ask")
    p.press("a", 300)
    p.snap(f"backup{line}-done")


def save(p: play.Play) -> None:
    """Save a table with Linn's rows; Mednafen writes it to the run's profile/sav"""
    for row in range(5):
        costume = bytes([CHUN_LI, choose.HERS | 1 if row < 2 else 0])
        p.agent.bus_write(RANKING + 16 * row + 8, costume)
    want = p.agent.bus_read(RANKING, 80)
    backup(p, 0)
    p.pad.advance(600)
    (p.run / "table").write_bytes(want)
    print("saved", want.hex(" ", 16))


def restore(p: play.Play, source: Path) -> None:
    """Load on this disc what ``save`` saved on the other, from a cold start with its
    profile/sav in place. A saved state would bring its own backup memory."""
    p.menu()
    p.agent.command("bpmode log", f"bp pc {arcade.FAULTS}")
    p.agent.clear_events()
    before = p.agent.bus_read(RANKING, 80)
    backup(p, 1)
    got = p.agent.bus_read(RANKING, 80)
    print("before", before.hex(" ", 16), "\nloaded", got.hex(" ", 16))
    print("the table is in the save:", got == (source / "table").read_bytes())


def main() -> None:
    began, name = time.monotonic(), sys.argv[2]
    more = sys.argv[3] if len(sys.argv) > 3 else "0"
    p = play.Play(Path(sys.argv[1]))
    p.agent.command("bpmode log", f"bp pc {arcade.FAULTS}")
    if name != "restore":
        p.load(p.run / "menu.mc0")
    p.agent.clear_events()
    if name == "loads":
        loads(p)
        return
    if name == "save":
        save(p)
    elif name == "restore":
        restore(p, Path(more))
    elif name == "rank":
        rank(p, int(more))
    else:
        mode(p, name, int(more))
    faults = len(p.agent.events())
    print(f"{name}: exceptions {faults}, {time.monotonic() - began:.0f} s", flush=True)
    assert faults == 0


if __name__ == "__main__":
    main()
