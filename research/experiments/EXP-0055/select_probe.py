"""Probe the Arcade select screen's portrait colours on the Bison cell (CAM-018).

usage: select_probe.py RUN-DIR watch KIND RANGE...  (KIND read or write)
       select_probe.py RUN-DIR mock
       select_probe.py RUN-DIR groups FIRST[-LAST]...  (colour indices 0-47)

RUN-DIR is an EXP-0025 ``launch.sh`` run holding ``roster.mc0`` (the Arcade
roster from ``arcade_run.py``). Both modes unlock the roster (``0xCC3A``),
move P1 to the Bison cell and press Start (6 frames, then 45 idle): three
times for ``watch``, printing the hits after each press with the fighter
byte and the classic mark; twice for ``mock``, which then reads Cammy's 48
select colours from the shadow ``0x0605484C`` (second buffer ``0x0605584C``),
swaps blue and green in every blue-dominant colour, writes both buffers and
saves ``mock-before.png`` / ``mock-after.png``.
"""

import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0028"))
import pads

SHADOWS = (0x5484C, 0x5584C)  # work RAM H offsets


def rgb(word: int) -> tuple[int, int, int]:
    return word & 31, (word >> 5) & 31, (word >> 10) & 31


def green(word: int) -> int:
    r, g, b = rgb(word)
    return (word & 0x8000) | r | (b << 5) | (g << 10)


def main() -> None:
    run, mode = Path(sys.argv[1]).resolve(), sys.argv[2]
    pad = pads.Pad(run)
    agent = pad.agent
    agent.run()
    agent.command(f"loadstate {run / 'roster.mc0'}", "pause")
    agent.write("workramh", 0xCC3A, b"\xff")
    for direction in ("right", "right", "down", "down", "down"):
        pad.hold(direction, 6)
        pad.advance(20)
    pad.advance(30)
    agent.clear_events()
    if mode == "watch":
        agent.command("bpmode log", f"bp {sys.argv[3]} " + " ".join(sys.argv[4:]))
    for press in range(3 if mode == "watch" else 2):  # mock and groups stop on Cammy
        pad.hold("start", 6)
        pad.advance(45)
        hits: dict[tuple, int] = {}
        for line in agent.events():
            f = dict(i.split("=", 1) for i in line.split() if "=" in i)
            key = (f.get("PC"), f.get("PR"))
            hits[key] = hits.get(key, 0) + 1
        agent.clear_events()
        fighter = agent.read("workramh", 0x4F626, 1).hex()
        mark = agent.read("workramh", 0x4F6A3, 1).hex()
        print(f"press {press + 1} id {fighter} mark {mark} hits {hits}", flush=True)
    if mode == "groups":
        # Paint each colour group pure red in turn; one screenshot per group.
        words = agent.read("workramh", SHADOWS[0], 96)
        for name in sys.argv[3:]:
            first, _, last = name.partition("-")
            data = bytearray(words)
            for i in range(int(first), int(last or first) + 1):
                data[2 * i : 2 * i + 2] = b"\x80\x1f"
            for offset in SHADOWS:
                agent.write("workramh", offset, bytes(data))
            pad.advance(4)
            agent.screenshot(run / f"group-{name}.png")
        for offset in SHADOWS:
            agent.write("workramh", offset, words)
    if mode == "mock":
        words = struct.unpack(">48H", agent.read("workramh", SHADOWS[0], 96))
        blue = [
            i
            for i, w in enumerate(words)
            if rgb(w)[2] > rgb(w)[0] + 2 and rgb(w)[2] >= rgb(w)[1]
        ]
        print("colours", " ".join(f"{w:04x}" for w in words))
        print("blue indices", blue)
        new = (green(w) if i in blue else w for i, w in enumerate(words))
        data = struct.pack(">48H", *new)
        agent.screenshot(run / "mock-before.png")
        for offset in SHADOWS:
            agent.write("workramh", offset, data)
        pad.advance(4)
        agent.screenshot(run / "mock-after.png")


if __name__ == "__main__":
    main()
