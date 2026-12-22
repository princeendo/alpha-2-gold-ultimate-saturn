import csv
import hashlib
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

base = Path("build/EXP-0078")
sat = Path("build/endings")
rows = list(csv.DictReader((sat / "index.csv").open()))
assert len(rows) == 86
with (base / "manifest.tsv").open("w") as out:
    for path in sorted(base.glob("*/*.png")):
        print(
            path.relative_to(base),
            path.stat().st_size,
            hashlib.sha256(path.read_bytes()).hexdigest(),
            sep="\t",
            file=out,
        )
with (base / "matches.csv").open("w") as out:
    print(
        "set,file,frame,x,y,correlation,mae,exact_pct,arcade_mean,saturn_mean,rgb444_equal",
        file=out,
    )
    for game in ("sfz2al", "sfz2alj"):
        for i in range(18):
            folder = base / f"{game}-{i}"
            paths = sorted(folder.glob("*.png"))
            assert "Average speed" in (folder / "log").read_text()
            frames = np.stack([np.asarray(Image.open(f).convert("RGB")) for f in paths])
            for row in rows:
                if int(row["ending"], 16) != i:
                    continue
                path = sat / "stills" / row["file"]
                assert hashlib.sha256(path.read_bytes()).hexdigest() == row["sha256"]
                ref = np.asarray(Image.open(path).convert("RGB"), dtype=np.float32)
                h, w, _ = ref.shape
                target = ref[::4, ::4]
                target = target - target.mean()
                best = (-2,)
                for x in sorted({192 - w // 2, int(row["left"]) + 16}):
                    for y in (16, 24, 8, 0, 32):
                        a = frames[:, y : y + h : 4, x : x + w : 4].astype(np.float32)
                        a -= a.mean((1, 2, 3), keepdims=True)
                        scores = (a * target).sum((1, 2, 3)) / np.maximum(
                            1, np.sqrt((a * a).sum((1, 2, 3)) * (target * target).sum())
                        )
                        k = int(scores.argmax())
                        best = max(best, (scores[k], k, x, y))
                _, k, x, y = best
                crop = frames[k, y : y + h, x : x + w]
                if np.array_equal(crop >> 4, ref.astype(np.uint8) >> 4):
                    assert np.array_equal(crop, ref // 16 * 17)
                corr = np.corrcoef(crop.ravel(), ref.ravel())[0, 1]
                stats = (
                    corr,
                    np.abs(crop - ref).mean(),
                    100 * (crop == ref).all(2).mean(),
                    crop.mean(),
                    ref.mean(),
                )
                print(
                    game,
                    path.name,
                    paths[k].stem,
                    x,
                    y,
                    *(round(float(v), 4) for v in stats),
                    int(np.array_equal(crop >> 4, ref.astype(np.uint8) >> 4)),
                    sep=",",
                    file=out,
                )

pairs = list(csv.DictReader((base / "matches.csv").open()))
assert len(pairs) == 172
sheet = Image.new("RGB", (3 * 390, 29 * 108))
for j, (a, b) in enumerate(zip(pairs[:86], pairs[86:], strict=True)):
    ref = Image.open(sat / "stills" / a["file"]).convert("RGB")

    def read(r, ref=ref):
        directory = base / f"{r['set']}-{int(r['file'][:2], 16)}"
        frame = Image.open(directory / (r["frame"] + ".png")).convert("RGB")
        x, y = int(r["x"]), int(r["y"])
        return frame.crop((x, y, x + ref.width, y + ref.height))

    first = read(a)
    if first.tobytes() != read(b).tobytes():
        print("different", a["file"], a["frame"], b["frame"])
    for col, img in enumerate((ref, first)):
        img.thumbnail((190, 106))
        sheet.paste(img, (j % 3 * 390 + col * 193, j // 3 * 108))
sheet.save(base / "pairs.png")


overview = Image.new("RGB", (6 * 192, 14 * 130))
draw = ImageDraw.Draw(overview)
with (base / "routes.csv").open("w") as out:
    print("route,samples,exit_frame,mode,step", file=out)
    for folder in sorted(base.glob("*/")):
        if not folder.is_dir():
            continue
        lines = (folder / "log").read_text().splitlines()
        assert lines[0].split() == ["entry", "2", "2"]
        end, mode, step, _ = map(int, lines[-2].split())
        assert mode != 0xA0000 or step > 2
        files = sorted(folder.glob("*.png"))
        stride = 1 if folder.name.endswith("dense") else 20
        assert [int(f.stem) for f in files] == list(range(2400 + stride, end, stride))
        print(folder.name, len(files), end, mode, step, sep=",", file=out)
        if folder.name.startswith("sfa-") and folder.name.count("-") == 1:
            i = int(folder.name.split("-")[1])
            for j in range(6):
                f = files[(2 * j + 1) * len(files) // 12]
                frame = Image.open(f).convert("RGB")
                overview.paste(frame.resize((192, 112)), (192 * j, 130 * i))
                draw.text((192 * j, 130 * i + 112), f"{i:02X}   {f.stem}")
overview.save(base / "alpha.png")
for path in (base / "sfa-10").glob("*.png"):

    def panel(f):
        return Image.open(f).convert("RGB").crop((80, 16, 304, 144)).tobytes()

    assert panel(path) == panel(base / "sfa-10-alt" / path.name)
