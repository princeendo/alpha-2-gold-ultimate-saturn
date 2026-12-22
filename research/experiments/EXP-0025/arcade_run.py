"""Drive a cold-booted launch.sh run through Arcade selection and progression.

usage:
  arcade_run.py RUN select (cammy|classic|bison|bison18) [--unlock]
  arcade_run.py RUN win LABEL

``select`` starts at power-on, presses Start every 6 s until SELECT.Z
is resident (title, then Arcade on Mode Select), saves ``roster.mc0``, picks
the fighter from Ryu's cell (Right, Right, Down, Down, Down; two Start
presses for Cammy, three for classic Cammy, one for Bison's alternate ID
18; a screenshot after each press), confirms Manual and Normal speed, and saves
``fight1-active.mc0`` once round one is live. ``--unlock`` writes the stock
Cammy unlock value ``FF`` to ``0x0600CC3A`` at the roster. It fails if the
roster never comes up, or if the fight does not have the Cammy asked for (P1's
ID, and the classic mark, slot ``+0x11F``; EXP-0047).

``win`` finishes the current match. In each live round it sets the CPU's
actual and displayed life words to 1, the method validated in EXP-0024,
then repeats walk-in Spiral Arrow inputs until the round ends. It logs
every main-state change with a screenshot and stops once the next match's
first round is live, saving ``LABEL-next.mc0``. During the victory screen
and map it also saves a screenshot every 15 frames.
"""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fight

ACTIVE = (1, 2, 2, 1)
STARTS = {"cammy": 2, "classic": 3, "bison": 0, "bison18": 1}
ROSTER = bytes.fromhex("D03DD23E")  # First words of SELECT.Z.
EXCEPTIONS = ("PC=06036EB4", "PC=06036EBC", "PC=06036EC4", "PC=06036ECC")


def menu(pad, names: str, rest: float) -> None:
    pad.keys(names, 1)
    time.sleep(0.1)
    pad.keys(names, 0)
    time.sleep(rest)


def overlay(agent) -> bytes:
    return agent.read("workramh", 0x66000, 4)


def wait_active(pad, timeout: float = 90) -> dict:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        state = fight.snapshot(pad.agent)
        if state["main"] == ACTIVE:
            return state
        time.sleep(0.1)
    raise RuntimeError("round one did not start")


def select(run: Path, fighter: str, unlock: bool) -> None:
    pad = fight.Pad(run)
    agent = pad.agent
    agent.run()
    time.sleep(30)  # Power-on logos.
    # Title, then Mode Select with Arcade as the default row. The menu
    # overlay is already resident on the title, so wait for SELECT.Z.
    for _ in range(30):
        if overlay(agent) == ROSTER:
            break
        menu(pad, "start", 6)
    else:
        raise RuntimeError("the roster did not come up")
    time.sleep(6)  # Roster fade-in.
    agent.screenshot(run / "roster.png")
    agent.savestate(run / "roster.mc0")
    if unlock:
        agent.write("workramh", 0xCC3A, b"\xff")
    for direction in ("right", "right", "down", "down", "down"):
        menu(pad, direction, 0.4)
    for press in range(STARTS[fighter]):
        menu(pad, "start", 0.7)
        agent.screenshot(run / f"press-{press + 1}.png")
    agent.screenshot(run / "selected.png")
    print("selected", agent.read("workramh", 0x4F626, 1).hex(), flush=True)
    menu(pad, "x", 1.2)  # Fighter.
    menu(pad, "x", 1.2)  # Manual.
    menu(pad, "x", 0.3)  # Normal speed.
    for index in range(12):
        agent.screenshot(run / f"to-fight-{index:02d}.png")
        time.sleep(0.6)
    state = wait_active(pad)
    agent.savestate(run / "fight1-active.mc0")
    agent.pause()
    ram = agent.read("workramh", 0x4F3E5, 1) + agent.read("workramh", 0x4F476, 8)
    print("fight1", state, "course", ram[:1].hex(), "route", ram[1:].hex(" "))
    agent.screenshot(run / "fight1-active.png")
    mark = agent.read("workramh", 0x4F6A3, 1)[0]
    print(f"mark {mark:02x}")
    want = (0x1E, fighter == "classic")
    if fighter in ("cammy", "classic") and (state["ids"][0], mark) != want:
        raise RuntimeError(f"ID {state['ids'][0]:02x} mark {mark:02x}, not {fighter}")


def win(run: Path, label: str) -> None:
    pad = fight.Pad(run)
    agent = pad.agent
    first = fight.snapshot(agent)
    base = len(agent.events())
    previous = None
    changes = shots = 0
    rounds_set = set()
    for _ in range(3000):
        state = fight.snapshot(agent)
        if any(code in line for line in agent.events()[base:] for code in EXCEPTIONS):
            agent.screenshot(run / f"{label}-exception.png")
            raise RuntimeError(f"SH-2 exception at {state}")
        if state["main"] != previous:
            changes += 1
            print(state, flush=True)
            agent.screenshot(run / f"{label}-{changes:02d}.png")
            previous = state["main"]
            if state["main"] == ACTIVE and state["ids"] != first["ids"]:
                pad.advance(60)
                agent.run()
                agent.savestate(run / f"{label}-next.mc0")
                agent.pause()
                agent.screenshot(run / f"{label}-next.png")
                print("next", fight.snapshot(agent), flush=True)
                return
        if state["main"] == ACTIVE and state["ids"] == first["ids"]:
            round_index = agent.read("workramh", 0x4F3C7, 1)
            if round_index not in rounds_set:
                rounds_set.add(round_index)
                original = agent.read("workramh", 0x4F9E0, 4)
                print("round", round_index.hex(), "cpu life", original.hex())
                agent.write("workramh", 0x4F9E0, bytes.fromhex("00010001"))
            pad.keys("right", 1)
            pad.advance(15)
            pad.keys("right", 0)
            for group in ("down", "down+right", "right+c"):
                pad.keys(group, 1)
                pad.advance(4)
                pad.keys(group, 0)
            pad.advance(48)
        else:
            pad.advance(15)
            if state["main"][2] in (3, 4):  # Victory screen and map.
                shots += 1
                agent.screenshot(run / f"{label}-v{shots:03d}.png")
    raise RuntimeError("next match did not start")


def main() -> None:
    run = Path(sys.argv[1]).resolve()
    if sys.argv[2] == "select" and sys.argv[3] in STARTS:
        select(run, sys.argv[3], "--unlock" in sys.argv[4:])
    elif sys.argv[2] == "win":
        win(run, sys.argv[3])
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
