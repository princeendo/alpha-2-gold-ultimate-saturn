"""Check the built disc and optionally match live Mednafen screenshots.

Run from the checkout: python -m research.experiments.EXP-0083.check
IMAGE-FILES [RUN ...] [--approved build/cammy-v5].
"""

import argparse
import struct
from importlib import import_module
from pathlib import Path

import numpy as np
from PIL import Image

four = import_module("research.experiments.EXP-0083.four")
ending = import_module("research.experiments.EXP-0054.ending")
plane = import_module("research.experiments.EXP-0053.plane")


def decode(files, fighter):
    program = (files / "0.BIN").read_bytes()
    data = (files / "ENDING.Z").read_bytes()
    pack = (files / ending.PACK).read_bytes()
    transfers = ending.u32(program, 0x0600E540, ending.PROGRAM_BASE)
    entry = ending.u32(data, transfers + 4 * fighter, ending.ENDING_BASE)
    vram, cram, offset = bytearray(0x80000), bytearray(0x1000), 0
    while True:
        size, dest = struct.unpack_from(">II", data, entry - ending.ENDING_BASE)
        chunk, target = pack[offset : offset + size], dest & 0x0FFFFFFF
        assert len(chunk) == size
        if target == 0x06053C0C:
            assert size == len(cram)
            cram[:] = chunk
        elif 0x05E00000 <= target < 0x05E80000:
            base = target - 0x05E00000
            assert base + size <= len(vram)
            vram[base : base + size] = chunk
        offset = (offset + size + 2047) // 2048 * 2048
        entry += 8
        if dest & 0x80000000:
            break
    assert offset == len(pack)
    result = []
    for left, top in four.ORIGINS:
        colours = [
            plane.pixel(vram, x, y)
            for y in range(top, top + 112)
            for x in range(left, left + 192)
        ]
        assert all(i % 16 for i in colours)
        result.append(
            np.array([plane.rgb555(cram, i) for i in colours], dtype=np.uint8).reshape(
                112, 192, 3
            )
            >> 3
        )
    return result


def rgb555(path):
    with Image.open(path) as im:
        return np.asarray(im.convert("RGB")) >> 3


def check(run, panels, control, smoke):
    # The retained no-cart EXP-0071 run shows every message in order.
    # Compare just the dialogue interior, away from the animated border.
    messages = []
    if control:
        for n in (
            32809,
            32989,
            33169,
            33349,
            33529,
            33769,
            33949,
            34129,
            34309,
            34549,
            34729,
            34909,
        ):
            messages.append(rgb555(control / f"clear-f{n:06d}.png")[168:218, 24:318])
        old = rgb555(control / "clear-f034969.png")
        assert not old[136:152, 80:272].any()
    seen = []
    below = None
    log = (run / "observe.log").read_text()
    assert "SH-2 exception" not in log
    frames = [
        int(line.split("'frame': ")[1].split(",")[0])
        for line in log.splitlines()
        if line.startswith("state ") and "'main': (1, 5, " in line
    ]
    assert frames
    matches = []
    for p in sorted(run.glob("clear-f*.png")):
        frame = int(p.stem[7:])
        if not frames[0] <= frame <= frames[-1]:
            continue
        shot = rgb555(p)
        crop = shot[24:136, 80:272]
        for i, expected in enumerate(panels):
            if np.array_equal(crop, expected):
                matches.append((i, p))
                strip = shot[136:152, 80:272]
                if below is None:
                    below = strip
                assert np.array_equal(strip, below) and strip.max(axis=2).all(), p
                for j, msg in enumerate(messages):
                    if np.array_equal(shot[168:218, 24:318], msg) and (
                        not seen or seen[-1] != (i, j)
                    ):
                        seen.append((i, j))
                        print("message", j + 1, four.IDS[i], p.name)
    groups = list(dict.fromkeys(i for i, _ in matches))
    for i in groups:
        same = [p for j, p in matches if j == i]
        print(
            run.name,
            four.IDS[i],
            same[0].name,
            same[-1].name,
            len(same),
            "matches of 21504 pixels",
        )
    assert groups == list(range(4)) and matches == sorted(matches)
    if messages:
        assert seen == list(
            zip((0, 0, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3), range(12), strict=True)
        ), seen
    if not smoke:
        assert "'main': (1, 5, 4, 1)" in log
        assert (
            "'main': (1, 7," in log and "stop " in log and "'main': (2, 1, 0, 0)" in log
        )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("files", type=Path)
    parser.add_argument("runs", type=Path, nargs="*")
    parser.add_argument("--approved", type=Path)
    parser.add_argument("--control", type=Path, help="EXP-0071/cammy-none run")
    parser.add_argument("--smoke", action="store_true", help="stop checks at credits")
    args = parser.parse_args()
    looks = {}
    for classic in (False, True):
        panels = decode(args.files, 0x1F if classic else 0x1E)
        looks[classic] = panels
        if args.approved:
            base = args.approved / ("classic" if classic else ".") / "native"
            for name, panel in zip(four.IDS, panels, strict=True):
                assert np.array_equal(panel, rgb555(base / f"{name}.png")), name
                print(base / name, "21504 pixels match")
    for run in args.runs:
        check(run, looks[run.name.startswith("classic")], args.control, args.smoke)


if __name__ == "__main__":
    main()
