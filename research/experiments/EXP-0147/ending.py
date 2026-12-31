"""One Arcade fight, then the ending, to the staff roll: ending.py RUN PAD [KEY]

RUN is a run of EXP-0093's start.sh with the state ``menu``. EXP-0135's ``SQUARE``
chooses the fighter. The count of fights won is set to the last, so that this win ends
the course. Prints when each file of music is named, and its cue."""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0093"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0135"))
import arcade
import play

NAMED = "0600BD00-0600BD00"  # r4 the number, r5 which file: EXP-0021's routine
LAST = 7
FILE_NAMES = 0x0601A868  # who is called for a file's name
ROLL = 30  # looks at the staff roll, 20 frames apart


def main() -> None:
    p = play.Play(Path(sys.argv[1]))
    two = sys.argv[2] == "2"
    arcade.choose(p, two, sys.argv[3] if len(sys.argv) > 3 else "a")
    print(p.state(), p.words(arcade.STAGE, 1), flush=True)
    if two:  # ``win`` helps the left side
        play.P1, play.P2 = play.P2, play.P1
        play.THIRD = play.P1
        fight = p.fight
        p.fight = lambda frames, first, second: fight(frames, second, first)
    p.agent.bus_write(arcade.STAGE, LAST.to_bytes(2, "big"))
    p.agent.command("bpmode log", f"bp pc {NAMED} pc {arcade.FAULTS}")
    p.agent.clear_events()
    p.win(12000, "toward+x,-,toward+y,-")
    last: tuple[int, ...] = ()
    rolling = 0
    for t in range(0, 12000, 20):
        now = p.words(play.MAIN, 4)
        if now != last:
            print(t, now, flush=True)
            last = now
        for event in p.agent.events():
            v = dict(re.findall(r"(\w+)=([0-9A-Fa-f]+)", event))
            print("  file", v.get("frame"), v.get("PC"), v.get("R4"), v.get("R5"))
        p.agent.clear_events()
        if now[:3] == (1, 5, 1) and t % 240 == 0:
            p.snap(f"end-{t:05d}")
        rolling += now[:3] == (1, 5, 4)
        if rolling == ROLL or now[0] != 1:
            break
        p.pad.advance(20)
    p.snap("roll")
    names = p.agent.bus_read(FILE_NAMES, 4).hex()
    print("end", p.state(), "names by", names, flush=True)


if __name__ == "__main__":
    main()
