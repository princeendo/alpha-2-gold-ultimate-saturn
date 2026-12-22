import csv

import numpy as np
from dense import code, out, rgb, sat
from PIL import Image, ImageDraw

rows = sorted(
    [r for p in out.glob("sfz2al-*/stats") for r in csv.reader(p.open()) if int(r[6])]
)
sheet = Image.new("RGB", (770, 148 * len(rows)))
for j, (g, name, t, _x, _y, _size, n, k) in enumerate(rows):
    a = code(rgb(Image.open(sat / "stills" / name)))
    c = np.load(out / f"{g}-{int(name[:2], 16)}-dense" / (name + ".npy"))
    yy, xx = np.where(a != c)
    print(name, t, n, k, xx.min(), xx.max(), yy.min(), yy.max())
    for i, img in enumerate([a, c, np.where(a == c, 0, 4095)]):
        sheet.paste(
            Image.fromarray(((img[:, :, None] >> [8, 4, 0]) % 16 * 17).astype("uint8")),
            (i * 257, j * 148 + 18),
        )
    ImageDraw.Draw(sheet).text((0, j * 148), name + "   " + t + "   " + n)
    if name == "0E-Rolento-06.png":
        detail = Image.new("RGB", (3 * 320, 144 + 20))
        for col, title in enumerate(("Saturn", "CPS-2", "Changed pixels")):
            left = col * 257 + 56
            top = j * 148 + 18 + 56
            crop = sheet.crop((left, top, left + 80, top + 36))
            detail.paste(
                crop.resize((320, 144), Image.Resampling.NEAREST), (320 * col, 20)
            )
            ImageDraw.Draw(detail).text((col * 320, 2), title)
        detail.save(out / "rolento.png")
sheet.save(out / "sheet.png")
