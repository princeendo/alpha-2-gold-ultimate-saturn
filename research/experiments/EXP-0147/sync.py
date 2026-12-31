"""When the ending's pictures change, in the sound recording's seconds: sync.py RUN

RUN records its sound to RUN.wav. The recording grows with the frames, in lumps, so the
most it has had for its frame puts the two on one clock. Prints each new substep of the
ending and each change of the second picture's colours."""

import sys
from importlib import import_module
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0093"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0135"))
import arcade
import play

story = import_module("story")
COUNT = len(story.credits.FREE_BANKS) // 4  # rows of colours for a picture
RATE, FPS = 48_000 * 4, 59.8261  # NTSC, 352 dots


def main() -> None:
    p = play.Play(Path(sys.argv[1]))
    wav = Path(f"{sys.argv[1]}.wav")
    state = p.run / "won.mc0"
    if not state.exists():
        arcade.choose(p, False, "y")
        p.agent.bus_write(arcade.STAGE, b"\0\7")
        p.win(12000, "toward+x,-,toward+y,-")
        p.until((1, 5, 0, 1), 600, 5)
        p.save("won")
    colours = story.SHADOW + 32 * story.credits.FREE_BANKS[COUNT]
    seen: tuple[object, ...] = ()
    lead = 0.0
    out = []
    for _ in range(1500):
        frame = int(p.agent.status()["frame"])
        lead = max(lead, wav.stat().st_size / RATE - frame / FPS)
        now = (p.words(play.MAIN, 4), p.words(story.SUBSTEP, 1), b"")
        if now[1] == (3,):
            now = (*now[:2], p.agent.bus_read(colours + 2, 6).hex())
        if now != seen:
            out.append((frame, now))
            seen = now
        if now[0][:3] == (1, 5, 3):
            break
        p.pad.advance(3)
    for frame, what in out:
        print(frame, f"{frame / FPS + lead:8.2f}", what)


if __name__ == "__main__":
    main()
