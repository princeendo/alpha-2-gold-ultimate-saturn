"""Convert the five local approvals to candidate Saturn banks and tiles."""

from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "build/LIN-009"
SOURCE = ROOT / "local/linn_ending/native"


def convert(name):
    portrait = name == "D"
    banks, step = (3, 8) if portrait else (19, 16)
    image = Image.open(SOURCE / f"{name}.png").convert("RGBA")
    w, h = image.size
    assert (w, h) == ((80, 96) if portrait else (192, 112))
    rgba = np.array(image, dtype=int)
    assert set(np.unique(rgba[:, :, 3])) == ({0, 255} if portrait else {255})
    pixels = (
        rgba.reshape(h // 16, 16, w // 16, 16, 4)
        .transpose(0, 2, 1, 3, 4)
        .reshape(-1, 256, 4)
    )
    colors, ids = np.unique(pixels.reshape(-1, 4), axis=0, return_inverse=True)
    ids = ids.reshape(-1, 256)
    count = np.array([np.bincount(row, minlength=len(colors)) for row in ids])
    count[:, colors[:, 3] == 0] = 0
    rgb = colors[:, :3]
    grid = np.clip((rgb + step // 2) // step * step, 0, 256 - step)
    dist = ((rgb[:, None] - grid[None, :]) ** 2).sum(2)

    def choose(hist):
        # Greedily add the colour that saves most squared error, then swap
        # individual entries while a replacement improves the whole bank.
        best = np.full(len(hist), 200000)
        picked = []
        for _ in range(15):
            score = hist @ np.maximum(0, best[:, None] - dist)
            if score.max() == 0:
                break
            k = score.argmax()
            picked.append(k)
            best = np.minimum(best, dist[:, k])
        for _ in range(4):
            for j in range(len(picked)):
                others = picked[:j] + picked[j + 1 :]
                if others:
                    base = dist[:, others].min(1)
                    score = hist @ np.maximum(0, base[:, None] - dist)
                    if score.max() > score[picked[j]]:
                        picked[j] = score.argmax()
        return sorted(set(picked))

    groups = []
    loss = np.full(len(ids), 10**9)
    for _ in range(banks):
        g = choose(count[loss.argmax()])
        groups.append(g)
        loss = np.minimum(loss, count @ dist[:, g].min(1))
    best_cost = 10**15
    for _ in range(16):
        costs = np.stack([count @ dist[:, g].min(1) for g in groups])
        assignment = costs.argmin(0)
        cost = costs.min(0).sum()
        if cost >= best_cost:
            break
        best_cost = cost
        winner = groups, assignment
        groups = [
            choose(count[assignment == j].sum(0)) if (assignment == j).any() else g
            for j, g in enumerate(groups)
        ]
    groups, assignment = winner
    lines = []
    for g in groups:
        lines.append(
            " ".join(
                f"{0x8000 | (r >> 3) | ((s >> 3) << 5) | ((b >> 3) << 10):04X}"
                for r, s, b in grid[g]
            )
        )
    preview = Image.new("RGBA", (w, h))
    for i, (row, bank) in enumerate(zip(ids, assignment, strict=True)):
        g = groups[bank]
        indices = dist[row][:, g].argmin(1)
        opaque = colors[row, 3] > 0
        lines.append(
            f"{bank} " + "".join(f"{n:X}" for n in np.where(opaque, indices + 1, 0))
        )
        tile = np.zeros((256, 4), dtype=np.uint8)
        tile[opaque, :3] = grid[g][indices[opaque]]
        tile[opaque, 3] = 255
        preview.paste(
            Image.fromarray(tile.reshape(16, 16, 4)),
            (i % (w // 16) * 16, i // (w // 16) * 16),
        )
    folder = OUT / ("dialogue" if portrait else "four")
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{name}.txt").write_text("\n".join(lines) + "\n")
    preview.save(OUT / f"{name}.png")
    print(
        name,
        "RGB root mean square error",
        round(float(np.sqrt(best_cost / (count.sum() * 3))), 2),
    )


if __name__ == "__main__":
    for key in ("01D2", "02F", "03D2", "04DB3-D", "D"):
        convert(key)
