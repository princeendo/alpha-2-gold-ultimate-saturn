import csv
import hashlib
import sys
from pathlib import Path

import numpy as np
from PIL import Image

base = Path("local/evidence/EXP-0079/frames")
out = Path("local/evidence/EXP-0079")
sat = Path("build/endings")
index = {r["file"]: r for r in csv.DictReader((sat / "index.csv").open())}


def rgb(a):
    return np.asarray(a.convert("RGB"), dtype=np.uint16) // 16


def code(a):
    return a[:, :, 0] * 256 + a[:, :, 1] * 16 + a[:, :, 2]


def run(game, i):
    folder = base / f"{game}-{i}-dense"
    dest = out / folder.name
    dest.mkdir(exist_ok=True)
    lines = (folder / "log").read_text().splitlines()
    assert lines[-1].startswith("Average speed")
    end, mode, step, _ = map(int, lines[-2].split())
    assert mode != 655360 or step > 2
    files = sorted(folder.glob("*.png"))
    assert [int(f.stem) for f in files] == list(range(2401, end))
    rows = [
        r
        for r in csv.DictReader(
            Path("research/experiments/EXP-0078/matches.csv").read_text().splitlines()
        )
        if r["set"] == game and int(r["file"][:2], 16) == i and r["rgb444_equal"] == "0"
    ]
    data = {}
    for r in rows:
        name = r["file"]
        f = sat / "stills" / name
        assert hashlib.sha256(f.read_bytes()).hexdigest() == index[name]["sha256"]
        a = code(rgb(Image.open(f)))
        data[name] = (a, int(r["x"]), int(r["y"]))
    best = {}
    seen = set()
    with (dest / "manifest").open("w") as log:
        for f in files:
            b = f.read_bytes()
            print(f.name, len(b), hashlib.sha256(b).hexdigest(), file=log)
            im = Image.open(f).convert("RGB").crop((64, 0, 320, 152))
            key = hashlib.sha256(im.tobytes()).digest()
            if key in seen:
                continue
            seen.add(key)
            frame = code(rgb(im))
            for name, (a, x, y) in data.items():
                h, w = a.shape
                c = frame[y : y + h, x - 64 : x - 64 + w]
                n = np.count_nonzero(a != c)
                if name not in best or n < best[name][0]:
                    best[name] = (n, f.stem, c.copy())
    with (dest / "stats").open("w") as log:
        for name, (n, t, c) in best.items():
            a, x, y = data[name]
            u, v = np.unique(a, return_inverse=True)
            counts = np.bincount(
                v.ravel() * 4096 + c.ravel(), minlength=len(u) * 4096
            ).reshape(-1, 4096)
            residual = a.size - counts.max(1).sum()
            print(game, name, t, x, y, a.size, n, residual, sep=",", file=log)
            np.save(dest / (name + ".npy"), c)


if __name__ == "__main__":
    run(sys.argv[1], int(sys.argv[2]))
