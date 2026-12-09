"""Contact sheets of every Cammy frame with the beret candidate marked.

usage: contact.py FILES-DIR OUT-DIR

Beret candidate red, other 8-C white, every other index grey, hair yellow;
frame numbers are set_census.py's. 40 frames (8 x 5) per sheet, each cell
144 x 176 px, the frame origin at (72, 160). Writes ``sheet-N.png``.
"""

import sys
from importlib import import_module
from pathlib import Path

sc = import_module("research.experiments.EXP-0049.set_census")
mcs = import_module("research.experiments.EXP-0047.palette_live").mcs

W, H, COLS, ROWS = 144, 176, 8, 5


def main() -> None:
    files, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    z, _cha, tiles, frames = sc.load(files)
    per = COLS * ROWS
    for sheet in range(0, len(frames), per):
        rgb = bytearray(W * COLS * H * ROWS * 3)
        for k, frame in enumerate(frames[sheet : sheet + per]):
            pix, _ = sc.frame_pixels(z, tiles, frame)
            top = sc.beret(pix)
            ox, oy = (k % COLS) * W + 72, (k // COLS) * H + 160
            for (x, y), p in pix.items():
                sx, sy = ox + x, oy + y
                if not (0 <= sx - (k % COLS) * W < W and 0 <= sy - (k // COLS) * H < H):
                    continue
                c = (
                    (255, 0, 0)
                    if (x, y) in top
                    else (255, 255, 255)
                    if 8 <= p <= 12
                    else (240, 200, 0)
                    if p >= 14
                    else (90, 90, 90)
                )
                at = (sy * W * COLS + sx) * 3
                rgb[at : at + 3] = bytes(c)
            for x in range(W):  # cell border
                at = (((k // COLS) * H) * W * COLS + (k % COLS) * W + x) * 3
                rgb[at : at + 3] = b"\x00\x40\x80"
        path = out / f"sheet-{sheet // per}.png"
        path.write_bytes(mcs.encode_png(W * COLS, H * ROWS, bytes(rgb)))
        print(path, "frames", sheet, "to", min(sheet + per, len(frames)) - 1)


if __name__ == "__main__":
    main()
