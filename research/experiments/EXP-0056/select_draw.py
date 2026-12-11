"""Inspect how the Arcade select screen draws Cammy (CAM-018 build, Task 1).

usage: select_draw.py RUN-DIR commands      banks, cells and sources of her parts
       select_draw.py RUN-DIR cells          colour use over 240 frames
       select_draw.py RUN-DIR cellmap        cell maps (beret/suit indices red)
       select_draw.py RUN-DIR runs FIELD BANK RUN...  move portrait runs, paint BANK
       select_draw.py RUN-DIR tops           repaint the sprite's top-row 8-12 pixels
       select_draw.py RUN-DIR free [FIRST]   CRAM banks FIRST-0x7F (hex, default 40)

RUN-DIR is an EXP-0025 ``launch.sh`` run holding ``cammy-p2.mc0``: the
Arcade roster with P1 on Cammy after two Start presses (EXP-0055
``select_probe.py``). Parts are VDP1 normal sprites (EXP-0025
``render_vdp1.py``); her small sprite uses bank ``0x60``, her portrait
``0x62``-``0x64``. ``free`` paints one bank at a time red in both CRAM
shadows, sets the upload flag, waits 5 frames and compares the screen with
an unpainted run of the same length.
"""

import sys
from collections import Counter, defaultdict
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "EXP-0028"))
sys.path.insert(0, str(HERE / "EXP-0025"))
import pads  # noqa: E402
import render_vdp1  # noqa: E402

BANKS = (0x600, 0x620, 0x630, 0x640)
SHADOWS = (0x53C0C, 0x54C0C)  # work RAM H offsets of the CRAM shadows
UPLOAD = 0x53C07
PORTRAIT_RUNS = 0x0607B318  # Cammy's portrait record 0x0607B30E: (cell, field, count-1)


def parts(agent, banks=BANKS):
    vram = agent.read("vdp1vram", 0, 0x80000)
    found = [c for c in render_vdp1.commands(vram) if (c[4] & 0x7F0) in banks]
    return vram, found


def pixel(vram: bytes, src: int, x: int, y: int) -> int:
    byte = vram[src + y * 8 + x // 2]
    return byte >> 4 if x % 2 == 0 else byte & 15


def commands(agent, pad, run) -> None:
    _, found = parts(agent)
    groups = defaultdict(list)
    for _, src, w, h, colr, _, x, y in found:
        groups[colr].append((src, w, h, x, y))
    for colr, items in sorted(groups.items()):
        srcs = [i[0] for i in items]
        print(
            f"colr {colr:04x} parts {len(items)} src {min(srcs):05x}..{max(srcs):05x}"
            f" x {min(i[3] for i in items)}..{max(i[3] for i in items)}"
            f" y {min(i[4] for i in items)}..{max(i[4] for i in items)}"
            f" sizes {sorted({(i[1], i[2]) for i in items})}"
        )


def cells(agent, pad, run) -> None:
    seen = {0x600: set(), 0x630: set()}
    frames = set()
    for _ in range(240):
        vram, found = parts(agent, tuple(seen))
        for c in found:
            seen[c[4] & 0x7F0].add(c[1])
        frames.add(tuple(sorted(c[1] for c in found if c[4] & 0x7F0 == 0x600)))
        pad.advance(1)
    print("sprite frames", len(frames))
    for bank, srcs in seen.items():
        use = Counter(
            pixel(vram, s, x, y) for s in srcs for y in range(16) for x in range(16)
        )
        print(f"bank {bank:03x} cells {len(srcs)} use {dict(sorted(use.items()))}")


def cellmap(agent, pad, run) -> None:
    zoom = 6
    for bank, hot, label, count in (
        (0x600, range(8, 13), "sprite", 2),
        (0x630, range(9, 16), "portrait63", 1),
    ):
        for frame in range(count):
            vram, found = parts(agent, (bank,))
            x0, y0 = min(c[6] for c in found), min(c[7] for c in found)
            w = max(c[6] for c in found) - x0 + 16
            h = max(c[7] for c in found) - y0 + 16
            image = Image.new("RGB", (w * zoom, h * zoom), "white")
            draw = ImageDraw.Draw(image)
            for _, src, _, _, _, _, x, y in found:
                for py in range(16):
                    for px in range(16):
                        p = pixel(vram, src, px, py)
                        if p:
                            X, Y = (x - x0 + px) * zoom, (y - y0 + py) * zoom
                            fill = (220, 0, 0) if p in hot else (150, 150, 150)
                            draw.rectangle(
                                [X, Y, X + zoom - 1, Y + zoom - 1], fill=fill
                            )
                X, Y = (x - x0) * zoom, (y - y0) * zoom
                draw.rectangle(
                    [X, Y, X + 16 * zoom - 1, Y + 16 * zoom - 1], outline=(0, 0, 255)
                )
                draw.text((X + 2, Y + 2), f"{src:05x}", fill=(0, 0, 160))
            image.save(run / f"cellmap-{label}-{frame}.png")
            pad.advance(31)


def free(agent, pad, run) -> None:
    count = 0

    def shot():
        nonlocal count
        count += 1
        path = run / f"free-{count}.png"
        agent.screenshot(path)
        image = Image.open(path).convert("RGB")
        path.unlink()
        return image

    def load():
        agent.run()
        agent.command(f"loadstate {run / 'cammy-p2.mc0'}", "pause")

    load()
    pad.advance(6)
    base = shot()
    unchanged = []
    for bank in range(int(sys.argv[3], 16) if len(sys.argv) > 3 else 0x40, 0x80):
        load()
        pad.advance(1)
        for offset in SHADOWS:
            agent.write("workramh", offset + bank * 32, b"\x80\x1f" * 16)
        agent.write("workramh", UPLOAD, b"\x01")
        pad.advance(5)
        box = ImageChops.difference(base, shot()).getbbox()
        if box:
            print(f"{bank:02x} used {box}", flush=True)
        else:
            unchanged.append(bank)
    print("unchanged banks", " ".join(f"{b:02x}" for b in unchanged))


def runs(agent, pad, run) -> None:
    """Move portrait runs (RUN-DIR runs FIELD BANK RUN...) and paint BANK red."""
    field, bank = int(sys.argv[3], 16), int(sys.argv[4], 16)
    for index in sys.argv[5:]:
        agent.bus_write(PORTRAIT_RUNS + 6 * int(index) + 2, field.to_bytes(2, "big"))
    for offset in SHADOWS:
        agent.write("workramh", offset + bank * 32, b"\x80\x1f" * 16)
    agent.write("workramh", UPLOAD, b"\x01")
    pad.advance(6)
    agent.screenshot(run / f"runs-{field:02x}-{bank:02x}-{'-'.join(sys.argv[5:])}.png")


def top_cells(agent, pad, frames: int = 60) -> dict[int, tuple]:
    """Every small-sprite frame seen in FRAMES frames: its top-row cells."""
    seen = {}
    for _ in range(frames):
        _, found = parts(agent, (0x600,))
        top = min(c[7] for c in found)
        key = tuple(sorted((c[1], c[6], c[7]) for c in found))
        seen.setdefault(key, tuple(c[1] for c in found if c[7] == top))
        pad.advance(1)
    return seen


def tops(agent, pad, run) -> None:
    """Repaint indices 8-12 of every frame's top-row cells and screenshot."""
    seen = top_cells(agent, pad)
    cells = sorted({src for row in seen.values() for src in row})
    print("frames", len(seen), "top-row cells", " ".join(f"{c:05x}" for c in cells))
    vram = agent.read("vdp1vram", 0, 0x80000)
    for src in cells:
        cell = bytearray(vram[src : src + 128])
        for i, byte in enumerate(cell):
            hi, lo = byte >> 4, byte & 15
            hi, lo = (3 if 8 <= hi <= 12 else hi), (3 if 8 <= lo <= 12 else lo)
            cell[i] = hi << 4 | lo
        agent.command(f"write vdp1vram {src:X} {bytes(cell).hex().upper()}")
    for shot in range(4):
        pad.advance(12)
        agent.screenshot(run / f"tops-{shot}.png")


def main() -> None:
    run, mode = Path(sys.argv[1]).resolve(), sys.argv[2]
    pad = pads.Pad(run)
    agent = pad.agent
    agent.run()
    agent.command(f"loadstate {run / 'cammy-p2.mc0'}", "pause")
    {
        "commands": commands,
        "cells": cells,
        "cellmap": cellmap,
        "free": free,
        "runs": runs,
        "tops": tops,
    }[mode](agent, pad, run)


if __name__ == "__main__":
    main()
