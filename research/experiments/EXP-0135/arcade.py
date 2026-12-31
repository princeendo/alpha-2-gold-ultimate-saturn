"""Play Arcade with Linn from Mode Select to the title: arcade.py RUN PAD [KEY]

RUN is a run of EXP-0093's start.sh with the state ``menu``. The pad picks Chun-Li's
square after three presses of Start, or with ``SQUARE=04+0`` another one, and wins every
fight as EXP-0093's ``win`` does. Saves a state before each fight and pictures of the
talks and of all that follows the last fight, and counts the console's exceptions.
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0093"))
import play

FAULTS = "06036EB4-06036ED3"
FIGHTING = (1, 2, 2, 1)
STAGE, SCENE = play.G + 0x54, play.G + 0x8B


def choose(p: play.Play, two: bool, key: str) -> None:
    pad, slot = ("2", play.P2) if two else ("", play.P1)
    square, _, starts = os.environ.get("SQUARE", "04+3").partition("+")
    p.load(p.run / "menu.mc0")
    if two:  # Arcade is the first row that a new Mode Select stands on
        p.press("2a", 60)
    else:
        p.row(1)
    p.until((1, 1, 2, 0), 3000, 20)
    p.pad.advance(60)
    for move in range(48):
        if p.byte(slot + 0xA2) == int(square, 16):
            break
        p.pad.hold(pad + ("down" if move % 8 == 7 else "right"), 6)
        p.pad.advance(14)
    else:
        raise RuntimeError("square not reached")
    for _ in range(int(starts)):
        p.press(pad + "start", 45)
    p.snap("chosen")
    p.press(pad + key, 60)
    for _ in range(12):  # style and speed
        if p.words(play.MAIN, 2) != (1, 1):
            break
        p.press(pad + "a", 40)
    p.until(FIGHTING, 6000, 10)


def main() -> None:
    p = play.Play(Path(sys.argv[1]))
    for old in p.run.glob("*.png"):  # the emulator does not write over one
        old.unlink()
    two = sys.argv[2] == "2"
    choose(p, two, sys.argv[3] if len(sys.argv) > 3 else "a")
    if two:  # ``win`` helps the left side
        play.P1, play.P2 = play.P2, play.P1
        play.THIRD = play.P1
        fight = p.fight
        p.fight = lambda frames, first, second: fight(frames, second, first)
    p.agent.command("bpmode log", f"bp pc {FAULTS}")
    p.agent.clear_events()
    for number in range(1, 13):
        stage, scene = p.words(STAGE, 1)[0], p.byte(SCENE)
        print(f"fight {number}: {p.state()} won {stage} talk {scene:02X}", flush=True)
        p.save(f"fight{number}")
        p.snap(f"fight{number}")
        p.win(12000, "toward+x,-,toward+y,-")
        over = False
        for t in range(0, 24000, 20):
            now = p.words(play.MAIN, 4)
            if now == FIGHTING:
                break
            over |= now[:2] == (1, 5) or now[0] != 1
            if over and now[0] == 2:
                p.snap("title")
                print(f"title; exceptions: {len(p.agent.events())}", flush=True)
                return
            if t % (240 if over else 80) == 0 and (over or number > 5):
                p.snap(f"after{number}-{t:05d}")
            p.pad.advance(20)
        else:
            raise RuntimeError(f"stopped at {p.state()}")
        p.pad.advance(30)


if __name__ == "__main__":
    main()
