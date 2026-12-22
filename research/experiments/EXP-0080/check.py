import hashlib
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, "research/experiments/EXP-0076")
sys.path.insert(0, "research/experiments/EXP-0079")
import compose as co
from dense import code, index, out, rgb, sat

root = Path("local/evidence/EXP-0080")
disc = Path("build/EXP-0073/files")
data = (disc / "ENDING.Z").read_bytes()
program = (disc / "0.BIN").read_bytes()
b = np.fromfile(out / "gfx.bin", np.uint8).reshape(-1, 16, 2, 4)
a = sum(
    ((b[:, :, :, j, None] >> np.arange(7, -1, -1, dtype=np.uint8)) & 1) << j
    for j in range(4)
).reshape(-1, 16, 16)
a = (a + 1) % 16
gfx = a
assert not gfx[0x1A420].any() and not gfx[0x12400:0x12404].any()


def check(i, name, t):
    pack = co.decode.Pack(disc, i)
    block = struct.unpack_from(
        ">I", program, co.decode.LAYOUTS - co.decode.PROGRAM_BASE + 4 * i
    )[0]
    row = index[name]
    left, top, w, h, frame = [
        int(row[key]) for key in ("left", "top", "width", "height", "frame")
    ]
    area = np.s_[top - 8 : top - 8 + h, left : left + w]

    def dump(f, i=i):
        return Path(f"local/evidence/EXP-0072/ram-{i:02X}-{f:05}.bin").read_bytes()

    ram = dump(frame - 2)
    screen, _idx, items, _notes = co.screen(pack, data, block, ram, dump(frame - 1))
    assert np.array_equal(
        screen[area], np.asarray(Image.open(sat / "stills" / name).convert("RGB"))
    )
    a = code(screen[area].astype(np.uint16) // 16)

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

    def snap(folder, n):
        return code(rgb(Image.open(folder / f"{n}.png")))[
            16 : 16 + h, 192 - w // 2 : 192 + w // 2
        ]

    def reg(offset):
        return struct.unpack_from(">H", ram, co.SHADOW + offset)[0]

    for game in ("sfz2al", "sfz2alj"):
        folder = root / f"{game}-{i}-dense"
        c = snap(folder, t)
        assert np.array_equal(c, np.load(out / folder.name / (name + ".npy")))
        print(game, name, np.sum(a != c))
        b = (folder / f"{t}.bin").read_bytes()
        if i in (1, 6):
            front = co.background(pack, reg, 0)[area]
            back = co.background(pack, reg, 1)[area]
            points = [(0, 32), (0, 48), (0, 96)] if i == 1 else [(79, 0)]
            assert list(zip(*np.where(a != c), strict=True)) == points
            for y, x in points:
                offset = 0x8100 + 64 * (x // 16) + 4 * (y // 16)
                tile, attr = struct.unpack_from(">HH", b, offset)
                lower = 0xC100 + 32 * (x // 32) + 4 * (y // 32)
                print(
                    hex(tile),
                    hex(attr),
                    b[lower : lower + 4].hex(),
                    hex(front[y, x]),
                    hex(back[y, x]),
                    hex(a[y, x]),
                    hex(c[y, x]),
                )
                assert tile == (0xA420 if i == 1 else 0xEF6B)
                assert gfx[tile + 65536, y % 16, x % 16] == 0
                if i == 1:
                    assert front[y, x] == 513
                    assert np.count_nonzero(front[:16, x : x + 16]) == 1
                else:
                    assert not front[y, x] and back[y, x] == 1037
                    assert np.array_equal(front[64:80, :16] % 16, gfx[0x1EF6B])
            if i == 1:
                hidden = bytearray(ram)
                struct.pack_into(">H", hidden, co.SHADOW + 0x20, reg(0x20) & ~1)
                lower_rgb = co.screen(pack, data, block, hidden, dump(frame - 1))[0][
                    area
                ]
                assert all(
                    code(lower_rgb.astype(np.uint16) // 16)[y, x] == c[y, x]
                    for y, x in points
                )
            else:
                assert b[0xC100:0x10100] == bytes.fromhex("09000000") * 4096
            if game == "sfz2al":
                trial = root / f"{game}-{i}-cells"
                for j in (1, 2):
                    changed = snap(trial, t + j)
                    assert all(
                        changed[y, x] == (0 if i == 1 else 4095) for y, x in points
                    )
                    assert np.sum(changed != snap(folder, t + j)) == (
                        1683 if i == 1 else 1
                    )
                    print("perturbed", j, np.sum(changed != snap(folder, t + j)))
            continue
        bare = render(items[6:])
        fg = co.sprites(pack, data, block, items[6:])[area] > 0
        palette = np.frombuffer(dump(frame - 1), ">u2", 2048, co.CRAM).reshape(128, 16)[
            96 if i == 5 else 117
        ]
        lut = sum(((palette >> (5 * j + 1)) & 15) << (8 - 4 * j) for j in range(3))

        def effect(folder, f):
            b = (folder / f"{f}.bin").read_bytes()
            overlay = np.zeros((512, 768), np.uint8)
            for x, y, tile, attr in struct.iter_unpack(">4H", b[0x2120:0x2150]):
                nx = (attr >> 8 & 15) + 1
                ny = (attr >> 12) + 1
                m = np.block(
                    [
                        [
                            gfx[
                                ((y & 0x6000) << 3)
                                + (tile & 0xFFF0)
                                + 16 * r
                                + ((tile + j) & 15)
                            ]
                            for j in range(nx)
                        ]
                        for r in range(ny)
                    ]
                )
                if attr & 32:
                    m = m[:, ::-1]
                x = x & 1023
                y = y & 1023
                region = overlay[y : y + ny * 16, x : x + nx * 16]
                region[m > 0] = m[m > 0]
            return overlay[32 : 32 + h, 256 - w // 2 : 256 + w // 2]

        def draw(mask, fg=fg, lut=lut, bare=bare):
            return np.where((mask > 0) & ~fg, lut[mask], bare)

        print("lags", [int(np.sum(draw(effect(folder, t - j)) != c)) for j in range(5)])
        mask = effect(folder, t - 2)
        assert np.array_equal(draw(mask), c)
        if i == 5:
            shifted = [dict(it, y=it["y"] + 1) for it in items[:6]]
            assert [it["flip"] for it in shifted] == [0, 0, 1, 1, 1, 0]
            assert np.sum(render(shifted + items[6:]) != c) == 66
            shifted[0]["flip"] = 1
            assert np.array_equal(render(shifted + items[6:]), c)
        else:
            hidden = np.ones_like(a, bool)
            for n in range(3608, 3620):
                hidden &= snap(out / "frames" / folder.name, n) != bare
            print("persistent", hidden.sum(), np.sum(hidden & (mask > 0) & ~fg))
            assert hidden.sum() == 17 and np.all((mask[hidden] > 0) & ~fg[hidden])
            assert np.sum((mask > 0) & fg) == 423
            assert np.sum((mask > 0) & ~fg) == 182
            # The extended probe produced another arrangement of the streaks.
            folder = root / f"{game}-8-long"
            assert np.array_equal(draw(effect(folder, t - 2)), snap(folder, t))


for args in [
    (1, "01-Ken-02.png", 3399),
    (6, "06-Sodom-01.png", 2823),
    (5, "05-Adon-03.png", 3095),
    (8, "08-Birdie-02.png", 3619),
]:
    check(*args)

with (root / "manifest.tsv").open("w") as log:
    for f in sorted(root.glob("sfz*/[0-9]*.*")):
        print(
            f.relative_to(root),
            f.stat().st_size,
            hashlib.sha256(f.read_bytes()).hexdigest(),
            sep="\t",
            file=log,
        )
