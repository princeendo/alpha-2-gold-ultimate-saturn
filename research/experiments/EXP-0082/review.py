"""Verify the two ending sequences and their artwork at native resolution."""

import hashlib
from collections import Counter
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from PIL import Image

OUT = Path("build/EXP-0082")
ROOT = Path("local/evidence/EXP-0082")
X = ROOT / "xmvsf-story"
A = ROOT / "sfa3-clear"
PICKS = {
    "XE": (X, [14100, 14500, 15800, 16100, 17100]),
    "AE": (
        A,
        [30800, 30950, 31350, 31800, 32100, 32350, 33500, 33700, 35250, 37400, 37800],
    ),
}


def read(folder, n):
    return Image.open(folder / f"{n}.png").convert("RGB")


def measure():
    frame = read(A, 31800).crop((0, 0, 384, 128))
    other = read(A, 32100)
    purple = set(frame.crop((0, 0, 120, 128)).get_flattened_data())
    pixels = {
        (x, y): frame.getpixel((x, y))
        for y in range(128)
        for x in range(384)
        if frame.getpixel((x, y)) not in purple
    }
    assert len(purple) == 8 and len(pixels) == 7910
    assert all(other.getpixel((x - 80, y)) == rgb for (x, y), rgb in pixels.items())
    xs, ys = zip(*pixels, strict=True)
    print("AE4 to AE5", len(pixels), min(xs), max(xs), min(ys), max(ys))
    with (OUT / "figure.tsv").open("w") as f:
        print("rgb\tpixels", file=f)
        for rgb, count in Counter(pixels.values()).most_common():
            print(bytes(rgb).hex().upper(), count, sep="\t", file=f)
    box = (0, 35, 81, 90)
    assert (
        read(A, 33700).crop(box).tobytes()
        == read(ROOT.parent / "EXP-0081/sfa3-blue", 3750).crop(box).tobytes()
    )
    box = (112, 32, 272, 128)
    for n in (14500, 15800, 17100):
        print(n, len(read(X, n).crop(box).getcolors(65536)))
    states = set()
    colours = set()
    base = read(X, 16914).crop(box)
    for n in range(16914, 16941):
        patch = read(X, n).crop(box)
        states.add(patch.tobytes())
        for a, b in zip(
            base.get_flattened_data(), patch.get_flattened_data(), strict=True
        ):
            if a != b:
                colours.update((a, b))
    print("Delta Red", len(states), len(colours))
    assert colours == {(255, g * 17, 0) for g in range(4, 13)}


def inventory():
    with (OUT / "frames.tsv").open("w") as f, (OUT / "writes.tsv").open("w") as log:
        print("source\tbytes\tsha256", file=f)
        print("route\tframe\taddress\tbefore\tafter", file=log)
        for d, first, last in [(X, 13500, 18300), (A, 30200, 38000)]:
            for line in (d / "log").read_text().splitlines():
                if " -> " in line:
                    t, addr, old, _, new = line.split()
                    assert int(t) < first
                    print(d.name, t, addr, old, new, sep="\t", file=log)
            for n in range(first, last + 1):
                p = d / f"{n}.png"
                data = p.read_bytes()
                assert data[:8] == b"\x89PNG\r\n\x1a\n"
                assert (
                    int.from_bytes(data[16:20]) == 384
                    and int.from_bytes(data[20:24]) == 224
                )
                print(
                    p.relative_to(ROOT),
                    len(data),
                    hashlib.sha256(data).hexdigest(),
                    sep="\t",
                    file=f,
                )


def package():
    guide = Path("build/EXP-0081/illustrated.md").read_text()
    gallery = "\n## Ending gallery\n"
    shots = {}
    with (OUT / "stills.tsv").open("w") as f:
        print("key\tsource\tbytes\tsha256", file=f)
        for prefix, (d, frames) in PICKS.items():
            for i, n in enumerate(frames, 1):
                key = f"{prefix}{i}"
                src = d / f"{n}.png"
                data = src.read_bytes()
                shots[key + ".png"] = data
                print(
                    key,
                    src,
                    len(data),
                    hashlib.sha256(data).hexdigest(),
                    sep="\t",
                    file=f,
                )
                gallery += f"\n**{key}** · Frame {n}\n\n![{key}]({key}.png)\n"
    guide = guide.replace(
        "## Portrait and sprite gallery", gallery + "\n## Portrait and sprite gallery"
    )
    for p in Path("build/EXP-0081").glob("??.png"):
        shots[p.name] = p.read_bytes()
    for name in ["cammy_ending_prompts.md", "ending_art_profile.md"]:
        guide = guide.replace("../../docs/" + name, name)
        shots[name] = Path("docs", name).read_bytes()
    for exp in ["0081", "0082"]:
        ref = f"research/experiments/EXP-{exp}/README.md"
        guide = guide.replace("../../" + ref, exp + ".md").replace(
            "../" + ref, exp + ".md"
        )
        shots[exp + ".md"] = Path(ref).read_bytes()
    for name in ["samples.csv", "evidence.tsv"]:
        shots[name] = Path("build/EXP-0081", name).read_bytes()
    for name in ["figure.tsv", "stills.tsv", "writes.tsv"]:
        shots[name] = (OUT / name).read_bytes()
    shots["cammy_art_profile.md"] = guide.encode()
    path = OUT / "cammy-ending-references.zip"
    with ZipFile(path, "w", ZIP_DEFLATED) as z:
        for name, data in shots.items():
            (OUT / name).write_bytes(data)
            z.writestr(name, data)
    with ZipFile(path) as z:
        assert z.testzip() is None and all(z.read(k) == v for k, v in shots.items())


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    inventory()
    measure()
    package()
