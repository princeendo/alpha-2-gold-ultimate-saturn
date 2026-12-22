import struct
import sys
from pathlib import Path

sys.path.insert(0, "research/experiments/EXP-0073")
import decode
import numpy as np
from dense import code, out, rgb, sat
from PIL import Image

b = np.fromfile(out / "gfx.bin", np.uint8).reshape(-1, 16, 2, 4)
a = sum(
    ((b[:, :, :, j, None] >> np.arange(7, -1, -1, dtype=np.uint8)) & 1) << j
    for j in range(4)
).reshape(-1, 16, 16)
a = (a + 1) % 16
for i, name, layer in [
    (1, "01-Ken-02", 0),
    (6, "06-Sodom-01", 0),
    (14, "0E-Rolento-06", 0),
]:
    p = out / f"sfz2al-{i}-dense"
    c = np.load(p / (name + ".png.npy"))
    ref = code(rgb(Image.open(sat / "stills" / (name + ".png"))))
    plane = np.load(p / (name + f".png.plane{layer}.npy")) % 16
    mask = ref != c
    for y, x in sorted(
        set(zip(*np.where(mask) // np.array([[16], [16]]), strict=True))
    ):
        window = np.s_[y * 16 : y * 16 + 16, x * 16 : x * 16 + 16]
        tile = plane[window]
        diff = mask[window]
        err = np.count_nonzero(a != tile, axis=(1, 2))
        j = err.argmin()
        if i == 14:
            assert np.array_equal(a[j] != tile, diff) and np.all(a[j][diff] == 0)
        else:
            assert err[j] == 0
        print(
            name,
            y,
            x,
            diff.sum(),
            hex(j),
            err[j],
            np.sum(err == err[j]),
            np.sum((a[j] != tile) ^ diff),
            np.unique(a[j][diff]),
        )
disc = Path("build/EXP-0073/files")
data = (disc / "ENDING.Z").read_bytes()
program = (disc / "0.BIN").read_bytes()
lut = {tile.tobytes() for tile in a}
for i, records in {
    0: [0x420, 0x270, 0x3B4, 0x234],
    5: [0x70, 0x130],
    8: [0x270, 0x27C, 0x288],
    9: [0xC, 0x534, 0x528],
    10: [0xD0],
    11: [0],
    13: [0x190, 0x1E8, 0x204],
    16: [0x148],
}.items():
    p = decode.Pack(disc, i)
    block = struct.unpack_from(
        ">I", program, decode.LAYOUTS - decode.PROGRAM_BASE + 4 * i
    )[0]
    for r in records:
        cells = {q[0] for q in decode.record(data, block + r)}
        print(
            i,
            hex(r),
            len(cells),
            sum(p.tiles[t].astype(np.uint8).tobytes() in lut for t in cells),
        )
        for t in cells:
            tile = p.tiles[t].astype(np.uint8)
            if tile.tobytes() not in lut:
                err = np.sum(a != tile, axis=(1, 2))
                print(
                    "missing",
                    i,
                    t,
                    err.min(),
                    hex(err.argmin()),
                    np.argwhere(tile != a[err.argmin()])[:4],
                )
plane = np.load(out / "sfz2al-6-dense/06-Sodom-01.png.plane0.npy") % 16
for y in range(3, 6):
    for x in range(3):
        tile = plane[16 * y : 16 * y + 16, 16 * x : 16 * x + 16]
        js = np.where((a == tile).all((1, 2)))[0]
        print(y, x, [hex(j) for j in js[:4]])
