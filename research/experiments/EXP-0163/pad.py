"""Pad and screenshot interface only. One fresh emulator per attempt."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0028"))
import pads

run = Path(sys.argv[1]).resolve()
pad = pads.Pad(run)
wait = pad.advance
hold = pad.hold


def snap(label):
    print(label)
    pad.agent.screenshot(run / f"{label}.png")


def press(key, rest):
    hold(key, 4)
    wait(rest)


def direction(frame):
    """Look for Zangief and brightly coloured opponents across the screen."""
    from PIL import Image

    with Image.open(run / f"play{frame:03}.png") as im:
        pixels = im.convert("RGB").crop((0, 60, 352, 184))
    skin = {(224, 160, 96), (240, 208, 144), (176, 112, 64)}
    xs = [j % 352 for j, c in enumerate(pixels.get_flattened_data()) if c in skin]
    if len(xs) < 250 or sum(xs) < 192 * len(xs):
        return "right"
    edge = sum(xs) // len(xs) - 60
    left = sum(
        1
        for j, (r, g, b) in enumerate(pixels.get_flattened_data())
        if j % 352 < edge and (b > r + 85 or r > g + 115 or g > r + 70)
    )
    return "left" if left > 120 else "right"


for _ in range(38):
    press("start", 40)
wait(105)
snap("menu")
if run.name.startswith("easy"):
    press("up", 25)
    press("up", 25)
    press("a", 380)
    snap("options")
    for _ in range(3):
        press("left", 20)
    if "power" in run.name or "low" in run.name:
        for _ in range(3):
            press("down", 20)
        for _ in range(3):
            press("left" if "low" in run.name else "right", 20)
    snap("settings")
    press("start", 360)
    snap("return")
    for _ in range(4):
        press("up", 22)
else:
    for _ in range(3):
        press("down", 22)
press("a", 45)
hold("up", 6)
wait(25)
snap("choice")
press("a", 760)
snap("select")
if "spin" in run.name:
    for key in ["right"] * 4 + ["down"]:
        hold(key, 6)
        wait(14)
elif "sim" in run.name:
    press("down", 20)
elif "chun" in run.name:
    for _ in range(2):
        press("right", 20)
snap("pick")
press("x", 90)
for _ in range(6):
    press("x", 55)
wait(780)
# Replay the observed best input sequence, including the manual sweep interval.
replay = run.name.endswith("-best")
for i in range(233 if replay else 2200):
    snap(f"play{i:03}")
    if (run / "stop").exists():
        break
    strategy = (
        (run / "plan").read_text().strip()
        if (run / "plan").exists()
        else run.name.split("-")[-1]
    )
    if replay:
        strategy = "down+c" if i == 158 else "press"
    toward = direction(i) if strategy.startswith("track") else "right"
    print(strategy, toward)
    for _ in range(10):
        if strategy.startswith("track"):
            if strategy == "trackmix" and i % 5 == 3:
                hold("down+c", 7)
            else:
                hold(
                    toward + "+x+y+z",
                    int(strategy[5:]) if strategy != "trackmix" else 8,
                )
        elif strategy == "spin":
            hold("right+x+y+z", 13)
        elif strategy in ("fast", "quick"):
            pad.keys("right", 1)
            hold("x+y+z" if strategy == "fast" else "a+b+c", 5)
            pad.keys("right", 0)
        elif strategy == "alternating":
            hold("right+x+y+z", 5)
            hold("right+a+b+c", 5)
        elif strategy == "custom":
            hold("right+x+y+z+a", 4)
            hold("right+x+y+z", 4)
        elif strategy == "rapid":
            hold("right+x+y+z", 3)
        elif strategy == "spacing":
            hold("right+x+y+z", 7)
            hold("x+y+z", 7)
        elif strategy == "press":
            hold("right+x+y+z", 8)
        elif strategy == "reach":
            hold("right+z", 5)
            hold("c", 5)
        elif strategy == "legs":
            hold("right+c", 3)
        elif strategy == "throw":
            hold("right+z", 11)
        elif strategy == "slide":
            hold("down+right+c", 8)
            hold("right", 6)
        elif strategy == "fire":
            hold("down", 3)
            hold("down+right", 3)
            hold("right+z", 7)
        else:
            hold(strategy, 10)
