"""Pictures of every screen with Linn's portrait: shots.py RUN MODE KEY [KEY2]

RUN is a run of EXP-0093's start.sh with the state ``menu``. MODE is ``1`` or ``2``
(Arcade with that pad, to the winner's screen and, after a loss, the roster again),
``versus`` (Linn on both sides, KEY and KEY2; the first wins) or ``dramatic`` (the
select screen, KEY and the partner's KEY2). Counts the console's exceptions."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0135"))
import arcade

play = arcade.play
PLAN = "toward+x,-,toward+y,-"


def pick(p: "play.Play", slot: int, pad: str, key: str, name: str) -> None:
    for move in range(48):
        if p.byte(slot + 0xA2) == 4:
            break
        p.pad.hold(pad + ("down" if move % 8 == 7 else "right"), 6)
        p.pad.advance(14)
    for _ in range(3):
        p.press(pad + "start", 45)
    p.snap(f"{name}-chosen")
    p.press(pad + key, 40)
    p.snap(f"{name}-picked")


def to_fight(p: "play.Play", name: str) -> None:
    """Through styles, the VS screen and loading"""
    shown = 0
    for t in range(500):
        now = p.words(play.MAIN, 4)
        if now == arcade.FIGHTING:
            return
        if now[:2] == (1, 1) and t % 3 == 0:
            p.press("a", 10)
            p.press("2a", 10)
        if now[:3] == (1, 2, 1) and t % 4 == 0:
            p.snap(f"{name}-vs{shown:02d}")
            shown += 1
        p.pad.advance(10)
    raise RuntimeError(p.state())


def finish(p: "play.Play", name: str, two: bool, lose: bool, plan: str) -> None:
    if two:  # ``win`` helps the left side
        play.P1, play.P2 = play.P2, play.P1
        fight = p.fight
        p.fight = lambda frames, first, second: fight(frames, second, first)
    if lose:
        me = play.P1
        for _ in range(400):
            now = p.words(play.MAIN, 4)
            if now == (1, 3, 1, 6):
                break
            if now == arcade.FIGHTING and not p.byte(me + 0x5C) & 0x80:
                p.agent.bus_write(me + 0x5C, bytes([0, 1, 0, 0x90]))
            p.pad.advance(20)
        p.pad.advance(30)
        p.snap(f"{name}-continue")
        p.press(("2" if two else "") + "start", 10)
        p.until((1, 1, 2, 0), 3000, 20)
        p.pad.advance(90)
        p.snap(f"{name}-again")
        return
    p.win(12000, plan)
    for n in range(8):
        p.pad.advance(60)
        p.snap(f"{name}-win{n}")


def main() -> None:
    p = play.Play(Path(sys.argv[1]))
    mode, keys = sys.argv[2], sys.argv[3:]
    p.agent.command("bpmode log", f"bp pc {arcade.FAULTS}")
    p.load(p.run / "menu.mc0")
    p.agent.clear_events()
    lose = keys[-1] == "lose"
    if mode in ("1", "2"):
        two = mode == "2"
        if two:
            p.press("2a", 60)
        else:
            p.row(1)
        p.until((1, 1, 2, 0), 3000, 20)
        p.pad.advance(60)
        pick(p, play.P2 if two else play.P1, "2" if two else "", keys[0], "a")
        to_fight(p, "a")
        finish(p, "a", two, lose, PLAN)
    else:
        p.row(2 if mode == "versus" else 6)
        p.pad.advance(500)
        pick(p, play.P1, "", keys[0], "p1")
        pick(p, play.P2, "2" if mode == "versus" else "", keys[1], "p2")
        to_fight(p, "v")
        if mode == "versus":
            finish(p, "v", False, False, "toward,toward+x,-")  # P2 waits
    print(sys.argv[2:], p.state(), "exceptions", len(p.agent.events()), flush=True)


if __name__ == "__main__":
    main()
