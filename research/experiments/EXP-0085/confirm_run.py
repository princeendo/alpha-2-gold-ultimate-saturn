"""Watch Cammy's small figure from the roster to the first map (CAM-037).

usage: confirm_run.py RUN-DIR SCENARIO

RUN-DIR is an EXP-0028 ``launch.sh`` run halted at its first agent poll, so
two images get the same inputs on the same frames. SCENARIO is ``classic``
or ``alpha`` (P1 alone), or two looks for P1-P2 (``classic-alpha``...). Each
side goes to the Bison cell and presses Start 2 (Alpha) or 3 (Classic) times,
then confirms. A line per shot gives the main state, both marks, and the VDP1
parts at the figures' heights by colour bank. Exits 1 if a part draws from
bank ``0x51`` (the fight beret bank, unloaded here), her small figure still uses
its stock bank, or a side is not the wanted Cammy. ``watch`` lines follow the 12
frames after the press that shows her, for reading by eye.
"""

import struct
import sys
from collections import Counter
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "EXP-0028"))
sys.path.insert(0, str(HERE / "EXP-0025"))
import fight  # noqa: E402
import pads  # noqa: E402
import render_vdp1  # noqa: E402

ROSTER = bytes.fromhex("D03DD23E")  # first words of SELECT.Z
MARKS = (0x4F6A3, 0x4FAA3)
SHADOW = 0x53C0C  # work RAM H offset of the CRAM shadow
PRESSES = {"alpha": 2, "classic": 3}
FIGURE_BANKS = (0x30, 0x31, 0x4E, 0x4F, 0x51, 0x60, 0x61)


def main() -> int:
    run, looks = Path(sys.argv[1]).resolve(), sys.argv[2].split("-")
    pad = pads.Pad(run)
    agent, bad = pad.agent, 0

    def shot(tag: str) -> None:
        nonlocal bad
        agent.screenshot(run / f"{tag}.png")
        vram = agent.read("vdp1vram", 0, 0x80000)
        banks = Counter(c[4] >> 4 & 0x7F for c in render_vdp1.commands(vram))
        bad += banks[0x51] + sum(banks[0x60 + side] for side in range(len(looks)))
        shown = {f"{b:02x}": banks[b] for b in FIGURE_BANKS if banks[b]}
        marks = [agent.read("workramh", at, 1).hex() for at in MARKS]
        main_state = ".".join(map(str, fight.snapshot(agent)["main"]))
        print(tag, main_state, "marks", *marks, "parts", shown, flush=True)

    def watch(side: int) -> None:
        """Her bank and on-screen skin and hair pixels over 12 frames. A frame
        drawn before her colours arrive would lose those pixels."""
        for frame in range(12):
            path = run / f"watch{side + 1}-{frame:02d}.png"
            agent.screenshot(path)
            vram = agent.read("vdp1vram", 0, 0x80000)
            used = Counter(c[4] >> 4 & 0x7F for c in render_vdp1.commands(vram))
            at = SHADOW + (0x60 + side) * 32
            words = struct.unpack(">8H", agent.read("workramh", at, 16))
            want = {tuple((w >> i & 31) for i in (0, 5, 10)) for w in words[1:]}
            left = 270 if side else 0
            box = Image.open(path).convert("RGB").crop((left, 105, left + 82, 215))
            count = sum(
                tuple(v >> 3 for v in pixel) in want
                for pixel in box.get_flattened_data()
            )
            bank = "own" if used[0x30 + side] else "stock"
            print(
                f"watch{side + 1}-{frame:02d} {bank} skin and hair {count}", flush=True
            )
            pad.advance(1)

    def tap(key: str, rest: int) -> None:
        pad.hold(key, 6)
        pad.advance(rest)

    for _ in range(60):
        if agent.read("workramh", 0x66000, 4) == ROSTER:
            break
        tap("start", 90)
    else:
        raise RuntimeError("the roster did not come up")
    for _ in range(100):
        if fight.snapshot(agent)["main"] == (1, 1, 2, 0):
            break
        pad.advance(15)
    pad.advance(360)
    agent.write("workramh", 0xCC3A, b"\xff")
    moves = (
        ("right", "right", "down", "down", "down"),
        ("2left",) * 2 + ("2down",) * 3,
    )
    if len(looks) == 2:
        tap("2start", 60)
    for side, look in enumerate(looks):
        for key in moves[side]:
            tap(key, 14)
        for press in range(1, PRESSES[look] + 1):
            pad.hold(("start", "2start")[side], 1 if press == 2 else 6)
            if press == 2:  # Alpha Cammy appears
                watch(side)
            pad.advance(40)
    shot("roster")
    want = ["1e01" if look == "classic" else "1e00" for look in looks]
    marks = [
        (agent.read("workramh", at - 0x7D, 1) + agent.read("workramh", at, 1)).hex()
        for at in MARKS[: len(looks)]
    ]  # fighter ID (+0xA2) and classic mark (+0x11F)
    for side in range(len(looks)):
        pad.keys(("x", "2x")[side], 1)
        pad.advance(6)
        pad.keys(("x", "2x")[side], 0)
        for frame in range(8, 57, 8):
            pad.advance(8)
            shot(f"confirm{side + 1}-{frame:02d}")
    keys = "x" if len(looks) == 1 else "x+2x"
    for _ in range(2):
        tap(keys, 70)
    for index in range(6):
        shot(f"map-{index}")
        pad.advance(40)
    if marks != want:
        print("ID and mark", marks, "want", want)
        bad += 1
    print("FAIL" if bad else "PASS", bad)
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
