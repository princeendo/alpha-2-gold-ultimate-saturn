"""Checks of the tool's own discs that no earlier experiment has (LIN-025, EXP-0172).

usage: check.py RUN partner MODE P1 PARTNER
       check.py RUN fights P1 PARTNER
       check.py RUN handoff P1 PARTNER FALLS
       check.py RUN music MODE
       check.py RUN state MODE NAME
       check.py hear DISC-FOLDER RECORDING.wav...

MODE is one of EXP-0168's verify.py, and ``versus`` for ``music``. P1 and PARTNER are
L for Linn or C for Chun-Li. ``partner`` takes a picture every 6 frames from the
partner's choice to the fight: their figures and names must not change (LIN-020).
``fights`` plays Dramatic Survival on from there, as her partner's shout after a KO
reset the game (LIN-027). In ``handoff`` one of the two falls in the first fight, P1 if
FALLS is 1 and the partner if 2, and the other must go on as the same fighter.
``music`` picks Linn and lets a fight run 50 s, for a recording. ``state`` saves the
start of a fight as NAME. ``hear`` prints the disc's three tunes that fit the last
minute of a recording best, and how well hers fits.
"""

import sys
from importlib import import_module
from pathlib import Path

sys.path.insert(0, ".")
modes = import_module("research.experiments.EXP-0168.verify")
P1, P2, THIRD, MAIN, FIGHTING = (
    modes.P1,
    modes.P2,
    modes.THIRD,
    modes.MAIN,
    modes.FIGHTING,
)
FIELDS = modes.FIGHTER, modes.MARK


def pick(p, slot: int, who: str) -> None:
    modes.solo.v157.move_to(p, slot, modes.CHUN_LI)
    for _ in range(3):
        if p.byte(slot + modes.MARK) == (2 if who == "L" else 0):
            break
        p.press("start", 45)
    assert p.byte(slot + modes.MARK) == (2 if who == "L" else 0)


def partner(p, mode: str, one: str, two: str) -> None:
    modes.enter(p, mode)
    pick(p, P1, one)
    p.press("x", 75)
    pick(p, P2, two)
    p.snap("pick")
    p.pad.hold("y", 4)
    for n in range(60):
        p.pad.advance(6)
        p.snap(f"exit{n:02d}")
        if p.words(MAIN, 2) != (1, 1):
            break
        if n % 10 == 9:
            p.pad.hold("a", 4)
    modes.solo.wait_talk_or_fight(p, "partner")
    p.snap("fight")
    got = [tuple(p.byte(s + f) for f in FIELDS) for s in (P1, THIRD)]
    print("in the fight", got, "frames of the exit", n + 1)
    assert got == [(modes.CHUN_LI, 2 if who == "L" else 0) for who in (one, two)]


def start_survival(p, one: str, two: str) -> None:
    modes.enter(p, "survdrama")
    for slot, who in ((P1, one), (P2, two)):
        pick(p, slot, who)
        p.press("x", 75)
    modes.solo.wait_talk_or_fight(p, "survdrama")
    p.save("first")


def fights(p, one: str, two: str) -> None:
    start_survival(p, one, two)
    for _ in range(900):
        main = p.words(MAIN, 4)
        if p.agent.events() or main[0] != 1:
            break
        if main == FIGHTING:
            p.win(40, "toward+x,-,toward+y,-")
        else:
            p.press("x", 10)
    print("ended at", p.state())
    # its crash resets the game without a fault at the addresses in FAULTS
    assert p.words(MAIN, 4) != (0, 0, 0, 0), "the game was reset"


def handoff(p, one: str, two: str, falls: str) -> None:
    def marks():
        return [(p.byte(s + FIELDS[0]), p.byte(s + FIELDS[1])) for s in (P1, THIRD)]

    start_survival(p, one, two)
    p.until(FIGHTING, 3000, 20)
    stays = marks()[1 if falls == "1" else 0]
    down, up = (P1, THIRD) if falls == "1" else (THIRD, P1)
    ko, foe = modes.solo.v158.ko_slot, p.byte(P2 + FIELDS[0])
    ko(p, falls == "1", down, [(up, 144), (P2, 144)], False)
    p.pad.advance(60)
    p.snap("down")
    ko(p, True, P2, [(up, 144)], False)
    for _ in range(900):
        p.pad.advance(6)
        if p.words(MAIN, 4) == FIGHTING and p.byte(P2 + FIELDS[0]) != foe:
            break
    p.pad.advance(60)
    p.snap("next")
    assert p.byte(P2 + FIELDS[0]) != foe and marks()[0] == stays, marks()
    p.fight(900, "toward+x,-,toward+y,-", "-")
    print("goes on as", stays, p.state())


def music(p, mode: str) -> None:
    if mode == "versus":
        rows = import_module("research.experiments.EXP-0150.list")
        p.row(2)
        p.pad.advance(400)
        while p.byte(rows.LIST + 3) != 19:
            p.press("down", 14)
        p.press("a+2b", 60)
        p.press("a+2a", 40)
        p.press("a", 40)
        p.press("start", 120)
        p.press("a+2a")
    else:
        modes.enter(p, mode)
        pick(p, P1, "L")
        p.press("x", 75)
        if modes.MODES[mode][2]:
            p.press("x", 75)
        modes.solo.wait_talk_or_fight(p, mode)
    p.until(FIGHTING, 6000, 20)
    print("fight", p.byte(P1 + modes.FIGHTER), p.byte(P1 + modes.MARK), "50 s")
    for _ in range(100):  # both stay alive, and the clock does not matter
        for slot in (P1, P2):
            if p.byte(slot + 0x5D) < 100:
                modes.solo.set_life(p, slot, 144)
        p.pad.advance(30)
    print(p.state())


def state(p, mode: str, name: str) -> None:
    modes.enter(p, mode)
    for slot in (P1, P2)[: 2 if modes.MODES[mode][2] else 1]:
        pick(p, slot, "L")
        p.press("x", 75)
    modes.solo.wait_talk_or_fight(p, mode)
    p.until(FIGHTING, 6000, 20)
    p.save(name)
    p.snap(name)
    print("saved", name, p.state())


def hear(disc: str, *recordings: str) -> None:
    import numpy as np
    from scipy.io import wavfile

    from tools.linn_addon import disc as image

    find = import_module("research.experiments.EXP-0058.find_streams")
    with next(Path(disc).glob("*Track 1*")).open("rb") as track:
        names = [f"S{n:02X}{part}.MUS" for n in range(0x100) for part in "01"]
        tunes = {}
        for name in names:
            try:
                data = image.read(track, name)
            except image.DiscError:
                continue
            words = np.frombuffer(data[: len(data) // 8192 * 8192], ">i2")
            pcm = words.reshape(-1, 2, 2048).transpose(0, 2, 1).reshape(-1, 2)
            if pcm.any():
                tunes[name] = find.mono8k(pcm, 32000)
    print(len(tunes), "tunes with sound")
    for path in recordings:
        rate, audio = wavfile.read(path)
        capture = find.mono8k(audio, rate)[-60 * find.RATE :]
        # a little noise, or silence would fit anything
        capture += np.random.default_rng(0).normal(0, 20, len(capture))
        fits = []
        for name, tune in tunes.items():
            for at in range(1, min(40, len(tune) // find.RATE - 5), 6):
                part = tune[at * find.RATE : (at + 5) * find.RATE]
                if np.linalg.norm(part) > 1e4:
                    fits.append((find.best_two(capture, part)[0][1], name, at))
        best: dict[str, float] = {}
        for fit, name, _ in fits:
            best[name] = max(best.get(name, 0), round(fit, 3))
        top = sorted(best.items(), key=lambda item: -item[1])[:3]
        hers = max(best.get("S3F0.MUS", 0), best.get("S3F1.MUS", 0))
        print(Path(path).name, *(f"{name} {fit}" for name, fit in top), f"hers {hers}")


def main() -> None:
    if sys.argv[1] == "hear":
        hear(*sys.argv[2:])
        return
    p = modes.play.Play(Path(sys.argv[1]))
    p.agent.command("bpmode log", f"bp pc {modes.arcade.FAULTS}")
    p.load(p.run / "menu.mc0")
    p.agent.clear_events()
    checks = (partner, fights, handoff, music, state)
    {c.__name__: c for c in checks}[sys.argv[2]](p, *sys.argv[3:])
    faults = len(p.agent.events())
    print(f"{' '.join(sys.argv[2:])}: exceptions {faults}", flush=True)
    assert faults == 0


if __name__ == "__main__":
    main()
