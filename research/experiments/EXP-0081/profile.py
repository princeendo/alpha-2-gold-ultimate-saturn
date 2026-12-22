"""Measure RGB samples and package unmodified, local-only reference frames."""

import csv
import hashlib
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from PIL import Image, ImageChops

ROOT = Path("local/evidence")
OUT = Path("build/EXP-0081")
SOURCES = {
    "X1": "0081/xmvsf-cammy/1560.png",
    "X2": "0081/xmvsf-cammy/2100.png",
    "X3": "0081/xmvsf-dense/12790.png",
    "X4": "0081/xmvsf-dense/12720.png",
    "A1": "0081/sfa3-blue/3750.png",
    "A2": "0081/sfa3-blue/3150.png",
    "A3": "0081/sfa3-blue/3180.png",
    "A4": "0081/sfa3-blue/2550.png",
    "U1": "0081/sfa3u-blue/3750.png",
    "U4": "0081/sfa3u-blue/2550.png",
    "G1": "0067/shots/cammy-vs.png",
    "G2": "0068/cammy-none/entry-0010.png",
    "G3": "0069/t00-alpha/t-6C00.png",
    "G4": "0067/shots/cammy-fight.png",
}
REGIONS = [
    ("X3", "head", (103, 31, 158, 89)),
    ("X3", "guard", (120, 102, 164, 134)),
    ("X2", "cry", (88, 53, 109, 69)),
    ("A1", "eyes", (36, 54, 89, 72)),
    ("A1", "cheek", (27, 85, 50, 99)),
    ("A2", "braids", (280, 70, 299, 118)),
    ("G1", "head", (29, 43, 100, 109)),
    ("G1", "uniform", (46, 114, 116, 162)),
]


def collect():
    frames = {}
    with (OUT / "evidence.tsv").open("w") as file:
        print("key\tfile\tbytes\tsha256", file=file)
        for key, suffix in SOURCES.items():
            path = ROOT / ("EXP-" + suffix)
            raw = path.read_bytes()
            digest = hashlib.sha256(raw).hexdigest()
            if key.startswith("G"):
                exp, filename = suffix.split("/", 1)
                index = (ROOT / ("EXP-" + exp) / "screenshots.tsv").read_text()
                assert f"{filename}\t{len(raw)}\t{digest}" in index.splitlines()
            frames[key] = Image.open(path).convert("RGB")
            assert frames[key].size == (
                (352, 240) if key.startswith("G") else (384, 224)
            )
            print(key, path, len(raw), digest, sep="\t", file=file)
    return frames


def measure(im):
    # Two manually registered views, same size, no palette conversions.
    tests = [
        ("X1", "X3", (66, 13, 103, 50), (114, 53, 151, 90)),
        ("A1", "U1", (0, 0, 384, 224), (0, 0, 384, 224)),
        ("A4", "U4", (48, 24, 176, 168), (48, 24, 176, 168)),
    ]
    for a, b, left, right in tests:
        delta = ImageChops.difference(im[a].crop(left), im[b].crop(right))
        assert delta.getbbox() is None, (a, b, delta.getbbox())
        print(a, b, delta.size, "identical")
    print(
        "X4 figure, relative to (170,60)", im["X4"].crop((170, 60, 240, 190)).getbbox()
    )
    with (OUT / "samples.csv").open("w") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["key", "region", "rgb", "count", "x0", "y0", "x1", "y1"])
        for key, name, box in REGIONS:
            patch = im[key].crop(box)
            for n, rgb in sorted(patch.getcolors(65536), reverse=True):
                points = [
                    (x, y)
                    for y in range(patch.height)
                    for x in range(patch.width)
                    if patch.getpixel((x, y)) == rgb
                ]
                xs, ys = zip(*points, strict=True)
                writer.writerow(
                    [
                        key,
                        name,
                        bytes(rgb).hex().upper(),
                        n,
                        min(xs) + box[0],
                        min(ys) + box[1],
                        max(xs) + box[0],
                        max(ys) + box[1],
                    ]
                )


def package():
    path = OUT / "cammy-references.zip"
    guide = Path("docs/cammy_art_profile.md").read_text()
    for key in SOURCES:
        guide = guide.replace(f"**{key} ·", f"![{key}]({key}.png)\n\n**{key} ·")
    guide = guide.replace(
        "**A4 →", "![A4](A4.png) ![A2](A2.png) ![A3](A3.png)\n\n**A4 →"
    )
    guide = guide.replace(
        "**G1** is",
        "![G1](G1.png) ![G2](G2.png) ![G3](G3.png) ![G4](G4.png)\n\n**G1** is",
    )
    with ZipFile(path, "w", ZIP_DEFLATED) as z:
        guide_zip = guide.replace(
            "../research/experiments/EXP-0081/README.md", "experiment.md"
        )
        z.writestr("cammy_art_profile.md", guide_zip)
        z.write(Path(__file__).with_name("README.md"), "experiment.md")
        for name in ("cammy_ending_prompts.md", "ending_art_profile.md"):
            z.write(Path("docs") / name, name)
        (OUT / "illustrated.md").write_text(
            guide.replace("](../research/", "](../../research/")
            .replace(
                "](cammy_ending_prompts.md)", "](../../docs/cammy_ending_prompts.md)"
            )
            .replace("](ending_art_profile.md)", "](../../docs/ending_art_profile.md)")
        )
        for key, suffix in SOURCES.items():
            source = ROOT / ("EXP-" + suffix)
            z.write(source, key + ".png")
            (OUT / (key + ".png")).write_bytes(source.read_bytes())
        for src in [
            OUT / "evidence.tsv",
            OUT / "samples.csv",
        ]:
            z.write(src, src.name)
    with ZipFile(path) as z:
        assert z.testzip() is None
        for key, suffix in SOURCES.items():
            assert z.read(key + ".png") == (ROOT / ("EXP-" + suffix)).read_bytes()


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True, parents=True)
    measure(collect())
    package()
