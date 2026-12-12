"""Export selected illustrations and a separate lossless, exact-pixel inventory."""

import csv
import hashlib
import io
import sys
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path("local/evidence/EXP-0063")
OUT = Path("build/endings")
NAMES = (
    "Ryu",
    "Ken",
    "Akuma",
    "Charlie",
    "Chun-Li",
    "Adon",
    "Sodom",
    "Guy",
    "Birdie",
    "Rose",
    "M. Bison",
    "Sagat",
    "Dan",
    "Sakura",
    "Rolento",
    "Dhalsim",
    "Zangief",
    "Gen",
)
# Checkpoint-relative video frame, visible width and height. All start at y=24.
PICKS = {
    0: [
        (379, 256, 128),
        (1012, 256, 128),
        (1180, 256, 128),
        (1886, 192, 128),
        (2540, 160, 112),
        (3424, 160, 112),
    ],
    6: [(703, 224, 96), (1703, 192, 112), (3100, 192, 112)],
    10: [(294, 192, 112), (1180, 192, 112), (2700, 192, 128), (3340, 192, 128)],
    13: [
        (304, 224, 128),
        (1286, 224, 128),
        (1897, 224, 128),
        (2460, 192, 128),
        (3340, 192, 128),
        (3800, 192, 128),
    ],
}


def folder(i):
    return ROOT / f"art{i:02X}"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def inventory(ids):
    # Keep motion, fades and lighting. Use the whole upper display for this
    # pass so we also catch drawing outside the typical picture window.
    for i in ids:
        seen = {}
        name = f"{i:02X}-{NAMES[i]}"
        dest = OUT / "variants"
        dest.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(dest / f"{name}.zip", "w") as archive:
            report = io.StringIO()
            rows = csv.writer(report)
            rows.writerow(
                ["frame", "file", "bytes", "sha256", "capture_sha256", "capture_bytes"]
            )
            for src in sorted(folder(i).glob("*.png")):
                raw = src.read_bytes()
                frame = Image.open(io.BytesIO(raw)).crop((0, 0, 352, 160))
                key = digest(frame.tobytes())
                if key not in seen:
                    buf = io.BytesIO()
                    frame.save(buf, format="PNG", compress_level=2)
                    data = buf.getvalue()
                    item = f"{name}-{src.name}"
                    archive.writestr(item, data)
                    seen[key] = (item, len(data), digest(data))
                rows.writerow([src.stem, *seen[key], digest(raw), len(raw)])
            archive.writestr(
                "index.csv", report.getvalue(), compress_type=zipfile.ZIP_DEFLATED
            )
        print(name, len(seen), flush=True)


def gallery():
    dest = OUT / "stills"
    dest.mkdir(parents=True, exist_ok=True)
    seen = set()
    cards = []
    with (OUT / "index.csv").open("w", newline="") as stream:
        rows = csv.writer(stream)
        rows.writerow(
            [
                "ending",
                "name",
                "frame",
                "left",
                "top",
                "width",
                "height",
                "file",
                "bytes",
                "sha256",
                "colours",
            ]
        )
        for i in sorted(PICKS):
            for n, (t, w, h) in enumerate(PICKS[i], 1):
                src = folder(i) / f"{t:05}.png"
                x = (352 - w) // 2
                im = Image.open(src).crop((x, 24, x + w, 24 + h))
                key = (im.size, digest(im.tobytes()))
                if key in seen or not im.getbbox():
                    raise ValueError(src)
                seen.add(key)
                target = dest / f"{i:02X}-{NAMES[i]}-{n:02}.png"
                im.save(target)
                raw = target.read_bytes()
                rows.writerow(
                    [
                        f"{i:02X}",
                        NAMES[i],
                        t,
                        x,
                        24,
                        w,
                        h,
                        target.name,
                        len(raw),
                        digest(raw),
                        len(im.getcolors(w * h)),
                    ]
                )
                cards.append((im, f"{NAMES[i]}  /  {n:02}"))
    print(len(cards), "stills")
    sheet = Image.new("RGB", (1184, 112 + 192 * ((len(cards) + 3) // 4)), "#12131a")
    draw = ImageDraw.Draw(sheet)
    draw.text((30, 24), "Street Fighter Alpha 2 Gold", font=ImageFont.load_default(30))
    draw.text(
        (32, 67),
        f"SEGA SATURN    /    USA    /    ARCADE ENDINGS    /    {len(cards)} STILLS",
        font=ImageFont.load_default(14),
        fill="#e4bd77",
    )
    for k, (im, label) in enumerate(cards):
        x = 32 + 288 * (k % 4)
        y = 108 + 192 * (k // 4)
        sheet.paste(im, (x + (256 - im.width) // 2, y + (128 - im.height) // 2))
        draw.text((x, y + 139), label, font=ImageFont.load_default(16))
        draw.text(
            (x + 256, y + 140),
            f"{im.width} x {im.height}",
            anchor="ra",
            font=ImageFont.load_default(13),
            fill="#aaaabd",
        )
    sheet.save(OUT / "overview.png")
    with zipfile.ZipFile(OUT / "ending-stills.zip", "w") as z:
        for path in [
            OUT / "index.csv",
            OUT / "overview.png",
            *sorted(dest.glob("*.png")),
        ]:
            z.write(path, path.relative_to(OUT))


if __name__ == "__main__":
    if sys.argv[1:]:
        inventory(map(int, sys.argv[1:]))
    else:
        gallery()
