import csv
import struct
import sys
from pathlib import Path

import numpy as np
from dense import code, index, out, rgb, sat
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "EXP-0076"))
import compose as co

disc = Path("build/EXP-0073/files")
data = (disc / "ENDING.Z").read_bytes()
program = (disc / "0.BIN").read_bytes()


def inspect(p):
    i = int(p.parent.name.split("-")[1])
    pack = co.decode.Pack(disc, i)
    block = struct.unpack_from(
        ">I", program, co.decode.LAYOUTS - co.decode.PROGRAM_BASE + 4 * i
    )[0]
    for _g, name, _t, _x, y, _size, n, _k in csv.reader(p.open()):
        if int(n) == 0:
            continue
        check(p, i, pack, block, name, y, n)


def check(p, i, pack, block, name, y, n):
    row = index[name]
    left, top, w, h, frame = [
        int(row[key]) for key in ("left", "top", "width", "height", "frame")
    ]
    area = np.s_[top - 8 : top - 8 + h, left : left + w]

    def dump(f, i=i):
        return Path(f"local/evidence/EXP-0072/ram-{i:02X}-{f:05}.bin").read_bytes()

    ram = dump(frame - 2)
    screen, idx, items, _notes = co.screen(pack, data, block, ram, dump(frame - 1))
    assert np.array_equal(
        screen[area], np.asarray(Image.open(sat / "stills" / name).convert("RGB"))
    )
    a = code(screen[area].astype(np.uint16) // 16)
    c = np.load(p.parent / (name + ".npy"))
    banks = idx[area]
    delta = a != c
    u, v = np.unique(banks, return_inverse=True)
    count = np.bincount(v.ravel() * 4096 + c.ravel(), minlength=len(u) * 4096).reshape(
        -1, 4096
    )
    print(
        name,
        n,
        "remap",
        a.size - count.max(1).sum(),
        "banks",
        np.unique(banks[delta] >> 4),
        "items",
        end=" ",
    )
    labels = np.zeros_like(a)
    for j, item in enumerate(items, 1):
        mask = co.sprites(pack, data, block, [item])[area]
        labels[(mask > 0) & ((mask & 2047) == banks)] = j

    def render(keep):
        original = co.objects
        co.objects = lambda _: keep
        try:
            return code(
                co.screen(pack, data, block, ram, dump(frame - 1))[0][area].astype(
                    np.uint16
                )
                // 16
            )
        finally:
            co.objects = original

    if name[:2] in ("00", "05", "06", "07", "08", "09", "0D", "10"):
        bg = render([])
        np.save(p.parent / (name + ".bg"), bg)
        print("no objects", np.sum(bg != c))
    for j in np.unique(labels[delta]):
        if not j:
            continue
        mask = labels == j
        if mask.sum() < 20:
            continue
        best = (0, 0, 0)
        for dy in range(-5, 6):
            for dx in range(-5, 6):
                aa = np.roll(c, (-dy, -dx), axis=(0, 1))
                best = max(best, (int(np.sum((a == aa) & mask)), dx, dy))
        print(hex(items[j - 1]["record"]), mask.sum(), best)
    if name in (
        "01-Ken-02.png",
        "05-Adon-01.png",
        "06-Sodom-01.png",
        "0D-Sakura-06.png",
        "0E-Rolento-06.png",
    ):

        def reg(offset):
            return struct.unpack_from(">H", ram, co.SHADOW + offset)[0]

        for layer in range(3):
            if reg(0x20) >> layer & 1:
                pixels = co.background(pack, reg, layer)[area]
                np.save(p.parent / (name + f".plane{layer}"), pixels)
                print(
                    "bg",
                    layer,
                    "nonzero on diff",
                    np.sum(pixels[delta] != 0),
                    np.unique(pixels[delta])[:6],
                )
        if i in (5, 13):
            for offset in (0x70, 0x80):
                original = ram
                ss = []
                for dx in range(-12, 13):
                    ram = bytearray(original)
                    struct.pack_into(
                        ">H", ram, co.SHADOW + offset, (reg(offset) + dx) & 65535
                    )
                    ss.append((int(np.sum(render(items) != c)), dx))
                ram = original
                print("scroll", offset, min(ss))
    if name.startswith("0D-Sakura-06"):
        original = ram
        ram = bytearray(original)
        for off, dx in [(0x70, -1), (0x80, -2)]:
            struct.pack_into(">H", ram, co.SHADOW + off, (reg(off) + dx) & 65535)
        print("combined", np.sum(render(items) != c))
        ram = original
    if i in (5, 8, 9, 16, 13, 0):
        if i == 8:
            print(
                "streaks",
                np.sum(render([it for it in items if it["number"] != 3]) != c),
            )
        if i == 5 and name.endswith("02.png"):
            for tm in [3006]:
                arcade = code(
                    rgb(
                        Image.open(
                            Path("local/evidence/EXP-0079/frames/sfz2al-5-dense")
                            / f"{tm}.png"
                        )
                    )
                )[16:144, 64:320]
                print(
                    "jump",
                    tm,
                    np.sum(arcade != a),
                    np.sum(arcade[labels > 0] != a[labels > 0]),
                )
        if i == 16:
            bare = render([it for it in items if it["record"] != 0x148])
            arc = [
                code(
                    rgb(
                        Image.open(
                            Path("local/evidence/EXP-0079/frames/sfz2al-16-dense")
                            / f"{tm}.png"
                        )
                    )
                )[16:144, 96:288]
                for tm in range(5000, 5068)
            ]
            print("snow", np.sum(np.all(np.array(arc) != bare, axis=0)))
    if i == 8:
        bare = render([it for it in items if it["number"] != 3])
        window = range(3608, 3620) if name.endswith("02.png") else range(3620, 3788)
        print(
            "bird",
            np.sum(
                np.all(
                    [
                        code(
                            rgb(
                                Image.open(
                                    Path(
                                        "local/evidence/EXP-0079/frames/sfz2al-8-dense"
                                    )
                                    / f"{tm}.png"
                                )
                            )
                        )[16 : 16 + h, 96:288]
                        != bare
                        for tm in window
                    ],
                    axis=0,
                )
            ),
        )
    if i == 1:
        ram = bytearray(ram)
        struct.pack_into(">H", ram, co.SHADOW + 0x20, reg(0x20) & ~1)
        print("ken", np.sum(render(items)[delta] != c[delta]))
    if i in (10, 11):
        print(
            "swaps",
            [
                (
                    hex(int(b)),
                    hex(int(a[banks == b][0])),
                    hex(int(c[banks == b][0])),
                )
                for b in np.unique(banks[delta])
            ],
        )
    if i == 5 and name.endswith("02.png"):
        yy, xx = np.where(labels > 0)
        assert len(yy) == 3131
        assert np.array_equal(
            np.minimum(15, ((a[yy, xx, None] >> [8, 4, 0]) % 16) + 3),
            ((arcade[yy + 24, xx + 17, None] >> [8, 4, 0]) % 16),
        )

    if i == 0:
        clean = render([it for it in items if it["type"] != 0x73])
        assert np.array_equal(
            clean[8:] if y == "8" else clean, c[8:] if y == "8" else c
        )
    if name == "06-Sodom-03.png":
        assert np.array_equal(render([it for it in items if it["record"] != 0x88]), c)
    for target, records, dx, dy, expected in [
        ("05-Adon-03.png", {0x130}, 0, 1, 66),
        ("07-Guy-04.png", {0xC8, 0x108}, 0, 1, 0),
        ("09-Rose-04.png", {0x2CC}, 2, 0, 0),
    ]:
        if name == target:
            adjusted = render(
                [
                    dict(it, x=it["x"] + dx, y=it["y"] + dy)
                    if it["record"] in records
                    else it
                    for it in items
                ]
            )
            assert np.sum(adjusted != c) == expected


for path in sorted(out.glob("sfz2al-*/stats")):
    inspect(path)
